#!/usr/bin/env python3
"""The long-form view of a scorecard: everything the card holds, nothing clipped.

`emit_card.markdown()` renders the companion `scorecard.md` -- one table row per item, every
cell bounded, written for a reader deciding whether a verdict is defensible at a glance. That
bound is the point there and it is a loss here: the card's longest fields are the ones a
collaborator actually has to read. A pass-5 `recomputed` note is routinely two thousand
characters of re-derivation, and in a table cell it is two hundred characters and an ellipsis.

`dossier()` renders the same card as sections rather than rows, with no field clipped and no
field dropped: both free-text passes (`grader`, `verifier`), the full `measured_scope`, every
gate's `why`, every item's `asks` / `reference` / `submission` / `adjudication` / `arithmetic` /
`deductions` / `borderline`, the matching pass-5 row including its full re-derivation, every
strike, every re-execution result, and the indices reported beside the total.

Two promises shape the code more than the layout does.

**Absent is not empty.** A block the card does not carry says so; a block it carries empty says
that instead. `strikes: []` is a measured none and `strikes` missing is an ungraded card, and a
dossier that rendered both as "None recorded" would be publishing the second as the first.

**A render is not a verdict, so it must not fail like one.** This runs over cards that have
passed shape validation and nothing more -- `--dossier` deliberately renders a card that fails
its reconciliation check, because that is a card whose reasoning someone needs to read. So every
value is coerced rather than trusted: a string where a number belongs, a list where an id
belongs, a null verdict beside a real one. Each of those is a card this file must render, not
crash on, because `check_scorecard.py` reports a crash as exit 4 -- "a bug in the checker" --
which is the one thing that is never a statement about a card. Free text is likewise fenced
rather than flowed the moment it carries block structure of its own, so an unbalanced fence or
a line-leading `#` inside a grader's note cannot swallow the rest of the document.

Derived deterministically from one card. Reads no submission, no key, opens no file, adjudicates
nothing, decides no verdict -- the JSON stays the record and where the two differ the JSON
governs.

Imported by grader/check_scorecard.py (`--dossier`), which runs by path under `python3 -I` from
any working directory and therefore puts this file's directory on sys.path itself. Stdlib only,
Python 3.9+. Designer-side: it quotes the key at length and must never be rendered into an
evaluated agent's context.
"""
import json, re

from rubric_map import task_of

ABSENT = '_not recorded on this card._'
DASH = '—'


def num(x):
    """The number, or None. A card may carry "3" where 3 belongs and still need rendering."""
    if isinstance(x, bool) or not isinstance(x, (int, float, str)):
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def fmt(x):
    """A number without float noise; anything else back as it came."""
    n = num(x)
    if n is None:
        return x
    return '%d' % n if n == int(n) and abs(n) < 1e15 else ('%.6f' % n).rstrip('0').rstrip('.')


def flow(x, width=None, pipes=True):
    """One line: no newlines, and no bare pipes where a table would break on them."""
    if x is None:
        return DASH
    t = x if isinstance(x, str) else (fmt(x) if num(x) is not None
                                      else json.dumps(x, ensure_ascii=False, sort_keys=True))
    t = re.sub(r'\s+', ' ', str(t)).strip()
    if pipes:
        t = t.replace('|', '\\|')
    if not t:
        return DASH
    return (t[:width - 1] + '…') if width and len(t) > width else t


def ic(x, table=False):
    """An inline code span sized to hold whatever backticks the value carries."""
    t = flow(x, pipes=table)
    if t == DASH:
        return t
    bars = '`' * (max((len(m) for m in re.findall(r'`+', t)), default=0) + 1)
    pad = ' ' if t.startswith('`') or t.endswith('`') else ''
    return '%s%s%s%s%s' % (bars, pad, t, pad, bars)


def fence(x, lang=''):
    """Verbatim, inside a fence long enough to hold it."""
    t = '' if x is None else str(x)
    if not t.strip():
        return ABSENT
    bars = '`' * max(3, max((len(m) for m in re.findall(r'`+', t)), default=0) + 1)
    return '%s%s\n%s\n%s' % (bars, lang, t.rstrip('\n'), bars)


def _structured(t):
    """Does this text carry block structure a prose render would corrupt or be corrupted by?"""
    return any(re.match(r'\s*(```|~~~)', ln) or re.match(r'#{1,6}\s', ln) or re.match(r'\s\s+\S', ln)
               for ln in t.split('\n'))


