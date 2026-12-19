# convert

Goal: every file in `subjects/<CODE>/material/originals/` has a clean, readable Markdown version in `material/md/`.

1. Which subject: the one the student names; if there is only one subject besides DEMO, that one; otherwise ask.
2. Run `python convert.py <CODE>`. If MarkItDown is missing, tell the student to run `pip install "markitdown[all]"` (or run it yourself if you are allowed to) and run again.
3. For every file listed as **needing the AI to read it** (scans, photos, handwritten notes): if you can read images or PDFs, read the original and write its Markdown yourself; otherwise list them for the student and suggest an OCR tool.
4. **Clean every new `.md`**, one file at a time, without changing the content:
   - one `#` heading per slide/section, in order; remove repeated slide footers, page numbers, logos' alt text, the teacher's name on every slide;
   - rebuild broken tables and bullet lists; join words split across lines;
   - formulas as readable text or LaTeX (`$E = mc^2$`); describe diagrams in one line `[Diagram: ...]` when the slide depends on them;
   - keep slide numbers as `<!-- slide 12 -->` so questions can point to them;
   - never add facts that are not in the original.
5. Files under `originals/past-exams/` are past exams or model answers: note it at the top of their `.md` files (`<!-- past exam: 2024-01 -->`). Ask the student only about other files that look like exams.
6. **Reply**: how many files are converted and cleaned, which ones need attention, and: "Next, say **units and concepts**."
