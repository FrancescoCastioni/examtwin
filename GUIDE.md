# examtwin: the full process

This guide is the whole method, step by step. It stays in the folder after you remove the demo subject.

examtwin turns your course material into an exam trainer that copies your real exam. Your AI assistant (Claude Code, Codex, Gemini CLI, or any AI chat) does the reading and writing; the page in your browser runs the exams, grades the closed questions and tracks your progress.

## 0. What you need

| Need | Why | How to check |
|---|---|---|
| A browser | runs the app | Chrome, Edge, Firefox, Safari, or the browser inside VS Code |
| Python 3.10 or newer | runs `serve.py`, `build.py`, `convert.py` | `python --version` |
| MarkItDown | converts PDF / PowerPoint / Word to Markdown | `pip install "markitdown[all]"` |
| An AI that can read and write files in a folder | builds the bank, grades your answers | Claude Code (`claude`), Codex CLI (`codex`), Gemini CLI (`gemini`), or a chat where you paste files |
| Your course files | the source of every question | slides, notes, book chapters, past exams |

## 1. Start the app

1. Open a terminal in the examtwin folder.
2. Run `python serve.py` and leave it running.
3. Open **http://127.0.0.1:8770** in your browser.

The server only answers on your own computer. It is what lets the page save files (your attempts, reviewed ticks, settings) straight into the folder. If the page says "not saved", the server is not running.

## 2. Try the demo (5 minutes)

The demo subject (code `DEMO`) is a small course about examtwin itself. Do one exam simulation, submit it, then look at every tab: Progress, Written answers, Closed questions, Reviewed, Settings. When you are done, go to **Settings → Remove the demo subject**, or tell your AI **"remove the demo"**.

## 3. Create your subject

Open your AI in the examtwin folder (for example run `claude`, `codex` or `gemini` there) and say:

> **new subject**

The AI asks you about your exam, one question at a time:
- name, teacher, a short code (2–8 capital letters or digits, e.g. `PHY`)
- exam date and duration
- the grading system: the scale (/20, /30, /100, %), the pass mark, the sections (how many questions of which type, how many points each section is worth), and whether wrong answers cost points
- whether you have past exams
- anything special about the teacher's style

It writes `subjects/<CODE>/subject.json` (the settings) and `subjects/<CODE>/SUBJECT.md` (the teacher's style and scope). You can change both later in the **Settings** tab.

### Question types

| Type | In the exam | Graded by |
|---|---|---|
| `mcq` | multiple choice, one or several correct options, 2–8 options | the page, instantly |
| `tf` | true / false | the page, instantly |
| `short` | a word, a phrase or a number (with a tolerance) | the page, instantly |
| `open` | a written answer | you tick key points; your AI grades it /10 afterwards |

### Scoring

- Each section has a number of questions and a number of points; every question in it is worth points ÷ count.
- Multiple choice is scored **partial** (each correct mark earns its share) or **all-or-nothing**.
- **Penalty**: the share of a question's points lost per wrong mark (0 = wrong marks cost nothing; 0.25 = the classic "−1/4"). A section never goes below 0.
- Your grade = points scored ÷ points possible × the scale's maximum.

## 4. Add your material

1. Put every file for the course in `subjects/<CODE>/material/originals/`: slides, PDFs, Word or PowerPoint files, notes, past exams. Sub-folders are fine.
2. Say **"convert"** to your AI. It runs `python convert.py <CODE>`, which writes one Markdown file per original into `material/md/`, then cleans them up (headings, slide numbers, formulas). Scanned PDFs and photos have no text: the AI reads those directly or tells you which ones need OCR.

Past exams go in the same folder. Tell the AI which files are past exams: their questions become `past-exam` questions and teach the AI the teacher's style.

The `material/` folder is never put into git: the slides belong to your teacher.

## 5. Units and concepts

Say **"units and concepts"**. The AI:
1. splits the course into **units** (lectures, chapters, weeks, modules: whatever your course uses) and writes them into `subject.json`;
2. gives each unit a **weight** (how many questions it gets in a balanced exam), from the past exams if you have them, otherwise equal;
3. writes `subjects/<CODE>/concepts/<UNIT>.md`: a numbered list of every testable idea in that unit (definitions, mechanisms, comparisons, formulas, examples), like `- U3-C07 **Chain rule**: …`.

The concept lists are also a ready summary to revise from.

## 6. Write the question bank

Say **"write questions"** (or "write questions for U3"). The AI works one unit at a time:
1. reads the unit's Markdown and concept list;
2. writes questions into `subjects/<CODE>/question-bank/<UNIT>.json`, each tied to the concepts it tests and to where it comes from in the material;
3. runs `python build.py <CODE>`, which checks every question and prints, per unit, how many questions there are against the **minimum** (enough for 8 different exams) and which **concepts have no question yet**.

A unit is **done** when it is above its minimum and every concept has at least one question (exhausted). Say **"continue"** to go on with the next unit. You can stop at any time and continue later, even with another AI.

## 7. Take exams

Reload the page. On **New exam**:
- **Exam simulation**: same sections, points and timer as the real exam. *Balanced* follows the unit weights; *Random* draws from the whole pool. "Only <section>" trains one part.
- **Practice by unit**: pick units and how many questions per section.
- **Retry mistakes**: every question you got wrong before.

Closed questions are graded instantly when you press **Submit & Evaluate**. Open questions: write, press **Reveal**, tick the key points you covered. Then the page saves two files into `subjects/<CODE>/write_up/`: an attempt write-up and an error report.

## 8. Get graded

Tell your AI: **"did a new exam"**. It finds the newest attempt and, using the teacher's style in `SUBJECT.md`:
- grades every open answer /10 (right, missing, wrong and why, model answer);
- writes a review file in `write_up/reviews/`;
- updates `write_up/grades.json` (Progress), `write_up/written.json` (Written answers tab) and `write_up/closed.json` (an explanation for every closed-question slip);
- tells you your grade, the trend, the main causes of lost points, and gives you one rewrite task.

Reload the page to see it.

## 9. Review

- **Progress**: readiness (not enough data / not ready / borderline / ready), average grade of all exams, % per unit, days to the exam, a Practise button per unit.
- **Written answers**: every graded open answer with the AI's corrections.
- **Closed questions**: every slip on a closed question with all options colour-coded and the AI's explanation.
- Tick **Reviewed** on an answer once you have understood it: it moves to the **Reviewed** tab. The counters show how many are still to review.

Reviewed ticks are one-way on the page. To undo one, delete its entry from `subjects/<CODE>/write_up/reviewed.json` and reload.

## 10. Every other day

1. `python serve.py`, open the page.
2. Do an exam simulation (or practise your weakest unit).
3. Tell your AI "did a new exam".
4. Go through Written answers and Closed questions, tick what you understood.

Say **"status"** any time to see what is done and what to do next.

## Trigger phrases

| Say | The AI follows |
|---|---|
| new subject | `prompts/new-subject.md` |
| convert | `prompts/convert.md` |
| units and concepts | `prompts/units-and-concepts.md` |
| write questions / continue | `prompts/write-questions.md` |
| did a new exam | `prompts/did-a-new-exam.md` |
| status | `prompts/status.md` |
| remove the demo | `prompts/remove-the-demo.md` |

You can edit every prompt in **Settings → Prompts** (Reset to default brings back the original).

## Sharing a subject with a classmate

Copy the folder `subjects/<CODE>/` without `material/` and `write_up/` (the slides are the teacher's, the results are yours). Your classmate puts it in their own `subjects/` folder and runs `python build.py <CODE>`.
