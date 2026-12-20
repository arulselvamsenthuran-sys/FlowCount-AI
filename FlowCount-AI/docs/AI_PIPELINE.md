# Phase 2 processing

The API validates multipart data and queues a private file. One spawned worker uses PyAV's FFmpeg libraries to open the MP4, inspect metadata, decode frames in presentation order and rotate pixels according to display metadata. Input must be square-pixel or unspecified, even dimensions, 96–1920 per side, ≤2,073,600 pixels, 1–60 average fps and 1–900 frames, using a bounded packet count when undeclared. The validator requires a supported ftyp brand, one video stream, known duration and frame count. Fragmented clips without usable timing, odd sizes, unusual brands and non-square pixels may fail. Browser codec support is a separate constraint.

## Detection

Ultralytics YOLOv8n provides pretrained COCO person detection with a small CPU footprint. The first job loads a trusted local checkpoint. Torch inference mode disables gradients. Ultralytics letterboxes the BGR image and returns original-pixel coordinates. Check shape and class 0 before tracking. FRAME SKIPPING is disabled.

| Backend option | Default | Rationale |
|---|---|---|
| MODEL | yolov8n.pt | Small baseline. Put the official yolov8s.pt in backend and change this value for a later accuracy comparison. |
| DEVICE | cpu | Predictable CPU hosting. auto selects CUDA only if supported by the installed Torch build and hardware. |
| CPU_THREADS | 4 | Leave capacity for decoding and the API. |
| IMAGE_SIZE | 640 | Common detector scale, balancing detail and CPU cost. |
| CONFIDENCE / TRACK_LOW | 0.10 / 0.10 | Retain weaker evidence for lost associations. |
| IOU | 0.70 | Suppress redundant overlapping proposals without aggressively removing nearby people. |
| TRACK_HIGH | 0.25 | First-pass association threshold. |
| NEW_TRACK | 0.30 | Require stronger evidence to start a trajectory. |
| MATCH_THRESHOLD | 0.80 | Initial assignment cost threshold, with score fusion enabled. |
| TRACK_BUFFER | 30 | Reference frames at 30 fps. Scale by source average fps to approximate one second of lost-track tolerance. |

## Tracking and encoding

ByteTrack uses motion prediction and overlap-based association, including a second pass for weaker detections. This avoids the cost of an appearance model. A fresh tracker resets IDs per video. Jobs never run simultaneously in the model worker. IDs can switch after close encounters, rapid changes, long occlusion or missed detections. A tracker ID is local to a clip and does not establish a person's identity.

The optional process callback receives (frame_index, timestamp_seconds, people) even on empty frames. Each immutable Person includes those first two fields, track_id, bounding_box in xyxy pixels, confidence, center_point and bottom_center_point ((x1+x2)/2, y2). Counter.update receives the same observations before annotation. It keeps the last point and pending hit per active ID. See COUNTING_ALGORITHM.md.

OpenCV draws labels, boxes, foot points and the boundary. The entry normal is (dy, -dx) for left in screen coordinates. The UI suppresses its overlay on processed footage. Preserve presentation timestamps relative to the first frame. Encode once with libx264, yuv420p, faststart and no audio. Flush, reopen and check codec, dimensions, count and duration. Varying timestamps are preserved, but last-frame duration may round. Variable-rate phone clips still need real-device tests.

## Phase 4

Unknown sample counts trigger a packet pass capped at 900 video packets before decoding. Reopen the local source for presentation order and require an exact decoded count. The encoder uses superfast H.264 at CRF 22 with two threads. Rotation must be a quarter-turn multiple.
