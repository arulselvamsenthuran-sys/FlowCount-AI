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

## Phase 4

Local defensive review by severity

- Critical. None identified in the reviewed paths. This is a scoped review.
- High residual deployment concern. Native media decoding shares the host. Keep external access disabled until ingress limits, worker isolation, disk quotas and egress restrictions are verified. PyAV uses the file protocol and MOV demuxer with external references disabled. There is no user-controlled subprocess.
- Medium. Missing request throttles and output limits addressed. Defaults per socket peer are 20 POST and 600 status/result reads per fixed minute, capped at 2048 peer/bucket pairs. Bursts around window boundaries remain possible. One inference job plus two waiting by default, 12 retained including uploads. 25 MB input, 32 MB output checked every five frames and after closing. Allow for multipart spooling, encoder buffers and transient overshoot. Result TTL 600 s, processing timeout 300 s and upload timeout 60 s. Existing random private directories contain fixed internal names. Retry cleanup after transient failures and deny expired access even before sweeping.
- Low. Reject extra fields and coercion in gate JSON. Production requires explicit HTTPS browser origins. The frontend restricts API configuration to HTTPS or loopback HTTP. CSP limits connections, forms, fonts, images, media, framing and objects. A nonce-based script policy remains future work. Avoid raw exception logging. Keep access logs disabled or redact job paths. The current browser holds credentials only in memory.
- Informational. Use --no-proxy-headers locally. Behind a proxy trust only explicitly configured proxy addresses with sanitized forwarding headers. Shared IPs share limits. Production requires explicit HTTPS frontend and API environment values and TLS termination. No startup deletion of unfamiliar temporary directories. After crashes use an isolated ephemeral volume with lifecycle cleanup.

npm audit and pip-audit found no known issues in audited versions. The CPU-suffixed wheels were skipped by the main Python audit. Separate upstream 2.13.0 torch and 0.28.0 torchvision checks returned no known findings. This does not verify the binary builds. No dependency upgrade applied. Tracked filename and common key pattern checks found only example environment files and no matching credentials. Keep the historical private backup branch local.

## Phase 5

The Docker build copies only application Python files and pinned requirements, verifies the model digest and runs as UID 1000. The private Space upload manifest is backend/space_files.txt. Do not put any Hugging Face access token in NEXT_PUBLIC_API_URL. Public deployment requires review of source visibility, licensing, platform quotas and proxy rate limits.

The live API uses the Railway domain with the exact Vercel production origin. Anonymous uploads are enabled. Bearer checks remain mandatory for results. Local .vercel and .env files are ignored. Monitor shared ingress limits and trial credit exhaustion.
