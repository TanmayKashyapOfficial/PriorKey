"""Deterministic, traceable evidence aggregation for uploaded past papers.

Priority labels are qualitative evidence bands, not probabilities of future
questions. Only resolved source papers count toward distinct-paper recurrence.
"""
from collections import defaultdict
from hashlib import sha256


MY_RULES = """
- Follow the supplied syllabus and paper pattern strictly.
- Prefer question styles present in the supplied papers, but do not predict certainty.
- Identify uncertainty rather than filling gaps with unsupported assumptions.
"""


def index_past_papers(files):
    """Hash and deduplicate uploaded past papers before AI extraction.

    Returns `(indexed_files, sources)`. AI-facing filenames are stable hashes;
    display names remain the user's original filenames. Duplicate bytes count once.
    """
    indexed, sources, seen = [], {}, set()
    for label, name, data in files:
        if label != "PAST PAPER":
            continue
        digest = sha256(data).hexdigest()
        if digest in seen:
            continue
        seen.add(digest)
        ai_name = f"paper_{digest}.pdf"
        indexed.append((label, ai_name, data))
        sources[ai_name] = {
            "paper_id": digest,
            "file_name": name,
            "sha256": digest,
        }
    return indexed, sources


def _nonnegative_int(value):
    try:
        return max(0, int(value))
    except (TypeError, ValueError):
        return 0


def rank_topics(questions, paper_sources=None):
    """Aggregate appearances, distinct papers, years, marks, and source refs.

    `paper_sources` is the mapping returned by `index_past_papers`. If supplied,
    a model-generated paper label counts as evidence only when it matches a
    hashed input label. The standalone sample path may omit this mapping.
    """
    sources = paper_sources or {}
    source_validation_enabled = paper_sources is not None
    submitted_papers = len(sources) if source_validation_enabled else None
    topics = {}
    known_papers = set()

    for q in questions:
        topic_name = str(q.get("topic", "")).strip()
        if not topic_name:
            continue
        paper_label = str(q.get("paper", "")).strip()
        resolved = bool(paper_label) and (not source_validation_enabled or paper_label in sources)
        paper_key = paper_label if resolved else "__unresolved__"
        year = _nonnegative_int(q.get("year"))
        marks = _nonnegative_int(q.get("marks"))
        topic_key = topic_name.casefold()
        topic = topics.setdefault(topic_key, {
            "topic": topic_name,
            "appearances": 0,
            "marks": 0,
            "papers": defaultdict(lambda: {"years": set(), "appearances": 0, "marks": 0, "refs": []}),
            "unresolved_appearances": 0,
        })
        topic["appearances"] += 1
        topic["marks"] += marks
        if not resolved:
            topic["unresolved_appearances"] += 1
            continue
        known_papers.add(paper_key)
        paper = topic["papers"][paper_key]
        if year:
            paper["years"].add(year)
        paper["appearances"] += 1
        paper["marks"] += marks
        page = _nonnegative_int(q.get("source_page"))
        question_number = str(q.get("question_number", "")).strip()
        if page or question_number:
            paper["refs"].append({
                "page": page or None,
                "question_number": question_number or None,
                "marks": marks,
            })

    total_papers = submitted_papers if submitted_papers is not None else len(known_papers)
    result = []
    priority_order = {"High priority": 0, "Medium priority": 1, "Additional revision": 2, "Insufficient evidence": 3}
    for topic in topics.values():
        evidence = []
        all_years = set()
        for paper_key, paper in topic["papers"].items():
            source = sources.get(paper_key, {})
            years = sorted(paper["years"])
            all_years.update(years)
            evidence.append({
                "paper_id": source.get("paper_id", paper_key),
                "paper": source.get("file_name", paper_key),
                "year": years[-1] if years else None,
                "years": years,
                "question_appearances": paper["appearances"],
                "marks": paper["marks"],
                "question_refs": paper["refs"],
            })
        distinct_papers = len(evidence)
        distinct_years = len(all_years)
        if distinct_papers >= 3 and distinct_years >= 2:
            priority = "High priority"
        elif distinct_papers >= 2:
            priority = "Medium priority"
        elif distinct_papers == 1 and distinct_years == 1:
            priority = "Additional revision"
        else:
            priority = "Insufficient evidence"
        evidence.sort(key=lambda item: (item["year"] or 0, item["paper"].casefold()))
        if distinct_papers:
            reason = (f"Found in {distinct_papers} distinct paper(s) across {distinct_years} known year(s); "
                      f"{topic['appearances']} question appearance(s), {topic['marks']} marks.")
        else:
            reason = "No question appearance could be tied to a submitted source paper and year."
        if topic["unresolved_appearances"]:
            reason += f" {topic['unresolved_appearances']} appearance(s) have unresolved paper references."
        quality = ("partially_resolved" if distinct_papers and topic["unresolved_appearances"] else
                   "source_and_year_present" if distinct_papers and distinct_years else
                   "source_year_missing" if distinct_papers else "source_unresolved")
        result.append({
            "topic": topic["topic"],
            "priority": priority,
            "priority_reason": reason,
            "asked_in": distinct_papers,
            "distinct_papers": distinct_papers,
            "total_papers": total_papers,
            "question_appearances": topic["appearances"],
            "marks": topic["marks"],
            "distinct_years": distinct_years,
            "years": sorted(all_years),
            "last_seen_year": max(all_years) if all_years else None,
            "evidence_quality": quality,
            "unresolved_appearances": topic["unresolved_appearances"],
            "paper_evidence": evidence,
        })
    return sorted(result, key=lambda item: (
        priority_order[item["priority"]],
        -item["distinct_papers"],
        -item["distinct_years"],
        -item["marks"],
        -item["question_appearances"],
        item["topic"].casefold(),
    ))
