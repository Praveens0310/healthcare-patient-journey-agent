"""Orchestrates the patient journey: intake -> triage -> slot -> checklist -> reminders."""

from .faq import answer_faq, load_kb
from .intake import extract_intake, triage
from .schedule import load_schedule, match_slot

_KB = load_kb()
_SCHEDULE = load_schedule()


def build_checklist(intake: dict) -> list:
    items = ["Arrive 10 minutes before your slot for registration."]
    if intake.get("is_child_visit"):
        items += [
            "Bring the child's vaccination card.",
            "Bring any growth charts and a list of medicines or allergies.",
            "One parent or guardian must accompany the child.",
        ]
    elif intake.get("is_follow_up"):
        items += [
            "Bring your previous reports and prescriptions.",
            "Bring the list of medicines you are currently taking.",
        ]
    else:
        items += [
            "Bring a government photo ID.",
            "Bring your insurance card (if any).",
            "Bring a list of medicines you currently take.",
            "Bring any recent lab reports.",
        ]
    if "fever" in intake.get("symptoms", []):
        items.append("Note down your temperature readings from the last 2 days, if any.")
    return items


def build_reminders(slot: dict | None) -> list:
    if not slot:
        return []
    when = f"{slot['day']}, {slot['date']} at {slot['time']} with {slot['doctor']}"
    return [
        f"Reminder (24h before): Your appointment at Green Valley Family Clinic is tomorrow — {when}. Please reply YES to confirm.",
        f"Reminder (2h before): Your appointment is in 2 hours — {when}. Please arrive 10 minutes early.",
    ]


def process_message(message: str, faq_question: str | None = None) -> dict:
    """Run the full patient-journey agent on one intake message."""
    intake = extract_intake(message)
    triage_result = triage(intake, message)

    slot = None
    if triage_result["level"] != "EMERGENCY":
        slot = match_slot(_SCHEDULE, intake, triage_result["level"])

    faq_result = None
    if faq_question:
        faq_result = answer_faq(_KB, faq_question)

    return {
        "intake": intake,
        "triage": triage_result,
        "slot": slot,
        "checklist": build_checklist(intake) if slot else [],
        "reminders": build_reminders(slot),
        "faq": faq_result,
        "disclaimer": "Demo on synthetic data only. Not a medical device; red-flag symptoms are escalated to emergency care.",
    }
