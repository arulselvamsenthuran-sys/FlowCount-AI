# Local evaluation

Private first four seconds only, H.264 at 1280×720, no audio. Both gates run left to right, IN upward. No full-video or unseen accuracy claim. Times below are seconds.

## First pass before inference

At four samples per second I estimated foot traffic from overview frames. C (Pedestrian flow, bottlenecks) at x .51–.82 and y .725 had IN 1.45 and 2.55. J (People Walking, Bond Street) at x .28–.56 and y .80 had OUT 1.50 and 2.10 and IN 2.60. At ±0.45 s, C matched one, FP 1, FN 1, precision/recall/F1 .50 each despite equal totals. J matched zero, FP 2, FN 3, all scores zero. Processing took 18.90 and 6.54 s respectively.

## Spatial-only baseline recheck after seeing predictions

I reviewed crops with a line drawn over the original frames at 0.25 s intervals. The overview estimates placed both station walkers too early. The rear foot still trails below the gate. At Bond Street the light trousers clear around 2 s, white shoes arrive near the end, and a foreground pedestrian hides the second approaching person's feet. I excluded that unresolved OUT. The revised labels below are provisional and subject to review bias. The algorithm did not improve between runs.

|Excerpt|Expected IN|Actual IN|Expected OUT|Actual OUT|Precision|Recall|F1|Processing time|FPS|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|C|2|2|0|0|1.00|1.00|1.00|8.92 s|13.11|
|J|1|1|1|1|1.00|1.00|1.00|6.14 s|19.38|

C review 1.75 and 3.15 IN. IDs 3 and 14 hit at 1.950 and 2.989, confirmed at 1.976 and 3.135. J review 2.00 IN and 3.75 OUT. IDs 6 and 20 hit at 2.084 and 3.555, confirmed at 2.135 and 3.737. Each excerpt has two matches, zero absolute count errors, FP, FN or flagged duplicates against these revised labels. No switch established at these crossings. ID continuity across the crowds remains unverified. Counting the hidden OUT would reduce J recall to 2/3.

A wider C gate (.12–.88 at .72) produced 20 events including the crowded queue. This is a serious overcount risk. Foot occlusion and box jitter can cross both margins. Do not extrapolate the narrow gate scores.

## Repeat locally

From backend run `.venv/Scripts/python evaluate.py reference.json`. The manifest records both label sets. Replace truth with initial to reproduce first scoring. Use private files C.mp4 and j.mp4 under the parent .tools folder. Prepare with FFmpeg using the corresponding original and `-t 4 -vf scale=1280:720 -c:v libx264 -an` for these 16:9 sources. For independent review, freeze a gate, step through the original with only the gate visible, record time and direction per person, flag ambiguous cases separately and freeze labels before inspecting predictions.

Match estimated hits in time order to the earliest unused same-direction label within 0.45 s, allowing for stride and sampling. Extra hits near consumed labels are potential duplicates and require visual review. CPU times include encode, first inference and parallel counter variants, excluding model construction. Outputs in order are current default, original spatial-only baseline, 0.5% margin, 1.5% margin and 95% box height. The narrower margin tied default. Both the wider margin and raised anchor missed J's late OUT (F1 .667), so retain bottom center and 1%. No detector or custom ID recovery sweep. Reserve the third clip for independent validation.

## Final configuration and tradeoff

A wide-gate inspection found ID 8 changing direction twice in 0.65 s, including a 40 ms reversal. ID 82 also repeatedly reversed. A 60 ms confirmation for shallow hits reduced 20 events to 11 but lost J's shallow OUT. At 30 ms the wide test had 14 events (10 IN, 4 OUT), eliminating the ID 8 sequence while ID 82 still reversed. The wide gate has no independent truth. This is evidence of fewer reversals, not an accuracy measurement.

|Excerpt|Expected IN|Actual IN|Expected OUT|Actual OUT|Precision|Recall|F1|Processing time|FPS|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|C|2|2|0|0|1.00|1.00|1.00|10.25 s|11.42|
|J|1|1|1|0|1.00|0.50|0.667|6.76 s|17.61|

Final confirmation PTS were 2.010 and 3.169 on C and 2.169 on J. Against revised labels there were three matches, no flagged duplicates or false positives, and one false negative. Absolute error is zero except J OUT (one). Against the initial estimates only one C event matches and J has no matches. The late J hit failed to sustain clearance. A 0.5% band recovered it but produced 16 wide events and admits more jitter. Retain the 1% margin and 30 ms conditional dwell as a conservative compromise for rapid crossings. Reassess on independently labeled data.

## Phase 4 investigation

Kept the Phase 3 provisional labels unchanged. The 116.67 s street original exceeds both size and duration limits. I inspected the original at 40 ms steps around 3–4 s and reused the same four-second excerpt. The approaching walker is partially hidden by another person. Human review is still needed around 3.55–3.95 s.

Track 20 remained associated through frames 99–117. The y=575 gate runs left to right so positive means OUT. At frame 104 the foot was 13.66 px above. The finite hit near x=503 occurred at 3.555 s. Distances at frames 109–113 were +5.12, +5.69, +6.90, +7.90 and +6.20 px. Confidence declined from .74 to .46 across those frames. Frame 112 at 3.737 s was the only one outside the 7.2 px margin. Its box was approximately (462,224,573,583). The old 30 ms timer restarted inside the band. No tracker switch, direction change or EOF flush was needed. The new rule uses sustained far-half evidence and still requires full clearance. It confirms on frame 112.

The original 10.65 s station container had no declared count. After bounded packet counting, all 310 video frames decoded. Before examining full predictions I labeled upward crossings at 1.75, 3.15, 5.00 and 7.65 s using 450 ms overview steps on the same narrow gate. Estimated hits were 1.961, 2.984 and 5.290. The last backpack walker is near the right endpoint. Verify 7.2–8.1 s before treating this as a definite miss. Labels remain frozen. The extension shares footage with tuning and is not an independent holdout.

|Gate|Expected IN/OUT|Before|After|TP/FP/FN after|Precision|Recall|F1|
|---|---|---|---|---|---|---|---|
|Station excerpt|2/0|2/0|2/0|2/0/0|1|1|1|
|Street excerpt|1/1|1/0|1/1|2/0/0|1|1|1|
|Full station after format support|4/0|3/0|3/0|3/0/1|1|.75|.857|

Matching uses the same ±450 ms direction-aware one-to-one rule. No duplicate or reversed matches were observed on those gates. The original independent overview labels were inaccurate and the revised excerpt labels are provisional. These small samples cannot establish general accuracy.

The wide gate changed from 10 IN / 4 OUT to 9 IN / 4 OUT. ID 82's box bottom oscillated while its top stayed near y=286. Its 3.442 IN, 3.510 OUT and 3.680 IN became a single IN. The first short-reversal trial yielded 15 events. Requiring 180 ms for shallow reversals and 60 ms of pre-clear support reduced this to 13. ID 55 now contributes an OUT close to IDs 71 and 103. Independent review of 2.55–2.75 s is needed. No proximity-based merging or wide-gate accuracy claim.

## Phase 5

The release image smoke fixture produced one IN and zero OUT in 30 synthetic frames. This checks wiring only. The provisional real clip scores above remain local and require independent human verification.