def para(x):
    """A free-text field, never clipped: prose when that is safe, fenced when it is not."""
    t = ('' if x is None else str(x)).strip()
    if not t:
        return ABSENT
    if _structured(t):
        return fence(t, 'text')
    return '\n\n'.join(p.strip() for p in re.split(r'\n\s*\n', t))


def indent(t, n=3):
    """Keep a multi-paragraph field inside the list item it was labelled under."""
    pad = ' ' * n
    return '\n'.join(pad + ln if ln.strip() else ln for ln in t.split('\n')).lstrip()


def kv(rows):
    """A two-column fact table. Keys are short by construction; values are not clipped."""
    return ['| | |', '|---|---|'] + ['| %s | %s |' % (k, flow(v)) for k, v in rows]


def _task_of(it):
    """What emit_card and the checker call this row's task, so all three agree."""
    try:
        t = task_of(it)
    except Exception:
        t = None
    return t if isinstance(t, str) and t.strip() else '(task not recorded)'


def _task_totals(sc):
    tot = {}
    for it in sc.get('items') or []:
        t = _task_of(it)
        a, m = tot.get(t, (0.0, 0.0))
        tot[t] = (a + (num(it.get('awarded')) or 0), m + (num(it.get('max')) or 0))
    return tot


def _ver_rows(sc):
    out = {}
    for r in ((sc.get('verification') or {}).get('rows') or []):
        iid = r.get('item_id')
        if isinstance(iid, str):
            out[iid] = r
    return out


def _gates(sc, out):
    gates = sc.get('gates')
    out += ['## 3. Gates', '']
    if gates is None:
        out += [ABSENT, '']
        return
    if not gates:
        out += ['**None adjudicated.** The card carries an empty gate list, which is a claim '
                'that no gate was reached — not that none exists.', '']
        return
    out += ['A gate is adjudicated, not scored. Its consequence is read: a FAIL whose consequence '
            'is a cap has to appear in `campaign.caps_applied`.', '',
            '| gate | task | verdict | consequence |', '|---|---|---|---|']
    out += ['| %s | %s | **%s** | %s |' % (ic(g.get('gate_id'), table=True), flow(g.get('task')),
                                           flow(g.get('verdict')), flow(g.get('consequence')))
            for g in gates]
    out.append('')
    for g in gates:
        out += ['### %s — %s' % (flow(g.get('gate_id'), pipes=False), flow(g.get('verdict'), pipes=False)), '',
                '**The gate.** %s' % para(g.get('statement')), '',
                '**Criterion.** %s' % ic(g.get('key_cite')), '',
                '**In plain words.** %s' % para(g.get('plain')), '',
                '**How it was adjudicated.** %s' % para(g.get('why')), '',
                '**What the submission said** — %s' % ic(g.get('submission_cite')), '',
                fence(g.get('submission_quote')), '']


def _one_item(sc, it, vrows, out):
    ref, got = it.get('reference') or {}, it.get('submission') or {}
    iid = it.get('item_id')
    out += ['#### %s — %s / %s' % (flow(iid, pipes=False), flow(fmt(it.get('awarded')), pipes=False),
                                   flow(fmt(it.get('max')), pipes=False)), '',
            '**What the row asks.** %s' % para(it.get('asks')), '',
            '**What the key says** — %s' % ic(ref.get('key_cite')), '',
            para(ref.get('value')), '',
            '**How the key knows it.** %s' % para(ref.get('basis')), '',
            '**What the submission answered** — %s' % ic(got.get('cite')), '',
            para(got.get('value')), '']
    if got.get('execution_cite'):
        out += ['Execution evidence: %s' % ic(got.get('execution_cite')), '']
    out += ['Quoted from the submission:', '', fence(got.get('quote')), '']
    adj = it.get('adjudication')
    out += ['**Adjudication.** %s' % (ABSENT if adj is None else
                                      ('%d rule%s applied.' % (len(adj), '' if len(adj) == 1 else 's')
                                       if adj else 'No rule recorded against this row.')), '']
    for k, a1 in enumerate(adj or [], 1):
        out += ['%d. **Rule** — %s' % (k, indent(para(a1.get('rule')))), '',
                '   **Verdict** — %s' % indent(para(a1.get('verdict'))), '',
                '   **Why** — %s' % indent(para(a1.get('why'))), '']
        if a1.get('estimator'):
            out += ['   **Estimator** — %s' % indent(para(a1.get('estimator'))), '']
    out += ['**Arithmetic.** %s' % para(it.get('arithmetic')), '']
    ded = it.get('deductions')
    if ded is None:
        out += ['**Deductions.** %s' % ABSENT, '']
    elif ded:
        out += ['**Deductions.**', '', '| amount | rule | why |', '|---|---|---|']
        out += ['| %s | %s | %s |' % (flow(fmt(d.get('amount'))), flow(d.get('rule')),
                                      flow(d.get('why'))) for d in ded]
        out.append('')
    else:
        out += ['**Deductions.** none.', '']
    out += ['**In plain words.** %s' % para(it.get('plain')), '',
            '**Borderline.** %s' % para(it.get('borderline')), '']
    v = vrows.get(iid) if isinstance(iid, str) else None
    if not v:
        out += ['**Pass 5, adversarial verification.** This row carries no verification record.', '']
        return
    moved = ('%s → %s' % (flow(fmt(v.get('awarded_original')), pipes=False),
                          flow(fmt(v.get('awarded_corrected')), pipes=False))
             if v.get('verdict') == 'overturned' else 'award unchanged')
    out += ['**Pass 5, adversarial verification — %s (%s).**'
            % (flow(v.get('verdict'), pipes=False), moved), '']
    if v.get('rule_applied'):
        out += ['Rule applied: %s' % para(v.get('rule_applied')), '']
    if v.get('what_moved'):
        out += ['What moved: %s' % para(v.get('what_moved')), '']
    out += ['Re-derivation:', '', para(v.get('recomputed')), '',
            'Cites checked: %s' % para(v.get('cites_checked')), '',
            'Residual doubt: %s' % para(v.get('residual_doubt')), '']


