# Assessment traceability

| Acceptance criterion | Phase | Status |
|---|---|---|
| Accept new MP4 clips through 15 seconds, 720p and 25 MB with useful errors | 1,2,4 | Local and server checks passed including exact limits |
| Evaluator sets line and entry direction | 1 | Complete |
| Replace video and clear counters and tracker history | 1,3 | Preview and tracker reset verified. Counting implemented |
| Run actual pretrained YOLO on people in new footage, no hardcoded or prerecorded results | 2 | Verified on synthetic clips |
| Show boxes, IDs and visible boundary on annotated playback | 1,2 | Annotated playback verified |
| Show processing state, elapsed time and hosting hardware | 1,2,4,5 | Job status and elapsed time implemented. Local CPU recorded |
| Update IN and OUT with playback and show final totals | 3 | Implemented locally |
| Count completed crossings only. Entry then exit yields one of each | 3 | Implemented locally |
| Reject turnbacks and repeats near line or after brief loss | 3,4 | Synthetic coverage, real occlusions remain uncertain |
| Test fast, simultaneous, opposite and partially occluded motion | 3,4 | Synthetic coverage, real occlusions remain uncertain |
| Explain original rule, tracking failures and impact on totals | 3,5 | See COUNTING_ALGORITHM.md |
| Test supplied authorised reference clips privately and generalise to unseen clips. Notify recruitment promptly if access or suitability fails | 2,4 | Two private excerpts reviewed |
| Protect credentials and footage, exclude private files | 1,4,5 | Private jobs and ignore rules in place. Recheck before sharing |
| Document AI and external code and understand modifications | 1–5 | Disclosure started |
| Deploy accessible real inference. CPU, async and post-processing allowed. Notify recruitment before deadline if blocked and request local fallback | 5 | Pending |
| Provide hosted URL and repository with reviewer access through recruitment | 5 | Pending |
| README covers setup, dependencies, model, tracker, crossing logic and limitations | 1,5 | Setup and tracking documented. Counting implemented |
| Compare expected and observed IN/OUT on at least two clips with failure notes | 4,5 | See ACCURACY_REPORT.md |
| Record 2–3 minute demo and send all links together in one assessment email reply within 48 hours of receipt | 5 | Pending |
| Prepare for 20–30 minute live walkthrough, unseen clips and a small code change or debugging task | 5 | Pending |

Expected effort is 6–10 hours. Accuracy carries 30%, tracking and edge cases 25%, technical understanding 20%, architecture 10%, functionality and deployment 10%, documentation and evidence 5%. No custom training, paid GPU, authentication, database or RTSP required. Optional webcam, event logs and optimisations follow mandatory work only.


## Phase 4

Phase 4 evidence lives in TEST_REPORT.md, ACCURACY_REPORT.md and PERFORMANCE_REPORT.md. Local verification covers the original station clip and a short street excerpt. Independent human labels, public hosting and submission remain open.
