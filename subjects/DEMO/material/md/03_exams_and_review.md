<!-- Demo material: unit U3 of the examtwin demo course. -->
# Unit 3: Exams and review

<!-- slide 1 -->
## Three modes
- **Exam simulation**: the real exam's sections, points and timer. "Only <section>" trains one part.
- **Practice by unit**: pick the units and how many questions per section.
- **Retry mistakes**: every question you got wrong before.

<!-- slide 2 -->
## Balanced or random
**Balanced** shares each section's questions across units by their weights, like the real exam. **Random** draws from the whole pool.

<!-- slide 3 -->
## How an exam is drawn
No question appears twice in one exam; two questions on the same **topic** are avoided; questions you have **not seen yet** come first. Every exam has an **ID**; "Retake exam by ID" gives you exactly the same questions again.

<!-- slide 4 -->
## Grading on the page
**Submit & Evaluate** grades closed questions (mcq, tf, short) instantly and shows the corrections in place. For open questions you press **Reveal** and tick the key points your answer covered; this is only a first estimate.

<!-- slide 5 -->
## Saved files
Submitting saves two files in `write_up/`: the **attempt** write-up (`attempts/`) and the **error report** (`errors/`). The server must be running; otherwise press "Save report + write-up" after starting it.

<!-- slide 6 -->
## "did a new exam"
Tell your AI **"did a new exam"**. It grades every open answer **/10** in the teacher's style, writes a **review file**, and updates `grades.json` (Progress), `written.json` (Written answers) and `closed.json` (an explanation for every closed-question slip). Below 6 it asks for a **rewrite**.

<!-- slide 7 -->
## Progress
Readiness: **not enough data** (fewer than 3 exams), **not ready** (average below pass), **borderline** (below "ready" or a unit below 50%), **ready**. The average covers all exams done. Each unit's % uses its last 20 answered questions and needs at least 5.

<!-- slide 8 -->
## Written answers and Closed questions
**Written answers** lists every graded open answer: question, your answer, what is missing, what is wrong, the model answer. **Closed questions** lists every slip with all options colour-coded (correct marked, wrong marked, correct missed, wrong left blank) and the AI's explanation.

<!-- slide 9 -->
## Reviewed
Tick **Reviewed** once you understand an answer: it moves to the Reviewed tab and the "still to review" count drops. Changed your mind? The Reviewed tab has an **Undo** button on every answer that moves it back to its list.
