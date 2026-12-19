# set up

Goal: turn a subject created by the page's setup wizard into a subject ready for "write questions", in one go: convert the files, split the course into units with concepts, and write `SUBJECT.md`.

1. **Which subject**: the code the student gives (`set up PHY`). Read `subjects/<CODE>/onboarding.json` (the student's answers: field of study, exam format, grading, language) and `subject.json` (already written from those answers; don't change the exam format unless the material clearly contradicts it, and then ask).
2. **Check the files.** `material/originals/course/` holds the course (slides, notes, book chapters); `material/originals/past-exams/` holds past exams and model answers. If `course/` is empty, stop and tell the student to put the files there first (the page's "Open the folder" button opens it).
3. **Convert**: follow `prompts/convert.md`, with one change: don't ask which files are past exams. Everything under `past-exams/` is, so mark those `.md` files `<!-- past exam: <date or name> -->` yourself.
4. **Units and concepts**: follow `prompts/units-and-concepts.md` (it replaces the placeholder unit `U1 "To be split"`). `SUBJECT.md` does not exist yet: take the scope from `onboarding.json` and the material. Weights come from the past exams; with none, every unit weighs 1.
5. **Write `subjects/<CODE>/SUBJECT.md`** in the student's field of study (from `onboarding.json`: keep every example and term in that field):
   ```markdown
   # <Name> (<CODE>)
   Field of study: <field>
   ## Exam
   <date, duration, parts and points, grading scale and pass mark in one short paragraph>
   ## Teacher style (grading rules for the AI)
   - <one rule per line, taken from the past exams and model answers: exact terms, a justification for every claim, units in numbers, steps shown, ...>
   ## Scope
   - <what the material covers; anything the student said is not examined>
   ## Unconfirmed answers
   - (none yet)
   ```
   With no past exams, write "No past exams yet: style rules are the defaults in AGENTS.md" under Teacher style and use AGENTS.md's grading rules.
6. Run `python build.py <CODE>`: the only problems allowed now are "no questions" for each unit.
7. **Reply**: the files converted (and any that need attention), the units with weights and number of concepts, the teacher-style rules you found (or that there were no past exams), then: "Next, say **write questions** (one unit at a time; say **continue** to go on). You can check everything in the Settings tab."
