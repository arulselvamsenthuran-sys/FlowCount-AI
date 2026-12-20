"""Per-video finite gate counter in oriented source pixels."""
from dataclasses import dataclass
from math import dist, hypot, isfinite

Point = tuple[float, float]


@dataclass(frozen=True)
class Config:
    margin_ratio: float = .01
    min_pixels: float = 2
    gap_seconds: float = .6
    clearance_fraction: float = .07
    confirmation_seconds: float = .03
    reversal_seconds: float = .18
    reversal_window: float = .4
    anchor_fraction: float = 1.0


@dataclass
class Track:
    point: Point
    time: float
    distance: float
    side: int
    last_event: float = -1
    candidate_since: float | None = None
    hit: tuple[Point, float] | None = None


class Counter:
    def __init__(self, line, width: int, height: int, config=Config()):
        self.config = config
        self.width, self.height = width, height
        self.margin = max(config.min_pixels, min(width, height)*config.margin_ratio)
        self.a, b = [(round(p.x*(width-1)), round(p.y*(height-1)))
                     for p in (line.start, line.end)]
        length = dist(self.a, b)
        if not length or line.entry not in ("left", "right"):
            raise ValueError("Invalid gate")
        self.length = length
        self.ux, self.uy = [(v-u)/length for u, v in zip(self.a, b)]
        self.entry = -1 if line.entry == "left" else 1
        self.active: dict[int, Track] = {}
        self.events = []
        self.frame = self.time = -1
        self.ins = self.outs = 0

    def intersection(self, old, point, d):
        # The most recent zero crossing supersedes any earlier touch.
        f = old.distance / (old.distance-d)
        x, y = [u+f*(v-u) for u, v in zip(old.point, point)]
        projection = (x-self.a[0])*self.ux + (y-self.a[1])*self.uy
        if -1e-8 <= projection <= self.length+1e-8:
            return (x, y), old.time+f*(self.time-old.time)
        return None

    def update(self, frame, seconds, people):
        if not isinstance(frame, int) or frame <= self.frame or not isfinite(seconds) or seconds <= self.time:
            return
        self.frame, self.time = frame, seconds
        self.active = {k: t for k, t in self.active.items()
                       if seconds-t.time <= self.config.gap_seconds}
        for person in people:
            ident = person.track_id
            if not isinstance(ident, int) or len(person.bounding_box) != 4:
                continue
            l, top, r, bottom = person.bounding_box
            if (ident <= 0 or not 0 < person.confidence <= 1 or
                    not 0 <= l < r <= self.width or not 0 <= top < bottom <= self.height):
                continue
            point = ((l+r)/2, top+(bottom-top)*self.config.anchor_fraction)
            self.observe(ident, point, bottom-top)

    def observe(self, ident, point, box_height):
        x, y = point
        d = self.ux*(y-self.a[1])-self.uy*(x-self.a[0])
        side = 1 if d > self.margin else -1 if d < -self.margin else 0
        old = self.active.get(ident)
        if old and old.time == self.time:
            return
        current = Track(point, self.time, d, side)
        self.active[ident] = current
        if not old or not old.side:
            return
        # Reject discontinuities, allowing more travel across missing frames.
        limit = min(.65, .22 + 2*(self.time-old.time))
        if hypot((x-old.point[0])/self.width, (y-old.point[1])/self.height) > limit:
            return
        current.last_event = old.last_event
        hit = old.hit
        if old.distance != d and old.distance*d <= 0:
            hit = self.intersection(old, point, d)
        # Accumulate evidence on the far half of the band. A hit still
        # requires full clearance on the confirming frame, including at EOF.
        since = old.candidate_since
        if since is None or self.time-old.time > .12:
            since = self.time
        if not side:
            current.side, current.hit = old.side, hit
            if hit and d*old.side < -.5*self.margin:
                current.candidate_since = since
        elif side != old.side and hit:
            # Near a tall box, a stride or a partial detection can move the
            # apparent feet across both margins without a completed crossing.
            reversing = self.time-old.last_event < self.config.reversal_window
            dwell = self.config.reversal_seconds if reversing else self.config.confirmation_seconds
            if abs(old.distance) <= self.margin:
                # Require sustained support before accepting a single clear sample.
                dwell = max(dwell, 2*self.config.confirmation_seconds)
            depth = self.config.clearance_fraction * (2 if reversing else 1)
            if abs(d) < box_height*depth and self.time-since < dwell:
                current.side, current.hit = old.side, hit
                current.candidate_since = since
                return
            current.last_event = self.time
            entering = side == self.entry
            self.ins += int(entering)
            self.outs += int(not entering)
            self.events.append(dict(
                event_id=len(self.events)+1, track_id=ident,
                direction="IN" if entering else "OUT", frame_index=self.frame,
                timestamp_seconds=self.time, intersection_point=hit[0],
                estimated_seconds=hit[1], in_total=self.ins, out_total=self.outs))

    def result(self, duration):
        """Read-only finalization. Never extrapolate across missing samples."""
        return dict(events=self.events, total_in=self.ins, total_out=self.outs,
                    total_crossings=len(self.events), video_duration_seconds=duration)
