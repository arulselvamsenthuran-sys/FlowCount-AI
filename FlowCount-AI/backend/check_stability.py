"""Local sequential API smoke test with an authorized MP4. No token logging."""
import json
import sys
import time
from pathlib import Path

import psutil
from fastapi.testclient import TestClient
from app.main import app


def run(path):
    data = Path(path).read_bytes()
    gate = dict(start=dict(x=.51, y=.725), end=dict(x=.82, y=.725))
    start = time.monotonic()
    with TestClient(app) as client:
        jobs = app.state.jobs
        expected = {}
        for n in range(10):
            direction = "left" if n % 2 == 0 else "right"
            begin = time.monotonic()
            response = client.post("/api/v1/analysis", files={"video": ("sample.mp4",data)},
                                   data={"line": json.dumps(dict(gate, entry=direction))})
            assert response.status_code == 202
            access = response.json()
            url = "/api/v1/analysis/"+access["job_id"]
            headers = {"Authorization":"Bearer "+access["token"]}
            while time.monotonic()-begin < 320:
                status = client.get(url+"/status",headers=headers).json()
                if status["status"] == "completed":
                    break
                assert status["status"] != "failed"
                time.sleep(.5)
            assert status["status"] == "completed"
            assert status["events"] == expected.setdefault(direction,status["events"])
            assert client.get(url+"/result",headers=headers).status_code == 200
            assert client.delete(url,headers=headers).status_code == 200
            memory = psutil.Process(jobs.process.pid).memory_info()
            print(n+1,jobs.process.pid,status["total_in"],status["total_out"],
                  round(time.monotonic()-begin,2),round(memory.rss/1e6,1))
            time.sleep(.35)
            assert not list(Path(jobs.root.name).iterdir())
        print("seconds",round(time.monotonic()-start,2))


if __name__ == "__main__":
    run(sys.argv[1])
