# examtwin: bugs from a cold end-to-end test (2026-12-19)

What I tested: a cold start on a copy of the project. I read README, GUIDE, AGENTS and every prompt. I ran the first-run wizard and a keyboard-only demo exam, then created a new subject (PROB, a 3-lecture probability course plus one past exam) and acted as the AI for "set up", "write questions" (31 questions) and "did a new exam". I took and submitted an exam simulation, then checked Progress, Written answers, Closed questions, Reviewed and Settings, plus edge cases: Back, reload mid-wizard and mid-exam, invalid input, a 390px screen and keyboard-only use.

Result: the whole journey works. No data loss, no JS errors. The findings below are fixable rough edges.

Test copy: `C:\Users\Fcast\AppData\Local\Temp\claude\s\667248839811\scratchpad\coldtest` (port changed to 8790 there). Screenshots are in its `shots\` folder.

---

## BUG-01 [P1] [bug] convert.py refuses to run without MarkItDown, even when every file is .md or .txt
- [x] Status: fixed (2026-12-19)
- **Where:** `convert.py` lines 26-29 (the import happens before the loop)
- **Steps to reproduce:**
  1. Have no `markitdown` installed.
  2. Put only `.md`/`.txt` files in `subjects/X/material/originals/course/`.
  3. Run `python convert.py X`.
- **Expected / Actual:** Expected: text files are copied, since `TEXT = {'.md', '.txt'}` only needs `shutil.copyfile`. Actual: the script exits with "MarkItDown is not installed" and converts nothing. A student who can't pip install (offline, school PC) is blocked at the first step.
- **Cause:** `from markitdown import MarkItDown` runs at the top of `main()`, not only when a non-text file needs it.
- **Suggested fix:** create `MarkItDown()` lazily on the first non-text file. If it's missing, add that file to `failed` with the install hint and keep copying the text files.
- **Evidence:** console output `MarkItDown is not installed. Run:  pip install "markitdown[all]"   then run this again.` (exit 1)

## BUG-02 [P2] [bug] Numeric short answers: "1/3" is marked wrong, "0.5abc" is marked right
- [x] Status: fixed (2026-12-19)
- **Where:** `index.html` line 374 (`shortOk`, the `parseFloat` call)
- **Steps to reproduce:**
  1. Bank question with `"numeric": {"value": 0.3333, "tol": 0.01}` (the past exam's answer was "1/3").
  2. Practice by unit, type `1/3`, submit. Result: 0 points.
  3. On a question with value 0.5, type `0.5abc`, submit. Result: full points.
- **Expected / Actual:** Expected: fractions are accepted and junk is rejected. Actual: `parseFloat` reads "1/3" as 1 and "0.5abc" as 0.5.
- **Cause:** `parseFloat` is lenient and knows no fractions.
- **Suggested fix:** trim and swap `,` for `.`. Accept `^-?\d+(\.\d+)?$` or `^-?\d+\s*/\s*\d+$` (evaluate the fraction). Treat anything else as wrong.
- **Evidence:** `shots/60_numeric_fraction.png`

## BUG-03 [P2] [bug] Settings saves a negative exam duration, which build.py then rejects
- [x] Status: fixed (2026-12-19)
- **Where:** `index.html` line 698 (`minutes: parseInt($('sMinutes').value) || 0`). `serve.py` `_file` only checks that the JSON parses.
- **Steps to reproduce:**
  1. Settings → Duration (minutes) = `-5` → Save subject settings.
  2. The header now says "· -5 min".
  3. Run `python build.py <CODE>`.
- **Expected / Actual:** Expected: the save is refused with a message, as already happens for a bad scale or bad sections. Actual: `"minutes": -5` is saved, and build.py fails with `ERROR subject.json: exam.minutes must be a whole number (0 = no timer)`, so questions.json is NOT written.
- **Suggested fix:** check `Number.isInteger(m) && m >= 0` before saving and flash an error. The same goes for weights: line 701 turns an empty weight field into 0, which silently drops the unit from balanced exams. Refuse empty or NaN weights instead.
- **Evidence:** the build.py output above

## BUG-04 [P2] [bug] Keyboard: Reveal (and ticking a key point after Submit) throws focus back to the top of the page
- [x] Status: fixed (2026-12-19)
- **Where:** `index.html` lines 1244-1248 (the reveal handler calls `render()`) and the `change` handler (`if (st.submitted) render();`)
- **Steps to reproduce:**
  1. Start an exam using only the keyboard.
  2. Type in an open answer, press Tab to reach Reveal, press Enter.
  3. Press Tab.
- **Expected / Actual:** Expected: focus moves to the first key-point checkbox of that question. Actual: `document.activeElement` is BODY, and the next Tab starts again at question 1's first option. On a 12-question exam that means tabbing through every question again.
- **Cause:** `render()` rebuilds the whole `#questions` innerHTML.
- **Suggested fix:** after `render()`, focus `.question[data-id=…] input[data-kp="0"]` (on reveal) or the checkbox just changed, or re-render only that question.
- **Evidence:** Playwright trace: focus BODY after Enter on Reveal

