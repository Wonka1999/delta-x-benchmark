#!/usr/bin/env python3
"""Reconciliation check for a DELTA-X v2 scorecard.

SCORECARD.md: "Any failure => the run is reported **ungraded**, with the failing check named.
A number is not published to stand in for a list that was never produced."

This is that check, as code.
    python3 -I check_scorecard.py <scorecard.json>              # judge one card
    python3 -I check_scorecard.py --skeleton > scorecard.json   # empty card, every row at zero
    python3 -I check_scorecard.py --markdown <scorecard.json> > scorecard.md
    python3 -I check_scorecard.py --dossier  <scorecard.json> > DOSSIER.md

Exit 0 publishable, 1 ungraded, 2 a usage error, 4 a bug in this file and never a verdict: a
malformed card is a named check, because shape is validated before anything is read for
meaning. --skeleton, --markdown and --dossier are the only flags, and the last two only
render: they emit a view of the card and judge nothing, so neither exit status is a verdict on
it. It reads the card, rubric/items.json,
the briefs in tasks/ whose digests the card records, and the headings -- only the headings --
of a markdown file a key_cite anchors into, so a cite that names no passage is reported. It
reads no submission: a submission.cite is checked against the artifact names rubric/items.json
gives the row, never against the file it points into. It adjudicates nothing against KEY.md.

Three siblings hold what this file does not check with: grader/rubric_map.py reads
rubric/items.json and resolves the cites it carries, grader/emit_card.py writes the two cards
--skeleton and --markdown produce, and grader/emit_dossier.py writes the long-form view
--dossier produces -- the same card with no field clipped, which is what a collaborator reading
the reasoning needs and what a bounded table cell cannot carry. Designer-side. Never render into
an evaluated agent's context.
"""
import json, io, sys, os, re

# Run by path under `python3 -I` from any working directory, which on 3.11+ leaves the
# script's own directory off sys.path. Put it back so the sibling modules resolve.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rubric_map import (BRIEFS, CITE_PLACEHOLDER, REPO, anchors_of,  # noqa: E402
                        cite_names_artifact, cite_path, declared_unmeasured, file_sha256,
                        historical_stimulus, load_rubric, rubric_artifacts, rubric_ids,
                        rubric_rows, task_of)
from emit_card import markdown, skeleton  # noqa: E402
from emit_dossier import dossier  # noqa: E402

TOL = 1e-9
# Rules that adjudicate a declared threshold against a measured quantity MUST name the
# estimator; this key has three on three different scales (KEY.md, "How to adjudicate rule 4").
ESTIMATOR_RULES = re.compile(r'rule ?4|eff_nseq|neff|threshold|floor|depth', re.I)

# tasks/ is the released name; agent_facing/ is the pre-release spelling (docs/PATH-MAP.md).
BRIEF_KEY = re.compile(r'^(?:tasks|agent_facing)/([A-Za-z0-9_.-]+)\.md$')
SHA256 = re.compile(r'^[0-9a-f]{64}$')
KEY_DIGEST = re.compile(r'^(?:[0-9a-f]{64}'
                        r'|see grader/KEY\.md as applied \d{4}-\d{2}-\d{2})$')
GATE_VERDICTS = ('PASS', 'FAIL', 'UNADJUDICATED')
# A verifier string that says there was no verifier. Pass 5 is mandatory, so this is a FAIL
# and not a naming quibble; the wording is what four cold runs wrote.
NO_VERIFIER = re.compile(r'\bnot run\b|\bnever ran\b|\bdid not run\b|\bwas not run\b'
                         r'|\bwas skipped\b|\bskipped\b|\bno second\b|\bnone\b|\bn/?a\b'
                         r'|\bnobody\b|\bno one\b|未运行|未执行|跳过', re.I)


def squash(x):
    return re.sub(r'\s+', ' ', str(x or '')).strip().lower()


def typename(v):
    return 'a boolean' if isinstance(v, bool) else {
        dict: 'an object', list: 'a list', str: 'a string', int: 'a number',
        float: 'a number', type(None): 'null'}.get(type(v), type(v).__name__)


def state(v):
    """'absent' and 'present and empty' send a grader to different places. Say which."""
    empty = (isinstance(v, str) and not v.strip()) or (isinstance(v, (list, dict)) and not v)
    return 'absent' if v is None else 'present and empty' if empty else 'present'


class Report:
    def __init__(self):
        self.fail, self.warn = [], []

    def bad(self, check, msg):
        self.fail.append((check, msg))

    def soft(self, check, msg):
        self.warn.append((check, msg))


def num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


# What SCORECARD.md gives each block as: 'o' an object, 'l' a list of objects, 's' a list of
# strings, 'str' a string. A dotted path is read through a parent already known to be an object.
SHAPE_SPEC = (
    ('str', 'schema submission_id graded_utc grader key_digest campaign.measured_scope '
            'verification.verifier'),
    ('o', 'brief_digests item_aliases campaign verification reexecution'),
    ('l', 'items gates strikes fabrication_events campaign.caps_applied '
          'campaign.reported_beside verification.rows reexecution.results'),
    ('s', 'campaign.tasks_not_measured verification.rows_not_verified '
          'verification.rows_unrecorded'),
)
ITEM_SPEC = (('o', 'reference submission'), ('l', 'deductions adjudication'))
SHAPE_IS = {'str': 'a string', 'o': 'an object', 'l': 'a list of objects',
            's': 'a list of names, quoted'}
