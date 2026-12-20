import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from app.main import app
from app.api.models import AnalysisRequest
from app.core.config import Settings

client = TestClient(app)


def test_health():
    origin = "http://localhost:3000"
    response = client.get("/api/v1/health", headers={"Origin": origin})
    assert response.json() == {"status": "ok"}
    assert response.headers["access-control-allow-origin"] == origin
    assert response.headers["x-content-type-options"] == "nosniff"


def test_origin_and_missing_route():
    response = client.get("/missing", headers={"Origin": "https://invalid.example"})
    assert "access-control-allow-origin" not in response.headers
    assert response.status_code == 404 and "error" in response.json()
    with pytest.raises(ValidationError):
        Settings(allowed_origins=["https://*.example.com"])


def test_line():
    point = {"x": 0, "y": 0}
    for end in [point, {"x": 2, "y": 0}]:
        with pytest.raises(ValidationError):
            AnalysisRequest(start=point, end=end, entry="left")
