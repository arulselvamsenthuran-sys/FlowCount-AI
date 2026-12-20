from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


def test_release_allowlist():
    root = Path(__file__).resolve().parents[1]
    files = (root / "space_files.txt").read_text().splitlines()
    sources = {p.relative_to(root).as_posix() for p in (root / "app").rglob("*.py")}
    assert set(files) == sources | {"Dockerfile", ".dockerignore", "README.md", "requirements.txt"}
    for name in files:
        path = (root / name).resolve(strict=True)
        assert path.is_relative_to(root) and path.is_file()


def test_ready_requires_live_warmed_worker():
    class Worker:
        alive = True

        def is_alive(self):
            return self.alive

    with TestClient(app) as client:
        jobs = app.state.jobs
        assert client.get("/api/v1/health").status_code == 200
        cold = client.get("/api/v1/ready")
        assert cold.status_code == 503 and cold.headers["retry-after"] == "5"
        worker = Worker()
        try:
            jobs.process = worker
            jobs.ready = True
            assert client.get("/api/v1/ready").json() == {"status": "ready"}
            worker.alive = False
            assert client.get("/api/v1/ready").status_code == 503
        finally:
            jobs.process = None
