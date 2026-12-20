from typing import Literal
from pydantic import Field, model_validator
from app.core.config import Settings


class Options(Settings):
    model: Literal["yolov8n.pt", "yolov8s.pt"] = "yolov8n.pt"
    device: Literal["cpu", "auto"] = "cpu"
    confidence: float = Field(.1, gt=0, le=1)
    iou: float = Field(.7, gt=0, le=1)
    image_size: int = Field(640, ge=320, le=1280, multiple_of=32)
    track_high: float = Field(.25, gt=0, le=1)
    track_low: float = Field(.1, gt=0, le=1)
    new_track: float = Field(.3, gt=0, le=1)
    match_threshold: float = Field(.8, gt=0, le=1)
    track_buffer: int = Field(30, ge=1, le=150)
    cpu_threads: int = Field(4, ge=1, le=16)
    job_timeout: int = Field(300, ge=10, le=1800)
    result_ttl: int = Field(600, ge=10, le=3600)
    uploads_per_minute: int = Field(20, ge=1, le=500)
    polls_per_minute: int = Field(600, ge=120, le=5000)
    retained_jobs: int = Field(12, ge=1, le=32)
    output_mb: int = Field(32, ge=20, le=100)
    upload_timeout: int = Field(60, ge=5, le=300)
    queue_size: int = Field(2, ge=1, le=5)

    @model_validator(mode="after")
    def thresholds(self):
        if not self.confidence <= self.track_low < self.track_high <= self.new_track:
            raise ValueError("Check detection and tracking thresholds")
        return self
