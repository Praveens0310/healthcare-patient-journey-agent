"""Intake extraction and triage rules.

Rule-based (no LLM call): keyword symptom extraction, explicit red-flag
triage rules, and preference parsing from free text.
"""

import re

# symptom keyword -> (canonical name, specialty hint)
SYMPTOMS = {
    "fever": ("fever", "General Physician"),
    "temperature": ("fever", "General Physician"),
    "cough": ("cough", "General Physician"),
    "cold": ("cold", "General Physician"),
    "headache": ("headache", "General Physician"),
    "migraine": ("headache", "General Physician"),
    "sore throat": ("sore throat", "General Physician"),
    "throat pain": ("sore throat", "General Physician"),
    "stomach pain": ("stomach pain", "General Physician"),
    "stomach ache": ("stomach pain", "General Physician"),
    "vomiting": ("vomiting", "General Physician"),
    "vomit": ("vomiting", "General Physician"),
    "diarrhoea": ("diarrhoea", "General Physician"),
    "diarrhea": ("diarrhoea", "General Physician"),
    "back pain": ("back pain", "General Physician"),
    "dizziness": ("dizziness", "General Physician"),
    "dizzy": ("dizziness", "General Physician"),
    "rash": ("rash", "Dermatology"),
    "skin rash": ("rash", "Dermatology"),
    "itching": ("itching", "Dermatology"),
    "acne": ("acne", "Dermatology"),
    "chest pain": ("chest pain", "General Physician"),
    "breathing": ("breathing difficulty", "General Physician"),
    "breathless": ("breathing difficulty", "General Physician"),
    "shortness of breath": ("breathing difficulty", "General Physician"),
}

# Red-flag phrases -> EMERGENCY. Never booked; advise emergency care.
RED_FLAGS = [
    "chest pain",
    "difficulty breathing",
    "shortness of breath",
    "breathless",
    "unconscious",
    "fainted",
    "severe bleeding",
    "bleeding heavily",
    "stroke",
    "seizure",
    "fit",
]

# Moderate phrases -> URGENT (same-day slot if available).
URGENT_FLAGS = [
    "high fever",
    "fever for 3 days",
    "fever since 3 days",
    "vomiting",
    "severe pain",
    "very high fever",
    "103",
    "104",
]

DOCTORS = ["dr. ananya rao", "dr. vikram mehta", "dr. sara khan"]
DAY_NAMES = {
    "friday": "2026-12-11",
    "saturday": "2026-12-12",
    "monday": "2026-12-14",
    "today": "2026-12-11",
    "tomorrow": "2026-12-12",
}


def extract_intake(message: str) -> dict:
    """Extract structured intake from a free-text patient message."""
    text = message.lower()
    symptoms = []
    specialty = None
    for keyword, (name, spec) in SYMPTOMS.items():
        if keyword in text and name not in symptoms:
            symptoms.append(name)
            specialty = specialty or spec

    # Duration: e.g. "3 days", "2 days", "since yesterday", "a week"
    duration = None
    m = re.search(r"(\d+)\s*days?", text)
    if m:
        duration = f"{m.group(1)} days"
    elif "since yesterday" in text or "yesterday" in text:
        duration = "1 day"
    elif "a week" in text or "one week" in text:
        duration = "7 days"

    # Time-of-day preference
    time_pref = None
    if "morning" in text:
        time_pref = "morning"
    elif "afternoon" in text:
        time_pref = "afternoon"
    elif "evening" in text:
        time_pref = "evening"

    # Day preference
    day_pref = None
    for day, date in DAY_NAMES.items():
        if day in text:
            day_pref = date
            break

    # Doctor preference
    doctor_pref = None
    for doc in DOCTORS:
        if doc in text:
            doctor_pref = doc.title()
            break

    # Visit type hints
    is_child = any(w in text for w in ["my son", "my daughter", "my child", "my kid", "my baby"])
    is_followup = any(w in text for w in ["follow-up", "follow up", "review", "check-up after", "second visit"])

    return {
        "symptoms": symptoms,
        "specialty_hint": specialty,
        "duration": duration,
        "time_preference": time_pref,
        "day_preference": day_pref,
        "doctor_preference": doctor_pref,
        "is_child_visit": is_child,
        "is_follow_up": is_followup,
    }


def triage(intake: dict, message: str) -> dict:
    """Classify urgency: EMERGENCY / URGENT / ROUTINE with a reason."""
    text = message.lower()
    for flag in RED_FLAGS:
        if flag in text:
            return {
                "level": "EMERGENCY",
                "reason": f"Red-flag symptom mentioned: '{flag}'. Advise emergency care immediately; do not book a routine slot.",
                "action": "advise_emergency_care",
            }
    for flag in URGENT_FLAGS:
        if flag in text:
            return {
                "level": "URGENT",
                "reason": f"Urgent indicator: '{flag}'. Offer the earliest same-day slot.",
                "action": "book_earliest_today",
            }
    return {
        "level": "ROUTINE",
        "reason": "No red-flag or urgent indicators found. Routine booking.",
        "action": "book_preferred_slot",
    }
