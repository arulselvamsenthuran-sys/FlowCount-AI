# Phase 4 local CPU performance

Windows, Intel Core i7-13620H, four Torch threads, OpenCV one thread, x264 two threads, YOLOv8n 640. The benchmark profiled process() with a loaded detector, a trace callback and a second counter. Each phase used the same 1280×720 inputs and order. The first job includes cold inference. Single samples with variable background load. Times in seconds. Encode measures the video stream encode calls including flush, excluding mux and decode. Peak working set is cumulative for the process in decimal MB.

|Clip|Frames|Before total|After total|Before encode|After encode|After detector FPS|After pipeline FPS|
|---|---:|---:|---:|---:|---:|---:|---:|
|Station 3.99 s|117|7.85|8.36|1.22|0.81|18.39|13.99|
|Street 3.97 s|119|5.75|6.31|1.09|0.75|26.99|18.86|
|Station wide 3.99 s|117|6.07|6.73|1.28|0.71|25.47|17.39|

Peak process memory changed from 493.2 to 463.7 MB. The superfast encoder reduced encode time with a possible size tradeoff. One progress notification every five frames reduces IPC while all frames are still processed. Total time increased, so no overall CPU speedup is established. The final detector-only timer was added on the after run. Baseline detector-only FPS was not isolated. Full station 10.56 s video stream, 310 frames, 16.53 s with the format fix alone and 17.65 s after counting changes. The original validator could not process it.

## Local API stability

Ten synthetic 30-frame uploads completed in 25.98 s including cleanup waits. One worker, RSS 331.7 to 332.3 MB, zero events each. Tests time upload through download and deletion, including polling. Every job checks directory cleanup and per-direction event equality. Short runs cannot exclude slower leaks.

Ten real street excerpt uploads completed in 67.55 s with one worker. First 10.17 s, warm 5.59–6.11 s. Worker RSS 413.8 to 414.4 MB, maximum sampled after a job 414.5 MB. The stability gate alternated one IN and one OUT across consecutive jobs. Each directory was cleared.

## Phase 5

The production Docker image under Docker Desktop with two CPUs and 4 GB memory processed 30 synthetic frames in 1.30 seconds after warmup. This excludes upload, startup and playback. No hosted benchmark is available.

## Railway trial deployment

One CPU inference thread, Docker, default 640 input. On the live service a synthetic 30-frame clip took 2.87 s (10.45 fps) and 150 frames at 720p took 9.74 s (15.40 fps). Processing excludes upload and download. Shared CPU model and sustained throughput were not measured. No paid upgrade enabled.
