/* examtwin exam generator: builds a new exam from a subject's question bank on every call. No DOM code here.
   The exam's shape comes from subjects/<CODE>/subject.json (exam.sections, units with weights). */

const Generator = (() => {
    const HISTORY_OLDEST = 1 / 3;   // when nothing unseen is left, pick among the least-recently-seen third

    // mulberry32: small seeded PRNG, returns floats in [0, 1)
    function mulberry32(a) {
        return () => {
            a |= 0; a = (a + 0x6D2B79F5) | 0;
            let t = Math.imul(a ^ (a >>> 15), 1 | a);
            t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
            return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
        };
    }
    const ID_SPACE = 36 ** 5;   // 5 base-36 chars → CODE-XXXXX
    const newSeed = () => Math.floor(Math.random() * ID_SPACE);
    const examId = (code, seed) => `${code}-${seed.toString(36).toUpperCase().padStart(5, '0')}`;

    function shuffle(arr, rnd) {
        const a = arr.slice();
        for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
        return a;
    }
    const pickOne = (arr, rnd) => arr[Math.floor(rnd() * arr.length)];

    // Pool after the start-screen filters. source: 'material' | 'past-exam' | 'extra'
    function filterPool(bank, f = {}) {
        const units = f.units ? new Set(f.units) : null;
        return bank.filter(q => {
            if (units && !units.has(q.unit)) return false;
            if (f.onlyPast) return q.source === 'past-exam';
            if (f.incPast === false && q.source === 'past-exam') return false;
            if (f.incExtra === false && q.source === 'extra') return false;
            return true;
        });
    }

    // n slots shared across units in proportion to their weights: whole shares first, then the leftover slots
    // drawn at random weighted by the fractions, so a light unit still gets a small section now and then.
    function allocate(n, units, rnd = Math.random) {
        const total = units.reduce((s, u) => s + u.weight, 0);
        if (!total || !n) return [];
        const raw = units.map(u => ({ id: u.id, x: n * u.weight / total }));
        raw.forEach(r => { r.k = Math.floor(r.x); r.frac = r.x - r.k; });
        let left = n - raw.reduce((s, r) => s + r.k, 0);
        while (left > 0) {
            const live = raw.filter(r => r.frac > 1e-9), sum = live.reduce((s, r) => s + r.frac, 0);
            let x = rnd() * sum, pick = live[live.length - 1];
            for (const r of live) { if ((x -= r.frac) < 0) { pick = r; break; } }
            pick.k++; pick.frac = 0; left--;
        }
        return raw.flatMap(r => Array.from({ length: r.k }, () => r.id));
    }

    // Unseen first, else the least-recently-seen third; uniform inside the tier.
    function pickByHistory(cands, seen, rnd) {
        const unseen = cands.filter(q => !(q.id in seen));
        if (unseen.length) return pickOne(unseen, rnd);
        const byAge = cands.slice().sort((a, b) => seen[a.id] - seen[b.id]);
        return pickOne(byAge.slice(0, Math.max(1, Math.ceil(byAge.length * HISTORY_OLDEST))), rnd);
    }

    // slots: unit ids or '*'; no question twice, avoid repeating a topic, fall back to any unit when one runs dry.
    function fillSlots(slots, typePool, ctx, label) {
        const out = [];
        for (const slot of slots) {
            const any = slot === '*';
            let cands = (any ? typePool : typePool.filter(q => q.unit === slot)).filter(q => !ctx.usedIds.has(q.id));
            let fallback = false;
            if (!cands.length && !any) { cands = typePool.filter(q => !ctx.usedIds.has(q.id)); fallback = true; }
            if (!cands.length) { ctx.short++; continue; }
            let pool = cands;
            if (ctx.topicRule) {
                const fresh = cands.filter(q => !ctx.usedTopics.has(q.topic));
                if (fresh.length) pool = fresh; else ctx.relaxed++;
            }
            const q = pickByHistory(pool, ctx.seen, ctx.rnd);
            if (fallback) ctx.notices.push(`${label}: a ${slot} slot was filled from ${q.unit} (not enough ${slot} questions).`);
            ctx.usedIds.add(q.id); ctx.usedTopics.add(q.topic);
            out.push({ q, slot, fallback });
        }
        return out;
    }

    /* o: { subject, bank, kind: 'exam'|'practice'|'retry', mode: 'balanced'|'random', only: sectionId (exam: one section only),
            filters: { units, incPast, onlyPast, incExtra }, counts: { sectionId: n } (practice), seen: { id: n }, mistakes: [ids], seed }
       returns { id, seed, date, kind, mode, only, sections: [ids], notices, warning, items: [{ id, section, order?, slot, fallback }] } */
    function generateExam(o) {
        const subject = o.subject, bank = o.bank || [];
        const kind = o.kind || 'exam';
        const mode = kind === 'exam' ? (o.mode || 'balanced') : kind === 'practice' ? (o.mode || 'balanced') : 'random';
        const seed = o.seed ?? newSeed();
        const rnd = mulberry32(seed);
        const ctx = { rnd, seen: o.seen || {}, usedIds: new Set(), usedTopics: new Set(), topicRule: kind !== 'retry', notices: [], relaxed: 0, short: 0 };

        let pool;
        if (kind === 'retry') { const m = new Set(o.mistakes || []); pool = bank.filter(q => m.has(q.id)); }
        else pool = filterPool(bank, o.filters);

        let sections = subject.exam.sections;
        if (kind === 'exam' && o.only) sections = sections.filter(s => s.id === o.only);
        const firstSection = t => subject.exam.sections.find(s => s.types.includes(t));   // retry: each type goes to its first section
        const count = s => kind === 'exam' ? s.count
            : kind === 'practice' ? Math.max(0, (o.counts || {})[s.id] | 0)
            : pool.filter(q => firstSection(q.type) === s).length;

        const units = subject.units.filter(u => !o.filters?.units || o.filters.units.includes(u.id));
        const blocks = {};
        // small sections first: they have fewer candidates per unit, so they choose topics first
        for (const s of sections.slice().sort((a, b) => count(a) - count(b))) {
            const n = count(s);
            if (!n) { blocks[s.id] = []; continue; }
            const typePool = pool.filter(q => kind === 'retry' ? firstSection(q.type) === s : s.types.includes(q.type));
            const live = units.filter(u => typePool.some(q => q.unit === u.id));
            const slots = mode === 'balanced' && kind !== 'retry' ? allocate(n, live, rnd) : Array.from({ length: n }, () => '*');
            blocks[s.id] = shuffle(fillSlots(slots, typePool, ctx, s.name), rnd);
        }
        const items = sections.flatMap(s => (blocks[s.id] || []).map(({ q, slot, fallback }) =>
            q.type === 'mcq' && !q.fixedOrder ? { id: q.id, section: s.id, order: shuffle(q.options.map((_, i) => i), rnd), slot, fallback }
                                               : { id: q.id, section: s.id, slot, fallback }));
        const want = sections.reduce((n, s) => n + count(s), 0);
        const warning = items.length < want ? `Only ${items.length} of ${want} questions could be drawn: the selected pool is too small.` : '';
        return { id: examId(subject.code, seed), seed, date: new Date().toISOString(), kind, mode, only: kind === 'exam' ? (o.only || '') : '',
                 sections: sections.map(s => s.id), filters: o.filters || {}, notices: ctx.notices, relaxed: ctx.relaxed, warning, items };
    }

    // Generates n balanced exams with a temporary history and checks every rule.
    function selfTest(n, bank, subject) {
        const byId = Object.fromEntries(bank.map(q => [q.id, q]));
        const seen = {}, distinct = new Set(), fails = [];
        let fallbacks = 0, relaxed = 0, short = 0;
        for (let e = 1; e <= n; e++) {
            const ex = generateExam({ subject, bank, kind: 'exam', mode: 'balanced', seen });
            const err = m => fails.push(`${ex.id}: ${m}`);
            if (ex.warning) short++;
            if (new Set(ex.items.map(i => i.id)).size !== ex.items.length) err('duplicate question');
            for (const s of subject.exam.sections) {
                const its = ex.items.filter(i => i.section === s.id);
                if (its.length > s.count) err(`section ${s.id}: ${its.length} > ${s.count}`);
                if (!ex.warning && its.length !== s.count) err(`section ${s.id}: ${its.length} != ${s.count}`);
                its.forEach(it => { if (!s.types.includes(byId[it.id].type)) err(`${it.id} (${byId[it.id].type}) in section ${s.id}`); });
            }
            for (const it of ex.items) {
                const q = byId[it.id];
                if (it.fallback) fallbacks++;
                else if (it.slot !== '*' && it.slot !== q.unit) err(`${it.id} in wrong slot ${it.slot}`);
                if (it.order && it.order.slice().sort((a, b) => a - b).join() !== q.options.map((_, i) => i).join()) err(`${it.id} bad option order`);
            }
            relaxed += ex.relaxed;
            ex.items.forEach(it => { distinct.add(it.id); seen[it.id] = e; });
        }
        return { exams: n, passed: fails.length === 0, failures: fails.slice(0, 20), failureCount: fails.length,
                 distinctQuestions: distinct.size, bankSize: bank.length, fallbacks, topicRelaxations: relaxed, shortExams: short };
    }

    return { generateExam, selfTest, filterPool, allocate, examId, mulberry32 };
})();

if (typeof module !== 'undefined') module.exports = Generator;   // node: build checks and tests
