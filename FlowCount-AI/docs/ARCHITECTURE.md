# Architecture

The App Router client dashboard owns the clip, validation state and typed line. File selection and drop share one validation path. A temporary video element reads the first frame. The preview owns the accepted object URL until replacement or unmount. Aborted selections cannot replace a newer clip.

Endpoints are fractions of the rendered video rectangle, with the origin at top left and y increasing down. The overlay shares the intrinsic aspect ratio inside the black container. Pointer offsets divide by its width and height. Whole-line motion clamps one translation for both points. The normal uses pixel dimensions before rotating. Left of a left-to-right line is above it. Playback controls sit outside the overlay.

The browser polls GET /api/v1/health every 15 seconds with a 4.5 second timeout. FastAPI handles errors, logging, CORS and configuration. AnalysisRequest validates normalized metadata. See API.md for the live job protocol.

## Local processing and planned hosting

Vercel serves the UI. The browser sends multipart video and line metadata directly to a Hugging Face Docker Space over HTTPS. Avoid Vercel Functions for uploads. Validate bytes, duration, dimensions, decoder limits and configuration on the server before processing. Isolate each job and delete temporary data.

PyAV decoding → YOLOv8 person boxes → ByteTrack identities → custom directional crossing events → FFmpeg annotated playback plus timestamped events, elapsed time and totals. Detection, tracking and annotated playback are live locally through one spawned process. Each process() call creates a Counter after orientation. Its summary travels over the worker pipe into the authorized job snapshot. The dashboard searches cumulative events at the media clock. The browser downloads the authorized result into a blob, deletes the job and revokes the blob URL on reset. See AI_PIPELINE.md.


## Phase 4

The single API event loop owns bounded peer windows and admission. One spawned model worker processes jobs serially. Progress messages occur every five frames and at completion. Counters and trackers are per job. No remote media processing or persistent event store.

## Phase 5

Production starts a single inference worker and warms it with a blank frame. A killed worker is replaced and warmed again. The dashboard is built separately. Its browser calls the API directly. See DEPLOYMENT.md for private ingress limitations.

## Live release

The Railway Docker service replaced the planned Hugging Face Space. Vercel serves Next.js. Direct browser requests carry the job capability to Railway. One replica is required for in-memory jobs.
