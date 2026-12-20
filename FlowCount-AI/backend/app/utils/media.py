import av


class InvalidMedia(Exception):
    pass


def validate(container):
    if len(container.streams.video) != 1 or len(container.streams) > 5:
        raise InvalidMedia()
    stream = container.streams.video[0]
    w, h = stream.codec_context.width, stream.codec_context.height
    if (stream.codec_context.name not in {"h264", "hevc", "mpeg4", "av1", "vp9"}
            or min(w, h) < 96 or max(w, h) > 1920 or w*h > 2073600
            or w%2 or h%2 or stream.sample_aspect_ratio not in (None, 0, 1)
            or not stream.average_rate or not 1 <= stream.average_rate <= 60
            or not 0 <= stream.frames <= 900 or not stream.duration
            or not 0 < stream.duration * stream.time_base <= 15
            or not container.duration or not 0 < container.duration <= 15000000):
        raise InvalidMedia()
    stream.codec_context.thread_count = 2
    stream.codec_context.options = {"max_pixels":"2073600", "err_detect": "explode"}
    return stream


def open_input(path):
    with path.open("rb") as file:
        header = file.read(12)
    if header[4:8] != b"ftyp" or header[8:] not in (
            b"isom", b"iso2", b"iso4", b"iso5", b"iso6", b"mp41", b"mp42", b"avc1", b"M4V ", b"dash"):
        raise InvalidMedia()
    return av.open(str(path), format="mov", options={
        "protocol_whitelist": "file", "enable_drefs": "0", "use_absolute_path": "0",
        "max_streams": "5", "max_pixels": "2073600"})


def encoder(output, stream, width, height):
    video = output.add_stream("libx264", rate=stream.average_rate)
    video.codec_context.width, video.codec_context.height = width, height
    video.codec_context.pix_fmt = "yuv420p"
    video.codec_context.time_base = stream.time_base
    video.codec_context.thread_count = 2
    video.codec_context.options = {"preset": "superfast", "crf": "22", "bf": "0", "maxrate": "8M", "bufsize": "8M"}
    return video


