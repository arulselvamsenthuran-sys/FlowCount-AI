from typing import Literal
from pydantic import BaseModel, Field, model_validator


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class Point(BaseModel, strict=True, extra="forbid", allow_inf_nan=False):
    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)


class AnalysisRequest(BaseModel, strict=True, extra="forbid"):
    start: Point
    end: Point
    entry: Literal["left", "right"]

    @model_validator(mode="after")
    def distinct_points(self):
        if self.start == self.end:
            raise ValueError("Choose two distinct endpoints")
        return self




