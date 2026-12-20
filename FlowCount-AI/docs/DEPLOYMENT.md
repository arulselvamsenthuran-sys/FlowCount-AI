# Release runbook

## Current deployment

Production uses [Vercel](https://flowcount-ai.vercel.app) and [Railway](https://flowcount-api-production.up.railway.app/api/v1/ready). The private Hugging Face attempt was blocked by a paid plan requirement. The Space instructions are historical. The owner authorized only free alternatives. Railway trial credits expire after 30 days or when exhausted. Check the dashboard before review. Do not upgrade or add a payment method. Railway CLI warned that railway.json support ends January 1, 2027. Review current configuration support before redeploying.

Reuse the Railway project flowcount-ai and service flowcount-api. Recreate the clean upload directory from the allowlist plus railway.json. Verify the linked project with railway status before railway up --service flowcount-api. Use port 7860 and ALLOWED_ORIGINS containing only https://flowcount-ai.vercel.app as a JSON array. Vercel uses NEXT_PUBLIC_API_URL=https://flowcount-api-production.up.railway.app. Both deploys were CLI uploads. A manual GitHub push alone does not update them.


Use the existing Vercel Hobby project senthu1/flowcount-ai. The CLI root is frontend from the application directory, or FlowCount-AI/frontend from Git root. The framework override selects Next.js because the empty project defaulted to Other. Avoid connecting the parent directory or deploying the local tools folder.

## Private Docker Space

Check hf auth whoami, inspect the owner's Spaces and reuse flowcount-ai-backend if present. Choose private Docker on free CPU only. Review backend/space_files.txt before each upload. Only those 21 paths belong at the Space root. The Docker ignore file controls the image context only. Exclude credentials, local weights, sample videos and development logs.

Set ALLOWED_ORIGINS as a JSON array of exact HTTPS origins. During isolated startup an empty list is rejected. Use an isolated HTTPS test origin until the actual Vercel production alias is known, then replace it. The app uses one Uvicorn process and one CPU worker on port 7860. The first model inference is part of readiness. Check /api/v1/health and /api/v1/ready after every restart. Download the official model only at build time and compare its SHA-256 to the reviewed version. Inspect build logs before changing pins.

## Frontend and verification

After verifying the Space runtime origin, use vercel link --project flowcount-ai --scope senthu1 from frontend. Set NEXT_PUBLIC_API_URL in production to the runtime HTTPS origin without a trailing slash. Rebuild with vercel deploy --prod. This public value must never include credentials. Confirm the assigned production URL, update Space CORS and test the exact origin. Use a new browser profile. Verify health, preflight, upload, progress, playback, counter seek, cancellation, reset and error recovery. Test only approved synthetic clips on hosted services.

A private Space requires Hugging Face authentication at ingress. The current browser talks directly to the API using per-job bearer capabilities. CORS alone cannot grant private access. Do not expose a platform token in client code. Anonymous evaluation needs a separate visibility decision and licensing review. If blocked, contact recruitment before the deadline for local fallback approval. Never imply a local demo has been accepted.

## Local Docker check

From backend in PowerShell run these commands with Docker Desktop running.

~~~powershell
docker build -t flowcount:release .
$env:ALLOWED_ORIGINS='["https://review.example.org"]'
docker run --rm -d --name flowcount-check -p 127.0.0.1:8787:7860 --cpus=2 --memory=4g -e ALLOWED_ORIGINS flowcount:release
curl.exe http://127.0.0.1:8787/api/v1/ready
.venv/Scripts/python smoke_release.py http://127.0.0.1:8787 https://review.example.org ../../.tools/people.mp4
docker stop flowcount-check
~~~

Wait for ready before the smoke check. Generate the synthetic people fixture as described in README. Inspect the model license and bundled codec terms in SECURITY.md before sharing. Keep the previous working image available for rollback. Restore the preceding deployment and its matching origin settings together if smoke tests fail.

## Free Railway alternative

Verify the account plan at sign-in. Only use an unbilled Free workspace or the included free trial without a payment method. Confirm the included resource balance before releasing. Do not upgrade. Railway Free sleeps when idle and compute can stop at the included quota. Keep the existing Vercel project. Never commit API credentials.

Stage only the files named in backend/space_files.txt plus backend/railway.json in a clean directory, with Dockerfile at its root. Set CPU_THREADS=1, MALLOC_ARENA_MAX=2, PORT=7860 and ALLOWED_ORIGINS to a JSON array of exact HTTPS frontend origins. Route the generated service domain to port 7860. Validate readiness after wakeup and use the verified Railway origin in NEXT_PUBLIC_API_URL. Repeat the same production verification as above. No private footage is required.
