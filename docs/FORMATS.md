# examtwin file formats

Every file the AI writes, with an example. `python build.py <CODE>` checks `subject.json`, the concept lists and the question bank; run it after every change.

## Folder of one subject

```
subjects/<CODE>/
  subject.json            settings: name, exam format, grading, units          (AI + Settings tab)
  SUBJECT.md              teacher style, scope, unconfirmed answers               (AI + Settings tab)
  onboarding.json         the setup wizard's answers (field of study, exam format) (the page; read by "set up")
  material/originals/     the student's files, any format: course/ and past-exams/ (student; never in git)
  material/md/            the same files as Markdown                              (convert.py + AI clean-up)
  concepts/<UNIT>.md      numbered concept list per unit                          (AI)
  question-bank/<UNIT>.json  questions per unit                                   (AI)
  questions.json          all questions merged                                    (build.py; never edit)
  write_up/attempts/      attempt_<EXAMID>_<date>.md                              (the page)
  write_up/errors/        errors_<EXAMID>.txt                                     (the page)
  write_up/reviews/       review_<EXAMID>.md                                      (AI)
  write_up/grades.json    open-answer grades, for Progress                        (AI)
  write_up/written.json   graded open answers, for the Written answers tab        (AI)
  write_up/closed.json    explanations of closed-question slips                   (AI)
  write_up/reviewed.json  answers ticked as reviewed                              (the page)
```

## subject.json

```json
{
  "code": "PHY",
  "name": "Physics I",
  "teacher": "Prof. Rossi",
  "language": "English",
  "exam": {
    "date": "2027-01-31",
    "minutes": 120,
    "scale": { "max": 20, "pass": 10, "ready": 12 },
    "sections": [
      { "id": "A", "name": "Multiple choice", "types": ["mcq", "tf"], "count": 10, "points": 5, "scoring": "partial", "penalty": 0.25 },
      { "id": "B", "name": "Exercises", "types": ["short"], "count": 4, "points": 6 },
      { "id": "C", "name": "Open questions", "types": ["open"], "count": 3, "points": 9 }
    ]
  },
  "units": [
    { "id": "U1", "name": "Kinematics", "weight": 2, "sources": ["material/md/01_kinematics.md"] },
    { "id": "U2", "name": "Dynamics", "weight": 3, "sources": ["material/md/02_dynamics.md", "material/md/book.md#ch4"] }
  ]
}
```

| Field | Meaning |
|---|---|
| `code` | 2–8 capital letters/digits, equal to the folder name; prefix of every exam ID (`PHY-7K2QX`) |
| `exam.date` | `YYYY-MM-DD`, optional; Progress counts the days |
| `exam.minutes` | duration of the real exam; 0 = no countdown |
| `exam.scale` | **number scale**: `max` grade, `pass` mark, optional `min` (lowest grade, default 0; e.g. 1 for Switzerland 1–6), optional `ready` (default: pass + a quarter of the gap to max). grade = min + % of points × (max − min).<br>**Grade bands** (letters, Germany 1.0–5.0, UK classes…): `{ "bands": [{ "label": "A", "min": 90 }, …, { "label": "F", "min": 0 }], "pass": 60, "ready": 75 }`: the grade is the label of the highest band whose `min` % of points is reached; `pass` and `ready` are percentages; one band must start at 0. Optional `country` = the preset it came from |
| `sections[].types` | question types this section draws: `mcq`, `tf`, `short`, `open` |
| `sections[].count` / `points` | questions in the section and points for the whole section (each question = points ÷ count) |
| `sections[].scoring` | multiple choice: `partial` (each correct mark earns its share) or `all` (all-or-nothing). Default `partial` |
| `sections[].penalty` | share of a question's points lost per wrong mark or wrong short answer. 0 or absent = no penalty |
| `units[].id` | letters/digits only (`U3`, `L10`, `CH4`, `W2`) |
| `units[].weight` | relative share of a balanced exam; 0 = never drawn. Default 1 |
| `units[].sources` | the Markdown files (or parts) the unit comes from |

## concepts/<UNIT>.md

One line per testable concept, id first. Anything else in the file (headings, notes) is ignored by build.py.

```markdown
# U2 Dynamics: concepts

- U2-C01 **Newton's first law**: a body keeps its velocity unless a net force acts on it.
- U2-C02 **Inertial frame**: a frame where the first law holds.
- U2-C03 **Friction (static vs kinetic)**: static ≤ μs·N, kinetic = μk·N; μk < μs.
```

Concept ids are `<UNIT>-C<number>`.

## question-bank/<UNIT>.json

A JSON list. Fields shared by every question:

| Field | Meaning |
|---|---|
| `id` | unique, `<UNIT>-<TYPE>-<nn>` by convention: `U2-MC-01`, `U2-TF-03`, `U2-SA-02`, `U2-OP-01` |
| `unit` | a unit id from subject.json |
| `topic` | a short topic name; an exam avoids two questions on the same topic |
| `type` | `mcq`, `tf`, `short`, `open` |
| `source` | `material` (from the course material), `past-exam` (a real past exam question), `extra` (beyond the slides, e.g. a book) |
| `question` | the question text |
| `concepts` | the concept ids it tests (at least one) |
| `refs` | where it comes from: `"material/md/02_dynamics.md §Friction"`, `"Past exam 2024-01 Q3"` |

Per type:

