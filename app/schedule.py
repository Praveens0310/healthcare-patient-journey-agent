"""Synthetic clinic schedule loading and slot matching."""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_schedule() -> dict:
    with open(DATA_DIR / "synthetic_schedule.json") as f:
        return json.load(f)


def _hour(time_str: str) -> int:
    return int(time_str.split(":")[0])


def _time_bucket(time_str: str) -> str:
    h = _hour(time_str)
    if h < 12:
        return "morning"
    if h < 16:
        return "afternoon"
    return "evening"


def match_slot(schedule: dict, intake: dict, urgency: str) -> dict | None:
    """Return the best available slot for the intake, or None.

    Priority: day preference, then time-of-day preference, then doctor
    preference, then specialty hint. URGENT takes the earliest slot today.
    """
    days = schedule["days"]
    if urgency == "URGENT":
        days = [d for d in days if d["date"] == "2026-12-11"] or days

    if intake.get("day_preference"):
        preferred = [d for d in days if d["date"] == intake["day_preference"]]
        days = preferred or days

    candidates = []
    for day in days:
        for slot in day["slots"]:
            if not slot["available"]:
                continue
            candidates.append((day, slot))

    if not candidates:
        return None

    def score(item):
        day, slot = item
        s = 0
        if intake.get("time_preference") and _time_bucket(slot["time"]) == intake["time_preference"]:
            s += 3
        if intake.get("doctor_preference") and slot["doctor"] == intake["doctor_preference"]:
            s += 3
        if intake.get("specialty_hint") and slot["specialty"] == intake["specialty_hint"]:
            s += 2
        # Prefer earlier slots within the same score (stable order keeps day/time order)
        return s

    best = max(candidates, key=score)
    day, slot = best
    return {
        "date": day["date"],
        "day": day["day"],
        "time": slot["time"],
        "doctor": slot["doctor"],
        "specialty": slot["specialty"],
    }
