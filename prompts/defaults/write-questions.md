# write questions

Also triggered by "continue" or "write questions for <UNIT>".

Goal: the unit's questions in `subjects/<CODE>/question-bank/<UNIT>.json`, until the unit is above its minimum and **every concept has at least one question** (exhausted).

1. **Pick the unit**: the one named; otherwise run `python build.py <CODE>` and take the first unit in its TO DO list.
2. **Read** `SUBJECT.md`, `docs/FORMATS.md`, the unit's concept list and its Markdown sources. If there are past exams, read them too: copy their style, length and difficulty.
3. **Which types**: only the types used by the subject's sections (`subject.json` → `exam.sections[].types`), in proportion to what the sections need. `build.py` prints the minimum per section for each unit.
4. **Write the questions** (append to the file; never change ids that already exist):
   - every question tests concepts from the list and names them in `concepts`; `refs` points to the Markdown file and section/slide;
   - only facts from the material (`source: "material"`); real past-exam questions copied as they were asked get `source: "past-exam"`; facts beyond the material get `source: "extra"`;
   - **multiple choice**: plausible wrong options built from real confusions between concepts (not jokes); vary the number of correct options if the exam does; `explanation` says why the right ones are right and the tempting wrong ones are wrong; `"single": true` when the real exam asks for exactly one answer;
   - **true/false**: one clear claim, no double negatives;
   - **short**: one unambiguous answer; list the accepted spellings, or use `numeric` with a tolerance; keep calculations hand-sized;
   - **open**: the way the teacher asks; `modelAnswer` = a full-marks answer in the teacher's style; 3–6 `keyPoints`, each one gradable on its own;
   - `topic`: a short name shared by questions on the same idea (exams avoid repeating a topic);
   - ids `<UNIT>-MC-01`, `-TF-`, `-SA-`, `-OP-`, numbered on from the highest existing one.
5. Work in **batches of about 10 questions**: write, run `python build.py <CODE>`, fix every ERROR, continue.
6. **Stop the unit** when build.py shows it above its minimum for every section and no uncovered concepts. Never pad with near-duplicates: the minimum is already capped by the number of concepts. Then, if the student said "continue" or asked for several units, go on with the next unit in the TO DO list; otherwise stop.
7. **Reply**: questions added per type, the unit's status from build.py, what is next. Remind the student to reload the page.
