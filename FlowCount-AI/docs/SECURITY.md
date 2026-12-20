# Phase 2 safeguards

- One FastAPI process, one spawned inference process, two additional queued uploads by default. Admission includes uploads, with up to 12 retained jobs. Upload timeout 60 seconds, worker timeout 300 seconds and terminal retention 600 seconds. Active cancellation or timeout terminates the worker. The next job starts a new one.
- ASGI byte limit of 25,016,384 including multipart overhead, followed by exact 25,000,000 file-byte limit. One file, one small JSON field. Ignore client MIME. Never derive a path from a submitted name. Check MP4 extension, brand, demuxer, stream, timing, resolution, sample count and actual decode. See AI_PIPELINE.md.
- Force MOV/MP4 demuxing, file protocol only, external data references disabled. No uploaded shell commands, model paths or remote URLs. Only trusted local .pt files are allowed. Never install a user-provided checkpoint.
- Random job IDs and independent 256-bit bearer capabilities. No tokens in URLs or application logs. Exact allowed origins, no-store, nosniff, sanitized client errors. Serve results only through protected API. Use HTTPS in deployment.
- Dedicated private temporary directories. Input removed on terminal state. Failed results discarded. Successful downloads trigger client DELETE. Disconnected clients fall back to expiration. Active file transfers delay deletion. Normal shutdown clears the temporary root.

## Remaining work

This is single-instance local software. CORS is not authentication. Add ingress throttling, per-client fairness, disk quotas, OS memory/CPU and network isolation, crash-orphan sweeping and monitoring before public exposure. Media libraries process untrusted bytes. Process separation enables hard cancellation but is not a security sandbox. There is no persistent recovery. An interrupted upload after acceptance can leave work running until timeout or expiry. Test slow clients, malformed codecs, unusual timestamps, TTL, long sessions and cancellation races under load. Repeat package and model provenance checks.

## Licensing

Review [Ultralytics terms](https://www.ultralytics.com/license) for both code and weights before sharing or hosting. Their community path uses AGPL-3.0. Resolve source availability and assessment confidentiality or obtain appropriate alternative rights. PyAV is BSD-3-Clause. Check bundled FFmpeg and libx264 GPL obligations and applicable codec rights before redistribution against [FFmpeg licensing](https://ffmpeg.org/legal.html). No project license or hosting permission has been assumed.

## Phase 3

Only completed job snapshots return events through the existing bearer check. No public event URLs. Tracks expire after 0.6 seconds without observations. Worker cancellation drops in-flight state. Retained summaries scale with crossings until job deletion or TTL. Keep review clips, logs and contact sheets private.