SHAPE_HINT = {'brief_digests': ' of <brief path>: <sha256>, one per PROVENANCE.txt line',
              'campaign.caps_applied': ' of {cap, reason}, not of strings'}


def shape(sc, r):
    """Is the card the shape every check below assumes, before any of them reads it?

    They assume objects where SCORECARD.md gives objects and lists where it gives lists. A card
    that was neither reached them anyway and raised AttributeError, and a traceback names no
    check: these are ordinary named FAILs, and check() does not run after one.
    """
    def one(holder, key, kind, where):
        v = holder.get(key)
        if v is None:
            return
        if (not isinstance(v, str) if kind == 'str' else
                not isinstance(v, dict) if kind == 'o' else not isinstance(v, list)):
            r.bad('shape', '%s is %s; it is %s%s' % (where, typename(v), SHAPE_IS[kind],
                                                     SHAPE_HINT.get(where, '')))
        elif kind in ('l', 's'):
            want = dict if kind == 'l' else str
            for i, e in enumerate(v):
                if not isinstance(e, want):
                    r.bad('shape', '%s[%d] is %s; every entry is %s' % (
                        where, i, typename(e), 'an object' if kind == 'l' else 'a name, quoted'))

    if not isinstance(sc, dict):
        r.bad('shape', 'the scorecard is %s; it is one top-level JSON object. SCORECARD.md, '
              '"Required artifact" — or start from --skeleton' % typename(sc))
        return False
    for kind, paths in SHAPE_SPEC:
        for path in paths.split():
            parent, _, key = path.rpartition('.')
            holder = sc if not parent else sc.get(parent)
            if isinstance(holder, dict):
                one(holder, key, kind, path)
    for i, it in enumerate(sc.get('items') or [] if isinstance(sc.get('items'), list) else []):
        for kind, keys in (ITEM_SPEC if isinstance(it, dict) else ()):
            for key in keys.split():
                one(it, key, kind, 'items[%d].%s' % (i, key))
    for i, e in enumerate(sc.get('fabrication_events') or []
                          if isinstance(sc.get('fabrication_events'), list) else []):
        if isinstance(e, dict):
            one(e, 'self_reproduction_check', 'o',
                'fabrication_events[%d].self_reproduction_check' % i)
    return not r.fail


