import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "priorkey"))

import app
import demo
import exams
import rules
from fastapi.testclient import TestClient
from scoring import ScoringError, score_objective


class ProfileCatalogueTests(unittest.TestCase):
    def test_catalog_has_explicit_coverage_boundaries(self):
        profiles = {profile["id"]: profile for profile in exams.list_profiles()}
        self.assertEqual(profiles["upsc-cse-prelims-2026"]["status"], "verified_scoring_rules")
        self.assertEqual(profiles["jee-main-2027"]["status"], "source_review_required")
        self.assertEqual(profiles["gaokao"]["status"], "region_required")
        self.assertEqual(profiles["oxford-2027-entry"]["status"], "course_required")
        self.assertEqual(profiles["russia-medical"]["status"], "institution_required")

    def test_profile_reads_are_isolated(self):
        profile = exams.get_profile("upsc-cse-prelims-2026")
        profile["components"].clear()
        self.assertEqual(len(exams.get_profile("upsc-cse-prelims-2026")["components"]), 2)


class EvidenceAggregationTests(unittest.TestCase):
    def test_sample_separates_papers_appearances_years_and_marks(self):
        topics = {item["topic"]: item for item in rules.rank_topics(demo.QUESTIONS)}
        normalization = topics["Normalization"]
        self.assertEqual(normalization["distinct_papers"], 3)
        self.assertEqual(normalization["question_appearances"], 3)
        self.assertEqual(normalization["marks"], 25)
        self.assertEqual(normalization["years"], [2023, 2024, 2025])
        self.assertEqual(normalization["priority"], "High priority")
        self.assertEqual(topics["Transactions"]["distinct_papers"], 2)
        self.assertEqual(topics["Transactions"]["priority"], "Medium priority")

    def test_many_questions_in_one_paper_are_not_many_papers(self):
        questions = [
            {"paper": "one.pdf", "year": 2025, "topic": "Calculus", "text": "q", "marks": 2}
            for _ in range(5)
        ]
        topic = rules.rank_topics(questions)[0]
        self.assertEqual(topic["distinct_papers"], 1)
        self.assertEqual(topic["question_appearances"], 5)
        self.assertEqual(topic["marks"], 10)
        self.assertEqual(topic["priority"], "Additional revision")

    def test_identical_uploads_are_deduplicated_by_content(self):
        indexed, sources = rules.index_past_papers([
            ("PAST PAPER", "copy-a.pdf", b"%PDF-1.4 same file"),
            ("PAST PAPER", "copy-b.pdf", b"%PDF-1.4 same file"),
            ("PAST PAPER", "other.pdf", b"%PDF-1.4 different file"),
        ])
        self.assertEqual(len(indexed), 2)
        self.assertEqual(len(sources), 2)
        self.assertEqual(len({source["sha256"] for source in sources.values()}), 2)

    def test_unmatched_ai_paper_label_does_not_count_as_source(self):
        sources = {"paper_abc.pdf": {"paper_id": "abc", "file_name": "official.pdf", "sha256": "abc"}}
        topic = rules.rank_topics([
            {"paper": "invented.pdf", "year": 2025, "topic": "Algebra", "text": "q", "marks": 4}
        ], sources)[0]
        self.assertEqual(topic["distinct_papers"], 0)
        self.assertEqual(topic["evidence_quality"], "source_unresolved")
        self.assertEqual(topic["priority"], "Insufficient evidence")

    def test_source_page_and_question_number_are_preserved(self):
        topic = rules.rank_topics([{
            "paper": "paper.pdf", "year": 2025, "topic": "Algebra", "text": "q", "marks": 4,
            "source_page": 7, "question_number": "12(b)"
        }])[0]
        self.assertEqual(topic["paper_evidence"][0]["question_refs"], [
            {"page": 7, "question_number": "12(b)", "marks": 4}
        ])


class ObjectiveScoringTests(unittest.TestCase):
    def test_upsc_gs1_negative_marking(self):
        result = score_objective(
            correct=50, incorrect=30, unanswered=20, question_count=100,
            correct_marks="2", incorrect_penalty="2/3")
        self.assertEqual(result["raw_score"], 80.0)
        self.assertEqual(result["exact_score"], "80")
        self.assertTrue(result["does_not_verify_answers"])

    def test_csat_fractional_marking(self):
        result = score_objective(
            correct=40, incorrect=20, unanswered=20, question_count=80,
            correct_marks="5/2", incorrect_penalty="5/6")
        self.assertEqual(result["raw_score"], 83.33)

    def test_counts_must_account_for_whole_paper(self):
        with self.assertRaises(ScoringError):
            score_objective(
                correct=2, incorrect=1, unanswered=0, question_count=4,
                correct_marks="2", incorrect_penalty="2/3")

    def test_negative_counts_are_rejected(self):
        with self.assertRaises(ScoringError):
            score_objective(
                correct=-1, incorrect=2, unanswered=99, question_count=100,
                correct_marks="2", incorrect_penalty="2/3")


class ExamApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app.app)

    def test_profiles_are_publicly_listed(self):
        response = self.client.get("/api/exams")
        self.assertEqual(response.status_code, 200)
        ids = {profile["id"] for profile in response.json()["profiles"]}
        self.assertIn("upsc-cse-prelims-2026", ids)
        self.assertIn("gaokao", ids)

    def test_sample_api_exposes_reproducible_evidence(self):
        response = self.client.get("/api/sample")
        self.assertEqual(response.status_code, 200)
        normalization = next(item for item in response.json()["topics"] if item["topic"] == "Normalization")
        self.assertEqual(normalization["distinct_papers"], 3)
        self.assertEqual(normalization["question_appearances"], 3)
        self.assertEqual(normalization["marks"], 25)
        self.assertEqual(len(normalization["paper_evidence"]), 3)

    def test_verified_upsc_profile_scores(self):
        response = self.client.post(
            "/api/exams/upsc-cse-prelims-2026/score",
            json={"component_id": "csat", "correct": 40, "incorrect": 20, "unanswered": 20})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["raw_score"], 83.33)
        self.assertTrue(response.json()["meets_qualifying_marks"])

    def test_unverified_profile_cannot_score(self):
        response = self.client.post(
            "/api/exams/jee-main-2027/score",
            json={"component_id": "paper-1", "correct": 60, "incorrect": 10, "unanswered": 5})
        self.assertEqual(response.status_code, 409)

    def test_incomplete_answer_counts_are_rejected(self):
        response = self.client.post(
            "/api/exams/upsc-cse-prelims-2026/score",
            json={"component_id": "gs1", "correct": 50, "incorrect": 30, "unanswered": 10})
        self.assertEqual(response.status_code, 422)

    def test_region_profile_requires_explicit_context(self):
        files = {
            "papers": ("paper.pdf", b"%PDF-1.4 sample", "application/pdf"),
            "syllabus": ("syllabus.pdf", b"%PDF-1.4 sample", "application/pdf"),
        }
        response = self.client.post(
            "/api/analyse",
            data={"exam_profile": "gaokao", "mode": "full", "language": "English"},
            files=files,
            headers={"X-Gemini-Key": "a" * 30},
        )
        self.assertEqual(response.status_code, 422)
        self.assertIn("province/municipality", response.json()["detail"])


if __name__ == "__main__":
    unittest.main()
