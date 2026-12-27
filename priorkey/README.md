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

## Limits to know
- There is no login. A paid pass stored in one browser could be copied to another.
- The request limit is best-effort and resets when the server restarts.
- Read web/terms.html and web/privacy.html and change them to match how you really work.

## Run on your laptop
    python -m pip install -r requirements.txt
    python -m uvicorn app:app --reload
