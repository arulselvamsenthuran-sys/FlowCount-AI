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
