# new subject

Goal: create `subjects/<CODE>/` with `subject.json` and `SUBJECT.md`, built from a short interview with the student. (The page's setup wizard does the same on screen; then the student says **set up <CODE>** instead.)

1. **Interview, one question at a time** (wait for each answer; offer a sensible default in brackets):
   1. Subject name and teacher.
   2. A short code: 2–8 capital letters or digits (suggest one from the name). It must not exist in `subjects/`.
   3. Exam date (YYYY-MM-DD) and duration in minutes (0 if there is no time limit).
   4. Grading system: the scale (e.g. /20, /30, /100), the pass mark, and a "ready" mark if they want one (default: pass + a quarter of the gap to the maximum).
   5. The exam's parts. For each part: its name, the question types (multiple choice with one answer, several answers, true/false, short answer or number, open/essay), how many questions, how many points the part is worth, and whether wrong answers cost points (how much). If they don't know, ask what past exams looked like.
   6. Multiple choice scoring: partial credit per correct option, or all-or-nothing?
   7. Do they have past exams? Model answers from the teacher? (They will put them in `material/originals/`.)
   8. The teacher's style: what loses points (vague terms, missing justification, no units, no steps…), what is out of scope, the exam language.
2. **Write `subjects/<CODE>/subject.json`** in the format of `docs/FORMATS.md` (types `mcq`, `tf`, `short`, `open`; section points = the whole part). Put one placeholder unit `{ "id": "U1", "name": "To be split", "weight": 1, "sources": [] }`: the real units come from "units and concepts".
3. **Write `subjects/<CODE>/SUBJECT.md`**:
   ```markdown
   # <Name> (<CODE>)
   ## Exam
   <date, duration, parts and points in one short paragraph, plus anything the student said about the format>
   ## Teacher style (grading rules for the AI)
   - <one rule per line: exact terms, a justification for every claim, units in numeric answers, ...>
   ## Scope
   - <what is examined / not examined>
   ## Unconfirmed answers
   - (none yet)
   ```
4. Create the empty folders `material/originals/course/`, `material/originals/past-exams/`, `material/md/`, `concepts/`, `question-bank/`, `write_up/attempts/`, `write_up/errors/`, `write_up/reviews/`.
5. Run `python build.py <CODE>`: the only problems allowed now are "no questions" / "no concept list".
6. **Reply**: a summary of the exam format you recorded (so the student can correct it), then: "Put all your course files (slides, notes, past exams) in `subjects/<CODE>/material/originals/`, then say **convert**." (Past exams go in `past-exams/`, everything else in `course/`.) Mention that everything can be changed later in the Settings tab.
