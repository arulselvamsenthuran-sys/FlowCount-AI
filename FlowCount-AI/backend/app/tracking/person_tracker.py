from dataclasses import dataclass
from types import SimpleNamespace
from ultralytics.trackers.byte_tracker import BYTETracker


@dataclass(frozen=True, slots=True)
class Person:
    frame_index: int
    timestamp_seconds: float
    track_id: int
    bounding_box: tuple[float, float, float, float]
    confidence: float
    center_point: tuple[float, float]
    bottom_center_point: tuple[float, float]


class Tracker:
    def __init__(self, config, fps):
        self.engine = BYTETracker(SimpleNamespace(
            track_high_thresh=config.track_high, track_low_thresh=config.track_low,
            new_track_thresh=config.new_track, match_thresh=config.match_threshold,
            track_buffer=max(1, round(config.track_buffer * fps / 30)), fuse_score=True))
        self.engine.reset()

    def update(self, boxes, index, seconds) -> list[Person]:
        people = []
        for row in self.engine.update(boxes):
            x, y, r, b, ident, score = map(float, row[:6])
            middle = (x+r)/2
            people.append(Person(index, seconds, int(ident), (x, y, r, b),
                                 score, (middle, (y+b)/2), (middle, b)))
        return people
