# Completed crossings

Detections repeat on every frame. One ByteTrack ID can enter many times or never cross. A fresh Counter tracks side changes separately for each ID in each video.

## Pixel contract

Use oriented decoded pixels after rotation. YOLO removes inference padding and scaling. The preview fits its overlay to the image itself. Multiply endpoint fractions by (width−1, height−1) and round as in annotation. The API checks finite unit coordinates and distinct points. A segment collapsing to one pixel location fails processing.

Use P=((left+right)/2,bottom) as a ground contact approximation. Feet may be hidden or cropped. Config.anchor_fraction measures from box top and stays fixed. For V=B−A, signed distance d=cross(V,P−A)/|V|. With screen y down, left means negative (up on a rightward line). Right means positive. Reversing endpoints reverses the normal.

For consecutive distances bracketing zero, interpolate position and PTS with f=d0/(d0−d1). Accept the hit only when dot(hit−A,V/|V|) lies in [0,|V|], inclusive with 1e−8 pixel roundoff allowance. On a run along the line, departure decides. A later outside hit replaces earlier evidence.

## State diagram

~~~
unknown → first clear side S → stable S
stable S → band → pending S → return S → stable S
stable or pending S → clear −S → stable −S (emit only with hit)
any → short absence → unchanged until observed
any → expired or implausible jump → initialize again
~~~

~~~
expire unseen IDs
for each observed ID once per presentation frame
    validate box and continuity
    replace pending hit on each zero crossing
    if inside band retain stable side and hit
    else if switching stable sides with valid hit append one event
    on every clear observation commit side and discard pending hit
~~~

The half-width is max(2 px, 1% of shorter dimension). Strict clearance on both sides implies more than two margins of normal travel. The confirming observation must clear the whole margin. Normally a depth of 7% of box height qualifies immediately. Shallower moves need 30 ms of support. After a finite hit, observations past half the destination margin can start the timer early. A first clear sample after the band needs 60 ms of support for shallow movement. Recent reversals within 400 ms use 14% depth or 180 ms of support. Strong returns still qualify immediately. Gaps over 120 ms restart the timer. Returning to the inner half-band or the origin cancels shallow evidence. Finalization reads confirmed events only, so repeated calls cannot manufacture crossings. This can miss a shallow last-frame transition. There is no smoothing, minimum speed or cooldown. Jitter spanning both margins can still trigger false events. Direct jumps use the same segment test. Normalized Euclidean travel above min(0.65, 0.22 + 2 × elapsed seconds) resets continuity. This heuristic can miss fast movement, especially at low FPS. The 0.6 s gap limit also excludes consecutive observations farther apart.

ByteTrack handles association. Only observed rows advance state. Never merge new IDs based on proximity. No validated cross-ID recovery comparison is available. A new ID may miss a crossing and an unrecognized swap may create one. Straight interpolation cannot recover hidden turns.

Use confirmation PTS for both the burned counters and binary search. Estimated time is for review only. The last reliable sample plus pending intersection summarizes the path in constant space per track. For A active tracks, N observations per frame and E events, processing costs O(A+N) per frame and O(A+E) space. Playback lookup costs O(log E). Rendering the expanded log costs O(E).

## Phase 5

Release packaging leaves the Phase 4 state transitions unchanged. Startup inference only checks detector availability. Each uploaded clip still creates its own tracker and counter.
