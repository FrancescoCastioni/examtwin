# Onboarding wizard: spec

A first-time setup on the page that asks one question per screen and creates a subject. It replaces the chat interview of "new subject". That prompt stays as a fallback for people who prefer it.

## When it opens

- Automatically when there is no real subject (the `subjects/` folder holds only `DEMO`, or nothing at all), unless the student clicked "Try the demo first".
- From **"+ New subject…"** in the subject picker, at any time.

## Flow

One question per screen, with a progress bar ("Step 5 of 13"), **Back** (every screen but the first), **Next** and **Enter** = Next. Next stays disabled until the screen's required answers are valid. Answers are kept in `localStorage` (`examtwin.onboarding`); reopening asks "Continue where you left off / Start over". The draft is deleted after Finish.

| # | Screen | Input | Required | Shown |
|---|---|---|---|---|
| 1 | Welcome | none · "Try the demo first" link (only if DEMO exists) | | first run only |
| 2 | Which AI do you use? | 5 cards: Claude Code · Codex CLI · Gemini CLI · Other AI that edits files · AI chat in the browser | yes | only if not chosen before (`examtwin.ai`) |
| 3 | Subject name | text | yes | |
| 4 | Field of study | text (tells the AI the context: law, medicine…) | yes | |
| 5 | Teacher | text | no | |
| 6 | Short code | text, pre-filled from the name; 2–8 capitals/digits; not already used | yes | |
| 7 | Exam date | date | no | |
| 8 | Exam length | minutes, 0 = no limit | yes | |
| 9 | Exam language | text, pre-filled "English" | yes | |
| 10 | Grading scale | country preset → editable preview (see below) | yes | |
| 11 | Question types | checkboxes: multiple choice · true/false · short answer · written (open) | ≥ 1 | |
| 12 | Exam parts | table: name · types (only those from 11) · questions · points · penalty (only if a closed type was ticked). Pre-filled with one part per type | ≥ 1 valid part | |
| 13 | Multiple-choice scoring | partial credit / all-or-nothing | yes | only if multiple choice was ticked |
| 14 | Summary | every answer, each with "Edit" → **Finish** | | |
| 15 | Done | **Open the folder** · what to say to the AI · **Copy** for chat users · **Go to the app** | | after Finish, outside the progress bar |

Not asked, on purpose: the teacher's style and the scope (the AI reads them from the past exams and the material), and "do you have past exams?" (the folder `past-exams/` answers that).

## Grading scale

The app always computes **% of points**; the scale only decides how that % is shown.

- **Number scale** `{ "min": 1, "max": 6, "pass": 4, "ready": 4.5 }`: grade = min + % × (max − min). `min` defaults to 0.
- **Grade bands** `{ "bands": [{ "label": "A", "min": 90 }, …], "pass": 60, "ready": 75 }`: the grade is the label of the highest band whose `min` % is reached. `pass` and `ready` are percentages. This covers letters (US, UK classes, Denmark) and lower-is-better scales (Germany, Austria, Poland) with one mechanism.

Country presets (typical values, always editable, check with the teacher): Portugal, Spain, France, Belgium, Italy, Netherlands, Switzerland, Germany, Austria, Poland, Denmark, United Kingdom, USA, plus "Other: number scale" and "Other: grade bands". The same editor is used in Settings.

## What Finish does

`POST /api/new-subject` (serve.py) validates the code and the subject, then creates:

```
subjects/<CODE>/
  subject.json              exam format, one placeholder unit U1 "To be split"
  onboarding.json           every answer, raw (the AI reads it in "set up")
  material/originals/course/       slides, notes, book chapters
  material/originals/past-exams/   past exams and model answers
  material/md/  concepts/  question-bank/  write_up/{attempts,errors,reviews}/
```

`POST /api/open-folder` opens `material/originals/` in Explorer / Finder / the file manager.

## The AI's part: "set up <CODE>"

`prompts/set-up.md`: read `onboarding.json` → convert (files in `past-exams/` are past exams) → units and concepts → write `SUBJECT.md` (field, exam, teacher style and scope taken from the past exams) → stop and say "write questions". Chat users get the same instructions through the Copy button (AGENTS.md + set-up.md + onboarding.json).
