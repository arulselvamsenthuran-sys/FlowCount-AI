import asyncio
import secrets
import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import FileResponse, JSONResponse
from starlette.datastructures import UploadFile
from starlette.exceptions import HTTPException

from app.api.models import AnalysisRequest
from app.services.jobs import Job

router = APIRouter(prefix="/api/v1/analysis")
LIMIT = 25_000_000


def reject(code, message):
    return JSONResponse({"error": {"message": message}}, status_code=code)


@router.post("", status_code=202)
async def upload(request: Request):
    jobs = request.app.state.jobs
    if jobs.full():
        return reject(429, "Queue full. Try again shortly.")
    jobs.uploading += 1
    folder = None
    try:
        async with asyncio.timeout(60):
            async with request.form(max_files=1, max_fields=1, max_part_size=2048) as form:
                video, raw = form.get("video"), form.get("line")
                if (not isinstance(video, UploadFile) or not video.filename
                        or not video.filename.lower().endswith(".mp4") or not isinstance(raw, str)):
                    return reject(400, "Provide an MP4 and counting line.")
                if not video.size or video.size > LIMIT:
                    return reject(413, "Video must be nonempty and at most 25 MB.")
                line = AnalysisRequest.model_validate_json(raw)
                folder = Path(tempfile.mkdtemp(dir=jobs.root.name))
                with (folder/"input.mp4").open("xb") as dest:
                    while chunk := await video.read(512*1024):
                        dest.write(chunk)
        key = secrets.token_urlsafe(24)
        job = jobs.items[key] = Job(folder, line)
        folder = None
        return {"job_id": key, "token": job.token}
    except (ValueError, HTTPException):
        return reject(422, "Invalid multipart data or line coordinates.")
    except TimeoutError:
        return reject(408, "Upload timed out.")
    finally:
        jobs.uploading -= 1
        if folder:
            shutil.rmtree(folder, ignore_errors=True)


def lookup(request, key):
    job = request.app.state.jobs.items.get(key)
    supplied = request.headers.get("authorization", "").encode()
    if not job or job.removed or not secrets.compare_digest(supplied, ("Bearer "+job.token).encode()):
        raise HTTPException(404)
    return job


@router.get("/{key}/status")
async def status(key: str, request: Request):
    return lookup(request, key).snapshot(key)


@router.delete("/{key}")
async def remove(key: str, request: Request):
    job = lookup(request, key)
    job.removed = True
    return {"status": "cancelled" if not job.end else "deleted"}


@router.get("/{key}/result")
async def result(key: str, request: Request):
    job = lookup(request, key)
    if job.status != "completed":
        return reject(409, "Result unavailable.")

    class Playback(FileResponse):
        async def __call__(self, *args, **kwargs):
            job.readers += 1
            try:
                await super().__call__(*args, **kwargs)
            finally:
                job.readers -= 1

    return Playback(job.folder/"result.mp4", media_type="video/mp4")


class UploadLimit:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST":
            return await self.app(scope, receive, send)
        size = 0
        limit = LIMIT + 16384
        length = dict(scope["headers"]).get(b"content-length", b"0")
        if not length.isdigit() or len(length)>10 or int(length)>limit:
            return await reject(413, "Upload exceeds limit.")(scope, receive, send)

        async def bounded():
            nonlocal size
            message = await receive()
            size += len(message.get("body", b""))
            if size > limit:
                raise HTTPException(413)
            return message
        await self.app(scope, bounded, send)
