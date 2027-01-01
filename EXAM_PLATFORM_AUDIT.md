# PriorKey international exam platform audit

**Audit date:** 1 January 2027  
**Branch:** `feat/exam-sprint-workspace`  
**Product scope:** The repository is a small Python/FastAPI service with a static HTML/CSS/JavaScript client. It is not yet a global assessment platform. See [GLOBAL_SUPPORT_MATRIX.md](GLOBAL_SUPPORT_MATRIX.md) for requested families and exact support status.

## Existing architecture

- **Frontend:** static HTML, CSS, and vanilla JavaScript (`priorkey/web/`). Browser storage holds a pass token, optional Gemini key, and revision progress.
- **Backend:** FastAPI (`priorkey/app.py`) serves static files and JSON endpoints. There is no database, account system, persistent exam history, or job queue.
- **AI:** Google Gemini is called from `priorkey/ai.py` for PDF question extraction, revision-sheet generation, and approximate topic matching. There is no independent verifier or benchmark harness in the baseline.
- **Payments:** optional Razorpay integration (`priorkey/pay.py`) stores no local customer/payment database.
- **Question data:** only a small explicitly made-up sample exists in `priorkey/demo.py`; there is no official question bank or answer key.
- **Dependencies:** FastAPI, Uvicorn, multipart upload support, Pydantic, Google GenAI SDK, and HTTPX.

## Material gaps found

1. No exam, syllabus, regional, institutional, or year model exists. The old prompt asks Gemini to infer topic names from uploads and has no exam-specific source-of-truth layer.
2. Revision answers are not independently checked. The “hidden paper” endpoint judges whether questions overlap; it does not solve questions, compare answer keys, or measure answer accuracy.
3. The baseline has no test suite or benchmark dataset. A sample result is explicitly fabricated demo content, not a test fixture for academic accuracy.
4. CBSE subjects differ; Gaokao pathways vary by province; Oxford admissions assessments vary by course; Russian university assessment is institution-specific and professional accreditation is a separate process. Treating these as one format would be inaccurate.
5. There is no authentication, persistent exam history, adaptive practice, handwriting/diagram pipeline, or tested long-duration exam session.
6. The rate limiter is process-local and relies on a forwarded IP header, so it is not a durable multi-instance abuse control. Upload validation checks total bytes and PDF magic bytes but does not perform malware scanning or deep PDF validation.
7. The frontend has no client-side exam simulator. The new deterministic endpoint is only a raw-mark calculator over user-reported counts; it cannot verify which answers are correct.

## Official-source research and profile boundaries