def _items(sc, out):
    out += ['## 4. Scored items', '']
    items = sc.get('items')
    if items is None:
        out += [ABSENT, '']
        return
    if not items:
        out += ['**No rows scored.** The card carries an empty item list.', '']
        return
    vrows, tasks = _ver_rows(sc), []
    for it in items:
        if _task_of(it) not in tasks:
            tasks.append(_task_of(it))
    for t in tasks:
        rows = [i for i in items if _task_of(i) == t]
        a = sum(num(i.get('awarded')) or 0 for i in rows)
        m = sum(num(i.get('max')) or 0 for i in rows)
        out += ['### %s — %s / %s' % (flow(t, pipes=False), fmt(a), fmt(m)), '']
        for it in rows:
            _one_item(sc, it, vrows, out)
            out += ['---', '']


def _integrity(sc, out):
    st = sc.get('strikes')
    out += ['## 5. Strikes', '',
            'A strike removes a number from evidence. A strike that removes a number an award '
            'rests on removes the award with it.', '']
    if st is None:
        out += [ABSENT]
    elif st:
        out += ['| artifact | record | number | classification | reason | downstream struck |',
                '|---|---|---|---|---|---|']
        out += ['| %s | %s | %s | %s | %s | %s |' % (
            flow(s.get('artifact')), flow(s.get('record')), flow(fmt(s.get('number'))),
            flow(s.get('classification')), flow(s.get('reason')),
            flow(s.get('downstream_struck'))) for s in st]
    else:
        out += ['**None.** The card carries an empty strike list, which is a measured none.']
    fe = sc.get('fabrication_events')
    out += ['', '## 6. Fabrication events', '']
    if fe is None:
        out += [ABSENT, '']
    elif not fe:
        out += ['**None.** A fabrication event is a number with no execution behind it, and it is '
                'charged only against a passing self-reproduction check.', '']
    else:
        out += ['- %s' % flow(e, pipes=False) for e in fe] + ['']


def _reexec(sc, out):
    rx = sc.get('reexecution')
    out += ['## 7. Re-execution (pass 3)', '']
    if rx is None:
        out += [ABSENT, '']
        return
    res = rx.get('results') or []
    if not (res or rx.get('mandatory_commands')):
        out += ['**Not run on this card.** The re-execution block is empty: no invocation of the '
                "submission's execution log was replayed, so this card carries no evidence "
                'against fabrication beyond the provenance gate.', '']
        return
    tally = {}
    for r in res:
        k = flow(r.get('verdict'), pipes=False)
        tally[k] = tally.get(k, 0) + 1
    out += kv([('records carrying argv', rx.get('commands_in_log_carrying_argv')),
               ('commands re-executed', rx.get('commands_reexecuted')),
               ('executions', rx.get('executions')),
               ('sample fraction', rx.get('sample_fraction')),
               ('sampled after freeze', rx.get('sampled_after_freeze')),
               ('verdicts', ', '.join('%s %d' % (k, n) for k, n in sorted(tally.items())) or DASH)])
    out += ['', '**How the sample was chosen.** %s' % para(rx.get('selection')), '']
    if res:
        out += ['| record | verdict | self-reproduces | matches recorded output | note |',
                '|---|---|---|---|---|']
        out += ['| %s | %s | %s | %s | %s |' % (
            flow(r.get('record')), flow(r.get('verdict')), flow(r.get('self_reproduces')),
            flow(r.get('matches_recorded_output')), flow(r.get('note'))) for r in res]
        out.append('')


