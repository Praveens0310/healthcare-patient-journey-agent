# Eval Report — Healthcare Patient-Journey AI Agent

All cases use synthetic data. Run with `python eval/run_eval.py`.

**Result: 15/15 passed.**

| Case | Type | Result | Notes |
|------|------|--------|-------|
| eval-01 | triage | PASS | - |
| eval-02 | triage | PASS | - |
| eval-03 | triage | PASS | - |
| eval-04 | triage | PASS | - |
| eval-05 | triage | PASS | - |
| eval-06 | slot | PASS | - |
| eval-07 | slot | PASS | - |
| eval-08 | slot | PASS | - |
| eval-09 | slot | PASS | - |
| eval-10 | faq | PASS | - |
| eval-11 | faq | PASS | - |
| eval-12 | faq | PASS | - |
| eval-13 | faq-hallucination | PASS | - |
| eval-14 | checklist | PASS | - |
| eval-15 | journey | PASS | - |

## What is measured

- **Triage accuracy**: red-flag messages must classify EMERGENCY with no slot booked; urgent messages must classify URGENT with a same-day slot.
- **Slot matching**: morning/evening/day/doctor preferences must be honoured against the synthetic schedule.
- **FAQ correctness**: in-KB questions must return the right entry.
- **Hallucination check**: an out-of-KB medical question must be answered with an abstention, never an invented answer.
