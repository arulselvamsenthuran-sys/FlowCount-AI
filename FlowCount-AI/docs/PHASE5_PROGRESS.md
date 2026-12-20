# Phase 5 release checkpoints

- [x] 5A - Existing project verification
- [x] 5B - Hugging Face Docker preparation
- [x] 5C - Hugging Face backend deployment
- [x] 5D - Vercel frontend deployment
- [x] 5E - Production integration
- [x] 5F - Live application verification
- [ ] 5G - GitHub and documentation
- [x] 5H - Submission preparation

5A verified main e64b85d against git ls-remote origin. Inspected assessment, prior logs (174 pytest, 7 Edge), expiry and rate controls, OUT at 3.737 s. Station endpoint at 7.65 s unresolved. Docker Desktop started. hf auth whoami requires login. Owner chose private Space only. Public release licensing remains unresolved. Docker preparation completed below. No verified deployment URLs yet.

5A rerun passed 174 tests in 20.94 s, npm run typecheck, lint, build. GitHub main e64b85d. Docker 29.10.1. Vercel CLI confirmed Hobby and created flowcount-ai in senthu1. No frontend deployment yet. Owner requests private Space only. CLI device authorization requested. Private ingress prevents anonymous direct video requests. Do not store platform credentials in browser code.

5B passed. backend/Dockerfile, .dockerignore, README.md, app/main.py, services/jobs.py and video_processor.py implement a UID 1000 worker with checksum-verified weights and readiness warmup. From backend docker build -t flowcount:release . and smoke_release.py against 127.0.0.1:8786 passed health, ready, preflight, validation, private retrieval, Range, deletion and a synthetic 30-frame job (1 IN, 0 OUT, 1.30 s on two local Docker CPUs). frontend/next.config.ts guards Vercel builds. frontend/.gitignore and .vercelignore exclude local artifacts.

Current 5C. Next run hf auth whoami. After login inspect account Spaces before creating a private CPU Space. No Git push authorized. No verified hosted URLs.

Resume check 5C. Approval review previously hit the usage limit on a CLI help query. New checks succeeded. Vercel ls found no deployments in the existing project. hf auth whoami still signed out. Fresh device login requested.

5G local documentation updated (README and docs). Added DEPLOYMENT.md, DEMO_SCRIPT.md and SUBMISSION_EMAIL.md. GitHub base URL returned 200. Framework override frontend/vercel.json selects Next.js on existing project. Final commit and push reserved for owner.

5H materials prepared. SUBMISSION_CHECKLIST.md and FINAL_INTERVIEW_TA.md complete. Demo remains unrecorded. Email is an unsent draft with missing links.

5G Git checks. README link returned 200. Two release-specific tests passed separately. No staged changes or push. No secrets should be put in deployment logs or this file. Manual commands are in SUBMISSION_CHECKLIST.md.

Additional 5B check passed. Local production Docker accepted 15 s at 720p and 25,000,000 bytes, processed 150 frames in 6.37 s. Scanned 82 tracked and untracked app files for common token and private key patterns and restricted extensions with no matches. No hosted performance result.

**Resume at 5C.** Device authorization expired without a CLI login. From the people counter folder the owner can run .\.tools\bin\uvx.exe --from huggingface_hub hf auth login and complete the browser prompt. Verify with hf auth whoami and list existing Spaces for that account. Reuse the private Space if present. No Space was created by this session. Do not create another Vercel project. No private token belongs in the browser. 5D–5F require a verified runtime origin and an access decision for anonymous users. 5G publication remains manual. No email sent.

5C update supersedes previous login instructions. CLI authentication verified for senthu07. Account had no Spaces. Official private Docker cpu-basic create for senthu07/flowcount-ai-backend returned HTTP 402 requiring PRO even for CPU Basic. Follow-up account listing confirmed no FlowCount Space. No source uploaded, no payment, no account changes. Do not repeat login. Next action requires owner decision on hosting. If owner independently enables PRO, check existing Spaces again before creating one. Private access still blocks anonymous evaluation. Otherwise obtain approval for a different host or recruitment fallback. Keep existing Vercel project senthu1/flowcount-ai. No production backend origin exists.

5C alternative authorized by owner. Absolutely no charges or paid services. Railway Free candidate, existing Vercel Hobby project senthu1/flowcount-ai retained. No public source or Git push authorized. Browserless Railway login requested. Before uploading check whoami and workspace plan, project list and exact files. Never use paid workspace. Production Docker tested locally with one CPU, 475 MiB RAM and no swap. 30 frames processed in 1.98 s, one IN. No cloud URL verified yet.

5C sizing check passed locally with a 25 MB, 15 s, 720p synthetic people fixture (10.09 s, 150 frames, 450.2 MB peak). 22 allowlisted files copied to .tools/railway-release-5c under the Git root. Recheck file list before upload. No private samples, weights, secrets or Git metadata included.

5D verified. Trial workspace had 30 days or $5 included credit remaining before deployment. No upgrade or payment. Railway project flowcount-ai, service flowcount-api. Vercel deploy --prod in linked frontend succeeded at https://flowcount-ai.vercel.app (anonymous HTTP 200). NEXT_PUBLIC_API_URL set to https://flowcount-api-production.up.railway.app. Railway ALLOWED_ORIGINS set via stdin to preserve JSON. Verify hosted runtime and browser next.

5C and 5E passed on Railway as authorized alternative. Hosted smoke_release.py verified health, readiness, CORS, invalid body rejection, real inference on 30 synthetic frames (1 IN, 0 OUT, 2.87 s), protected result download, Range, H.264 decoding, deletion and subsequent access denial. No assessment videos uploaded.

Hosted 25,000,000-byte 720p, 15 s synthetic upload passed. 150 frames, 2 IN and 0 OUT in 9.74 s. First browser run passed six checks, skipped private clip. Added SYNTHETIC_GATE=1 to exercise event navigation without private media. README, deployment, checklist, architecture, performance and email draft updated.

5F verified live at https://flowcount-ai.vercel.app using TEST_URL and SYNTHETIC_GATE=1. All seven Edge suite checks passed in 18.5 s. Typecheck and lint passed. No paid resource or upgrade enabled. Trial access may end at 30 days or credit exhaustion. 5G owner manual Git review and push pending. Next review SUBMISSION_CHECKLIST.md and record the demo before sending.
