# FlowCount AI

Webtezza AI Developer Intern assessment

[Open FlowCount AI](https://flowcount-ai.vercel.app) · [API health](https://flowcount-api-production.up.railway.app/api/v1/health) · [Model readiness](https://flowcount-api-production.up.railway.app/api/v1/ready)

**Release status** — The frontend runs on Vercel Hobby and the [FastAPI backend](https://flowcount-api-production.up.railway.app) runs on Railway trial credits. Access may stop when credits or the trial expire. The hosted CPU worker processed a 15-second 720p synthetic MP4 of 25,000,000 bytes in 9.74 seconds. See [deployment](docs/DEPLOYMENT.md) and the [acceptance checklist](docs/SUBMISSION_CHECKLIST.md).

## How it works

~~~text
Next.js dashboard → direct MP4 upload → FastAPI queue → CPU worker
    ↑                                      ↓
private playback + event log ← H.264 + counts ← YOLOv8n → ByteTrack → gate
~~~

YOLOv8n keeps per-frame inference practical on a CPU. ByteTrack associates high and low confidence boxes without a separate appearance network. A per-video state machine uses the bottom-center point P of each box. For a segment A to B, signed distance is cross(B−A, P−A) / length(B−A). The interpolated hit must project onto the finite segment. Hysteresis preserves the previous side near the line. Confirming the other side emits one event and re-arms the reverse direction. Same-ID gaps up to 0.6 seconds may resume if travel is plausible. ID switches and hidden feet can lose events.

## Evidence

|Local sample|Expected IN / OUT|Observed IN / OUT|CPU seconds|
|---|---|---|---:|
|Station excerpt|2 / 0|2 / 0|8.36|
|Street excerpt|1 / 1|1 / 1|6.31|
|Full station|4 / 0|3 / 0|17.65|

Counts use provisional labels. The full station endpoint needs independent review. Measurements used an i7-13620H with four Torch threads. Hosted results below use synthetic clips and a single CPU inference thread setting. A separate two-CPU Docker smoke test processed 30 synthetic frames in 1.30 seconds. See [performance](docs/PERFORMANCE_REPORT.md) and [test evidence](docs/TEST_REPORT.md).

The API bounds uploads, queue size and retention, checks a bearer capability per job and returns private no-store results. OpenAI Codex assisted with design, implementation, tests and release work. See [disclosure](docs/AI_DISCLOSURE.md) and [security](docs/SECURITY.md).

## Using the dashboard

Choose a local MP4, preview it, position the crossing boundary and select entry. Start analysis uploads directly to FastAPI. Watch real YOLOv8n person detections and ByteTrack IDs, then switch between original and annotated footage. A bottom-center path must intersect the selected segment and clear both sides of a dead band. Each completed transition re-arms the opposite direction. Occlusion and ID changes can lose events. Switch to Original and edit to clear results. See [algorithm](docs/COUNTING_ALGORITHM.md), [accuracy](docs/ACCURACY_REPORT.md) and [Tamil interview guide](docs/INTERVIEW_TA.md). See [interview preparation](docs/FINAL_INTERVIEW_TA.md).

## Development on Windows

Use Node 22+ (tested with 26), npm, and Python 3.12. From this directory in two PowerShell terminals run the following.

```powershell
Set-Location backend
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
curl.exe -fL https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt -o yolov8n.pt
Copy-Item .env.example .env
.venv\Scripts\python -m uvicorn app.main:app --port 8000 --no-proxy-headers --no-access-log
```

```powershell
Set-Location frontend
npm ci
Copy-Item .env.example .env.local
npm run dev
```

Skip environment copies if already configured. Defaults are http://localhost:3000 and http://127.0.0.1:8000/api/v1/health. This workspace also has a uv-created backend environment. Use its Python directly to run Uvicorn or pytest. Its Python installation lives in the parent workspace's .tools folder.

Set NEXT_PUBLIC_API_URL to a public API origin without a trailing slash before building. Set backend ALLOWED_ORIGINS to a JSON list of exact frontend origins and ENVIRONMENT to production to disable API docs. The root example is a reference. Keep secrets out of public variables.

## Verification

Frontend uses Next.js App Router, React, strict TypeScript, Tailwind, a shadcn-style Button, Lucide and local Inter. Run `npm run typecheck`, `npm run lint`, `npm audit`, `npm run build`, and `npm start` for a local production build. Backend uses FastAPI, Uvicorn and Pydantic. Run `.venv\Scripts\python -m pytest -q` and `uvx pip-audit -r requirements.txt` from backend.

Browser tests require Edge, both services and generated test clips. With FFmpeg on PATH, from frontend use an empty fixture folder.

```powershell
$env:FIXTURES="$PWD\tmp"
New-Item -ItemType Directory -Force $env:FIXTURES
foreach ($size in '1280x720','360x640','320x240') {
  $seconds = if ($size -eq '320x240') {16} else {15}
  ffmpeg -f lavfi -i "testsrc2=size=${size}:rate=5" -t $seconds -c:v libx264 -preset ultrafast "$env:FIXTURES\$size.mp4"
}
$env:PYTHONPATH="."
Push-Location ../backend
.venv\Scripts\python -c "import runpy,os,pathlib; runpy.run_path('tests/test_analysis.py')['fixture'](pathlib.Path(os.environ['FIXTURES'])/'people.mp4','multiple',30)"
Pop-Location
npm test -- --workers=1
```

Set TEST_URL for other frontend ports. For nondefault ports set TEST_URL, NEXT_PUBLIC_API_URL and ALLOWED_ORIGINS consistently. Browser tests exercise geometry, metadata, playback, invalid files, reset, direction and responsive sizing. They do not measure AI accuracy.

## Limits

Use authorised clips only. Browser validation checks a common MP4 header, metadata and decoding, up to 25,000,000 bytes and 15 seconds. Codec support varies. Preview is muted. The server validates media before inference. Run one Uvicorn worker. In Linux use Python 3.12 x86-64, the same CPU requirements and local trusted checkpoint. PyAV bundles FFmpeg libraries. Confirm libx264 is available. Review [pipeline](docs/AI_PIPELINE.md), [API](docs/API.md), [test report](docs/TEST_REPORT.md) and [security and licensing](docs/SECURITY.md). See [requirements](docs/REQUIREMENTS.md), [architecture](docs/ARCHITECTURE.md), [roadmap](docs/ROADMAP.md) and [disclosure](docs/AI_DISCLOSURE.md).

