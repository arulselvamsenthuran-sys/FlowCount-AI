"""Local only. Use an independent timeline of [seconds, direction] pairs."""
import json
import shutil
import sys
import tempfile
from pathlib import Path
from time import perf_counter

from app.counting.engine import Counter, Config


def score(truth, events, tolerance=.45):
    remaining = sorted(truth)
    matched = duplicates = 0
    for event in sorted(events, key=lambda e: e["estimated_seconds"]):
        def eligible(row):
            return (row[1] == event["direction"] and
                    abs(row[0]-event["estimated_seconds"]) <= tolerance)
        pair = next(filter(eligible, remaining), None)
        if pair:
            remaining.remove(pair)
            matched += 1
        elif any(map(eligible, truth)):
            duplicates += 1
    stats = {}
    for direction in ("IN", "OUT"):
        expected = sum(row[1] == direction for row in truth)
        actual = sum(e["direction"] == direction for e in events)
        stats[direction] = dict(expected=expected, actual=actual, error=abs(expected-actual))
    return dict(**stats, matched=matched, missed=remaining, fp=len(events)-matched,
                fn=len(remaining), possible_duplicates=duplicates,
                precision=matched/len(events) if events else None,
                recall=matched/len(truth) if truth else None,
                f1=2*matched/(len(events)+len(truth)) if events or truth else None)


def run(spec):
    from app.api.models import AnalysisRequest
    from app.services.jobs import config
    from app.services.video_processor import process
    from app.detection.person_detector import Detector

    model = Detector(config)
    for case in spec:
        line = AnalysisRequest(**case["line"])
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            shutil.copyfile(case["file"], folder/"input.mp4")
            variants = [Counter(line, *case["size"], Config(**options)) for options in
                        [dict(clearance_fraction=0), dict(margin_ratio=.005), dict(margin_ratio=.015), dict(anchor_fraction=.95)]]
            def compare(i, t, people):
                for counter in variants:
                    counter.update(i, t, people)
            start = perf_counter()
            result = process(folder, line, config, model, lambda *args: None, compare)
            elapsed = perf_counter()-start
            print(case["file"], elapsed, (variants[0].frame+1)/elapsed)
            print(result)
            for events in [result["events"], *(v.events for v in variants)]:
                print(score(case["truth"], events))


if __name__ == "__main__":
    run(json.loads(Path(sys.argv[1]).read_text()))