```json
[
  { "id": "U2-MC-01", "unit": "U2", "topic": "Friction", "type": "mcq", "source": "material",
    "question": "Which statements about friction are true?",
    "options": ["Kinetic friction is usually smaller than maximum static friction", "Friction always opposes motion relative to the surface", "Friction depends on the contact area", "Static friction can be zero"],
    "correct": [0, 1, 3],
    "explanation": "Area does not matter in the simple model: F = μN.",
    "concepts": ["U2-C03"], "refs": ["material/md/02_dynamics.md §Friction"] },

  { "id": "U2-MC-02", "unit": "U2", "topic": "Newton's laws", "type": "mcq", "single": true, "source": "past-exam",
    "question": "A book rests on a table. The reaction to the book's weight is:",
    "options": ["The table pushing up on the book", "The book pulling the Earth up", "The book pushing down on the table", "There is none"],
    "correct": [1],
    "explanation": "Action–reaction pairs act on different bodies: Earth pulls book, book pulls Earth.",
    "concepts": ["U2-C05"], "refs": ["Past exam 2024-01 Q4"] },

  { "id": "U2-TF-01", "unit": "U2", "topic": "Inertial frames", "type": "tf", "source": "material",
    "question": "A frame accelerating with respect to an inertial frame is also inertial.",
    "answer": false,
    "explanation": "Only frames moving at constant velocity relative to an inertial frame are inertial.",
    "concepts": ["U2-C02"], "refs": ["material/md/02_dynamics.md §Frames"] },

  { "id": "U2-SA-01", "unit": "U2", "topic": "Weight", "type": "short", "source": "material",
    "question": "Weight in newtons of a 3 kg mass (g = 9.8 m/s²)?",
    "numeric": { "value": 29.4, "tol": 0.1 },
    "explanation": "W = m·g = 3 × 9.8 = 29.4 N.",
    "concepts": ["U2-C04"], "refs": ["material/md/02_dynamics.md §Weight"] },

  { "id": "U2-SA-02", "unit": "U2", "topic": "Units", "type": "short", "source": "material",
    "question": "What is the SI unit of force?",
    "answers": ["newton", "N"],
    "explanation": "1 N = 1 kg·m/s².",
    "concepts": ["U2-C04"], "refs": ["material/md/02_dynamics.md §Units"] },

  { "id": "U2-OP-01", "unit": "U2", "topic": "Newton's laws", "type": "open", "source": "material",
    "question": "State Newton's three laws and give one everyday example of each.",
    "modelAnswer": "1st: ... 2nd: F = ma ... 3rd: ...",
    "keyPoints": [
      { "text": "First law: constant velocity without net force (inertia)", "ref": "02_dynamics.md §Laws" },
      { "text": "Second law: F = m·a, with the direction of the net force", "ref": "02_dynamics.md §Laws" },
      { "text": "Third law: equal and opposite forces on different bodies", "ref": "02_dynamics.md §Laws" },
      { "text": "One correct example for each law", "ref": "02_dynamics.md §Examples" }
    ],
    "concepts": ["U2-C01", "U2-C05", "U2-C06"], "refs": ["material/md/02_dynamics.md §Laws"] }
]
```

| Type | Required |
|---|---|
| `mcq` | `options` (2–8 strings), `correct` (indices, at least one), `explanation`. `"single": true` = the student may pick only one (round boxes); then exactly one correct index. `"fixedOrder": true` keeps the options in order (e.g. "all of the above") |
| `tf` | `answer` (true/false), `explanation` |
| `short` | `answers` (accepted texts; case, accents, extra spaces and a final dot are ignored) **or** `numeric` `{ "value": …, "tol": … }` (absolute tolerance; a comma decimal is accepted), `explanation` |
| `open` | `modelAnswer`, `keyPoints` (`{ text, ref }`, 3–6 of them: what a full-marks answer must contain) |

## write_up/grades.json (Progress)

```json
[
  { "exam": "PHY-7K2QX", "date": "2027-01-10T14:05", "kind": "exam", "review": "write_up/reviews/review_PHY-7K2QX.md",
    "grades": { "U2-OP-01": 6, "U3-OP-02": 3 }, "grade": 11.4 },
  { "exam": "PHY-TEST1", "drop": true }
]
```

`grades` = each open answer /10. `grade` = the exam's grade on the subject's scale with those grades (only used when the browser has no record of the exam):
`grade = min + (closed points scored + Σ score/10 × that question's points) ÷ points possible × (max − min)`; with grade bands, `grade` is that fraction as a percentage (0–100) (the attempt file gives each open question's points and the totals).
`{ "exam": …, "drop": true }` leaves a test run out of Progress and the review tabs.

## write_up/written.json (Written answers tab)

Newest first. One entry per graded open answer, never for rewrites.

```json
[
  { "exam": "PHY-7K2QX", "date": "2027-01-10T14:05", "id": "U2-OP-01",
    "answer": "the student's text, verbatim ('' if blank)", "score": 6,
    "missing": "- **Third law**: forces act on different bodies", "wrong": "", "model": "**1st law** ..." }
]
```

## write_up/closed.json (Closed questions tab)

One entry per closed-question slip (wrong, partial, or full points with a wrong mark).

```json
[
  { "exam": "PHY-7K2QX", "date": "2027-01-10T14:05", "id": "U2-MC-01", "m": [0, 2], "f": 0.33, "p": 0.5,
    "why": "**Contact area** is wrong: in the model F = μN, area does not appear. **Missed:** ..." }
]
```

`m` = what the student answered: indices of the marked options in the bank's order for `mcq` (`[]` if blank), `[0]` True / `[1]` False for `tf`, the typed text for `short`. `f` = points scored ÷ question points (0 if negative). `p` = the question's points.

Text in `missing`, `wrong`, `model` and `why` may use `**bold**`, `- ` bullets and `|` tables.

## write_up/reviewed.json

Written by the page. `[{ "key": "<EXAMID>|<question id>", "at": "<ISO time>" }]`. The Reviewed tab's Undo button removes an entry.
