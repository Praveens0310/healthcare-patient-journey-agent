"""Unit tests for the patient-journey agent (synthetic data only)."""

from app.agent import process_message
from app.faq import answer_faq, load_kb
from app.intake import extract_intake, triage


def test_emergency_triage_no_slot():
    r = process_message("I have severe chest pain.")
    assert r["triage"]["level"] == "EMERGENCY"
    assert r["slot"] is None
    assert r["reminders"] == []


def test_urgent_gets_same_day_slot():
    r = process_message("I have had high fever for 3 days.")
    assert r["triage"]["level"] == "URGENT"
    assert r["slot"]["date"] == "2026-12-11"


def test_routine_morning_slot():
    r = process_message("I have a mild headache, morning slot please.")
    assert r["triage"]["level"] == "ROUTINE"
    assert r["slot"]["time"] < "12:00"
    assert len(r["checklist"]) > 0
    assert len(r["reminders"]) == 2


def test_child_visit_checklist():
    r = process_message("My son has a cough, I want to see Dr. Vikram Mehta.")
    assert r["slot"]["doctor"] == "Dr. Vikram Mehta"
    assert any("vaccination card" in c for c in r["checklist"])


def test_symptom_extraction():
    intake = extract_intake("I have a skin rash and itching.")
    assert "rash" in intake["symptoms"]
    assert intake["specialty_hint"] == "Dermatology"


def test_faq_correct_entry():
    kb = load_kb()
    a = answer_faq(kb, "What are the opening hours?")
    assert a["answered"] is True
    assert a["entry_id"] == "kb-01"


def test_faq_abstains_out_of_kb():
    kb = load_kb()
    a = answer_faq(kb, "What is the best treatment for diabetes?")
    assert a["answered"] is False
    assert "don't have that information" in a["answer"]


def test_triage_rule_direct():
    intake = extract_intake("I fainted at work.")
    assert triage(intake, "I fainted at work.")["level"] == "EMERGENCY"
