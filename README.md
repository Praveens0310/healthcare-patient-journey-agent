# Healthcare Patient-Journey AI Agent — synthetic demo

A patient-journey AI agent for a small clinic, built entirely on **synthetic
(fictional) data**. It takes a patient's intake message, extracts structured
intake, triages urgency, matches the patient to a slot in a synthetic clinic
schedule, generates a pre-visit checklist and follow-up reminders, and answers
clinic FAQs from a small synthetic knowledge base.

Live demo (static, runs in the browser, no backend needed):
**https://praveens0310.github.io/healthcare-patient-journey-agent/**

## What the agent does

1. **Intake extraction** — pulls symptoms, duration, preferred time of day,
   preferred day, and preferred doctor from free text.
2. **Triage** — classifies urgency as EMERGENCY, URGENT, or ROUTINE using
   explicit red-flag rules. Emergencies are never booked; the agent advises
   emergency care instead.
3. **Slot matching** — matches the patient to the earliest available slot in
   the synthetic schedule that fits their preference (morning / afternoon /
   evening, day, doctor, specialty).
4. **Pre-visit checklist** — generated from the visit type (new patient,
   follow-up, child visit).
5. **Reminders** — 24-hour and 2-hour reminder message templates.
6. **FAQ answers** — keyword retrieval over a 10-entry synthetic clinic
   knowledge base. If no entry matches, the agent says it does not know and
   directs the patient to the front desk — it never invents an answer.

## Tech

- Python 3.12, FastAPI backend (`app/`) serving the same agent logic over
  HTTP (`POST /api/process`), plus a static HTML/JS demo (`docs/`) that runs
  the same logic client-side for the live demo.
- No LLM API is called: extraction and retrieval are rule-based and keyword
  based, so the demo runs anywhere with no keys and no cost. The retrieval
  step is the same pattern as a small RAG setup (retrieve from a knowledge
  base, answer only from what was retrieved, abstain when nothing matches).
- Eval harness (`eval/`) with 15 synthetic test cases: triage accuracy,
  slot-matching correctness, FAQ correctness, and hallucination checks
  (the agent must abstain on out-of-KB questions). See
  `eval/eval_report.md` for the latest results.

## Run locally

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload
# open http://127.0.0.1:8000
```

Run the eval harness:

```bash
python eval/run_eval.py
```

Run the tests:

```bash
.venv/bin/pytest -q
```

## Honesty statement — please read

- **All patient data is synthetic.** Every name, symptom, schedule, and
  FAQ entry is fictional and invented for this demo.
- **No real hospital deployment.** This agent has never run in a real
  clinic or hospital. It is a portfolio project built on synthetic data.
- **No paid deployment experience.** Building and deploying this demo does
  not constitute paid AI-workflow deployment experience or healthcare
  employment.
- **Not a medical device.** The triage rules are simple keyword rules, not
  clinical judgement. The agent never diagnoses; it only routes and
  schedules, and it always escalates red-flag symptoms to emergency care.

## Project structure

```
app/            FastAPI backend + agent logic
  intake.py     symptom / preference extraction + triage rules
  schedule.py   synthetic schedule loading + slot matching
  faq.py        keyword retrieval over the synthetic KB
  agent.py      orchestrates intake -> triage -> slot -> checklist -> reminders
  main.py       FastAPI app (API + serves the static demo)
data/           synthetic schedule, FAQ knowledge base
docs/           static live demo (GitHub Pages)
eval/           15-case eval harness + latest report
tests/          pytest unit tests
```

## Why this exists

Built as a gap-closing project for a Forward Deployed Engineer role in
healthcare AI: to evidence hands-on work with a patient-journey agent,
synthetic-data evaluation, and deployment of a working demo — without
claiming experience I do not have.