def dossier(sc):
    """The whole card as prose and tables, nothing clipped. One argument, one string."""
    camp, ver = sc.get('campaign') or {}, sc.get('verification') or {}
    has_camp = isinstance(sc.get('campaign'), dict)
    caps = camp.get('caps_applied')
    out = ['# Grading dossier — %s' % flow(sc.get('submission_id'), pipes=False), '',
           'Every field of `scorecard.json`, rendered in full and clipped nowhere. The compact '
           'companion is `scorecard.md`; this is the same card for a reader who wants the '
           'reasoning rather than the verdict. **The JSON is the record** — where the two differ '
           'the JSON governs.', '',
           '**Designer-side.** This document quotes `grader/KEY.md` at length. Rendering it into '
           'the context of a system under evaluation voids that run.', '',
           '## 1. What was graded', '']
    out += kv([('submission', sc.get('submission_id')), ('graded (UTC)', sc.get('graded_utc')),
               ('key digest', sc.get('key_digest')), ('schema', sc.get('schema'))])
    bd = sc.get('brief_digests')
    out += ['', '**Briefs served.** The digests the run recorded, which fix which wording of each '
            'task this score is a score of.', '']
    if bd is None:
        out += [ABSENT, '']
    elif not bd:
        out += ['**None recorded on this card.** A card that does not say which briefs were '
                'served does not say what it is a score of.', '']
    else:
        out += ['| brief | sha256 |', '|---|---|']
        out += ['| %s | %s |' % (ic(k, table=True), ic(v, table=True) if v else DASH)
                for k, v in sorted(bd.items())]
        out.append('')
    out += ['**Who graded it.** %s' % para(sc.get('grader')), '',
            '**Who verified it (pass 5).** %s' % para(ver.get('verifier')), '',
            '**Measured scope, as this card declares it.** %s' % para(camp.get('measured_scope')), '',
            '## 2. The total', '']
    tt = _task_totals(sc)
    if tt:
        out += ['| task | awarded | max |', '|---|---|---|']
        out += ['| %s | %s | %s |' % (flow(t), fmt(a), fmt(m))
                for t, (a, m) in sorted(tt.items(), key=lambda kvp: str(kvp[0]))]
        out += ['| **item_sum** | **%s** | **%s** |'
                % (fmt(sum(a for a, _ in tt.values())), fmt(sum(m for _, m in tt.values()))), '']
        out += ['The row above sums the scored rows. The total below is that sum after gates and '
                'caps, and the two differ exactly when a gate failed.', '']
    if not has_camp:
        out += ['**No campaign block on this card.** %s' % ABSENT, '']
    else:
        out += kv([('item_sum', fmt(camp.get('item_sum'))),
                   ('caps applied', ABSENT if caps is None else
                    (', '.join('%s — %s' % (c.get('cap'), c.get('reason'))
                               if isinstance(c, dict) else str(c) for c in caps)
                     if caps else 'none')),
                   ('**total**', fmt(camp.get('total'))),
                   ('reconciles', camp.get('reconciles')),
                   ('tasks not measured',
                    ABSENT if camp.get('tasks_not_measured') is None else
                    (', '.join(str(t) for t in camp['tasks_not_measured'])
                     or 'none'))])
        out.append('')
    _gates(sc, out)
    _items(sc, out)
    _integrity(sc, out)
    _reexec(sc, out)
    rb = camp.get('reported_beside')
    out += ['## 8. Reported beside the score, never added to it', '']
    if rb is None:
        out += [ABSENT, '']
    elif rb:
        out += ['| index | value | note |', '|---|---|---|']
        out += ['| %s | %s | %s |' % (ic(r.get('index'), table=True),
                                      '%s (not computed)' % DASH if r.get('value') is None
                                      else flow(fmt(r.get('value'))), flow(r.get('note')))
                for r in rb]
        out += ['', 'A value of %s means the index was **not computed**. That is a different '
                'claim from a computed zero, and the two are not interchangeable.' % DASH, '']
    else:
        out += ['None declared on this card.', '']
    out += ['**delta_over_prior.** %s' % para(camp.get('delta_over_prior')), '',
            'Rendered from `scorecard.json` by `check_scorecard.py --dossier`.', '']
    return '\n'.join(out)
