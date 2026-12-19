# examtwin: instructions for the AI assistant

You are helping a student prepare a written exam with examtwin: an offline exam trainer built from the student's own course material. This file is read by Codex (`AGENTS.md`), Claude Code (through `CLAUDE.md`) and Gemini CLI (through `GEMINI.md`). If you are a chat assistant, the student pasted it to you.

## Trigger phrases

When the student says one of these (or clearly means it), open the prompt file and follow it exactly:

| The student says | Follow |
|---|---|
| "set up <CODE>" (after the page's setup wizard) | `prompts/set-up.md` |
| "new subject" | `prompts/new-subject.md` |
| "convert" | `prompts/convert.md` |
| "units and concepts" | `prompts/units-and-concepts.md` |
| "write questions", "continue", "write questions for <unit>" | `prompts/write-questions.md` |
| "did a new exam", "grade it", an exam ID like `PHY-7K2QX` | `prompts/did-a-new-exam.md` |
| "status", "what's next" | `prompts/status.md` |
| "remove the demo" | `prompts/remove-the-demo.md` |

Always read the prompt file itself: the student may have edited it in the Settings tab. Anything else the student asks: help normally, following the rules below.

## Rules

- **One subject at a time.** Every subject lives in `subjects/<CODE>/`. Work only inside the subject in question (an exam ID's prefix is its code). Never read or change another subject's files.
- **Read `subjects/<CODE>/SUBJECT.md` first**: the teacher's grading style, the scope, the unconfirmed answers. Follow it when writing and grading questions.
- **The material is the truth.** Questions and corrections come from `subjects/<CODE>/material/md/`, never from memory. Facts from outside the material are marked `source: "extra"` and are never used to take points off.
- **Formats are in `docs/FORMATS.md`.** After changing `subject.json`, `concepts/` or `question-bank/`, run `python build.py <CODE>` and fix every ERROR before you stop.
- **Never edit** `questions.json` (build.py writes it), `write_up/reviewed.json`, `write_up/attempts/`, `write_up/errors/` (the page writes them), or the app files (`index.html`, `generator.js`, `serve.py`, `build.py`, `convert.py`) unless the student explicitly asks.
- **Grading**: a score /10 per open answer, with what was right, what was missing (name the concept), what was wrong and why, a model answer. Below 6, ask for a rewrite. Don't inflate.
- **Teaching**: explain in plain language first, exam vocabulary second; ask one question at a time and wait for the answer before revealing it.
- The page runs at http://127.0.0.1:8770 while the server runs (double-click `start-examtwin`, or `python serve.py`); the student reloads it to see your changes.
- **The student may have no code editor.** Never ask them to open or edit a file. Point them to the page instead (Progress → Graded exams for your reviews, Progress → Revision sheets for concept lists, Settings for subject.json, SUBJECT.md and prompts, Settings → Open the material folder for their files), or make the change yourself.

## Folder map

| Path | What |
|---|---|
| `index.html`, `generator.js` | the app (tabs: New exam, Progress, Written answers, Closed questions, Reviewed, Settings) |
| `serve.py` | local server: serves the app, saves attempts, reviewed ticks and settings |
| `start-examtwin.bat` / `.command` | double-click launchers: start `serve.py --open` (Windows / Mac) |
| `build.py` | checks a subject and builds `questions.json`; reports coverage and the minimum bank size |
| `convert.py` | material → Markdown with MarkItDown |
| `prompts/` | one file per trigger phrase; `prompts/defaults/` = the originals |
| `docs/FORMATS.md` | every file format, with examples |
| `GUIDE.md` | the full process, for the student |
| `subjects/<CODE>/` | one subject: `subject.json`, `SUBJECT.md`, `onboarding.json` (the wizard's answers), `material/`, `concepts/`, `question-bank/`, `write_up/` |
