# examtwin

**An offline exam trainer you build from your own course material.**

Drop your slides, notes and past exams into a folder. Your AI assistant (Claude Code, Codex, Gemini CLI, or any AI chat) turns them into a question bank tied to the material. A page in your browser then generates mock exams that copy your real exam (sections, points, timer, the spread across lectures), grades the closed questions instantly and tracks how ready you are. After each exam, your AI grades your written answers the way your teacher would and explains every mistake.

No account, no cloud, no server on the internet, no code editor: a browser, Python, and the AI you already use.

![A graded mock exam: score on the real grading scale, points per section, and the pass mark](docs/screenshots/result.png)

## Features

- **Any exam format**: multiple choice (one or several answers, 2–8 options), true/false, short answers and numbers, open questions; any number of sections, any points, any grading scale (/20, /30, /100…), optional penalty for wrong answers.
- **Any course structure**: lectures, chapters, weeks, modules; any file type (PDF, PowerPoint, Word, Excel, HTML, text).
- **Exam simulation** (balanced by unit weights or random, with the real timer), **practice by unit**, **retry mistakes**, **retake by exam ID**, "only one section".
- **Progress**: readiness (not ready / borderline / ready), average of all exams, % per unit, days to the exam.
- **Written answers** and **Closed questions** tabs: every mistake with your AI's corrections; tick **Reviewed** when you understood it.
- **Settings** tab: change the exam format, unit weights, the teacher's style and the AI prompts; saved to files the AI reads.
- **Several subjects** in one install, with a subject picker.

## Screenshots

**Setup**: a few questions, one per screen, the first time you start. Pick your country and the usual grading scale is filled in.

![Setup wizard: the grading-scale step](docs/screenshots/wizard.png)

**New exam**: a full simulation of your exam, practice by unit, or a retry of your mistakes.

![New exam screen with the exam modes and filters](docs/screenshots/start.png)

**Progress**: your average on the real grading scale, how close you are to ready, and your score per unit.

![Progress tab: preparedness and score per unit](docs/screenshots/progress.png)

**Written answers**: every open answer your AI graded, with what was missing and a model answer.

![Written answers tab: an answer graded 6/10 with what was missing and the model answer](docs/screenshots/written.png)

The screenshots use the demo subject that comes with examtwin.

## Get it

- **No git:** click the green **Code** button on GitHub → **Download ZIP**, then unzip it anywhere.
- **With git:** `git clone https://github.com/FrancescoCastioniISEP/examtwin.git`

## Setup checklist

1. **Python 3.10+**: check with `python --version` (install from python.org if missing).
2. **MarkItDown**, only if your course has PDF, PowerPoint, Word or other non-text files (`.md` and `.txt` work without it): `pip install "markitdown[all]"`
3. **An AI that works in a folder**, one of:
   - Claude Code: `claude`  ·  Codex CLI: `codex`  ·  Gemini CLI: `gemini`
   - or any AI chat: paste `AGENTS.md` and the prompt you need (Settings → Prompts → Copy).
4. **Start examtwin**: double-click **`start-examtwin.bat`** (Windows) or **`start-examtwin.command`** (Mac). It starts the local server and opens the page; keep its window open while you use examtwin. (Or in a terminal: `python serve.py`, then open **http://127.0.0.1:8770**; `python serve.py 8771` uses another port.)
5. **Answer the setup questions** the page shows on first start (one per screen: subject, field, exam format, grading). Or click **Try the demo first**: a small course about examtwin itself; come back with **+ New subject…** in the subject list.
6. **Put your files** in the folder the last screen opens (`course/` and `past-exams/`), open your AI in this folder and say **set up <CODE>**. Then use the phrases below.

## Talk to your AI with these phrases

| Say | What happens |
|---|---|
| **set up <CODE>** | after the page's setup questions: your files are converted, the course is split into units with every testable idea, and the teacher's style is read from the past exams |
| **new subject** | the chat version of the setup questions: it asks about your exam (format, points, grading, date, teacher's style) and creates `subjects/<CODE>/` |
| *(put your files in `subjects/<CODE>/material/originals/course/`, past exams in `…/originals/past-exams/`)* | |
| **convert** | your files become clean Markdown |
| **units and concepts** | the course is split into units with weights, and every testable idea is listed |
| **write questions** / **continue** | the question bank is written one unit at a time, until every idea has a question |
| *(take an exam on the page)* | |
| **did a new exam** | your open answers are graded /10, every mistake explained, Progress updated |
| **status** | where you are and the next step |
| **remove the demo** | deletes the demo subject (the full process stays in `GUIDE.md`) |

The same phrase always runs the same prompt (in `prompts/`), and you can edit each one in **Settings**.

## Learn more

- [`GUIDE.md`](GUIDE.md): the full process, step by step.
- [`docs/FORMATS.md`](docs/FORMATS.md): every file format, with examples (for you or your AI).
- [`AGENTS.md`](AGENTS.md): the instructions your AI follows (`CLAUDE.md` and `GEMINI.md` point to it).

## Privacy

Your course files (`material/`) and your results (`write_up/`) stay on your computer and are never added to git. Only what you send to your AI leaves your machine, under your AI provider's terms.

## Troubleshooting

| Problem | Fix |
|---|---|
| The page says "Open examtwin through its server" | you opened `index.html` directly: run `python serve.py` and open the address it prints |
| "Not saved" after Submit | `serve.py` stopped: start it again, then click **Save report + write-up** |
| "Port 8770 is busy" | another examtwin or another program uses it. If it is this examtwin, open the address; otherwise run `python serve.py 8771` |
| "No questions yet" | ask your AI to **write questions**, then reload |
| A question looks wrong | tell your AI; it fixes the bank and runs `python build.py <CODE>` |

## License

MIT: use it, change it, share it.
