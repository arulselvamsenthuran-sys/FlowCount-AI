import json
import time
from pathlib import Path

import av
import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient
from ultralytics.utils import ASSETS

from app.main import app
from app.services.jobs import config
from app.api.models import AnalysisRequest
from app.detection.person_detector import Detector
from app.services.video_processor import process

LINE = dict(start=dict(x=.1, y=.5), end=dict(x=.9, y=.5), entry="left")


def fixture(path, kind, count=10, rotation=0):
    image = cv2.imread(str(ASSETS/"bus.jpg"))
    if kind == "one":
        image = image[320:970, 65:220]
    with av.open(str(path), "w") as out:
        stream = out.add_stream("libx264", rate=10)
        stream.codec_context.width, stream.codec_context.height = 1280, 720
        stream.codec_context.pix_fmt = "yuv420p"
        stream.set_display_rotation(rotation)
        scaled = cv2.resize(image, (round(720*image.shape[1]/image.shape[0]), 720))
        for i in range(count):
            img = np.zeros((720,1280,3), np.uint8)
            if kind != "empty":
                x = 200+i*3
                img[:,x:x+scaled.shape[1]] = scaled
            for packet in stream.encode(av.VideoFrame.from_ndarray(img, format="bgr24")):
                out.mux(packet)
        for packet in stream.encode():
            out.mux(packet)


def test_inference(tmp_path):
    model = Detector(config)
    for kind in ["multiple", "one", "empty", "multiple"]:
        fixture(tmp_path/"input.mp4", kind)
        rows = []
        start = time.perf_counter()
        process(tmp_path, AnalysisRequest(**LINE), config, model, lambda *args: None,
                lambda i,t,people: rows.append([p.track_id for p in people]))
        elapsed = time.perf_counter()-start
        print(kind, elapsed, len(rows)/elapsed, rows)
        assert len(rows)==10
        if kind == "empty":
            assert not any(rows)
        else:
            assert all(1 in row for row in rows)
            assert (len(rows[0]) == 1) == (kind == "one")


def submit(client, data, name="clip.mp4", line=LINE):
    return client.post("/api/v1/analysis", files={"video":(name,data,"video/mp4")},
                       data={"line":json.dumps(line)})


def access(response):
    assert response.status_code == 202, response.text
    job = response.json()
    return "/api/v1/analysis/"+job["job_id"], {"Authorization":"Bearer "+job["token"]}


def wait(client, base, headers):
    for _ in range(600):
        result = client.get(base+"/status", headers=headers).json()
        if result["status"] in ("completed","failed"):
            return result
        time.sleep(.15)
    pytest.fail("timeout")


def test_validation_and_queue(tmp_path):
    with TestClient(app) as client:
        assert submit(client,b"x","bad.avi").status_code == 400
        assert submit(client,b"").status_code == 413
        assert submit(client,bytes(25_000_001)).status_code == 413
        assert submit(client,b"x",line=dict(LINE,end=dict(x=2,y=1))).status_code==422
        assert client.get("/api/v1/analysis/unknown/status").status_code==404
        fixture(tmp_path/"long.mp4","empty",151)
        bad = [b"not video", b"xxxxftypisom"+bytes(200), (tmp_path/"long.mp4").read_bytes()]
        jobs = [access(submit(client,data)) for data in bad]
        assert submit(client,b"x").status_code == 429
        for base,headers in jobs:
            assert wait(client,base,headers)["status"]=="failed"


def test_job(tmp_path):
    path = tmp_path/"people.mp4"
    fixture(path,"multiple",30)
    with TestClient(app) as client:
        data = path.read_bytes()
        base,headers = access(submit(client,data))
        for suffix in ("/status","/result"):
            assert client.get(base+suffix).status_code == 404
        assert client.delete(base).status_code == 404
        time.sleep(.3)
        assert client.delete(base,headers=headers).json()["status"]=="cancelled"
        base,headers = access(submit(client,data))
        result = wait(client,base,headers)
        print(result)
        assert result["progress"]==100 and result["processed_frames"]==30
        assert client.get(base+"/result",headers=dict(headers,Range="bytes=0-99")).status_code==206
        output = tmp_path/"out.mp4"
        output.write_bytes(client.get(base+"/result",headers=headers).content)
        with av.open(str(output)) as video:
            stream = video.streams.video[0]
            assert stream.codec_context.name=="h264" and stream.codec_context.pix_fmt=="yuv420p"
            assert video.duration==3000000 and (stream.codec_context.width,stream.codec_context.height)==(1280,720)
            assert len(list(video.decode(stream)))==30
        client.delete(base,headers=headers)
        time.sleep(.6)
        assert not list(Path(app.state.jobs.root.name).iterdir())


def test_limit_and_rotation(tmp_path):
    path = tmp_path/"limit.mp4"
    fixture(path,"empty",150,90)
    raw = path.read_bytes()
    # Append an ISO BMFF free-space atom to reach exactly 25 decimal MB.
    remaining = 25_000_000 - len(raw)
    data = raw + remaining.to_bytes(4,"big") + b"free" + bytes(remaining-8)
    with TestClient(app) as client:
        base, headers = access(submit(client,data))
        final = wait(client,base,headers)
        print("limit",final)
        assert final["status"]=="completed"
        path.write_bytes(client.get(base+"/result",headers=headers).content)
        with av.open(str(path)) as video:
            track = video.streams.video[0]
            assert (track.cctx.width, track.cctx.height)==(720,1280)
            assert video.duration==15000000 and track.frames==150


if __name__=="__main__":
    fixture(Path("../../.tools/people.mp4"),"multiple",30)


