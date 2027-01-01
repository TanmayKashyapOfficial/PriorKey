"""Deterministic objective scoring primitives; no AI-generated grades."""
from fractions import Fraction


class ScoringError(ValueError):
    pass


def score_objective(*, correct, incorrect, unanswered, question_count, correct_marks, incorrect_penalty):
    """Score counts under a published objective marking rule.

    `correct_marks` and `incorrect_penalty` are rational strings such as '2'
    or '2/3'. The score is raw exam scoring only; it is not an answer checker.
    """
    counts = (correct, incorrect, unanswered)
    if any(not isinstance(value, int) or isinstance(value, bool) or value < 0 for value in counts):
        raise ScoringError("Answer counts must be non-negative integers.")
    if not isinstance(question_count, int) or question_count <= 0:
        raise ScoringError("Question count must be a positive integer.")
    if sum(counts) != question_count:
        raise ScoringError("Correct, incorrect and unanswered counts must equal the paper question count.")
    try:
        reward = Fraction(correct_marks)
        penalty = Fraction(incorrect_penalty)
    except (ValueError, ZeroDivisionError):
        raise ScoringError("Marking values must be valid rational numbers.") from None
    if reward < 0 or penalty < 0:
        raise ScoringError("Marks and penalties cannot be negative.")
    raw = correct * reward - incorrect * penalty
    return {
        "correct": correct,
        "incorrect": incorrect,
        "unanswered": unanswered,
        "question_count": question_count,
        "raw_score": round(float(raw), 2),
        "exact_score": str(raw),
        "maximum_from_question_count": round(float(question_count * reward), 2),
        "scoring_kind": "objective_raw_score",
        "does_not_verify_answers": True,
    }
