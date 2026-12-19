# Review — DEMO-4F7KQ — 2026-12-19 (example written by an AI after "did a new exam")

| Part | Score |
|---|---|
| U2-OP-01 Concept lists | 6/10 → 3.0/5 pts |
| U3-OP-01 After an exam | 3/10 → 1.5/5 pts · **rewrite** |
| Multiple choice | 4.33/6 |
| Short answers | 2/4 |
| **Total** | **10.83/20** (pass 10) · time 0:14:52 of 0:20:00 |

## U2-OP-01 Concept lists — 6/10
- **Right:** one file per unit with the unit's ideas; written first so the AI knows what to ask; a revision sheet.
- **Missing:** each concept has an **id** (U2-C07) and every question names its concepts, **because** that is what lets build.py report the concepts still without a question; that report defines when a unit is **exhausted**.
- **Wrong:** nothing.
- **Model answer:** A concept list (`concepts/<UNIT>.md`) has one line per testable idea, each with an id. Questions name the concepts they test, so build.py reports uncovered concepts: a unit is exhausted when none is left. It doubles as a revision sheet.

## U3-OP-01 After an exam — 3/10 · rewrite
- **Right:** Submit grades the closed questions; the AI grades and writes a review.
- **Missing:** the page **saves the attempt and the error report in write_up/** (only while `serve.py` runs); you say the exact phrase **"did a new exam"**; the AI grades each open answer **/10** and updates **grades.json, written.json, closed.json**; you **reload** the page.
- **Wrong:** "the page shows your score" is only the first estimate: open answers count fully only after the AI's grades.
- **Model answer:** see U3-OP-01 in the bank: six steps, in order.

## Closed questions: what to fix
- **U1-MC-01**: you also need **an AI that can read and write files**: it builds the bank and grades.
- **U2-MC-02**: the clean-up **never adds facts**; it does make **formulas readable**.
- **U2-TF-01**: False: a unit is done only when it is above its minimum **and every concept has a question**.
- **U3-SA-01**: the rewrite threshold is **6**/10, not 5.

## What to practise next
1. Rewrite U3-OP-01 with the six steps in order.
2. Re-read U2 §When a unit is done.
