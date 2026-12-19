"""Check a subject and build its question bank for the app.

    python build.py            every subject in subjects/
    python build.py PHY        one subject

For each subject: checks subject.json and every question in question-bank/*.json (lists all problems, not just the first),
writes questions.json, then reports per unit the concept coverage (concepts/<unit>.md) and the minimum bank size
(enough questions for MIN_EXAMS different exams, capped at about PER_CONCEPT per concept for a small course). Exit code 1 if anything is invalid.
"""
import json, math, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TYPES = {'mcq', 'tf', 'short', 'open'}
SOURCES = {'material', 'past-exam', 'extra'}
MIN_EXAMS = 8          # the bank should hold enough questions for this many different exams
MIN_PER_UNIT = 5       # and never fewer than this per unit
PER_CONCEPT = 2        # but a small course is never asked for more than ~2 questions per concept (split across sections)
CONCEPT_LINE = re.compile(r'^\s*[-*]\s*\**([A-Za-z0-9]+-C\d+)\b')
ID_OK = re.compile(r'^[\w.-]+$')


def check_subject(s, code, err):
    if s.get('code') != code:
        err(f"subject.json: code must be {code!r} (the folder name), got {s.get('code')!r}")
    if not s.get('name'):
        err('subject.json: missing name')
    ex = s.get('exam') or {}
    sc = ex.get('scale') or {}
    num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
    if 'bands' in sc:  # grade bands: pass and ready are percentages
        b = sc['bands']
        if not isinstance(b, list) or len(b) < 2 or not all(isinstance(x, dict) and x.get('label') and num(x.get('min')) and 0 <= x['min'] <= 100 for x in b):
            err('subject.json: exam.scale.bands must list at least 2 { "label", "min" (0-100 %) }')
        elif not any(x['min'] == 0 for x in b):
            err('subject.json: exam.scale.bands needs one band from 0 % (the lowest grade)')
        if not num(sc.get('pass')) or not 0 <= sc['pass'] <= 100:
            err('subject.json: exam.scale.pass must be a percentage (0-100) with bands')
    elif not num(sc.get('max')) or sc['max'] <= sc.get('min', 0):
        err('subject.json: exam.scale.max must be a number above min (min defaults to 0)')
    elif not num(sc.get('pass')) or not sc.get('min', 0) <= sc['pass'] <= sc['max']:
        err('subject.json: exam.scale.pass must be between min and max')
    if not isinstance(ex.get('minutes', 0), int) or ex.get('minutes', 0) < 0:
        err('subject.json: exam.minutes must be a whole number (0 = no timer)')
    if ex.get('date') and not re.match(r'^\d{4}-\d\d-\d\d$', ex['date']):
        err('subject.json: exam.date must look like 2027-01-31')
    ids = set()
    for i, sec in enumerate(ex.get('sections') or []):
        w = f'subject.json: section {i + 1}'
        if not sec.get('id') or sec['id'] in ids:
            err(f'{w}: missing or duplicate id')
        ids.add(sec.get('id'))
        if not sec.get('name'):
            err(f'{w}: missing name')
        if not sec.get('types') or not set(sec['types']) <= TYPES:
            err(f'{w}: types must be a list from {sorted(TYPES)}')
        if not isinstance(sec.get('count'), int) or sec['count'] < 1:
            err(f'{w}: count must be a whole number >= 1')
        if not isinstance(sec.get('points'), (int, float)) or sec['points'] <= 0:
            err(f'{w}: points must be > 0')
        if sec.get('scoring', 'partial') not in ('partial', 'all'):
            err(f"{w}: scoring must be 'partial' or 'all'")
        if not isinstance(sec.get('penalty', 0), (int, float)) or sec.get('penalty', 0) < 0:
            err(f'{w}: penalty must be a number >= 0')
    if not ids:
        err('subject.json: exam.sections is empty')
    uids = set()
    for u in s.get('units') or []:
        if not u.get('id') or not re.match(r'^[A-Za-z0-9]+$', u['id']) or u['id'] in uids:
            err(f"subject.json: unit {u.get('id')!r}: id missing, duplicate or not letters/digits")
        uids.add(u.get('id'))
        if not isinstance(u.get('weight', 1), (int, float)) or u.get('weight', 1) < 0:
            err(f"subject.json: unit {u.get('id')}: weight must be >= 0")
    if not uids:
        err('subject.json: units is empty')
    return uids


