# API v1

GET /api/v1/health returns {"status":"ok"} for API liveness. Model loading is lazy.

POST /api/v1/analysis accepts multipart fields video (MP4 file) and line (JSON string). Example line:

```json
{"start":{"x":0.12,"y":0.5},"end":{"x":0.88,"y":0.5},"entry":"left"}
```

Coordinates are fractions in [0,1]. Endpoints must differ. Entry is left or right relative to start → end. The 202 response contains job_id and token strings. All operations below require Authorization: Bearer <token>. Keep the token in memory only.

| Method and path | Response |
|---|---|
| GET /api/v1/analysis/{job_id}/status | JSON with job_id, status, progress, processed_frames, total_frames, processing_time_seconds and nullable error |
| GET /api/v1/analysis/{job_id}/result | MP4 after completion, supports Range and 206 |
| DELETE /api/v1/analysis/{job_id} | Status cancelled for pending work or deleted for terminal jobs. Access ends immediately. |

queued → validating (includes worker startup) → processing → encoding (flush and verification) → completed. Failures set failed with a safe message. Progress uses processed frames divided by declared frames, capped at 99 until verified. Elapsed time excludes queue wait and upload. Poll every 500 ms. Browser downloads a protected blob and releases the server job, then plays and seeks locally.

HTTP errors use an error object with a message. 400/422 invalid fields, 408 upload timeout, 413 size, 404 missing/expired or bad token, 409 unavailable result, 429 capacity. Invalid media discovered after acceptance yields a failed job. Restarting the single-instance service invalidates all jobs.

## Phase 3

Completed status also includes total_in, total_out, total_crossings, video_duration_seconds and events. Each event carries job-local event_id (one-based), track_id, direction, frame_index (zero-based), timestamp_seconds (confirmation PTS), estimated_seconds (interpolated hit), intersection_point in oriented pixels, in_total and out_total. Equal confirmation times retain worker observation order.

## Phase 4

POST requires multipart/form-data (415 otherwise). Strict line JSON rejects extra fields, booleans and numeric strings. 429 includes Retry-After for capacity or rate limits. Storage failures return 503 with a retry delay. GET status and result share a read budget. DELETE remains available for cleanup. Expired capabilities immediately return 404. Timeouts use 408 during upload and a sanitized failed state for processing.

## Phase 5

GET /api/v1/ready returns 503 with Retry-After while the model worker warms and 200 after successful inference. Health only checks API liveness. Development loads lazily and becomes ready after a successful job.
