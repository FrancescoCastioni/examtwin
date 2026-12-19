<!-- Demo material: unit U1 of the examtwin demo course. In a real subject, this folder holds your converted slides. -->
# Unit 1: Setting up

<!-- slide 1 -->
## What examtwin is
examtwin is an offline exam trainer built from **your own course material**. Your AI assistant reads the material and writes the questions; the page in your browser runs mock exams that copy the real exam (sections, points, timer, spread across units) and tracks your progress. Nothing goes to the cloud except what you send to your AI.

<!-- slide 2 -->
## What you need
- a browser;
- **Python 3.10 or newer**, to run `serve.py`, `build.py` and `convert.py`;
- **MarkItDown** (`pip install "markitdown[all]"`), to turn PDF, PowerPoint and Word files into Markdown;
- an AI that can read and write files in a folder: Claude Code, Codex CLI, Gemini CLI, or a chat where you paste files.

<!-- slide 3 -->
## The server
Double-click **start-examtwin.bat** (Windows) or **start-examtwin.command** (Mac): it starts the server and opens the page. (Or run `python serve.py` in the examtwin folder and open **http://127.0.0.1:8770**.) The server only answers on your own computer. It must be running for the page to **save** anything: attempts, error reports, reviewed ticks and settings. If the page says "not saved", start the server.

<!-- slide 4 -->
## One folder per subject
Each subject lives in `subjects/<CODE>/`. The **code** is 2–8 capital letters or digits (e.g. `PHY`) and is the prefix of every exam ID (`PHY-7K2QX`), so the AI always knows which subject an exam belongs to. The subject picker at the top of the page switches subject; each subject keeps its own history and progress.

<!-- slide 5 -->
## subject.json
The subject's settings: name, teacher, exam **date** and **minutes**, the grade **scale** (`max`, `pass`, optional `ready`), the exam **sections** and the **units**. The AI writes it after the "new subject" interview; you can change it in the **Settings** tab.

<!-- slide 6 -->
## Sections and scoring
A section has question **types**, a **count** and **points** for the whole section, so each question is worth points ÷ count. Multiple choice is scored **partial** (each correct mark earns its share) or **all**-or-nothing. A **penalty** is the share of a question's points lost per wrong mark; a section never goes below 0.

<!-- slide 7 -->
## The grade
Grade = points scored ÷ points possible × the scale's maximum. A practice set with fewer questions is graded on the same scale, so every exam counts in the average.

<!-- slide 8 -->
## SUBJECT.md
The teacher-style note: how this teacher grades (exact terms, justifications, units, steps), what is out of scope, and answers that are still unconfirmed. Every prompt tells the AI to follow it, so grading matches your teacher.

<!-- slide 9 -->
## Trigger phrases and prompts
You talk to your AI with plain phrases: "new subject", "convert", "units and concepts", "write questions", "did a new exam", "status", "remove the demo". Each phrase runs a fixed prompt file in `prompts/`, so the AI does the same thing every time. Edit a prompt in **Settings → Prompts**; **Reset to default** brings back the original.

<!-- slide 10 -->
## What stays private
`material/` (the teacher's slides) and `write_up/` (your attempts and grades) are never put in git. To share a subject with a classmate, copy its folder without those two.
