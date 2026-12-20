# FlowCount AI

**[Open the live application](https://flowcount-ai.vercel.app)** · [API health](https://flowcount-api-production.up.railway.app/api/v1/health) · [Model readiness](https://flowcount-api-production.up.railway.app/api/v1/ready)

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB) ![FastAPI](https://img.shields.io/badge/API-FastAPI-009688) ![Next.js 16](https://img.shields.io/badge/Next.js-16-111111) ![YOLOv8n and ByteTrack](https://img.shields.io/badge/YOLOv8n-ByteTrack-475569)

FlowCount AI measures pedestrian traffic in both directions across a line you draw on a video. Upload a short MP4, choose which way counts as **IN**, and review each crossing in annotated playback.

Built by **Senthuran** for the **Webtezza AI Developer Intern assessment**. The live demo uses Vercel Hobby and Railway trial credits. Availability depends on the remaining credit and trial period.

## Contents

[Overview](#overview) · [Try the application](#try-the-application) · [Results](#results) · [Technology stack](#technology-stack) · [Architecture](#architecture) · [Counting algorithm](#counting-algorithm) · [Project structure](#project-structure) · [Local setup](#local-setup) · [Configuration](#configuration) · [Docker](#docker) · [API](#api) · [Testing](#testing) · [Deployment](#deployment) · [Security and privacy](#security-and-privacy) · [Limitations](#limitations) · [Disclosure](#disclosure) · [Documentation](#documentation) · [Author](#author)

## Overview

The unit of measurement is a **completed crossing**. Someone who walks in and later walks out contributes one IN and one OUT. Someone who approaches the line and turns back before clearing it contributes neither. Totals describe traffic through the selected boundary. Starting occupancy is unknown.

### Key features

- Move the line or either endpoint with a pointer, touch or keyboard. Horizontal, vertical and diagonal lines are supported.
- Follow people with labeled boxes, tracking IDs and foot points. Multiple tracks can cross in the same frame.
- Monitor progress, cancel a job, or replace the video to start with fresh tracking and counting state.
- Compare original and processed video. Seek to an event or replay the clip while keeping final totals visible.

## Try the application

1. Choose an authorized MP4 up to **15 seconds** and **25,000,000 bytes**. The preview stays local.
2. Draw the line across the walking surface where people’s **feet** should cross. Keep its endpoints inside the entrance to exclude nearby queues.
3. Check the IN arrow. For a horizontal line drawn left to right, the default IN direction is upward. Select **Reverse** to swap directions.
4. Select **Start analysis**. The browser uploads the clip directly to the backend. Wait for processing and encoding to finish.
5. Play **Processed** and expand **Event log**. Select an event to jump just before it. Playback counters start at zero even when the final totals are nonzero.
6. Switch to **Original** to adjust the boundary. Editing the configuration clears the previous result and allows another run.

## Results

### Counting accuracy on reference footage

**Provisional labels.** These local measurements used an Intel Core i7-13620H with four PyTorch threads. The two excerpt labels were revised after reviewing predictions. The full station clip overlaps the tuning footage. Independent human verification is pending.

| Clip | Expected IN / OUT | Observed IN / OUT | Processing time | Observation |
|---|---:|---:|---:|---|
| Station, first 4 s | 2 / 0 | 2 / 0 | 8.36 s | Both reviewed entries matched |
| Street, first 4 s | 1 / 1 | 1 / 1 | 6.31 s | Revised confirmation recovered a late OUT at 3.737 s |
| Station, full 10.65 s | 4 / 0 | 3 / 0 | 17.65 s | One possible miss near the right endpoint at 7.65 s |

The [evaluation script](FlowCount-AI/backend/evaluate.py) matches estimated crossing times to unused labels of the same direction within ±0.45 seconds. Equal totals can hide a missed crossing and an extra detection. The [accuracy report](FlowCount-AI/docs/ACCURACY_REPORT.md) preserves the earlier estimates, the revised labels and the crowded-scene failures.

### Hosted processing performance

The Railway Docker service used CPU inference with one PyTorch thread and a detector image size of 640. These synthetic runs tested the deployed workflow and upload limits. They do not measure real-world counting accuracy.

| Synthetic input | Decoded frames | Processing time | Throughput |
|---|---:|---:|---:|
| 3 s at 10 fps | 30 | 2.87 s | 10.45 fps |
| 15 s at 10 fps, 1280 × 720, exactly 25 MB | 150 | 9.74 s | 15.40 fps |

Processing time excludes upload, queue wait and playback. Shared CPU availability and cold starts can affect later runs. See the [performance report](FlowCount-AI/docs/PERFORMANCE_REPORT.md) for local memory and repeat-job measurements.

## Technology stack

| Layer | Tools | Role |
|---|---|---|
| Browser | Next.js 16 App Router, React 19, TypeScript, Tailwind CSS | Preview, boundary editor, playback and results |
| API | Python 3.12, FastAPI, Pydantic, Uvicorn | Validation, job lifecycle and protected downloads |
| Vision | Ultralytics YOLOv8n, PyTorch CPU, ByteTrack | Detect people and associate observations across frames |
| Media | PyAV, FFmpeg, headless OpenCV, NumPy | Decode, rotate, annotate and encode H.264 video |
| Verification | pytest, HTTPX, Playwright with Edge, ESLint | Algorithm, API and browser checks |
| Hosting | Vercel Hobby, Docker on Railway | Frontend delivery and CPU inference |

## Architecture

```mermaid
flowchart LR
    V["Vercel · Next.js"] -->|Dashboard| B["Browser"]
    B -->|MP4 and line settings| A["Railway · FastAPI"]
    A --> Q["Bounded job queue"]
    Q --> W["Single CPU worker"]
    W --> D["YOLOv8n"] --> T["ByteTrack"] --> C["Crossing engine"]
    C --> R["Annotated MP4 and event totals"]
    R --> A
    A -->|Protected status and video| B
```

### Video processing pipeline

1. FastAPI checks the multipart request, assigns a random job ID and stores the input in a private temporary directory.
2. PyAV validates the video, decodes frames in presentation order and applies display rotation. The detector processes every frame.
3. **YOLOv8n** provides pretrained person detection with a small CPU footprint. The detector filters to people and returns boxes in the original, oriented image coordinates.
4. **ByteTrack** associates detections using predicted motion and overlap. Its second association pass can retain tracks through weaker detections without a separate appearance model.
5. The [counting engine](FlowCount-AI/backend/app/counting/engine.py) updates each track independently. OpenCV draws the boxes, IDs, anchor points, line, arrow and cumulative counts.
6. PyAV encodes a silent H.264 MP4 and verifies the result. The browser downloads the protected video, releases the server job and uses the event list for playback.

## Counting algorithm

### Geometry and direction

The anchor approximates ground contact using the bottom center of a bounding box. For a line from A to B, define the following quantities in oriented video pixels.

```text
P = ((left + right) / 2, bottom)
V = B - A
d = (V.x * (P.y - A.y) - V.y * (P.x - A.x)) / length(V)
```

The sign of the perpendicular distance determines the side. Screen coordinates increase downward, so the **left** side of a directed line has negative distance. Reversing entry swaps IN and OUT.

When two observations straddle zero, the engine interpolates the hit using `t = d0 / (d0 - d1)`. The projected hit must fall between the endpoints, including either endpoint. This detects fast crossings between frames and excludes movement across the line’s extension.

### Confirmation and duplicate prevention

| Situation | Per-track decision |
|---|---|
| First observation | Establish a side only after the anchor clears the neutral band |
| Near the line | Retain the previous stable side and any valid intersection |
| Returns to the original side | Discard the pending transition |
| Clears the opposite side | Confirm a valid hit with sufficient distance or sustained movement, then commit the new side |
| Crosses again | Allow another event in the reverse direction |
| Disappears briefly | Resume a plausible same-ID trajectory for up to 0.6 seconds |

The neutral half-width is the larger of two pixels and 1% of the shorter image dimension. This **hysteresis** reduces repeated counts from small box movements. Shallow reversals within 400 ms require stronger evidence. Each confirmed event changes the stable side, so remaining on that side adds no further events.

A track that starts in the band has no assumed origin. An expired or changed ID starts fresh. The engine does not infer a crossing from missing frames alone or promote ambiguous pending events at the end of a video.

The video and dashboard use the **confirmation timestamp**. A binary search finds the latest cumulative event at the player’s current time, including simultaneous events. Seeking backward or replaying therefore recalculates the displayed counts. See the [state diagram and thresholds](FlowCount-AI/docs/COUNTING_ALGORITHM.md).

## Project structure

```text
README.md
FlowCount-AI/
├── backend/
│   ├── app/
│   │   ├── api/          Request schemas and analysis routes
│   │   ├── core/         Runtime settings
│   │   ├── counting/     Geometry, state and crossing events
│   │   ├── detection/    YOLO adapter
│   │   ├── tracking/     ByteTrack adapter
│   │   ├── services/     Jobs, annotation and video processing
│   │   └── utils/        Media validation and encoding
│   ├── tests/
│   ├── evaluate.py
│   └── requirements.txt
├── frontend/
│   ├── src/              Dashboard, components, hooks and API client
│   ├── tests/            Playwright browser tests
│   └── package.json
└── docs/                 Design decisions, evidence and limitations
```

## Local setup

Use **Python 3.12**, **Node.js 22 or newer** with npm, Git and a browser that supports H.264 MP4. Development was checked with Node.js 26. A GPU is optional. The backend uses CPU wheels and PyAV’s bundled FFmpeg libraries. The browser fixture generator also needs the FFmpeg command-line tool.

The examples use PowerShell. The repository contains an inner directory with the same project name.

### 1. Clone the repository

```powershell
git clone https://github.com/arulselvamsenthuran-sys/FlowCount-AI.git
Set-Location FlowCount-AI
```

Open two terminals at this Git root. The following commands enter the inner application directory.

### 2. Install and start the backend

For a fresh checkout, confirm that `py -3.12 --version` finds Python 3.12. If you use uv instead of the Windows launcher, run `uv venv --python 3.12 --seed .venv` inside the backend directory before the installation step. If you already have a configured Python 3.12 environment with dependencies installed, skip environment creation and package installation.

```powershell
Set-Location FlowCount-AI/backend
if (!(Test-Path .venv\Scripts\python.exe)) { py -3.12 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
if (!(Test-Path yolov8n.pt)) {
    curl.exe -fL https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt -o yolov8n.pt
}
if ((Get-FileHash yolov8n.pt -Algorithm SHA256).Hash -ne 'F59B3D833E2FF32E194B5BB8E08D211DC7C5BDF144B90D2C8412C47CCFC83B36') {
    throw 'Unexpected model checksum. Check the download before starting.'
}
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1 --no-proxy-headers --no-access-log
```

Check [local API health](http://127.0.0.1:8000/api/v1/health). Development loads the model on the first job. On Linux x86-64, use `python3.12 -m venv .venv` and `.venv/bin/python` for the Python commands.

### 3. Install and start the frontend

```powershell
Set-Location FlowCount-AI/frontend
npm ci
if (!(Test-Path .env.local)) { Copy-Item .env.example .env.local }
npm run dev
```

Open [localhost:3000](http://localhost:3000). For a production-style local build, stop the development server and run `npm run build` followed by `npm start`.

## Configuration

Use the [backend example](FlowCount-AI/backend/.env.example) and [frontend example](FlowCount-AI/frontend/.env.example). The [application-level example](FlowCount-AI/.env.example) is a reference. Keep private values out of all `NEXT_PUBLIC_` variables.

| Variable | Local default | Purpose |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | `http://127.0.0.1:8000` | Browser API origin without a trailing slash. Set before building |
| `ENVIRONMENT` | `development` | Production disables interactive API documentation |
| `ALLOWED_ORIGINS` | `["http://localhost:3000","http://127.0.0.1:3000"]` | Exact browser origins as a JSON array. Production requires HTTPS |
| `MODEL`, `DEVICE` | `yolov8n.pt`, `cpu` | Trusted local checkpoint and inference device |
| `IMAGE_SIZE`, `CPU_THREADS` | `640`, `4` | Detector resolution and CPU parallelism |
| `QUEUE_SIZE`, `JOB_TIMEOUT` | `2`, `300` | Waiting jobs and processing timeout in seconds |
| `RESULT_TTL`, `UPLOAD_TIMEOUT` | `600`, `60` | Result retention and upload timeout in seconds |

## Docker

The deployed backend uses a Python 3.12 slim image, FFmpeg, CPU PyTorch, a checksum-verified checkpoint and a non-root user. The container listens on port 7860.

**Release files:** The Dockerfile and readiness changes are part of the deployment workspace. If your checkout lacks `FlowCount-AI/backend/Dockerfile`, use [Local setup](#local-setup). The following commands require the release files and Docker Desktop or Docker Engine.

```powershell
Set-Location FlowCount-AI/backend
docker build -t flowcount:release .
$env:ALLOWED_ORIGINS='["https://flowcount-ai.vercel.app"]'
docker run --rm -d --name flowcount-check -p 127.0.0.1:8787:7860 --env ALLOWED_ORIGINS flowcount:release
curl.exe -fsS http://127.0.0.1:8787/api/v1/health
curl.exe -fsS http://127.0.0.1:8787/api/v1/ready
```

Allow time for model warmup before checking readiness. This example tests the production container locally. For local browser development, use the development origins in [Configuration](#configuration). Stop the test container with `docker stop flowcount-check`.

## API

All paths below use the prefix `/api/v1`. The live service exposes readiness separately from API health.

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | API liveness |
| GET | `/ready` | Model worker readiness on the deployed release. Returns 503 while warming |
| POST | `/analysis` | Submit multipart fields `video` and `line`. Returns 202 with a job ID and access token |
| GET | `/analysis/{job_id}/status` | Progress, processing time, completed totals and event timeline |
| GET | `/analysis/{job_id}/result` | Annotated MP4 with HTTP Range support |
| DELETE | `/analysis/{job_id}` | Cancel an active job or release a finished result |

The `line` field is a JSON string with normalized coordinates. A horizontal example with upward entry is shown below.

```json
{"start":{"x":0.12,"y":0.5},"end":{"x":0.88,"y":0.5},"entry":"left"}
```

Job-specific requests require the bearer token returned by the upload. Keep it in memory and send it in the Authorization header. See the [API reference](FlowCount-AI/docs/API.md) for lifecycle states and errors.

## Testing

From the backend directory with the model installed, run `.\.venv\Scripts\python.exe -m pytest -q`. From the frontend directory, run `npm run typecheck`, `npm run lint` and `npm run build`. Dependency checks use `npm audit` and, with uv installed, `uvx pip-audit -r requirements.txt` from the backend.

The release verification recorded **174 backend tests** and **two additional release checks** in separate runs. The **seven-test Edge suite** passed against the hosted frontend. It covered real processing, cancellation, playback, event navigation, seeking, reset and responsive layout. Offline and queue-busy responses were simulated.

<details>
<summary>Generate synthetic browser fixtures and run Playwright on Windows</summary>

Start both services, install Microsoft Edge and put FFmpeg on PATH. Run these commands from the frontend directory with an empty fixture folder.

```powershell
$env:FIXTURES = Join-Path $PWD 'tmp'
New-Item -ItemType Directory -Force $env:FIXTURES
foreach ($size in '1280x720','360x640','320x240') {
    $seconds = if ($size -eq '320x240') { 16 } else { 15 }
    ffmpeg -f lavfi -i "testsrc2=size=${size}:rate=5" -t $seconds -c:v libx264 -preset ultrafast "$env:FIXTURES\$size.mp4"
}
Push-Location ../backend
.\.venv\Scripts\python.exe -c "import runpy,os,pathlib; runpy.run_path('tests/test_analysis.py')['fixture'](pathlib.Path(os.environ['FIXTURES'])/'people.mp4','multiple',30)"
Pop-Location
$env:TEST_URL = 'http://127.0.0.1:3000'
$env:SYNTHETIC_GATE = '1'
npm test -- --workers=1
```

The release tests use `SYNTHETIC_GATE` for event navigation. Earlier versions skip that optional case without a local review clip. Never upload private assessment footage to run hosted tests.

</details>

## Deployment

| Service | Role | Status |
|---|---|---|
| [Vercel](https://flowcount-ai.vercel.app) | Next.js frontend built from the frontend directory | Live on Hobby |
| [Railway](https://flowcount-api-production.up.railway.app/api/v1/health) | FastAPI Docker backend with one CPU inference worker | Live on trial credits |
| Hugging Face Docker Spaces | Original backend target | Creation required a paid plan, so no Space was deployed |

The browser sends videos directly to Railway. Vercel serves the dashboard and does not proxy uploads. The production API allows the exact Vercel origin. Run a single API instance because job state and temporary files are local to that instance.

## Security and privacy

- Preview stays in the browser until analysis starts. Use only footage you are authorized to process.
- The server checks actual upload size, container, stream metadata, dimensions, duration and decoded frames. It creates internal paths independently of the supplied filename.
- Random job identifiers and separate bearer capabilities protect status, video retrieval and deletion. Private responses use `no-store`.
- The browser downloads the result into a local blob and requests server cleanup. Unclaimed results expire after ten minutes by default. Active transfers delay deletion.
- Queue limits, rate limits and timeouts constrain resource use. Anonymous uploads and native media decoding still require operational safeguards. See the [security review](FlowCount-AI/docs/SECURITY.md).

## Limitations

- Hidden feet, unstable boxes and overlapping pedestrians can produce missed or extra crossings. Place the line where feet are visible and avoid queues.
- A tracker ID is local to one clip. The application does not recognize people across videos or reliably reconnect changed IDs.
- A camera moving during recording changes the scene under the fixed line. Shallow crossings at the last frame may lack confirmation.
- Browser codec support varies. Output is muted. Restarting the backend invalidates pending jobs and stored results.

## Disclosure

OpenAI Codex assisted with design, implementation, debugging, tests, deployment and documentation. Ultralytics supplies the pretrained YOLOv8n model and ByteTrack implementation. The project-specific code handles crossing geometry, per-track confirmation, event generation, job management and playback synchronization. No custom detector training is claimed.

See the [AI and external code disclosure](FlowCount-AI/docs/AI_DISCLOSURE.md) and review dependency and model licensing requirements before redistribution.

## Documentation

| Topic | Supporting material |
|---|---|
| Design | [Architecture](FlowCount-AI/docs/ARCHITECTURE.md) · [AI pipeline](FlowCount-AI/docs/AI_PIPELINE.md) · [Counting algorithm](FlowCount-AI/docs/COUNTING_ALGORITHM.md) |
| Evidence | [Accuracy](FlowCount-AI/docs/ACCURACY_REPORT.md) · [Performance](FlowCount-AI/docs/PERFORMANCE_REPORT.md) · [Test report](FlowCount-AI/docs/TEST_REPORT.md) |
| Assessment | [Requirements](FlowCount-AI/docs/REQUIREMENTS.md) · [Roadmap](FlowCount-AI/docs/ROADMAP.md) · [Tamil interview guide](FlowCount-AI/docs/INTERVIEW_TA.md) |

## Author

**Senthuran** · Webtezza AI Developer Intern assessment · [GitHub repository](https://github.com/arulselvamsenthuran-sys/FlowCount-AI)
