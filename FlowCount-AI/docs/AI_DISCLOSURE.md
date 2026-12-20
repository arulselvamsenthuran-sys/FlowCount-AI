# AI assistance and third-party software

FlowCount AI · Webtezza AI Developer Intern assessment

## My contribution — Senthuran

I tested how counting-line placement affects the results on the hosted dashboard. In a crowded station clip, YOLOv8n detected people, but the first line placement recorded no crossings. I moved and extended the line across the pedestrian flow and reran the analysis. The final placement recorded 25 crossings.

I checked IN and OUT separately against my manual counts.

| Test clip | Manual IN / OUT | Application IN / OUT |
| --- | ---: | ---: |
| Station bottleneck | 16 / 9 | 15 / 10 |
| Pedestrian corridor | 6 / 0 | 6 / 0 |

The station totals matched, but the application counted one fewer entry and one more exit. These results show why line placement and direction matter. They do not establish which individual events differed or whether detection, tracking or crossing logic caused the discrepancy.

I also set a no-cost hosting requirement and authorised the deployment.

## How I used AI tools

- **ChatGPT** helped me interpret the assessment requirements and plan development in phases.
- **OpenAI Codex** generated substantial application code, including the dashboard, line editor, upload validation, video jobs, detector and tracker integration, crossing engine, playback and event log. It used sampled frames and track traces to debug counting behaviour, wrote and ran tests, and drafted documentation.
- **Release work** included Codex preparing Docker packaging and readiness checks, deploying the API to Railway and the frontend to Vercel, and running hosted tests with synthetic clips.

## Project-specific counting logic

Ultralytics supplies detections and track IDs. The [crossing engine](../backend/app/counting/engine.py), written with Codex, decides when to count a crossing. It does not import a third-party counting implementation.

For each track, the engine measures the signed distance from the bottom centre of the bounding box to the directed line. It interpolates the crossing point and rejects intersections beyond either endpoint. The selected entry side determines IN or OUT.

A narrow band around the line preserves the last confirmed side to reduce repeated counts from jitter. Confirmation depends on how far the anchor moves relative to box height or how long it stays across the line. Rapid reversals require stronger evidence. A confirmed return can count again. Short gaps can resume under the same ID if motion is plausible. Hidden feet and ID changes can still cause errors.

## Third-party implementations

| Component | Software and role |
| --- | --- |
| Detection and tracking | Ultralytics pretrained YOLOv8n for person detection, PyTorch for CPU inference and Ultralytics ByteTrack for per-video track IDs. The project did not train the model or implement ByteTrack. |
| Video | NumPy and OpenCV for frame processing and overlays, PyAV and FFmpeg for decoding and H.264 output via libx264 |
| API | FastAPI, Starlette, Pydantic, Uvicorn and python-multipart for request handling, validation and uploads |
| Dashboard | Next.js, React, TypeScript, Tailwind CSS, Inter and Lucide. The local button adapts the shadcn/ui composition pattern using Radix Slot and styling utilities. |
| Testing | pytest and HTTPX for backend checks, Playwright for browser tests |

See the [backend requirements](../backend/requirements.txt), [frontend manifest](../frontend/package.json) and [licensing notes](SECURITY.md#licensing).

## Evaluation transparency

Codex generated synthetic fixtures and reviewed sampled frames of authorised clips. It revised some early provisional labels after seeing predictions and labelled the extended station clip before its first predictions. These labels are not independent ground truth. See the [accuracy report](ACCURACY_REPORT.md) for earlier evaluations.
