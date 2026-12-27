"""Made-up sample data, used when no API key is set. It is NOT read from your files."""

QUESTIONS = [
    {"paper": p, "year": y, "topic": t, "text": "sample", "marks": m}
    for p, y, t, m in [
        ("2023.pdf", 2023, "Normalization", 10), ("2024.pdf", 2024, "Normalization", 10),
        ("2025.pdf", 2025, "Normalization", 5), ("2024.pdf", 2024, "Transactions", 10),
        ("2025.pdf", 2025, "Transactions", 10), ("2023.pdf", 2023, "ER Model", 5),
    ]
]

SHEET = {
    "important_questions": [{
        "topic": "Normalization", "question": "What is normalization? Explain 1NF, 2NF and 3NF.",
        "marks": 10, "source": "sample data",
        "answer": "Normalization organises tables to reduce repeated data. 1NF: single values in each cell. "
                  "2NF: 1NF with no partial dependency. 3NF: 2NF with no transitive dependency."}],
    "revision": [{"heading": "Transactions (ACID)", "source": "sample data",
                  "points": ["Atomicity: all or nothing", "Consistency: rules stay true",
                             "Isolation: transactions do not disturb each other",
                             "Durability: saved changes stay saved"]}],
    "warnings": [],
}
