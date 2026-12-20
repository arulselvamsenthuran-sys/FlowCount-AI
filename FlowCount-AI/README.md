# FlowCount AI

Webtezza intern assessment · Phase 4

Choose a local MP4, preview it, position the crossing boundary and select entry. Start analysis uploads directly to FastAPI. Watch real YOLOv8n person detections and ByteTrack IDs, then switch between original and annotated footage. A bottom-center path must intersect the selected segment and clear both sides of a dead band. Each completed transition re-arms the opposite direction. Occlusion and ID changes can lose events. Switch to Original and edit to clear results. See [algorithm](docs/COUNTING_ALGORITHM.md), [accuracy](docs/ACCURACY_REPORT.md) and [Tamil interview guide](docs/INTERVIEW_TA.md). Deployment remains pending. See [performance](docs/PERFORMANCE_REPORT.md) and [Phase 4 interview guide](docs/PHASE4_TA.md).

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

Set TEST_URL for other frontend ports. The Phase 2 production preview used 127.0.0.1 ports 3200 and 8200 with matching origin and API settings. Browser tests exercise geometry, metadata, playback, invalid files, reset, direction and responsive sizing. They do not measure AI accuracy.

## Limits

Use authorised clips only. Browser validation checks a common MP4 header, metadata and decoding, up to 25,000,000 bytes and 15 seconds. Codec support varies. Preview is muted. The server validates media before inference. Run one Uvicorn worker. In Linux use Python 3.12 x86-64, the same CPU requirements and local trusted checkpoint. PyAV bundles FFmpeg libraries. Confirm libx264 is available. Review [pipeline](docs/AI_PIPELINE.md), [API](docs/API.md), [test report](docs/TEST_REPORT.md) and [security and licensing](docs/SECURITY.md). See [requirements](docs/REQUIREMENTS.md), [architecture](docs/ARCHITECTURE.md), [roadmap](docs/ROADMAP.md) and [disclosure](docs/AI_DISCLOSURE.md).

