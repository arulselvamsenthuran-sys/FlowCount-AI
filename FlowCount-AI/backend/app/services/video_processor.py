from pathlib import Path
import av
from app.counting.engine import Counter
import cv2
from app.utils.media import validate, open_input, encoder, InvalidMedia
from app.services.annotation import annotate
from app.tracking.person_tracker import Tracker


def process(folder: Path, line, config, detector, report, consume=None):
    """consume(index, seconds, people) is called even for frames without tracks."""
    target = folder / "result.mp4"
    path = folder/"input.mp4"
    with open_input(path) as probe:
        video_stream = validate(probe)
        total = video_stream.frames
        if not total:
            # Fragmented MP4 may omit frame count. Bound packet enumeration,
            # then require an exact match with decoded presentation frames.
            for packet in probe.demux(video_stream):
                if packet.size:
                    total += 1
                    if total > 900:
                        raise InvalidMedia()
            if not total:
                raise InvalidMedia()
    with open_input(path) as source:
        stream = validate(source)
        tracker = Tracker(config, float(stream.average_rate))
        report("processing", 0, total)
        previous = -1
        count = 0
        with av.open(str(target), "w", options={"movflags": "+faststart"}) as output:
            for index, frame in enumerate(source.decode(stream)):
                if (frame.is_corrupt or frame.pts is None or index >= total or
                        (frame.width, frame.height) != (stream.codec_context.width, stream.codec_context.height)):
                    raise InvalidMedia()
                if not index:
                    origin = frame.pts
                pts = frame.pts - origin
                seconds = float(pts * stream.time_base)
                if pts <= previous or seconds >= 15:
                    raise InvalidMedia()
                previous = pts
                image = frame.to_ndarray(format="bgr24")
                rotation = frame.rotation % 360
                if rotation not in (0, 90, 180, 270):
                    raise InvalidMedia()
                if rotation:
                    image = cv2.rotate(image, {90: cv2.ROTATE_90_COUNTERCLOCKWISE,
                                               180: cv2.ROTATE_180, 270: cv2.ROTATE_90_CLOCKWISE}[rotation])
                height, width = image.shape[:2]
                if not index:
                    counter = Counter(line, width, height)
                    video = encoder(output, stream, width, height)
                people = tracker.update(detector.detect(image), index, seconds)
                if consume:
                    consume(index, seconds, people)
                counter.update(index, seconds, people)
                annotate(image, people, line, counter.ins, counter.outs)
                encoded = av.VideoFrame.from_ndarray(image, format="bgr24")
                encoded.pts, encoded.time_base = pts, stream.time_base
                for packet in video.encode(encoded):
                    output.mux(packet)
                count += 1
                if count % 5 == 0 or count == total:
                    if target.exists() and target.stat().st_size > config.output_mb * 1_000_000:
                        raise InvalidMedia()
                    report("processing", count, total)
            if count != total:
                raise InvalidMedia()
            report("encoding", count, total)
            for packet in video.encode():
                output.mux(packet)
        if target.stat().st_size > config.output_mb * 1_000_000:
            raise InvalidMedia()
        with av.open(str(target)) as check:
            result = check.streams.video[0]
            if (result.codec_context.name != "h264" or result.codec_context.pix_fmt != "yuv420p"
                    or (result.codec_context.width, result.codec_context.height) != (width, height) or result.frames != count
                    or abs(result.duration*result.time_base-stream.duration*stream.time_base)
                    > max(.05, 1/stream.average_rate)):
                raise RuntimeError("Encoding failed")
            return counter.result(float(stream.duration*stream.time_base))


def worker(pipe, config):
    from app.detection.person_detector import Detector
    cv2.setNumThreads(1)
    detector = None
    while True:
        try:
            folder, line = pipe.recv()
        except EOFError:
            return
        try:
            if detector is None:
                detector = Detector(config)
            if folder is None:
                import numpy as np
                detector.detect(np.zeros((320, 320, 3), dtype=np.uint8))
                pipe.send(("ready",))
                continue
            summary = process(folder, line, config, detector, lambda *event: pipe.send(event))
            pipe.send(("completed", summary))
        except (InvalidMedia, av.error.InvalidDataError):
            pipe.send(("failed", "Invalid MP4. Check duration, resolution, frame rate and file integrity."))
        except Exception:
            pipe.send(("failed", "Analysis failed. Check model installation or try another MP4."))
            detector = None