def check_question(q, f, seen, units, concepts, err):
    qid = q.get('id')
    if not qid or not ID_OK.match(str(qid)):
        return err(f'{f}: question with missing or invalid id: {str(q)[:80]}')
    if qid in seen:
        err(f'{f}: duplicate id {qid} (also in {seen[qid]})')
    seen[qid] = f
    w = f'{f} {qid}'
    for k in ('unit', 'topic', 'type', 'source', 'question'):
        if not q.get(k):
            err(f'{w}: missing {k}')
    if q.get('unit') and q['unit'] not in units:
        err(f"{w}: unit {q['unit']!r} is not in subject.json")
    if q.get('type') and q['type'] not in TYPES:
        err(f"{w}: type must be one of {sorted(TYPES)}")
    if q.get('source') and q['source'] not in SOURCES:
        err(f"{w}: source must be one of {sorted(SOURCES)}")
    if not q.get('refs'):
        err(f'{w}: missing refs (where in the material this comes from)')
    cs = q.get('concepts')
    if not cs or not isinstance(cs, list):
        err(f'{w}: missing concepts (the concept ids it tests)')
    else:
        for c in cs:
            if c not in concepts:
                err(f'{w}: concept {c} is not in any concepts/*.md file')
    t = q.get('type')
    if t in ('mcq', 'tf', 'short') and not q.get('explanation'):
        err(f'{w}: missing explanation')
    if t == 'mcq':
        opts, corr = q.get('options'), q.get('correct')
        if not isinstance(opts, list) or not 2 <= len(opts) <= 8 or not all(isinstance(o, str) and o for o in opts):
            return err(f'{w}: options must be 2 to 8 non-empty strings')
        if not corr or len(set(corr)) != len(corr) or any(not isinstance(i, int) or not 0 <= i < len(opts) for i in corr):
            err(f'{w}: correct must be distinct indices 0-{len(opts) - 1}, got {corr}')
        elif q.get('single') and len(corr) != 1:
            err(f'{w}: single-answer question must have exactly one correct index')
    elif t == 'tf':
        if not isinstance(q.get('answer'), bool):
            err(f'{w}: answer must be true or false')
    elif t == 'short':
        num = q.get('numeric')
        ok_text = isinstance(q.get('answers'), list) and q['answers'] and all(isinstance(a, str) and a.strip() for a in q['answers'])
        ok_num = isinstance(num, dict) and isinstance(num.get('value'), (int, float)) and isinstance(num.get('tol', 0), (int, float)) and num.get('tol', 0) >= 0
        if not ok_text and not ok_num:
            err(f'{w}: short answer needs answers (list of accepted texts) or numeric {{value, tol}}')
    elif t == 'open':
        if not q.get('modelAnswer'):
            err(f'{w}: missing modelAnswer')
        kps = q.get('keyPoints')
        if not kps or any(not kp.get('text') or not kp.get('ref') for kp in kps):
            err(f'{w}: keyPoints must be a list of {{text, ref}}')


def build(sdir):
    code = sdir.name
    problems = []
    err = problems.append
    try:
        subject = json.loads((sdir / 'subject.json').read_text(encoding='utf-8'))
    except Exception as e:
        print(f'[{code}] ERROR subject.json: {e}')
        return False
    units = check_subject(subject, code, err)

    concepts = {}   # concept id -> unit
    for f in sorted((sdir / 'concepts').glob('*.md')):
        for line in f.read_text(encoding='utf-8').splitlines():
            m = CONCEPT_LINE.match(line)
            if m:
                concepts[m.group(1)] = m.group(1).rsplit('-C', 1)[0]

    seen, bank = {}, []
    for f in sorted((sdir / 'question-bank').glob('*.json')):
        try:
            qs = json.loads(f.read_text(encoding='utf-8'))
        except json.JSONDecodeError as e:
            err(f'{f.name}: invalid JSON: {e}')
            continue
        if not isinstance(qs, list):
            err(f'{f.name}: must be a JSON list of questions')
            continue
        for q in qs:
            check_question(q, f.name, seen, units, concepts, err)
        bank += qs

    print(f'\n[{code}] {subject.get("name", "")}')
    if problems:
        for p in problems[:60]:
            print('  ERROR', p)
        if len(problems) > 60:
            print(f'  ... and {len(problems) - 60} more')
        print(f'  {len(problems)} problem(s): questions.json NOT written')
        return False

    (sdir / 'questions.json').write_text(json.dumps(bank, ensure_ascii=False, indent=0), encoding='utf-8')
    print(f'  {len(bank)} questions -> subjects/{code}/questions.json')

    # coverage and minimum size per unit
    sections = subject['exam']['sections']
    wsum = sum(u.get('weight', 1) for u in subject['units']) or 1
    total_count = sum(s['count'] for s in sections) or 1
    covered = {c for q in bank for c in q.get('concepts', [])}
    print(f"  {'unit':6} {'concepts':>14}  " + '  '.join(f"{s['name'][:18]:>18}" for s in sections))
    todo = []
    for u in subject['units']:
        uc = [c for c, uu in concepts.items() if uu == u['id']]
        miss = [c for c in uc if c not in covered]
        cells = []
        for s in sections:
            have = sum(1 for q in bank if q['unit'] == u['id'] and q['type'] in s['types'])
            need = math.ceil(MIN_EXAMS * s['count'] * u.get('weight', 1) / wsum) if u.get('weight', 1) else 0
            if uc:  # cap by what the material holds: no padding a small unit with near-duplicates
                need = min(need, max(1, math.ceil(PER_CONCEPT * len(uc) * s['count'] / total_count)))
            cells.append(f"{have:>4} / min {need:<4}{'!' if have < need else ' '}")
            if have < need:
                todo.append(f"{u['id']}: {s['name']} has {have}, needs at least {need}")
        n_u = sum(1 for q in bank if q['unit'] == u['id'])
        if u.get('weight', 1) and n_u < MIN_PER_UNIT:
            todo.append(f"{u['id']}: only {n_u} questions (minimum {MIN_PER_UNIT})")
        cov = f'{len(uc) - len(miss)}/{len(uc)}' if uc else 'no list'
        print(f"  {u['id']:6} {cov:>14}  " + '  '.join(f'{c:>18}' for c in cells))
        if not uc:
            todo.append(f"{u['id']}: no concept list yet (concepts/{u['id']}.md)")
        elif miss:
            todo.append(f"{u['id']}: {len(miss)} concept(s) without a question: {', '.join(miss[:12])}{' ...' if len(miss) > 12 else ''}")
    if todo:
        print('  TO DO (minimum first, then every concept covered = unit exhausted):')
        for t in todo:
            print('   -', t)
    else:
        print('  Every unit is above its minimum and every concept has a question.')
    return True


def main():
    subjects = HERE / 'subjects'
    dirs = [subjects / a for a in sys.argv[1:]] or sorted(p.parent for p in subjects.glob('*/subject.json'))
    if not dirs:
        sys.exit('No subjects yet. Ask your AI: "new subject".')
    ok = all([build(d) for d in dirs])
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