## BUG-05 [P2] [ux] Progress tab overflows sideways at 390px; pass/ready labels overlap
- [x] Status: fixed (2026-12-19)
- **Where:** `index.html` around line 494: the By-unit `<table class="lec">` lacks the `stack` class that the wizard and Settings tables use. Score-bar labels are around lines 486-487.
- **Steps to reproduce:** open Progress with the viewport 390px wide.
- **Expected / Actual:** Expected: no horizontal scroll. Actual: `scrollWidth` is 531 (vs 390). The Practise buttons fall off the card, and "pass 18" and "ready 21" print on top of each other.
- **Suggested fix:** add `stack` and `data-label`s to the unit table, or wrap it in an `overflow-x:auto` div. Put the ready label below the bar, or hide the second label when the two are less than about 12% apart.
- **Evidence:** `shots/51_phone_Progress.png`

## BUG-06 [P2] [bug/docs] The port is hard-coded, and "Port 8770 is busy" tells users to open a page that may belong to another program
- [x] Status: fixed (2026-12-19)
- **Where:** `serve.py` line 13 (`PORT = 8770`) and line 148. README Troubleshooting row "Port 8770 is busy".
- **Steps to reproduce:** have anything else on 8770 (here another examtwin copy was running) and run `python serve.py`.
- **Expected / Actual:** Expected: a way to choose another port. Actual: you can only edit the code. The message and README say "examtwin is already running: just open the address". With two copies, the browser then silently shows the *other* copy's subjects and saves files into the other folder.
- **Suggested fix:** accept `python serve.py 8790` (or a `--port` option) and print the actual URL. Change the message to "Port 8770 is busy (another examtwin or another program). Open it if it's yours, or run `python serve.py 8771`." Update README, GUIDE §1 and the file:// message (index.html line 1451, which hard-codes 8770) to say "the address serve.py prints".
- **Evidence:** I had to change `PORT` to 8790 in the copy.

## BUG-07 [P2] [docs/design] build.py's minimum is impossible for a small course
- [x] Status: fixed (2026-12-19)
- **Where:** `build.py` `MIN_EXAMS = 8`. GUIDE §6 ("A unit is done when it is above its minimum…"). `prompts/write-questions.md` step 6. `prompts/status.md`.
- **Steps to reproduce:** create a 3-lecture course with 25 concepts and the exam format 8 MC + 2 short + 2 open. Run build.py.
- **Expected / Actual:** Expected: a target you can reach from the material. Actual: it asks for 100 questions (66 MC, 17 short, 17 open), 4 per concept. Ceil rounding per unit inflates it further (19+28+19 = 66 > 64). Open questions alone need 17 for 3 short lectures. The AI is told not to stop before the minimum but also "only facts from the material", so it must pad or never finish, and "status" keeps saying "write questions" forever. The app itself works fine with 31 questions (self-test PASS).
- **Suggested fix:** cap the minimum by concepts (for example `min(need, concepts × k)`), or make "every concept covered" the done rule with the minimum as a soft warning. Say in GUIDE/write-questions that a small course may stop at "exhausted".
- **Evidence:** build.py output "L2: Multiple choice has 7, needs at least 28"

