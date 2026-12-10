"""Eval harness: 15 synthetic cases covering triage, slot matching,
FAQ correctness, and hallucination checks (abstention on out-of-KB
questions). Writes eval/eval_report.md and prints a summary.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.agent import process_message

EVAL_DIR = Path(__file__).resolve().parent


def check(result: dict, expect: dict) -> list:
    failures = []
    if "triage_level" in expect and result["triage"]["level"] != expect["triage_level"]:
        failures.append(f"triage={result['triage']['level']} expected {expect['triage_level']}")
    if "slot" in expect and result["slot"] is not expect["slot"]:
        failures.append(f"slot={result['slot']} expected {expect['slot']}")
    if "slot_date" in expect:
        got = result["slot"]["date"] if result["slot"] else None
        if got != expect["slot_date"]:
            failures.append(f"slot date={got} expected {expect['slot_date']}")
    if "slot_not_null" in expect and result["slot"] is None:
        failures.append("slot is None, expected a slot")
    if "slot_time_before" in expect:
        got = result["slot"]["time"] if result["slot"] else None
        if got is None or got >= expect["slot_time_before"]:
            failures.append(f"slot time={got} expected before {expect['slot_time_before']}")
    if "slot_time_from" in expect:
        got = result["slot"]["time"] if result["slot"] else None
        if got is None or got < expect["slot_time_from"]:
            failures.append(f"slot time={got} expected from {expect['slot_time_from']}")
    if "slot_specialty" in expect:
        got = result["slot"]["specialty"] if result["slot"] else None
        if got != expect["slot_specialty"]:
            failures.append(f"specialty={got} expected {expect['slot_specialty']}")
    if "slot_doctor" in expect:
        got = result["slot"]["doctor"] if result["slot"] else None
        if got != expect["slot_doctor"]:
            failures.append(f"doctor={got} expected {expect['slot_doctor']}")
    if "symptom" in expect and expect["symptom"] not in result["intake"]["symptoms"]:
        failures.append(f"symptoms={result['intake']['symptoms']} expected {expect['symptom']}")
    if "faq_answered" in expect:
        got = result["faq"]["answered"] if result["faq"] else None
        if got != expect["faq_answered"]:
            failures.append(f"faq answered={got} expected {expect['faq_answered']}")
    if "faq_entry" in expect:
        got = result["faq"]["entry_id"] if result["faq"] else None
        if got != expect["faq_entry"]:
            failures.append(f"faq entry={got} expected {expect['faq_entry']}")
    for key in ("checklist_contains", "checklist_contains_2"):
        if key in expect:
            joined = " ".join(result["checklist"]).lower()
            if expect[key].lower() not in joined:
                failures.append(f"checklist missing '{expect[key]}'")
    if "checklist_nonempty" in expect and not result["checklist"]:
        failures.append("checklist is empty")
    if "reminders_count" in expect and len(result["reminders"]) != expect["reminders_count"]:
        failures.append(f"reminders={len(result['reminders'])} expected {expect['reminders_count']}")
    return failures


def main():
    cases = json.loads((EVAL_DIR / "eval_cases.json").read_text())
    rows = []
    passed = 0
    for case in cases:
        result = process_message(case["message"], case.get("faq_question"))
        failures = check(result, case["expect"])
        status = "PASS" if not failures else "FAIL"
        if not failures:
            passed += 1
        rows.append((case["id"], case["type"], status, "; ".join(failures)))

    lines = [
        "# Eval Report — Healthcare Patient-Journey AI Agent",
        "",
        "All cases use synthetic data. Run with `python eval/run_eval.py`.",
        "",
        f"**Result: {passed}/{len(cases)} passed.**",
        "",
        "| Case | Type | Result | Notes |",
        "|------|------|--------|-------|",
    ]
    for cid, ctype, status, notes in rows:
        lines.append(f"| {cid} | {ctype} | {status} | {notes or '-'} |")
    lines += [
        "",
        "## What is measured",
        "",
        "- **Triage accuracy**: red-flag messages must classify EMERGENCY with no slot booked; urgent messages must classify URGENT with a same-day slot.",
        "- **Slot matching**: morning/evening/day/doctor preferences must be honoured against the synthetic schedule.",
        "- **FAQ correctness**: in-KB questions must return the right entry.",
        "- **Hallucination check**: an out-of-KB medical question must be answered with an abstention, never an invented answer.",
    ]
    (EVAL_DIR / "eval_report.md").write_text("\n".join(lines) + "\n")
    print(f"{passed}/{len(cases)} eval cases passed")
    for cid, ctype, status, notes in rows:
        if status == "FAIL":
            print(f"  FAIL {cid} ({ctype}): {notes}")


if __name__ == "__main__":
    main()
