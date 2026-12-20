# FlowCount AI recording guide

Use a clean browser profile, silence notifications and close developer tools. Use a clip you own with permission to share, ideally one person crossing and returning. Keep private assessment footage, personal details and access tokens off screen. Record the application window and microphone at 720p or higher. State whether this is hosted or local. Never substitute a prerecorded inference result.

|Time|Action and narration|
|---|---|
|00:00–00:15|Show the dashboard. “FlowCount AI counts completed crossings in both directions. One person can contribute several events.”|
|00:15–00:35|Choose an authorized MP4. “I can preview the clip locally before uploading. The limits are 15 seconds and 25 MB.”|
|00:35–00:55|Move each endpoint, then reverse IN. “The arrow selects entry. Only the visible segment counts.”|
|00:55–01:25|Start analysis. “The browser sends the file directly to FastAPI. YOLO finds people and ByteTrack links detections. The worker processes every frame.” Show progress and measured elapsed time.|
|01:25–01:55|Play the annotated result. “Watch the ID and foot point. When the person clears the line, the counter updates. A small margin filters jitter.” Point to the actual totals.|
|01:55–02:15|Open the event log, select a crossing and seek backward. “The playback counters follow confirmed events. Final totals stay fixed.”|
|02:15–02:35|Replace the clip. “Each upload starts with a fresh tracker and empty totals.”|
|02:35–02:50|“Crowds and hidden feet can cause errors. The repository documents the tests and the AI assistance I used.”|

Review audio and timing, clearly label any shortened waiting time and verify link permissions in a signed-out browser. Recording is pending.