## BUG-08 [P2] [ux] Just seeing the welcome screen saves a draft; the next visit loses "Try the demo first"
- [x] Status: fixed (2026-12-19)
- **Where:** `index.html` line 956 (`wDraw` → `wSave()`, also on the welcome step)
- **Steps to reproduce:**
  1. Open the app for the first time, type nothing.
  2. Close or reload.
- **Expected / Actual:** Expected: the welcome screen with "Try the demo first" again. Actual: "Continue where you left off? You started setting up a subject." with no demo link. You must click Start over first. A first-timer didn't start anything.
- **Suggested fix:** don't save while `WSTEP === 'welcome'` (or while `A` is untouched). Also show the demo link on the "Continue" card.
- **Evidence:** `shots/02_second_visit.png`

## BUG-09 [P3] [ux] Reloading mid-wizard drops you on the demo app with no hint
- [x] Status: fixed (2026-12-19)
- **Where:** `index.html` boot / wizard start (`wizard(first)` runs only when there is no real subject)
- **Steps to reproduce:** after trying the demo, choose "+ New subject…", fill 8 screens, press F5.
- **Expected / Actual:** Expected: the wizard comes back with "Continue where you left off?". Actual: the DEMO start screen. The draft survives, but you only find it again by reopening "+ New subject…".
- **Suggested fix:** on boot, if `examtwin.onboarding` exists and has a name, reopen the wizard or show a banner "Finish setting up <name>".
- **Evidence:** `shots/13_wiz_reload.png`

## BUG-10 [P3] [ux] "Edit" on the wizard summary sends you through every later screen again
- [x] Status: fixed (2026-12-19)
- **Where:** `index.html` line 1042 (`goto`)
- **Steps to reproduce:** on Check your answers, click Edit next to Subject, change it, press Next.
- **Expected / Actual:** Expected: back to the summary. Actual: step 3 (field of study), then 10 more Next clicks.
- **Suggested fix:** remember `returnTo = 'summary'` on goto. Next on a valid screen then jumps back to the summary (still passing through `parts` if `types` changed).

## BUG-11 [P3] [ux] Header shows the demo subject while the new-subject wizard is open
- [x] Status: fixed (2026-12-19)
- **Where:** `index.html` `wizard()`: the header card (`subjName`, `subjExam`, picker) stays
- **Steps:** after the demo, choose "+ New subject…".
- **Expected / Actual:** Expected: a neutral header ("New subject"). Actual: "examtwin demo: how to use examtwin · 6 Multiple choice…" above "What subject is the exam for?". The picker also still shows DEMO.
- **Evidence:** `shots/12_wiz_scale.png`

## BUG-12 [P3] [bug] Negative points round differently from the penalty in the section header
- [x] Status: fixed (2026-12-19)
- **Where:** `index.html` line 734 (`fmt` uses `Math.round`, which rounds -37.5 to -37)
- **Steps:** a section with 1.5 points per question and penalty 0.25; mark one wrong option.
- **Expected / Actual:** The header says "−0.38 per wrong answer" but the question shows "-0.37 / 1.50" (also in the attempt and error files).
- **Suggested fix:** `const fmt = x => (Math.sign(x) * Math.round(Math.abs(x) * 100) / 100)…`

## BUG-13 [P3] [ux] A finished, saved exam shows up as "Unfinished exam … · submitted" after a reload
- [x] Status: fixed (2026-12-19)
- **Where:** `index.html` `refreshStart()` (resume box) and the `submitBtn` handler: `K.inProgress` is cleared only by "Back to start"
- **Steps:** submit an exam (files saved), then reload the page instead of clicking "Back to start".
- **Expected / Actual:** Expected: no "unfinished" box, or "Last exam (saved)". Actual: "Unfinished exam … submitted · Resume / Discard".
- **Suggested fix:** treat `saved.finished` as done: hide the box, or label it "View last exam".

## BUG-14 [P3] [ux] Suggested code for "Introduction to Probability" is "INT"
- [x] Status: fixed (2026-12-19)
- **Where:** `index.html` line 851 (`suggestCode`: first 3 letters of the joined words)
- **Suggested fix:** with 2+ words, use the initials of the significant words (IP / ITP) and fall back to the first 3 letters. The code also isn't re-suggested if you go back and change the name: it keeps the old suggestion.

