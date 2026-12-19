<!-- Demo material: unit U2 of the examtwin demo course. -->
# Unit 2: Building the question bank

<!-- slide 1 -->
## From files to Markdown
Put every course file in `material/originals/` and say **"convert"**. `convert.py` uses **MarkItDown** to write one Markdown file per original into `material/md/`. Markdown is plain text, so any AI reads it quickly and every question can point to the exact section it comes from.

<!-- slide 2 -->
## The clean-up
Converted slides are messy, so the AI cleans each file: one heading per slide, repeated footers and page numbers removed, tables and lists rebuilt, formulas made readable. It **never adds facts** that are not in the original.

<!-- slide 3 -->
## Scans and photos
A scanned PDF or a photo has no text to extract: `convert.py` flags it. The AI then reads the image directly, or the student runs an OCR tool.

<!-- slide 4 -->
## Units
The course is split into **units** following the teacher's own structure: lectures, chapters, weeks or modules. Unit ids are letters and digits only (`L3`, `CH4`, `W2`).

<!-- slide 5 -->
## Weights
A unit's **weight** is its share of a balanced exam. With past exams, the AI sets weights from how often each unit was asked; without them, all weights are equal. Weight 0 = the unit is never drawn.

<!-- slide 6 -->
## Concept lists
For each unit the AI writes `concepts/<UNIT>.md`: one line per testable idea (definition, mechanism, comparison, formula, example), with an id like `U2-C07`. Every question names the concepts it tests. The list is also a revision sheet.

<!-- slide 7 -->
## Question types
- `mcq`: multiple choice, one or several correct options;
- `tf`: true or false;
- `short`: a word, phrase or number (with a tolerance);
- `open`: a written answer with a model answer and key points.
The first three are graded by the page; open answers are graded by the AI.

<!-- slide 8 -->
## Sources
Each question says where it comes from: `material` (the course material), `past-exam` (a real past exam question, copied as asked) or `extra` (beyond the material, never used to take points off). The New exam filters use this.

<!-- slide 9 -->
## build.py
`python build.py <CODE>` checks `subject.json` and every question, lists **all** problems, writes `questions.json`, and prints per unit: the questions per section against a **minimum** (enough for **8 different exams**, never fewer than 5 per unit) and the concepts still without a question.

<!-- slide 10 -->
## When a unit is done
A unit is **exhausted** when it is above its minimum and **every concept has at least one question**. The bank has no fixed size: it grows with the course. The AI works one unit at a time, so you can stop and continue later, even with another AI.

<!-- slide 11 -->
## Good wrong options
Wrong options in multiple choice come from **real confusions** between concepts (a term from a neighbouring idea, a reversed rule), never jokes, because that is what the real exam tests.