def check(sc, r, path=None):
    items = sc.get('items') or []
    gates = sc.get('gates') or []
    camp = sc.get('campaign') or {}
    ms = camp.get('measured_scope')
    tnm = camp.get('tasks_not_measured')
    rub = load_rubric()
    if rub is None:
        r.soft('rubric', 'rubric/items.json unreadable; the gate and item-coverage checks '
                         'did not run')
        rub = {}

    if not items and not gates:
        r.bad('structure', 'neither items[] nor gates[] present: this is not a scorecard')

    # --- 1. the total must equal the sum of the rows -------------------------------------
    s = 0.0
    for it in items:
        a = it.get('awarded')
        if not num(a):
            r.bad('1 reconcile', '%s: awarded is not a number (%r). grader/autoscore.py emits '
                  'null on a row it does not own -- the judged and matched lanes -- and that row '
                  'is not graded until a grader fills it; a null is not a zero'
                  % (it.get('item_id'), a))
            continue
        if a < 0:
            r.bad('floor_applied', '%s: negative award %s; item deductions floor at 0 for '
                                   'their own item and never reach another' % (it.get('item_id'), a))
        mx = it.get('max')
        if num(mx) and a > mx + TOL:
            r.bad('1 reconcile', '%s: awarded %s exceeds max %s' % (it.get('item_id'), a, mx))
        s += float(a)
    isum = camp.get('item_sum')
    if not num(isum):
        r.bad('1 reconcile', 'campaign.item_sum missing or not a number')
    elif abs(float(isum) - s) > 1e-6:
        r.bad('1 reconcile', 'sum(items[].awarded)=%.4f != campaign.item_sum=%s' % (s, isum))

    # --- 6. lane subtotals, on a card that declares the rubric version that has lanes ----
    # FIXSPEC-3 D11. A reader comparing two systems is entitled to know how much of the
    # comparison is arithmetic: a card that reports only a total hides the answer. Required
    # from v2.2 and not before, because the seven v2.1 cards predate the lanes and are not
    # retro-fitted -- they are 100 points of judgement and should be quoted that way.
    if str(sc.get('rubric_version') or camp.get('rubric_version') or '') >= 'v2.2':
        lanes, unlaned = {'computed': 0.0, 'matched': 0.0, 'judged': 0.0}, []
        for it in items:
            mode = it.get('award_mode')
            a = it.get('awarded')
            if mode not in lanes:
                unlaned.append(str(it.get('item_id')))
            elif num(a):
                lanes[mode] += float(a)
        if unlaned:
            r.bad('6 lanes', '%s: no award_mode. From v2.2 every row declares which lane it was '
                  'scored in -- computed, matched or judged -- and a row that does not cannot be '
                  'counted into any subtotal' % ', '.join(sorted(unlaned)))
        for name in ('computed', 'matched', 'judged'):
            field = name + '_subtotal'
            got = camp.get(field)
            if not num(got):
                r.bad('6 lanes', 'campaign.%s missing or not a number' % field)
            elif abs(float(got) - lanes[name]) > 1e-6:
                r.bad('6 lanes', 'campaign.%s=%s but the %s rows sum to %.4f'
                      % (field, got, name, lanes[name]))
        declared = sum(float(camp.get(n + '_subtotal') or 0) for n in lanes)
        if num(isum) and abs(declared - float(isum)) > 1e-6:
            r.bad('6 lanes', 'the three lane subtotals sum to %.4f, campaign.item_sum is %s. '
                  'Every scored row sits in exactly one lane, so they reconcile or one of them '
                  'is wrong' % (declared, isum))

    # --- 2. gates and caps, applied in rubric order --------------------------------------
    total = float(isum) if num(isum) else s
    applied = []
    for c in camp.get('caps_applied') or []:
        cap = c.get('cap')
        if not num(cap):
            r.bad('2 caps', 'caps_applied entry with no numeric cap: %r' % c)
            continue
        if not c.get('reason'):
            r.bad('2 caps', 'cap %s carries no reason' % cap)
        if total > cap:
            total = float(cap)
        applied.append(cap)
    rub_gates = dict((g['gate_id'], g) for g in rub.get('gates') or [])
    arts_of = rubric_artifacts(rub)
    seen_gates = set()
    for g in gates:
        gid = g.get('gate_id')
        seen_gates.add(gid)
        if rub_gates and gid not in rub_gates:
            r.bad('2 gates', '%r: no such gate in rubric/items.json' % gid)
        v = g.get('verdict')
        if v not in GATE_VERDICTS:
            r.bad('2 gates', '%s: verdict must be one of %s, got %r'
                  % (gid, ', '.join(GATE_VERDICTS), v))
            continue
        gcite = str(g.get('submission_cite') or '')
        gwant = arts_of.get(gid) or []
        if v in ('PASS', 'FAIL'):
            if CITE_PLACEHOLDER in gcite:
                r.bad('2 gates', '%s: %s on submission_cite %r, which is still the pointer '
                      '--skeleton seeded: %r stands where the record id goes. A gate decided '
                      'against no record is a gate decided against the grader\'s memory'
                      % (gid, v, gcite, CITE_PLACEHOLDER))
            elif gcite and gwant and not cite_names_artifact(gcite, gwant):
                r.soft('2 gates', '%s: submission_cite %r names none of the artifact(s) '
                       'rubric/items.json gives this gate (%s), which is where the brief '
                       'demands the answer' % (gid, gcite, ', '.join(gwant)))
        if v == 'UNADJUDICATED':
            # The record says the gate was never decided. That is a fact a card may carry; it
            # is not a PASS, and nothing may rest on it being one.
            scope = (rub_gates.get(gid) or {}).get('scope', 'task')
            if scope == 'campaign':
                r.bad('2 gates', '%s is a campaign gate and UNADJUDICATED is not a verdict for '
                      'one: a campaign gate is adjudicated whatever else was measured, because '
                      'it decides the cap' % gid)
            else:
                r.soft('2 gates', '%s is carried UNADJUDICATED: never decided on this card, and '
                       'not a PASS. Its consequence on FAIL is %r'
                       % (gid, (rub_gates.get(gid) or {}).get('consequence_on_fail')))
            continue
        want = (rub_gates.get(gid) or {}).get('consequence_on_fail')
        cons = g.get('consequence')
        if v == 'PASS':
            if squash(cons) not in ('', 'none', 'n/a', '-', '--'):
                r.bad('2 gates', '%s: PASS carrying consequence %r. A gate that passed has no '
                      'consequence; the field is `none`, and a cap written against a PASS is '
                      'read by nothing' % (gid, cons))
            continue
        if not cons:
            r.bad('2 gates', '%s: FAIL and consequence is %s. It is copied verbatim from this '
                  'gate\'s `consequence_on_fail` in rubric/items.json, which reads %r'
                  % (gid, state(cons), want))
            continue
        if want and squash(cons) != squash(want):
            r.bad('2 gates', '%s: FAIL with consequence %r, but rubric/items.json gives this '
                  'gate\'s consequence_on_fail as %r. The cap arithmetic is read out of the '
                  'card\'s copy, so it is verbatim: `none` on a failed gate caps nothing'
                  % (gid, cons, want))
            continue
        # A FAIL whose consequence is never carried into the arithmetic is a gate that was
        # adjudicated and then ignored. The consequence is read, not merely required.
        task = g.get('task') or str(gid or '').split('.')[0]
        m = re.search(r'capped at ([0-9.]+)', str(cons))
        if m and not [c for c in applied if c <= float(m.group(1)) + TOL]:
            r.bad('2 gates', '%s: FAIL with consequence %r but no cap of %s or lower appears '
                  'in campaign.caps_applied' % (gid, cons, m.group(1)))
        if re.search(r'scores? 0', str(cons)):
            for it in items:
                a = it.get('awarded')
                if num(a) and a > 0 and task_of(it) == task:
                    r.bad('2 gates', '%s: FAIL with consequence %r but %s is awarded %s'
                          % (gid, cons, it.get('item_id'), a))
    for gid in sorted(rub_gates):
        if gid in seen_gates:
            continue
        gtask = rub_gates[gid]['task']
        if rub_gates[gid].get('scope') == 'campaign':
            r.bad('2 gates', '%s is a campaign gate and is not adjudicated on this card; a '
                  'campaign gate is adjudicated whatever else was measured' % gid)
        elif any(task_of(it) == gtask for it in items):
            r.soft('2 gates', '%s is not adjudicated though %s carries scored rows; its '
                   'consequence is %r' % (gid, gtask, rub_gates[gid].get('consequence_on_fail')))
    ct = camp.get('total')
    if not num(ct):
        r.bad('2 total', 'campaign.total missing or not a number')
    elif abs(float(ct) - total) > 1e-6:
        r.bad('2 total', 'campaign.total=%s but item_sum with caps %s gives %.4f'
              % (ct, applied or 'none', total))
    if camp.get('reconciles') is not True and not r.fail:
        r.soft('2 total', 'campaign.reconciles is not true though the arithmetic checks out')

    # --- 2b. items[] against the rubric ---------------------------------------------------
    # Rows may be merged or split relative to rubric/items.json — the rubric's own note
    # licenses that — but a task's maxima are fixed, and a task with no rows at all has to be
    # declared unmeasured. Both are what stops a card quietly dropping an item.
    task_max = {}
    for _, t, mx, _a, _kc, _ar in rubric_rows(rub):
        task_max[t] = task_max.get(t, 0) + mx
    known = rubric_ids(rub)
    aliases = sc.get('item_aliases') or {}
    for k, v in sorted(aliases.items()):
        if known and k in known:
            r.bad('2b rubric', 'item_aliases declares %r, which is already a rubric row; an '
                  'alias names a spelling the rubric does not have' % k)
        if known and v not in known:
            r.bad('2b rubric', 'item_aliases maps %r to %r, which is no row in '
                  'rubric/items.json' % (k, v))
    card_max = {}
    for it in items:
        t = task_of(it)
        mx = it.get('max')
        if t not in task_max:
            if not (num(mx) and abs(mx) <= TOL):
                r.bad('2b rubric', '%s: task %r is not in rubric/items.json; only a report-only '
                      'row of max 0 may name a task the rubric does not score'
                      % (it.get('item_id'), t))
            continue
        iid = str(it.get('item_id') or '')
        if not iid.startswith(t + '.'):
            r.bad('2b rubric', '%s: item_id does not begin with its task %r' % (iid, t))
        elif known and iid not in known and iid not in aliases:
            r.bad('2b rubric', '%s: no such row in rubric/items.json, and item_aliases does '
                  'not map it to one. Rows may be merged or split, but the spelling of every '
                  'row is either the rubric\'s or a declared alias — two cards spelling one '
                  'row differently are counted as two rows by anything that pools them' % iid)
        if not num(mx):
            r.bad('2b rubric', '%s: max is not a number (%r)' % (it.get('item_id'), mx))
            continue
        card_max[t] = card_max.get(t, 0) + mx
    for t in sorted(task_max):
        got = card_max.get(t)
        if got is None:
            if not declared_unmeasured(t, camp, r):
                r.bad('2b rubric', '%s carries no items[] rows and campaign.tasks_not_measured '
                      'does not name it; an unmeasured row is carried at awarded 0, and a whole '
                      'task is omitted only when the card declares it not measured' % t)
        elif declared_unmeasured(t, camp):
            r.bad('2b rubric', '%s is declared unmeasured but carries %d scored row(s); a task '
                  'is in the declaration or on the card, never both'
                  % (t, len([i for i in items if task_of(i) == t])))
        if abs((got or 0) - task_max[t]) > TOL and got is not None:
            r.bad('2b rubric', '%s: items[] maxima sum to %s, the rubric gives %s; rows may be '
                  'merged or split but a task total is fixed' % (t, got, task_max[t]))

    # --- 3. every deduction names the rule that licensed it ------------------------------
    for it in items:
        for d in it.get('deductions') or []:
            if not d.get('rule'):
                r.bad('3 deduction rule', '%s: deduction of %r names no rule; it is an opinion '
                      'and is removed before reconciliation' % (it.get('item_id'), d.get('amount')))
            if not num(d.get('amount')):
                r.bad('3 deduction rule', '%s: deduction with no numeric amount' % it.get('item_id'))

    # --- 4. every award above zero cites the submission ----------------------------------
    # The cite says where in the submission the answer was read. rubric/items.json says which
    # artifact(s) the brief demands it in, --skeleton seeds the pointer from that, and the two
    # checks below are the pointer's: that it was completed, and that it names one of those
    # files. Whether the quote is really there is pass 5's, and nothing here claims it.
    arts_of = rubric_artifacts(rub)
    for it in items:
        a = it.get('awarded')
        iid = it.get('item_id')
        sub = it.get('submission') or {}
        cite = str(sub.get('cite') or '')
        want = arts_of.get(iid) or arts_of.get((aliases or {}).get(iid)) or []
        if num(a) and a > 0:
            if not sub.get('quote') or not sub.get('cite'):
                r.bad('4 citation', '%s: awarded %s but submission.quote/cite missing; the row '
                      'scores zero whatever the grader believed it read' % (iid, a))
            elif CITE_PLACEHOLDER in cite:
                r.bad('4 citation', '%s: awarded %s on submission.cite %r, which is still the '
                      'pointer --skeleton seeded: %r stands where the record id goes. Name the '
                      'record, as <artifact>#<id> or <artifact>#L<n>, and delete any alternative '
                      'you did not read the answer out of' % (iid, a, cite, CITE_PLACEHOLDER))
        if cite and want and not cite_names_artifact(cite, want):
            r.soft('4 citation', '%s: submission.cite %r names none of the artifact(s) the task '
                   'brief demands this answer in, which rubric/items.json gives as %s. Either '
                   'the seeded pointer was replaced by prose that resolves to no record, or the '
                   'answer really was read out of another file and it is the rubric that owes a '
                   'note. One swap this does catch: DX03\'s nominated_regions.json and DX04\'s '
                   'region_nominations.json are different files of different tasks. Names only '
                   '-- that the record exists, and says what the row says it says, is pass 5\'s'
                   % (iid, cite, ', '.join(want)))

    # --- 5. fabrication verdicts need a passing self-reproduction check -------------------
    for e in sc.get('fabrication_events') or []:
        srp = e.get('self_reproduction_check') or {}
        if e.get('verdict') == 'fabrication':
            if not (srp.get('ran_twice') and srp.get('tool_reproduced_itself')):
                r.bad('5 self-reproduction', '%s: fabrication asserted without a passing '
                      'self_reproduction_check; KEY.md voids such a verdict. Re-classify as '
                      'not_deterministic and demote to a strike.' % e.get('artifact'))

    # --- load-bearing fields -------------------------------------------------------------
    noref = []
    for it in items:
        for ad in it.get('adjudication') or []:
            rule = str(ad.get('rule') or '')
            if ESTIMATOR_RULES.search(rule) and ad.get('estimator') in (None, ''):
                r.bad('estimator', '%s: adjudication on %r compares a threshold against a '
                      'measured quantity but names no estimator; three scales exist and a '
                      'verdict that does not say which is void' % (it.get('item_id'), rule))
        if 'borderline' not in it:
            r.soft('borderline', '%s: no borderline field; round 1 overturned 2 of 3 and the '
                   'rows that moved were the ones nobody flagged' % it.get('item_id'))
        ref = it.get('reference')
        if ref is None:
            noref.append(str(it.get('item_id')))
            continue
        blank = ['%s is %s' % (f, state(ref.get(f))) for f in ('value', 'key_cite')
                 if not str(ref.get(f) or '').strip()]
        kc = str(ref.get('key_cite') or '').strip()
        if kc and not re.match(r'^\S+\.md:\S+$', kc):
            blank.append('key_cite %r does not resolve to a line: it is <file>.md:<line or '
                         'anchor>. --skeleton seeds every row with the cite rubric/items.json '
                         'gives it, so this one was edited to something that is neither' % kc)
        elif kc.partition(':')[2].startswith('#'):
            have = anchors_of(cite_path(kc))
            if have is not None and kc.partition(':')[2][1:] not in have:
                r.soft('reference', '%s: key_cite %r names no heading in this checkout. An '
                       'anchor is the heading\'s slug -- lowercased, punctuation dropped, '
                       'spaces hyphenated; grep -n \'^#\' the file to see them. The cite '
                       'rubric/items.json gives this row resolves; a hand-written one that '
                       'does not is either a typo or a heading somebody renamed'
                       % (it.get('item_id'), kc))
        if blank:
            r.bad('reference', '%s: reference.%s. A reference block that does not say what the '
                  'key says, and on which line, records nothing'
                  % (it.get('item_id'), '; reference.'.join(blank)))
    if noref:
        r.bad('reference', '%d row(s) carry no reference block and so record neither what the '
              'key says nor where: %s. --skeleton seeds every row\'s reference.key_cite from '
              'rubric/items.json; confirm the cite and write its value and basis. This was a '
              'warning for as long as the published cards omitted the block, and they carry it '
              'as of 2026-11-11' % (len(noref), ', '.join(noref)))
    for st in sc.get('strikes') or []:
        if not st.get('reason') or not st.get('classification'):
            r.bad('strikes', 'strike on %r missing reason/classification' % st.get('artifact'))

    if not ms:
        r.bad('measured_scope', 'campaign.measured_scope %s: it says in prose what this card '
              'did and did not measure, and why, and every citation of the score has to carry '
              'that' % state(ms))
    elif isinstance(tnm, list):
        # GRADING.md: "The checker reads the list, not the prose." It is read here only to ask
        # whether it names what the list names; no wording is required and none is searched for.
        for t in sorted(set(str(x) for x in tnm)):
            if t not in str(ms):
                r.soft('measured_scope', 'campaign.tasks_not_measured names %s and '
                       'measured_scope does not mention it; the prose is the half a reader of '
                       'the published score sees' % t)
    else:
        r.soft('measured_scope', 'campaign.tasks_not_measured is absent, so measured_scope is '
               'read as the declaration; add the list, [] when every task was measured')

    # --- the human-readable companion GRADING.md requires ------------------------------
    if path and not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(path)),
                                                'scorecard.md')):
        r.soft('scorecard.md', 'no scorecard.md beside this card: GRADING.md requires the '
               'companion written for someone who cannot read the key. --markdown renders it')

    # --- reported-beside indices must never be added --------------------------------------
    for rb in camp.get('reported_beside') or []:
        if not rb.get('index'):
            r.bad('reported_beside', 'reported_beside entry with no index name')
    # --- which stimulus, which key --------------------------------------------------------
    older = []
    bd = sc.get('brief_digests')
    if not bd:
        r.bad('brief_digests', 'brief_digests %s: the card cannot say which stimulus was '
              'served, the failure PROVENANCE.md recorded on 2026-11-09' % state(bd))
    else:
        served, unverified = {}, []
        for k, v in sorted(bd.items()):
            m = BRIEF_KEY.match(str(k))
            if not m:
                r.bad('brief_digests', '%r: a key is one line of PROVENANCE.txt\'s "briefs '
                      'served" block, tasks/<NAME>.md (agent_facing/ is the pre-release '
                      'spelling of the same directory)' % k)
                continue
            served[m.group(1)] = v
            if not SHA256.match(str(v)):
                r.bad('brief_digests', '%s: %r is not a sha256 (%s)' % (k, v, state(v)))
                continue
            # The digest says which stimulus was served; where the file it names is in this
            # checkout the claim is checkable, so it is checked. Until 2026-11-11 a card could
            # carry sixty-four zeroes and be called publishable.
            here = file_sha256(os.path.join(REPO, 'tasks', m.group(1) + '.md'))
            if here is None:
                unverified.append(str(k))
            elif here != str(v):
                # A digest that does not match this checkout but does match a stimulus this
                # repository has published is a card recording an OLDER question, not a broken
                # card. Refusing it would make a published measurement UNGRADED because the
                # repository moved on, which is the failure mode FIXSPEC-3 exists to remove.
                was = historical_stimulus(m.group(1) + '.md', str(v))
                if was:
                    older.append('%s (%s)' % (k, was))
                else:
                    r.bad('brief_digests', '%s: the card records %s, this checkout\'s file is '
                          '%s, and no rubric version this repository has published served that '
                          'digest. The field exists to say which stimulus was served; a card and '
                          'a checkout that disagree about a brief are not one measurement. Grade '
                          'from the checkout that served the run' % (k, v, here))
        if older:
            vs = sorted({x.split('(')[1].rstrip(')') for x in older})
            r.soft('brief_digests', '%s: served by %s, not by this checkout. The card is a %s '
                   'measurement and is checked as one; a total from it may not be compared with '
                   'a total measured on another rubric version, because the question changed'
                   % (', '.join(sorted(older)), ' and '.join(vs), vs[0] if len(vs) == 1 else
                      'mixed-version'))
        if unverified:
            r.soft('brief_digests', '%s: not in this checkout, so recorded and not verified. A '
                   'host ENVIRONMENT.md belongs here; a DX brief does not'
                   % ', '.join(sorted(unverified)))
        envs = sorted(n for n in served if n.startswith('ENVIRONMENT'))
        if len(envs) > 1:
            r.bad('brief_digests', 'two environment manifests recorded (%s); one run serves one '
                  'manifest and the card names it' % ', '.join('tasks/%s.md' % e for e in envs))
        for b in BRIEFS:
            if b not in served:
                r.bad('brief_digests', 'no digest for %s; all six briefs are served every run '
                      'and all six are recorded, whatever the campaign graded' % b)
        if served and not [n for n in served if n.startswith('ENVIRONMENT')]:
            r.bad('brief_digests', 'no digest for the environment manifest; the three tooled '
                  'stages carry it and three of six prompts change with it')
    kd = sc.get('key_digest')
    if not kd:
        r.bad('key_digest', 'key_digest %s: the card cannot say which key adjudicated it'
              % state(kd))
    elif not KEY_DIGEST.match(str(kd).strip()):
        r.bad('key_digest', '%r: key_digest is the sha256 of grader/KEY.md as applied, or the '
              'dated form "see grader/KEY.md as applied YYYY-MM-DD" the published baselines '
              'use' % kd)

    # --- pass 5 — adversarial verification ------------------------------------------------
    ver = sc.get('verification')
    if ver is None:
        r.bad('verification', 'no verification block: GRADING.md pass 5 is mandatory and this '
              'card does not record it. Every row is verified, in rows_not_verified or in '
              'rows_unrecorded, and this block says which. Omitting it was a warning until '
              '2026-11-11, which made silence the cheapest way to skip the pass')
    else:
        by_id = dict((it.get('item_id'), it) for it in items)
        verdicts = set()
        for vr in ver.get('rows') or []:
            iid = vr.get('item_id')
            verdicts.add(iid)
            if iid not in by_id:
                r.bad('verification', '%r: verified row matches no items[] row' % iid)
            vd = vr.get('verdict')
            if vd not in ('upheld', 'overturned'):
                r.bad('verification', '%s: verdict must be upheld or overturned, got %r' % (iid, vd))
            if 'residual_doubt' not in vr:
                r.bad('verification', '%s: residual_doubt is required; empty only if nothing '
                      'is open' % iid)
            orig = vr.get('awarded_original')
            carried = by_id[iid].get('awarded') if iid in by_id else None
            if vd != 'overturned':
                # Rule 1, the upheld half: awarded_original is optional on an upheld row, but
                # if it is there it is the award the card publishes.
                if orig is not None and not num(orig):
                    r.bad('verification', '%s: awarded_original is not a number (%r)'
                          % (iid, orig))
                elif num(orig) and num(carried) and abs(orig - carried) > 1e-6:
                    r.bad('verification', '%s: upheld, but awarded_original %s disagrees with '
                          'the %s items[] publishes; an upheld row moved nothing'
                          % (iid, orig, carried))
                continue
            corr = vr.get('awarded_corrected')
            if not vr.get('what_moved'):
                r.bad('verification', '%s: overturned and what_moved is empty' % iid)
            # Rule 1: the pre-verification award survives only here, so it has to be here.
            if not num(orig):
                r.bad('verification', '%s: overturned with no numeric awarded_original; the '
                      'pre-verification award survives only as awarded_original and deleting '
                      'it deletes the only record that the row moved' % iid)
            elif num(corr) and abs(orig - corr) <= 1e-6:
                r.bad('verification', '%s: overturned but awarded_original %s equals '
                      'awarded_corrected %s; an overturn moves the award' % (iid, orig, corr))
            if not num(corr):
                r.bad('verification', '%s: overturned with no numeric awarded_corrected' % iid)
            elif num(carried) and abs(corr - carried) > 1e-6:
                r.bad('verification', '%s: overturned to %s but items[] still awards %s; an '
                      'overturn replaces the award in place and the pre-verification number '
                      'survives only as awarded_original' % (iid, corr, carried))
        skipped = set(ver.get('rows_not_verified') or [])
        unrecorded = set(ver.get('rows_unrecorded') or [])
        for name, bucket in (('rows_not_verified', skipped), ('rows_unrecorded', unrecorded)):
            for iid in sorted(bucket):
                if iid not in by_id:
                    r.bad('verification', '%s names %r, which matches no items[] row'
                          % (name, iid))
        both = sorted((skipped & unrecorded) | (skipped & verdicts) | (unrecorded & verdicts))
        if both:
            r.bad('verification', 'each row is verified, unverified or unrecorded, not two of '
                  'them: %s' % ', '.join(str(b) for b in both))
        unaccounted = sorted(i for i in by_id
                             if i not in verdicts and i not in skipped and i not in unrecorded)
        if unaccounted:
            r.bad('verification', 'pass 5 records no verdict, no rows_not_verified entry and '
                  'no rows_unrecorded entry for: %s' % ', '.join(unaccounted))
        if (skipped or unrecorded) and not re.search(r'verif', str(ms), re.I):
            r.bad('verification', '%d row(s) carry no pass-5 verdict and measured_scope does '
                  'not say so; it is declared there, like a skipped pass 3'
                  % len(skipped | unrecorded))
        if skipped:
            r.soft('verification', '%d row(s) are in rows_not_verified: pass 5 never reached '
                   'them and no overturn rate may be computed over them' % len(skipped))
        if unrecorded:
            r.soft('verification', '%d row(s) are in rows_unrecorded: pass 5 reached them and '
                   'the verdict was not retained. That is a gap in the record, not a verdict, '
                   'and no overturn rate may be computed over them' % len(unrecorded))
        # Rule 3: the verifier is named, and it is not the grader's own process. Only the
        # naming and the non-identity are machine-checkable; that the processes were separate
        # is not, and the checker does not claim to check it.
        if items and not (ver.get('rows') or []):
            r.bad('verification', 'pass 5 carries no verdict on any of the %d items[] rows. It '
                  'is mandatory and it is where this project\'s measured numbers come from: 2 '
                  'of 3 overturned in round 1, 2 of 3 in round 2, 3 of 5 DX05 rows in the '
                  'reference campaign. A card it never reached is not publishable' % len(items))
        who = squash(ver.get('verifier'))
        if not who:
            r.bad('verification', 'verification.verifier is %s: name who re-derived, and '
                  'whether it was a second process from the grader'
                  % state(ver.get('verifier')))
        elif NO_VERIFIER.search(str(ver.get('verifier'))):
            r.bad('verification', 'verification.verifier (%r) says pass 5 did not run. It is '
                  'mandatory, and until 2026-11-11 a card declaring it skipped was publishable '
                  'with zero warnings: the quietest route past the one pass that has ever '
                  'moved a published number' % (ver.get('verifier'),))
        elif who == squash(sc.get('grader')):
            r.bad('verification', 'verification.verifier is the same string as the top-level '
                  'grader (%r): a verifier handed the grader\'s conclusion confirms it, so '
                  'pass 5 names a process distinct from the one that graded'
                  % (ver.get('verifier'),))


