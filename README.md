<div align="center">

# PriorKey

### Revise what matters first.

AI-assisted exam revision that turns past question papers into a focused study plan.

**A [Quantum Pillar](#about-quantum-pillar) product**

**Live site: [prior-key.vercel.app](https://prior-key.vercel.app)**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Gemini API](https://img.shields.io/badge/Google%20Gemini-API-007AFF)
![JavaScript](https://img.shields.io/badge/JavaScript-vanilla-F7DF1E?logo=javascript&logoColor=black)
![License](https://img.shields.io/badge/License-All%20rights%20reserved-black)

[Overview](#overview) · [Features](#features) · [How it works](#how-it-works) · [Getting started](#getting-started) · [Security](#security-and-privacy)

<img src="preview.png" alt="PriorKey website on a computer screen" width="800">

</div>

---

## Overview

Students often face a large pile of notes and old papers with little time before an exam. The hard part is deciding **what to study first**.

PriorKey reads a syllabus, past question papers and optional notes, then shows which topics have been asked most and builds a short revision sheet around them. Every answer points back to a source, so students can verify it.

## Features

| Feature | Description |
|---|---|
| **Topic ranking** | Scores topics by frequency (50%), marks (30%) and recency (20%) |
| **Important questions** | Questions with answers sized to their marks |
| **Revision sheet** | Concise notes with source references |
| **Pass mode** | Narrows the sheet to the essentials |
| **Match check** | Compares the sheet with a paper it has not seen |
| **Languages** | English, Hindi and Hinglish |
| **PDF export** | Branded, print-ready sheet |
| **Bring your own key** | Each user connects their own Gemini API key |

## How it works

```mermaid
flowchart LR
    A[Syllabus and past papers] --> B[Extract questions with Gemini]
    B --> C[Rank topics in Python]
    C --> D[Generate revision sheet with Gemini]
    N[Optional notes] --> D
    D --> E[Review, check match, save as PDF]
```

The AI reads and writes. The ranking itself is calculated by transparent rules in [`rules.py`](priorkey/rules.py), so the weighting can be inspected and tuned.

## Tech stack

- **Backend:** Python, FastAPI, Pydantic
- **AI:** Google Gemini API with structured JSON output
- **Frontend:** HTML, CSS and vanilla JavaScript
- **Payments:** Razorpay integration, disabled unless configured
- **Hosting:** Vercel

## Project structure

```
priorkey/
├── app.py            # API routes, validation, security headers
├── ai.py             # Gemini prompts and response schemas
├── rules.py          # Topic-ranking method
├── pay.py            # Payment verification and access passes
├── demo.py           # Sample data
├── requirements.txt
└── web/              # Interface, privacy and terms pages
```

## Getting started

**Requirements:** Python 3.10+ and a [Gemini API key](https://aistudio.google.com/apikey) (18+).

```bash
git clone https://github.com/TanmayKashyapOfficial/PriorKey.git
cd PriorKey/priorkey
python -m pip install -r requirements.txt
python -m uvicorn app:app --reload
```

Open `http://127.0.0.1:8000` and paste your key into the page.

### Optional configuration

| Variable | Purpose |
|---|---|
| `RAZORPAY_KEY_ID` | Enables payments, together with the secret |
| `RAZORPAY_KEY_SECRET` | Verifies payments and signs access passes |
| `SUPPORT_EMAIL` | Shown to users for help |

## Security and privacy

- API keys are sent per request and are not stored in a database
- Content Security Policy and other protective response headers
- PDF type and size validation (4 MB per request)
- Basic, best-effort rate limiting
- Server-side payment signature and amount verification

Files and keys pass through the PriorKey server to Google. With a free-tier key, Google may use submitted content to improve its products, so avoid uploading personal data.

## Limitations

- Results are study suggestions, **not guaranteed exam questions**
- AI output can contain errors and should be checked
- Accuracy depends on the number and quality of past papers
- There are no user accounts yet

## Roadmap

- [ ] User accounts and per-user limits
- [ ] Larger file uploads
- [ ] Published accuracy tests by subject
- [ ] Practice tests

## About Quantum Pillar

Quantum Pillar is a technology company building software, intelligent systems and digital platforms.

**Founder:** [Tanmay Kashyap](https://github.com/TanmayKashyapOfficial)

## License

© 2026 Quantum Pillar. All rights reserved. The source is published for viewing and evaluation.
