# Reviewer access and submission

|Requirement|Status|Evidence|Remaining issue|
|---|---|---|---|
|Hosted application|Hosted|https://flowcount-ai.vercel.app|Trial expiry and credit balance|
|MP4 upload|Hosted pass|150 frames decoded, 25 MB at 720p|Synthetic fixture|
|YOLO inference|Hosted pass|smoke_release.py|Synthetic fixture|
|Tracking|Local pass|test_inference|Crowd ID switches possible|
|Bounding boxes|Local pass|annotation.py and Edge playback|Check hosted output|
|Tracking IDs|Local pass|annotation.py|IDs are clip-local|
|Line placement|Local pass|dashboard.spec.ts|Hosted mobile review|
|Entry reversal|Local pass|test_direction|Hosted replay|
|IN and OUT|Provisional|ACCURACY_REPORT.md|Verify late OUT and station endpoint|
|Timeline counters|Local pass|analysis.spec.ts|Hosted seek|
|Final totals|Local pass|test_counter.py|Hosted cross-check|
|Fresh upload|Local pass|check_stability.py|Hosted reset|
|Processing status|Local pass|test_job|Measure cold start|
|Invalid uploads|Local pass|test_validation_and_queue|Hosted negative tests|
|Hosting environment|Documented|Railway trial CPU and Vercel Hobby|Shared host capacity|
|Processing time|Hosted pass|PERFORMANCE_REPORT.md|Timing varies|
|GitHub access|Partial|Base URL returned 200|Verify final commit and reviewer access|
|README|Prepared|Application README|Push manually|
|Two-clip summary|Provisional|README and accuracy report|Human label review|
|AI disclosure|Prepared|AI_DISCLOSURE.md|Candidate review|
|Demo readiness|Script ready|DEMO_SCRIPT.md|Record and verify access|
|Submission email|Draft ready|SUBMISSION_EMAIL.md|Fill links, review and send manually|

## Final steps

- Confirm permission to share the chosen demo clip. Keep the supplied videos and assessment private.
- Test every link without an existing login. Request an approved local fallback promptly if deployment remains blocked.
- Review Git status, staged filenames, content and ignore rules. Push only main after approval. Never push the local backup branch.
- Reply once in the original recruitment thread within 48 hours of receipt with the app, repository, documentation and 2–3 minute recording links. Keep them available through review.

## Manual Git release

From the people counter repository root, after reviewing the final links and file list, run in PowerShell. Stop on any unexpected status, secret, private file or failed check. Review the staged diff before committing.

~~~powershell
git status -sb
git add -- FlowCount-AI/README.md FlowCount-AI/docs FlowCount-AI/backend/app FlowCount-AI/backend/tests/test_release.py FlowCount-AI/backend/railway.json FlowCount-AI/frontend/tests/analysis.spec.ts FlowCount-AI/backend/Dockerfile FlowCount-AI/backend/.dockerignore FlowCount-AI/backend/README.md FlowCount-AI/backend/space_files.txt FlowCount-AI/backend/smoke_release.py FlowCount-AI/frontend/next.config.ts FlowCount-AI/frontend/.gitignore FlowCount-AI/frontend/.vercelignore FlowCount-AI/frontend/vercel.json
git diff --cached --check
git diff --cached
git commit -m "Prepare FlowCount AI Docker and Vercel release with readiness checks and assessment documentation"
git push origin main
git rev-parse HEAD
git ls-remote origin refs/heads/main
~~~

The last two hashes must match. If Git rejects the push, inspect the remote changes before integrating them. Never force push.

Live follow-up supersedes local-only rows for playback, ID overlays, line changes, entry setting, event navigation, seeking, reset, invalid body handling and responsive preview. See TEST_REPORT.md. Confirm the service remains available before submission.
