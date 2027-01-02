# PriorKey global academic support matrix

**Status date:** 1 January 2027  
**Interpretation rule:** a catalogue entry or source link is not the same as an implemented, verified examination. “Implemented and tested” means the software behavior has a test; it does not mean academic answers have been benchmarked.

## Verified implementation in this branch

| Area | Current status | Boundary |
|---|---|---|
| General user-supplied syllabus and paper pattern | Partially supported | PDFs can be sent to Gemini for extraction and revision generation. No OCR, page-completeness guarantee, human review, or independent answer validation. |
| Evidence aggregation | Implemented and software-tested | Distinct question appearances, source papers, years, marks, SHA-256 deduplication, and visible page/question references. AI extraction labels must match hashed upload labels to count as source-resolved. |
| UPSC CSE Prelims 2026 score arithmetic | Implemented and software-tested | GS I and CSAT raw-score calculator from user-entered correct/incorrect/unanswered totals. It does not assess answer correctness or predict selection. |
| UPSC CSE Mains 2026 | Structure catalogued | Subjective papers are not automatically graded. No independently validated rubric or essay benchmark. |

## National and international coverage

| Family | Examples in the requested scope | Current status |
|---|---|---|
| India school boards | CBSE Class X and XII | Official 2026–27 subject SQP/MS indexes catalogued. No individual subject pattern extraction or question benchmark completed. |
| India school boards | ICSE, ISC, State Boards, NIOS | Not researched or configured. User-uploaded documents can be used in the generic workflow. |
| China school and entrance | Gaokao | Regional selection is required; Ministry sources describe variation. No province-specific current profile is implemented. |
| China school and entrance | Zhongkao, provincial assessments, university and graduate entry | Not researched or configured. |
| United Kingdom school | GCSE, IGCSE, A-Level, Scottish qualifications | Not researched or configured. |
| Oxford admissions | Course-specific assessment | Course and entry year are required. General official test guidance is linked. No course/test pattern or question benchmark implemented. |
| Cambridge admissions | Course-specific assessment | Not researched or configured. |
| US school and admissions | SAT, ACT, AP, state assessments | Not researched or configured. |
| International curricula | IB, Cambridge International, Pearson Edexcel | Not researched or configured. |
| India competitive | UPSC CSE Prelims 2026 | Verified 2026 scoring rules encoded and software-tested. Future notices require refresh. |
| India competitive | UPSC CSE Mains 2026 | Structure catalogued; no automated subjective grading. |
| India competitive | UPSC CSE 2027 | Annual calendar listed, but no CSE 2027 rules enabled. |
| India engineering | JEE Main 2027 | Official bulletin and syllabus are listed; details were not extracted and checked. Scoring disabled. JEE Advanced and GATE not researched/configured. |
| India medical | NEET UG 2026 | Official bulletin/syllabus references listed; detailed pattern not independently reviewed. Scoring disabled. NEET PG, INI-CET, FMGE not researched/configured. |
| India other entrance | CLAT, CUET, CAT, XAT, UGC-NET, CSIR-NET | Not researched or configured. |
| Russian medical education | University exams and professional primary accreditation | SSMU accreditation page is catalogued as an institution-specific example. No universal Russian medical examination is assumed; no scoring profile implemented. |
| Professional qualifications | USMLE, PLAB, AMC, MRCP, MRCS, NCLEX, FE/PE, CFA, FRM, ACCA, CPA, CA, CMA, actuarial, law, IT/cloud/cyber, aviation, teaching, language tests | Not researched or configured. No licensing/qualification claims. |
| University, undergraduate and postgraduate | Semester, practical, lab, viva, coursework, MBA, MBBS, M.Tech, MSc, LLM, etc. | Generic user-document workflow only. No dedicated institutional profiles or full simulation. |
| Doctoral and research education | PhD entrance, coursework, qualifying/candidacy, proposal and thesis defence | No specialised module or rubric implemented. |
| Academic research intelligence | Paper extraction, literature comparison, gap analysis, research methods | No dedicated PriorKey Research module implemented. |

## Document capabilities

| Capability | Current status |
|---|---|
| Digital PDF upload | Implemented, 4 MB combined request limit. |
| PDF magic-byte check | Implemented; not deep parsing or malware scanning. |
| Text-based extraction through Gemini | Existing workflow; not independently measured. |
| Scanned PDF OCR | Not implemented or benchmarked. |
| Mathematical notation, tables, diagrams | Not separately handled or benchmarked. |
| Source paper hashing/deduplication | Implemented for exact duplicate bytes in the analysis input. Similarity-based duplicate detection is not implemented. |
| Per-question page/question number | Requested from Gemini and stored when returned; not guaranteed. Missing references remain absent. |
| Question-bank rights and provenance | No corpus. `benchmarks/manifest.json` is empty. |

## Validation and operations

| Requirement | Current status |
|---|---|
| Unit/API software tests | 17 tests pass. They cover arithmetic, evidence aggregation, source identity, and API boundaries. |
| Gemini integration tests | Not run; no user API key was used. |
| Gold-standard answer benchmark | None. No academic accuracy percentage is available. |
| 10,000-paper benchmark | Not started; zero verified benchmark papers recorded. |
| Browser smoke | Local FastAPI preview loaded; sample evidence table and score calculator interacted with; no console errors and no page-level horizontal overflow at 375 px. |
| Cross-browser testing | Not performed beyond the available Chromium-based preview. |
| Security and privacy audit | Source review only; no penetration test, malware scan, retention test, or compliance certification. |
| Production persistence/authentication | No database, account system, durable exam sessions, or history. |

## Sources

The source-reviewed examples and limitations are documented in [EXAM_PLATFORM_AUDIT.md](EXAM_PLATFORM_AUDIT.md). The benchmark policy and empty manifest are in [benchmarks/README.md](benchmarks/README.md) and [benchmarks/manifest.json](benchmarks/manifest.json).
