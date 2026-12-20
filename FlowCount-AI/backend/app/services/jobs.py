import asyncio
import multiprocessing as mp
import secrets
import shutil
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from contextlib import asynccontextmanager

from app.api.models import AnalysisRequest
from app.core.options import Options

config = Options()


@dataclass
class Job:
    folder: Path
    line: AnalysisRequest
    token: str = field(default_factory=lambda: secrets.token_urlsafe(32))
    status: str = "queued"
    processed: int = 0
    total: int = 0
    error: str | None = None
    start: float = 0
    end: float = 0
    readers: int = 0
    summary: dict = field(default_factory=dict)
    removed: bool = False

    def snapshot(self, key):
        return dict(**self.summary, job_id=key, status=self.status, processed_frames=self.processed,
                    total_frames=self.total, error=self.error,
                    progress=100 if self.status == "completed" else min(
                        99, self.processed * 100 // max(1, self.total)),
                    processing_time_seconds=round((self.end or time.monotonic())-self.start, 2)
                    if self.start else 0)


def run_worker(pipe, options):
    from app.services.video_processor import worker
    worker(pipe, options)


class Jobs:
    def __init__(self):
        self.root = tempfile.TemporaryDirectory(prefix="flowcount-", ignore_cleanup_errors=True)
        self.items = {}
        self.windows = {}
        self.uploading = 0
        self.process = None

    def retry_after(self, peer, upload):
        # Single event loop. Bound peer cardinality even during bursts.
        now = int(time.monotonic())
        key = (peer, upload)
        until, count = self.windows.get(key, (0, 0))
        if now >= until:
            if len(self.windows) >= 2048:
                self.windows = {k:v for k,v in self.windows.items() if v[0] > now}
                if len(self.windows) >= 2048:
                    return 60
            until, count = now + 60, 0
        limit = config.uploads_per_minute if upload else config.polls_per_minute
        if count >= limit:
            return until - now
        self.windows[key] = until, count + 1
        return 0

    def full(self):
        active = sum(not j.end for j in self.items.values())
        return (active+self.uploading >= config.queue_size+1
                or len(self.items)+self.uploading >= config.retained_jobs)

    ready = False

    def spawn(self):
        ctx = mp.get_context("spawn")
        self.pipe, child = ctx.Pipe()
        self.process = ctx.Process(target=run_worker, args=(child, config), daemon=True)
        self.process.start()
        child.close()

    async def warmup(self):
        try:
            self.spawn()
            self.pipe.send((None, None))
            async with asyncio.timeout(config.job_timeout):
                while not self.pipe.poll():
                    if not self.process.is_alive():
                        raise RuntimeError
                    await asyncio.sleep(.1)
                if self.pipe.recv() != ("ready",):
                    raise RuntimeError
            self.ready = True
        except Exception:
            await self.stop()
            await asyncio.sleep(5)

    async def stop(self):
        self.ready = False
        if self.process:
            if self.process.is_alive():
                self.process.kill()
            await asyncio.to_thread(self.process.join)
            self.pipe.close()
            self.process.close()
            self.process = None

    async def execute(self, job):
        job.start = time.monotonic()
        job.status = "validating"
        try:
            if not self.process:
                self.spawn()
            self.pipe.send((job.folder, job.line))
            while not job.removed:
                if time.monotonic()-job.start > config.job_timeout:
                    raise TimeoutError
                if not self.pipe.poll():
                    if not self.process.is_alive():
                        raise RuntimeError
                    await asyncio.sleep(.04)
                    continue
                stage, *data = self.pipe.recv()
                job.status = stage
                if stage == "completed":
                    self.ready = True
                    job.summary = data[0]
                    break
                if stage == "failed":
                    job.error = data[0]
                    if config.environment == "production" and data[0].startswith("Analysis failed"):
                        await self.stop()
                    break
                job.processed, job.total = data
            if job.removed:
                await self.stop()
                job.status = "cancelled"
        except Exception as exc:
            await self.stop()
            job.status = "failed"
            job.error = "Processing timed out." if isinstance(exc, TimeoutError) else "Worker unavailable."
        job.end = time.monotonic()
        try:
            (job.folder/"input.mp4").unlink(missing_ok=True)
        except OSError:
            job.removed = True
        if job.status != "completed":
            shutil.rmtree(job.folder, ignore_errors=True)

    async def loop(self):
        while True:
            for key, job in list(self.items.items()):
                if job.end and time.monotonic()-job.end >= config.result_ttl:
                    job.removed = True
                if job.removed and not job.readers and (job.end or not job.start):
                    shutil.rmtree(job.folder, ignore_errors=True)
                    if not job.folder.exists():
                        self.items.pop(key)
            await asyncio.sleep(.2)

    async def dispatch(self):
        while True:
            if config.environment == "production":
                if self.process and not self.process.is_alive():
                    await self.stop()
                if not self.process:
                    await self.warmup()
                    continue
            job = next((j for j in self.items.values() if not j.removed and not j.start), None)
            if job:
                await self.execute(job)
            else:
                await asyncio.sleep(.08)


@asynccontextmanager
async def lifespan(app):
    jobs = app.state.jobs = Jobs()
    tasks = [asyncio.create_task(jobs.loop()), asyncio.create_task(jobs.dispatch())]
    try:
        yield
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        await jobs.stop()
        jobs.root.cleanup()

