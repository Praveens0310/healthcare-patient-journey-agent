"""Keyword retrieval over the synthetic clinic FAQ knowledge base.

Answers only from retrieved entries. If nothing matches above the
threshold, the agent abstains — it never invents an answer.
"""

import json
import re
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
MIN_SCORE = 2

STOPWORDS = {
    "what", "is", "the", "for", "do", "you", "i", "my", "can", "how", "are",
    "a", "an", "and", "or", "of", "to", "in", "on", "it", "me", "we", "us",
    "your", "please", "there", "here", "with", "by", "at", "from", "any", "if",
    "should", "would", "could", "get", "have", "has", "be", "been", "am", "an",
}


def load_kb() -> list:
    with open(DATA_DIR / "synthetic_kb.json") as f:
        return json.load(f)


def _tokens(text: str) -> set:
    return {t for t in re.findall(r"[a-z]+", text.lower()) if t not in STOPWORDS}


def answer_faq(kb: list, question: str) -> dict:
    """Return the best matching KB entry, or an abstention."""
    q_tokens = _tokens(question)
    best = None
    best_score = 0
    for entry in kb:
        entry_tokens = _tokens(entry["question"]) | set(entry["keywords"])
        score = len(q_tokens & entry_tokens)
        # Exact phrase match on a keyword boosts strongly
        for kw in entry["keywords"]:
            if kw in question.lower():
                score += 2
        if score > best_score:
            best_score = score
            best = entry
    if best is None or best_score < MIN_SCORE:
        return {
            "answered": False,
            "entry_id": None,
            "answer": "I don't have that information in the clinic guide. Please call the front desk and they will help you.",
        }
    return {
        "answered": True,
        "entry_id": best["id"],
        "answer": best["answer"],
    }
