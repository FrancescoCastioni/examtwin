# units and concepts

Goal: the course split into units in `subject.json`, a weight per unit, and a numbered concept list per unit in `concepts/<UNIT>.md`.

1. Read `subjects/<CODE>/SUBJECT.md` (scope: leave out what is not examined) and skim every file in `material/md/`.
2. **Units.** Follow the course's own structure: one unit per lecture, chapter, week or module, whatever the teacher uses. Split one huge file by its chapters/headings; merge tiny files that are one topic. Short ids, letters and digits only (`L1`, `CH3`, `W2`, `U4`), names the student will recognise. Each unit's `sources` lists its Markdown files (or `file.md#Heading`).
3. **Weights.** If there are past exams: count how many questions or points each unit got in them, and set weights in proportion (a unit never asked gets 1, not 0, unless it is out of scope). With no past exams: weight 1 for all, more for units the teacher said matter more. Explain the weights in one line each in your reply.
4. **Concept lists**, one file per unit, `subjects/<CODE>/concepts/<UNIT>.md`, in the format of `docs/FORMATS.md`:
   - every testable idea: each definition, mechanism or process, comparison/difference, property, formula, classification, worked example, advantage/disadvantage, and every fact a past exam asked;
   - one line each: `- <UNIT>-C<nn> **<name>**: <one-sentence explanation in plain words>`;
   - only from the material; book-only or extra facts get `(extra)` at the end of the line;
   - in material order. Aim for completeness, not brevity: this list decides when the unit is "done".
5. Update `subject.json` (replace the placeholder unit) and run `python build.py <CODE>`.
6. **Reply**: the units with weights and number of concepts, and: "Next, say **write questions** (one unit at a time; say **continue** to go on)." The concept lists are also a good revision sheet: tell the student.
