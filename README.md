# examtwin

**An offline exam trainer you build from your own course material.**

Drop your slides, notes and past exams into a folder. Your AI assistant (Claude Code, Codex, Gemini CLI, or any AI chat) turns them into a question bank tied to the material. A page in your browser then generates mock exams that copy your real exam (sections, points, timer, the spread across lectures), grades the closed questions instantly and tracks how ready you are. After each exam, your AI grades your written answers the way your teacher would and explains every mistake.

No account, no cloud, no server on the internet: a browser, Python, and the AI you already use.

## Features

- **Any exam format**: multiple choice (one or several answers, 2–8 options), true/false, short answers and numbers, open questions; any number of sections, any points, any grading scale (/20, /30, /100…), optional penalty for wrong answers.
- **Any course structure**: lectures, chapters, weeks, modules; any file type (PDF, PowerPoint, Word, Excel, HTML, text).
- **Exam simulation** (balanced by unit weights or random, with the real timer), **practice by unit**, **retry mistakes**, **retake by exam ID**, "only one section".
- **Progress**: readiness (not ready / borderline / ready), average of all exams, % per unit, days to the exam.
- **Written answers** and **Closed questions** tabs: every mistake with your AI's corrections; tick **Reviewed** when you understood it.
- **Settings** tab: change the exam format, unit weights, the teacher's style and the AI prompts; saved to files the AI reads.
- **Several subjects** in one install, with a subject picker.

## Get it

- **No git:** click the green **Code** button on GitHub → **Download ZIP**, then unzip it anywhere.
- **With git:** `git clone https://github.com/FrancescoCastioniISEP/examtwin.git`

## Setup checklist

1. **Python 3.10+**: check with `python --version` (install from python.org if missing).
2. **MarkItDown** (converts your files to text): `pip install "markitdown[all]"`
3. **An AI that works in a folder**, one of:
   - Claude Code: `claude`  ·  Codex CLI: `codex`  ·  Gemini CLI: `gemini`
   - or any AI chat: paste `AGENTS.md` and the prompt you need (Settings → Prompts → Copy).
4. **Start examtwin**: in a terminal in this folder run `python serve.py` (leave it running) and open **http://127.0.0.1:8770**.
5. **Try the demo subject**: take one exam simulation and look at every tab. It is a small course about examtwin itself, deliberately below the minimum bank size so you also see build.py's to-do list.
6. **Open your AI in this folder** and say the phrases below, in order.

## Talk to your AI with these phrases

| Say | What happens |
|---|---|
| **new subject** | it asks about your exam (format, points, grading, date, teacher's style) and creates `subjects/<CODE>/` |
| *(put your files in `subjects/<CODE>/material/originals/`)* | |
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
| The page says "Open examtwin through its server" | you opened `index.html` directly: run `python serve.py` and open http://127.0.0.1:8770 |
| "Not saved" after Submit | `serve.py` stopped: start it again, then click **Save report + write-up** |
| "Port 8770 is busy" | examtwin is already running: just open the address |
| "No questions yet" | ask your AI to **write questions**, then reload |
| A question looks wrong | tell your AI; it fixes the bank and runs `python build.py <CODE>` |

## License

MIT: use it, change it, share it.
