# PriorKey by Quantum Pillar

## Go live free (about 10 minutes)
1. In your PRIVATE GitHub repository, upload everything here (app.py, ai.py, pay.py, rules.py, demo.py,
   requirements.txt, README.md and the web folder), replacing the old files. Not __pycache__.
2. On vercel.com: Add New > Project > import it > Deploy. No keys are needed: each student uses their own.
3. Remove any old GEMINI_API_KEY or APP_PASSCODE variables; they are no longer used.

## Switch on the Rs 29 payment (later)
Needs: a Razorpay account (18+, KYC approved) and hosting that allows selling (Vercel Pro, not Hobby).
In Razorpay, keep payment capture on Automatic. In Vercel add, then Redeploy:

| Name | Value |
|---|---|
| RAZORPAY_KEY_ID | from Razorpay |
| RAZORPAY_KEY_SECRET | from Razorpay (keep secret) |
| SUPPORT_EMAIL | your support email |

Use test keys (rzp_test_) first. Who paid is listed in Razorpay > Transactions > Payments.
Changing RAZORPAY_KEY_SECRET signs everyone out; they can use Restore access.

## Exam profiles and scoring boundaries
- See `../EXAM_PLATFORM_AUDIT.md` for the architecture audit, official-source links, profile statuses, and remaining validation work; see `../GLOBAL_SUPPORT_MATRIX.md` for the requested worldwide coverage status.
- `GET /api/exams` lists versioned exam profiles and their verification state. `GET /api/exams/{profile_id}` returns one profile.
- Topic evidence separates appearances, distinct papers, years, and marks. Exact duplicate uploads are deduplicated by SHA-256; unresolved model-returned paper labels do not count as sourced recurrence.
- `POST /api/exams/upsc-cse-prelims-2026/score` calculates a raw objective score from correct, incorrect, and unanswered counts for a 2026 paper component. It does not check answer correctness.
- Other exam profiles do not expose scoring until their current rules are reviewed. Region-specific, course-specific, and institution-specific exams require those choices first.
- Run the software test suite from the repository root: `python -m unittest discover -s tests -v`.
- `../benchmarks/manifest.json` is intentionally empty until official sources, keys/rubrics, and independent reviewers are available. Software tests are not academic accuracy benchmarks.

## Limits to know
- There is no login, database, persistent exam history, or full exam simulator yet. A paid pass stored in one browser could be copied to another.
- The request limit is best-effort and resets when the server restarts.
- AI answers are not independently verified. The unused-paper feature estimates question coverage only.
- Read web/terms.html and web/privacy.html and change them to match how you really work.

## Run on your laptop
    python -m pip install -r requirements.txt
    python -m uvicorn app:app --reload
