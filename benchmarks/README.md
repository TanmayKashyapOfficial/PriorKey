# Academic benchmark data

`manifest.json` is deliberately empty. The project has no authenticated question/answer corpus, and the made-up UI sample is not an academic benchmark. No exam accuracy percentage should be reported from the current test suite.

## Record format for a future verified item

Each item should include:

- stable item ID and question type;
- exam, paper, subject, year, region/institution where applicable, and difficulty;
- current syllabus/pattern version;
- official source URL and exact page/question reference;
- a local text hash rather than copied protected text when the source license does not permit reproduction;
- official answer key or marking rubric reference;
- independently worked answer and reviewer identity/role;
- model output, separate accuracy/explanation/extraction judgments, failure notes, and latency.

## Evaluation gates

1. Confirm use and redistribution rights before storing full paper text.
2. Check the source version and exam variant.
3. Have a second reviewer independently solve or grade each item.
4. Keep extraction, answer correctness, explanation quality, and scoring accuracy as separate metrics.
5. Retain incorrect answers and regressions in the record; do not silently delete failed items.
6. Publish a rate only with its denominator, sample composition, and review method.

The current `tests/test_platform.py` checks software behavior and arithmetic only. It does not benchmark academic answers.