## BUG-15 [P3] [ux] "Step N of M" changes total mid-way
- [x] Status: fixed (2026-12-19)
- **Where:** the wizard step list (the `mcq` step appears only after ticking Multiple choice)
- **Steps:** "Step 10 of 12" on question types becomes "Step 11 of 13" on the next screen. Harmless but looks like a glitch. Count the mcq step as possible until types are known, or show no total before the types step.

## BUG-16 [P3] [bug] Retake with an empty ID shows "No saved exam with ID ."
- [x] Status: fixed (2026-12-19)
- **Where:** `index.html` line 1090
- **Suggested fix:** if the ID is empty, say "Type or pick an exam ID".

## BUG-17 [P3] [bug] Console 404s for every missing write_up file
- [x] Status: fixed (2026-12-19)
- **Where:** the page fetches `write_up/reviewed.json`, `grades.json`, `written.json`, `closed.json` for each subject. A new subject logs 4+ "Failed to load resource: 404" errors on every load.
- **Suggested fix:** create `[]` files when the subject is created (`serve.py _new_subject`), or add an `/api/...` read that returns `[]`.

## BUG-18 [P3] [docs] README contradicts itself on where files go
- [x] Status: fixed (2026-12-19)
- **Where:** README step 6 says "the folder the last screen opens (`course/` and `past-exams/`)". The phrase table row says "put your files in `subjects/<CODE>/material/originals/`" with no sub-folders. `prompts/convert.md` doesn't mention `past-exams/` at all and asks the student which files are past exams.
- **Suggested fix:** use `material/originals/course/` and `material/originals/past-exams/` in every place. In convert.md: "files under past-exams/ are past exams; only ask about others".

## BUG-19 [P3] [docs] "set up" runs units-and-concepts before SUBJECT.md exists
- [x] Status: fixed (2026-12-19)
- **Where:** `prompts/set-up.md` steps 4-5 vs `prompts/units-and-concepts.md` step 1 ("Read SUBJECT.md (scope)")
- **Suggested fix:** in set-up, write SUBJECT.md (step 5) before units and concepts (step 4), or say "skip reading SUBJECT.md if it does not exist yet".

## BUG-20 [P3] [docs] Small prompt inconsistencies
- [x] Status: fixed (2026-12-19)
- `prompts/remove-the-demo.md` reply says "say **new subject**", but the main path is now the page's "+ New subject…" wizard. Mention both.
- `convert.py`'s last line says 'ask your AI to clean it ("convert X")'. When the AI itself ran it (inside "set up"), this is circular. Say "Next: the AI cleans each .md (prompts/convert.md step 4)".
- `README` Setup checklist makes MarkItDown mandatory. Say it is only needed for PDF/Office files (see BUG-01).

## BUG-21 [P3] [ux] Exam control panel takes a quarter of a phone screen
- [x] Status: fixed (2026-12-19)
- **Where:** `.controls-panel` at 390x844: the fixed panel is 220px tall (4 buttons on 2 rows plus the score pill and timer on separate rows)
- **Suggested fix:** on narrow screens, put the score pill and timer on one row and make Start screen / Clear / Show Solutions icon-sized, or tuck them into a "⋯" menu.
- **Evidence:** `shots/53_phone_exam.png`

---

## Not tested
- **Real file conversion (PDF/PPTX/DOCX)**: MarkItDown isn't installed, and I didn't pip install it (no external services allowed). My course was .md/.txt, so I did convert.py's copy step by hand (see BUG-01).
- **The real "Open the folder" button**: I intercepted it in the browser so it wouldn't open Explorer on the desktop. The server code (`os.startfile`) was read, not run.
- **"Copy" buttons (wizard chat-user Copy, Settings → Copy)**: headless clipboard. The Settings fallback "Press Ctrl+C to copy." appeared as designed.
- **The chat-only path ("new subject" interview, AI chat in the browser)**: read, not run.
- **Timer running out (60-minute countdown to overtime)**: not waited for.
- **Grade-band scales (Germany/USA letters)**: only seen in the wizard; I didn't take an exam with one.
- **Safari/Firefox**: only Chromium was used.
