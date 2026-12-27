"""YOUR METHOD lives here. Change these numbers and rules, then re-run the hidden-paper test."""

# How much each signal matters when ranking topics (should add up to 1.0)
WEIGHT_FREQUENCY = 0.5   # in how many past papers the topic appeared
WEIGHT_MARKS = 0.3       # how many marks it carried
WEIGHT_RECENCY = 0.2     # asked in recent years counts more

# Extra instructions for the AI, written in plain English or Hindi
MY_RULES = """
- Follow the syllabus and paper pattern strictly.
- Prefer questions in the same style and length as the past papers.
"""


def rank_topics(questions):
    """Rank topics using only what is really in the past papers."""
    papers = sorted({q["paper"] for q in questions})
    years = {q["paper"]: q["year"] for q in questions}
    ordered = sorted(papers, key=lambda p: (years[p], p))
    recency = {p: (i + 1) / len(ordered) for i, p in enumerate(ordered)}

    topics = {}
    for q in questions:
        t = topics.setdefault(q["topic"].strip().lower(),
                              {"topic": q["topic"].strip(), "papers": set(), "marks": 0})
        t["papers"].add(q["paper"])
        t["marks"] += max(q["marks"], 0)

    top_marks = max((t["marks"] for t in topics.values()), default=0) or 1
    result = []
    for t in topics.values():
        score = (WEIGHT_FREQUENCY * len(t["papers"]) / len(papers)
                 + WEIGHT_MARKS * t["marks"] / top_marks
                 + WEIGHT_RECENCY * max(recency[p] for p in t["papers"]))
        result.append({"topic": t["topic"], "asked_in": len(t["papers"]),
                       "total_papers": len(papers), "marks": t["marks"],
                       "score": round(score * 100)})
    return sorted(result, key=lambda x: (-x["score"], x["topic"]))