| Exam family | Official source reviewed | Current profile boundary |
|---|---|---|
| UPSC CSE Prelims 2026 | [UPSC 2026 notice](https://upsc.gov.in/uploads/2026/05/Civil-Services-Preliminary-Examination-2026-Notice-E.pdf) | Objective score rules encoded for GS I and CSAT. GS I: 100 questions, 200 marks, two hours. CSAT: 80 questions, 200 marks, two hours, qualifying at 33%. A wrong answer loses one third of that question’s marks. Historical 2026 profile only. |
| UPSC CSE Mains 2026 | Same UPSC notice | Paper groups and qualifying/merit distinction are catalogued. Subjective answers are not automatically scored. |
| UPSC CSE 2027 | [UPSC 2027 calendar](https://cms.upsc.gov.in/examination-calendar/) | Calendar only; no CSE 2027 marking rules enabled. |
| JEE Main 2027 | [NTA 2027 bulletin listing](https://jeemain.nta.nic.in/document/information-bulletin-2027/) and [2027 syllabus listing](https://jeemain.nta.nic.in/document/syllabus-2027/) | Profile is visible, but bulletin details were not extractable in this pass. No scoring rules enabled. Paper 1, Paper 2A, and Paper 2B must stay distinct. |
| NEET UG 2026 | [NTA 2026 bulletin listing](https://neet.nta.nic.in/document/information-bulletin-english/) and [NTA 2026 syllabus notice](https://www.nta.ac.in/Download/Notice/Notice_20260108180635.pdf) | Official 2026 source is listed; detailed pattern could not be independently read here, so no scoring rules enabled. A 2025 format is not treated as a 2026 fact. |
| CBSE X and XII 2026–27 | [Class X SQP/MS index](https://cbseacademic.nic.in/SQP_CLASSX_2026-27.html), [Class XII SQP/MS index](https://cbseacademic.nic.in/SQP_CLASSXii_2026-27.html) | Subject-specific sample paper/marking scheme references. No universal class-wide scoring profile. |
| Gaokao | [China MOE guidance](https://www.moe.gov.cn/srcsite/A06/s3732/201808/t20180807_344610.html), [eight-province reform plans](https://www.moe.gov.cn/jyb_xwfb/gzdt_gzdt/s5987/201904/t20190424_379274.html) | Province/municipality and year are required. No current regional paper or scoring profile validated. |
| Oxford undergraduate | [Oxford admissions tests](https://www.ox.ac.uk/admissions/undergraduate/applying/guide-for-applicants/admissions-tests) | Course and entry year are required. No universal Oxford test. The relevant test may be ESAT, TMUA, TARA, UCAT, LNAT, or another course-specific assessment. |
| Russian medical education | [Siberian State Medical University primary accreditation](https://www.ssmu.ru/nauka/structura-nauka/upps/moas/accreditation_primary/) | Institution and assessment stage are required. Professional primary accreditation is represented separately from university course examinations; no national university exam is invented. |

## Implemented foundation

- `priorkey/exams.py` stores versioned profiles with source URLs, subject context, status, guidance, and caveats. Profiles explicitly distinguish verified scoring rules from source-review requirements and region/course/institution requirements.
- `priorkey/rules.py` hashes and deduplicates exact uploaded past-paper bytes before AI extraction. It separates question appearances, distinct source papers, known years, and marks; retains per-paper evidence and visible page/question references; and assigns qualitative priority bands without exposing a confidence percentage.
- Only questions whose model-returned file label exactly matches a hashed upload count as source-resolved recurrence. Other labels are surfaced as unresolved and cannot inflate distinct-paper counts.
- The file-upload analysis accepts an exam context and passes its boundaries into Gemini prompts. Prompts prohibit guessing missing text, marks, pages, question numbers, sources, and answer verification; they require uncertainty warnings for ambiguous or underspecified questions.
- `priorkey/scoring.py` calculates exact objective raw marks using rational values. It validates answer counts and clearly returns `does_not_verify_answers: true`.
- FastAPI exposes `GET /api/exams`, `GET /api/exams/{profile_id}`, and `POST /api/exams/{profile_id}/score`. Unverified profiles cannot score.
- The UI lists profile status and official source links, shows distinct-paper and question-appearance evidence separately, and provides expandable source trails. The paper-coverage feature is labeled an AI estimate and is not presented as answer-accuracy testing.
- No official paper text or answer keys were copied into the repository.

## Verification status

The test suite is `tests/test_platform.py`. It was run from the repository root with `python -m unittest discover -s tests -v`: **17 tests passed**. Python syntax compilation also passed for all changed Python modules and the test module.

It tests registry boundaries, defensive copies, exact UPSC marking arithmetic, invalid counts, profile API responses, refusal to score unverified JEE rules, required region details, content-based PDF deduplication, one-paper-many-question counting, source-label rejection, page/question references, and sample API evidence. A browser preview verified the public profile list, sample desk, the 80/200 score calculator response for sample counts, no console errors, and no horizontal overflow at a 375 px viewport. The live preview did not call Gemini or test a real PDF. It does **not** test AI answer quality or independently verify every official-source detail.

`benchmarks/manifest.json` is intentionally empty. It prevents this software test result from being mistaken for exam-answer accuracy; see `benchmarks/README.md` for the required verified-item workflow.

## Remaining work before any global-support claim

- Review the full JEE Main 2027 and NEET UG 2026 bulletins and encode each paper/session/subject option only after source verification.
- Obtain 2027 CSE notification after publication; keep 2026 as historical.
- Select and validate a specific Gaokao province and a specific Oxford course/test.
- Select a Russian institution and distinguish degree assessments, state final attestation, and professional accreditation under current regulations.
- Build a licensed or source-linked question bank with stable IDs, question hashes, year, syllabus version, question type, official answer, marking scheme, and provenance; do not republish protected paper content without permission.
- Add a real quiz/session UI: timer, navigation, marked-for-review state, autosave, submission, paper-specific scoring, answer review, accessibility, and interruption recovery.
- Add independently solved benchmark sets per exam and subject, with reviewer/answer-key provenance and separate metrics for extraction, answer correctness, explanation, calculation, and latency. No such accuracy metrics exist today.
- Add robust persistence/authentication, cross-instance rate limits, file scanning/validation, timeouts, privacy/retention controls, monitoring, and recovery before production-scale deployment.
- Add human-reviewed rubrics for UPSC essays and university/medical subjective answers. No LLM confidence score should be presented as verification.
