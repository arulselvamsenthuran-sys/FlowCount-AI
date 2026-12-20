"""Run from backend with an owned synthetic MP4. No platform credentials."""
import json
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

import av
import httpx


def check(base, origin, sample):
    host = urlsplit(base)
    if host.scheme != "https" and host.hostname not in ("127.0.0.1", "localhost"):
        raise ValueError("Use HTTPS for a remote backend")
    api = base.rstrip("/") + "/api/v1"
    with httpx.Client(headers={"Origin": origin}, timeout=60) as client:
        for endpoint in ("health", "ready"):
            response = client.get(api+"/"+endpoint)
            response.raise_for_status()
            assert response.headers["access-control-allow-origin"] == origin
            print(endpoint, response.json())
        url = api+"/analysis"
        pre = client.options(url, headers={"Access-Control-Request-Method":"POST",
                                         "Access-Control-Request-Headers":"authorization,content-type"})
        assert pre.status_code == 200 and pre.headers["access-control-allow-origin"] == origin
        assert client.post(url,content=b"invalid").status_code == 415
        gate = dict(start=dict(x=.24,y=.1),end=dict(x=.24,y=.99),entry="left")
        start = time.monotonic()
        response = client.post(url, files={"video":("synthetic.mp4",Path(sample).read_bytes())},
                               data={"line":json.dumps(gate)})
        response.raise_for_status()
        job = response.json()
        url += "/"+job["job_id"]
        headers = {"Authorization":"Bearer "+job["token"]}
        try:
            assert client.get(url+"/status").status_code == 404
            while time.monotonic()-start < 340:
                state = client.get(url+"/status",headers=headers).json()
                if state["status"] in ("completed","failed"):
                    break
                time.sleep(.5)
            assert state["status"] == "completed", state.get("error")
            assert len(state["events"]) == state["total_in"] + state["total_out"]
            assert client.get(url+"/result").status_code == 404
            assert client.get(url+"/result",headers={**headers,"Range":"bytes=0-99"}).status_code == 206
            import io
            with av.open(io.BytesIO(client.get(url+"/result",headers=headers).content)) as video:
                assert sum(1 for _ in video.decode(video=0)) == state["processed_frames"]
            print({k:state[k] for k in ("total_in","total_out","processed_frames","processing_time_seconds")})
        finally:
            assert client.delete(url,headers=headers).status_code == 200
        assert client.get(url+"/status",headers=headers).status_code == 404


if __name__ == "__main__":
    check(*sys.argv[1:])
