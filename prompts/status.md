# status

Goal: tell the student where each subject stands and the single next step.

1. For every subject in `subjects/` (or the one named): run `python build.py <CODE>`.
2. Check, in order, and stop at the first missing step for each subject:
   - `material/originals/` empty → "put your files in material/originals, then say **convert**";
   - originals without a `.md` in `material/md/` → "say **convert**";
   - placeholder unit only / no `concepts/` files → "say **units and concepts**";
   - units in build.py's TO DO list → "say **write questions** (next: <UNIT>)";
   - attempts in `write_up/attempts/` without a review → "say **did a new exam**";
   - otherwise → "take an exam simulation; your weakest units are …" (from the review files).
3. **Reply** with one short table: subject · questions in the bank · units done / total · exams graded · last grade · next step. Nothing else.
