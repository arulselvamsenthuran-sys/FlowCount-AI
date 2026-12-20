import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.core.options import Options
from app.services.jobs import Job, config
from app.api.models import AnalysisRequest

LINE = dict(start=dict(x=0, y=.5), end=dict(x=1, y=.5), entry="left")
BASE = "/api/v1/analysis"


def test_private_results_and_expiration():
    with TestClient(app) as client:
        jobs = app.state.jobs
        path = Path(jobs.root.name)/"owned"
        path.mkdir()
        (path/"result.mp4").write_bytes(b"private")
        job = jobs.items["sample"] = Job(path, AnalysisRequest(**LINE), status="completed",
                                        start=time.monotonic()-1, end=time.monotonic())
        other = Job(path, job.line)
        for method, suffix in [("GET", "/status"), ("GET", "/result"), ("DELETE", "")]:
            response = client.request(method, BASE+"/sample"+suffix,
                                      headers={"Authorization": "Bearer "+other.token})
            assert response.status_code == 404
            assert response.headers["cache-control"] == "no-store"
            assert response.headers["x-frame-options"] == "DENY"
        headers = {"Authorization": "Bearer "+job.token}
        assert client.get(BASE+"/sample/result", headers=headers).content == b"private"
        job.end -= config.result_ttl + 1
        assert client.get(BASE+"/sample/status", headers=headers).status_code == 404
        time.sleep(.5)
        assert not path.exists()


def test_limits(monkeypatch):
    monkeypatch.setattr(config, "uploads_per_minute", 1)
    monkeypatch.setattr(config, "polls_per_minute", 1)
    with TestClient(app) as client:
        for method, url, first in [("POST", BASE, 415), ("GET", BASE+"/x/status", 404)]:
            assert client.request(method, url).status_code == first
            response = client.request(method, url, headers={"X-Forwarded-For":"192.0.2.2"})
            assert response.status_code == 429 and int(response.headers["retry-after"]) > 0


def test_invalid_schema():
    with pytest.raises(ValidationError):
        Options(environment="production", allowed_origins=["http://example.org"])
    for point in [dict(x=True,y=.2),dict(x="0",y=.2),dict(x=.1,y=.2,extra=0)]:
        with pytest.raises(ValidationError):
            AnalysisRequest(**dict(LINE,start=point))
    with TestClient(app) as client:
        r=client.post(BASE, files={"video":("a.mp4",b"data")},data={"line":"private-input"})
        assert r.status_code == 422 and "private-input" not in r.text


def test_timeout(monkeypatch):
    monkeypatch.setattr(config, "job_timeout", 0)
    with TestClient(app) as client:
        jobs=app.state.jobs
        path=Path(jobs.root.name)/"timeout"
        path.mkdir()
        job=jobs.items["short"]=Job(path, AnalysisRequest(**LINE))
        for _ in range(60):
            if job.end and not path.exists():
                break
            time.sleep(.05)
        assert job.status=="failed" and "timed out" in job.error
        assert not path.exists() and not jobs.full()
