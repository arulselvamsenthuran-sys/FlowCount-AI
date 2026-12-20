# Phase 2 evidence

Windows, Intel Core i7-13620H (10 cores), Python 3.12, Torch 2.13.0+cpu, CPU four Torch threads, YOLOv8n 640. All clips synthetic, 1280 × 720, 10 fps. People were translated crops of the packaged Ultralytics bus image. Benchmarks are single runs, not predictions for hosted hardware.

| Case | Seconds of video | Frames | Processing seconds | Processing fps |
|---|---:|---:|---:|---:|
| Multiple, model loaded, first inference | 1 | 10 | 0.431 | 23.21 |
| One person, warm | 1 | 10 | 0.317 | 31.55 |
| Empty, warm | 1 | 10 | 0.287 | 34.79 |
| Multiple again, warm | 1 | 10 | 0.329 | 30.40 |
| Multiple, cold API worker | 3 | 30 | 4.84 | 6.20 |
| Empty, 90° rotation, cold worker, exactly 25 MB | 15 | 150 | 9.14 | 16.41 |

Direct measurements cover process(), including decode, tracking, annotation and encoding. Cold jobs include Python worker and model startup, excluding upload and waiting. Multiple-person observations were IDs 1–4 on each of ten frames, the single person was ID 1, and empty frames had no tracks. These are observations, not crossing totals.

- Baseline passed 3 pytest and 2 Edge tests from the appropriate directories. Running pytest from the parent without backend on the import path failed collection.
- Final backend run passed 7 tests. Cases include invalid extensions, empty and oversized input, renamed and broken MP4, 15.1 seconds, invalid endpoints, missing IDs, unauthorized operations, queue saturation, cancellation, cleanup, real inference and reset. H.264 yuv420p 30-frame result decoded for 3 seconds, Range returned 206. Rotated exact-limit output was 720 × 1280 and 15 seconds.
- Edge passed 4 tests for offline state, cancellation/restart, real playback and switching, geometry, responsive layout, invalid uploads and clearing. Inspected playback screenshot. No unexpected browser errors in successful path. Production build, TypeScript and lint passed.
- Initial unspecified aspect ratio 0/1 rejected valid MP4. Fixed. Browser tests initially selected help text instead of buttons. Scoped selectors. Initial CPU Torch upstream audit flagged two advisories. Updated Torch and TorchVision together, checked dependencies and reran tests. npm audit and Python audit reported no known issues in checked versions. CPU wheel suffixes were skipped by pip-audit so upstream versions were audited separately.
- No local reference videos. Unverified: real crowds, opposing motion, occlusion, long ID continuity, unseen phone codecs, physical touch, Linux hosting, stress, TTL and hard timeouts. No counting accuracy evaluation in this phase.

## Phase 3

Baseline 7 pytest passed. Final 152 passed in 24.59 s including parameterized paths at six frame rates, independent IDs, duplicate observations, same-ID gaps, reversal, endpoint and outside paths, invalid coordinates, near-line stride, real model and API tests. See ACCURACY_REPORT.md for separate footage results.

TypeScript, ESLint and production build passed. npm audit reported zero known issues. pip-audit found none for audited versions and skipped the Torch and TorchVision CPU wheel versions. Browser tests use TEST_URL and REVIEW_CLIP (private C excerpt). Seeking to 3.95 s originally assumed all events had fired before the actual end. Corrected to seek to media duration. A later run logged connection refused during startup. Run after the API passes health. No long-session memory profiling or comprehensive ID-switch labeling. Git status unavailable in this workspace.
Final Edge rerun passed all six tests in 20.8 s including console checks, cancellation, annotated playback, log navigation, seek, replay, responsive controls and reset.

## Phase 4

Baseline 152 pytest passed in 22.66 s. Initial browser run found stopped services. After starting local servers all six baseline tests passed in 20.4 s. Full baseline station input failed metadata validation because frame count was undeclared. See ACCURACY_REPORT.md.

Final pytest 174 passed in 25.02 s. New checks cover final IN/OUT, missing observations, turnbacks, repeated result calls, rapid returns, invalid observations, expiry, capability separation, no-store headers, strict schemas, throttling and worker timeout. Existing queue tests submit multiple jobs before completion. The queue UI test initially matched Next's route announcer as well as the visible alert. Scoped to main. Final Edge 7 passed in 21.8 s with the production frontend, real local API and a mocked 429 for the retry case. TypeScript, ESLint and production build passed. No external system testing. No prolonged load, proxy, crash recovery or Linux testing.

Run check_stability.py from backend with the private video path as the only argument. This uses a fixed test gate at y=.725 from x=.51 to .82, alternating direction to check isolation. The evaluation gate for the street accuracy report differs.

## Phase 5

Phase 5 reran 174 backend tests in 20.94 s, frontend type checking, lint and build. Docker health, readiness, exact test origin preflight, invalid body rejection, real 30-frame processing, unauthorized reads, authenticated Range and full decoding, deletion and subsequent access denial passed locally. Phase 4 browser results are local. No hosted test is claimed.

Two additional release tests passed separately. They verify the source manifest against the application tree and readiness behavior for cold, active and stopped workers. Docker reported torch 2.13.0+cpu, OpenCV 5.1.0 and PyAV 19.1.0.

Local production Docker also accepted a synthetic 1280×720 MP4 padded with a valid free atom to exactly 25,000,000 bytes. All 150 frames at 10 fps decoded and returned in 6.37 processing seconds. Empty scene totals 0 IN and 0 OUT. Hosted verification still pending.

Railway sizing simulation on Docker Desktop using a one-CPU cap, 475 MiB memory, no swap, CPU_THREADS=1 and MALLOC_ARENA_MAX=2. A synthetic people video of 25,000,000 bytes, 1280×720 at 10 fps for 15 s, processed in 10.09 s with 2 IN / 0 OUT. All 150 frames decoded. Peak cgroup memory 450,187,264 bytes with no OOM events. This is local evidence only.

## Live Railway and Vercel

Anonymous production Edge run with TEST_URL=https://flowcount-ai.vercel.app and SYNTHETIC_GATE=1 passed all seven checks in 18.5 s. Real analysis, cancellation, annotated playback, synthetic vertical gate, event navigation, end/start/end seeking, clearing and responsive preview passed. Offline and 429 tests deliberately simulated the network conditions. API smoke checks verified CORS, readiness, rejection of invalid input, unauthorized access denial, authenticated Range, decoded frame count and deletion. The 15 s 25 MB 720p test returned 2 IN and 0 OUT in 9.74 s. No hosted TTL soak test or independent crowd labeling.