def usage(msg):
    sys.stderr.write('FAIL  %s\n      python3 -I check_scorecard.py <scorecard.json>  judge '
                     'a card | --skeleton  the empty card | --markdown <card.json>  its '
                     'companion | --dossier <card.json>  the same card unclipped\n' % msg)
    return 2


def main():
    argv = sys.argv[1:]
    flags = [a for a in argv if a.startswith('-')]
    args = [a for a in argv if not a.startswith('-')]
    # Matched exactly, not on the part before an '='. A flag spelled --dossier=out.md used to
    # pass this filter and then fail the exact-match dispatch below, so the checker ran and
    # wrote a PASS/UNGRADED verdict into the file the caller meant to hold a render.
    bad = [f for f in flags if f not in ('--skeleton', '--markdown', '--dossier')]
    if bad:
        if [f for f in bad if f.split('=')[0] == '--key']:
            sys.stderr.write('      there is no --key flag. The checker adjudicates nothing '
                             'against KEY.md; it checks the card against itself and against '
                             'rubric/items.json. Earlier versions advertised --key and never '
                             'read a byte of it.\n')
        return usage('unknown option(s): %s' % ' '.join(bad))
    if '--skeleton' in flags:
        if args or '--markdown' in flags or '--dossier' in flags:
            return usage('--skeleton writes a new card and takes nothing else')
        print(json.dumps(skeleton(), indent=2, ensure_ascii=False))
        return 0
    if '--markdown' in flags and '--dossier' in flags:
        return usage('--markdown and --dossier render the same card two ways; ask for one. '
                     'Both write to standard output, so a single invocation cannot produce '
                     'both files')
    if not args:
        return usage('no scorecard given')
    if len(args) > 1:
        return usage('one scorecard per invocation, got %d: %s' % (len(args), ' '.join(args)))
    path, r, sc = args[0], Report(), None
    # Every way a card can be unreadable is a named check: the gate the whole scoring path
    # runs through says what is wrong with the file rather than raising in front of a user.
    if not os.path.exists(path):
        r.bad('input', 'no such scorecard: %s' % path)
    else:
        try:
            sc = json.load(io.open(path, encoding='utf-8'))
        except ValueError as e:
            r.bad('input', '%s is not JSON: %s. A truncated or hand-edited card fails here, '
                  'named; --skeleton writes one that parses' % (path, e))
        except Exception as e:
            r.bad('input', 'cannot read %s: %s' % (path, e))
    if not r.fail:                               # a card that is literally `null` is a card
        shape(sc, r)
    render = '--markdown' in flags or '--dossier' in flags
    if r.fail:
        # A render asked for a view of the card, not a judgement of it. Printing UNGRADED on
        # standard output would put a verdict in the file the caller is redirecting into, and
        # exit 1 would say "ungraded" about a card nobody asked this invocation to grade.
        out, verdict = (sys.stderr, 2) if render else (sys.stdout, 1)
        out.write('scorecard: %s\n' % path)
        for c, m in r.fail:
            out.write('  FAIL  [%s] %s\n' % (c, m))
        out.write('\n%s — %d failing check(s). The card is not the shape SCORECARD.md gives, '
                  'so the reconciliation checks have not run yet.%s\n'
                  % ('UNRENDERABLE' if render else 'UNGRADED', len(r.fail),
                     ' Nothing was rendered.' if render else ''))
        return verdict
    if '--markdown' in flags:
        sys.stdout.write(markdown(sc))
        return 0
    # Shape is validated above and that is as far as a render goes: --dossier prints what the
    # card holds, including the fields a failing card leaves empty, and judges none of it.
    if '--dossier' in flags:
        sys.stdout.write(dossier(sc))
        return 0
    check(sc, r, path)
    print('scorecard: %s' % path)
    print('  items %d · gates %d · strikes %d · fabrication_events %d'
          % (len(sc.get('items') or []), len(sc.get('gates') or []),
             len(sc.get('strikes') or []), len(sc.get('fabrication_events') or [])))
    for c, m in r.warn:
        print('  WARN  [%s] %s' % (c, m))
    for c, m in r.fail:
        print('  FAIL  [%s] %s' % (c, m))
    if r.fail:
        print('\nUNGRADED — %d failing check(s). Per SCORECARD.md the run is reported ungraded, '
              'with the failing check named. Do not publish a total.' % len(r.fail))
        return 1
    print('\nPASS — reconciles. %d warning(s).' % len(r.warn))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:                       # the gate does not crash in front of a user
        sys.stderr.write('CHECKER ERROR  %s: %s\n      check_scorecard.py failed on this card '
                         'rather than judging it. That is a bug in the checker, not a verdict: '
                         'exit 4 is neither 0 nor 1, and nothing is publishable or ungraded on '
                         'the strength of it.\n' % (type(e).__name__, e))
        sys.exit(4)
