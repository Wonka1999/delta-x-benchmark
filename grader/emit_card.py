#!/usr/bin/env python3
"""The two cards check_scorecard.py writes, as against the card it judges.

Emission, not checking. Both are derived deterministically — one from rubric/items.json,
one from a card already read — and neither reads a submission, adjudicates anything, or
decides a verdict:

* `skeleton()` is the empty card `--skeleton` prints: every rubric row at zero, every gate
  verdict blank, and the two pointers a grader used to have to invent seeded from the
  rubric. A starting point, not a passing card.
* `markdown()` is the `scorecard.md` companion `--markdown` renders beside a card, written
  for a reader who cannot see the key. The JSON stays the record; where the two differ the
  JSON governs.

Imported by grader/check_scorecard.py, which runs by path under `python3 -I` from any
working directory and therefore puts this file's directory on `sys.path` itself. Stdlib
only, Python 3.9+. Designer-side. Never render into an evaluated agent's context.
"""
import os, re

from rubric_map import (BRIEFS, REPO, file_sha256, load_rubric, rubric_rows, seed_cite,
                        task_of)


def cell(x, width=200):
    """One table cell: no newlines, no bare pipes, no unbounded prose."""
    t = re.sub(r'\s+', ' ', '' if x is None else str(x)).strip().replace('|', '\\|')
    return (t[:width - 1] + '\u2026') if len(t) > width else (t or '\u2014')


def markdown(sc):
    """scorecard.md, rendered from scorecard.json, deterministically. GRADING.md has required
    it beside every card since 2026-11-09 and nothing generated it, so no published card has
    one. The JSON stays the record; this is the view for a reader who cannot see the key.
    """
    camp, ver = sc.get('campaign') or {}, sc.get('verification') or {}
    caps = ', '.join('%s — %s' % (c.get('cap'), c.get('reason'))
                     for c in camp.get('caps_applied') or []) or 'none'
    out = ['# Scorecard — %s' % cell(sc.get('submission_id'), 80), '', '| | |', '|---|---|']
    out += ['| %s | %s |' % (k, cell(v, 300)) for k, v in (
        ('graded', sc.get('graded_utc')), ('grader', sc.get('grader')),
        ('verifier (pass 5)', ver.get('verifier')), ('key', sc.get('key_digest')),
        ('item_sum', camp.get('item_sum')), ('caps applied', caps),
        ('**total**', camp.get('total')))]
    out += ['', '**Scope.** %s' % cell(camp.get('measured_scope'), 2000), '',
            'Pass 5: %d verified, %d never reached, %d verdict lost. Strikes: %d. '
            'Fabrication events: %d.' % (len(ver.get('rows') or []), len(ver.get('rows_not_verified') or []),
               len(ver.get('rows_unrecorded') or []), len(sc.get('strikes') or []),
               len(sc.get('fabrication_events') or [])), '']
    if sc.get('gates'):
        out += ['## Gates', '', '| gate | verdict | consequence | what it turned on |',
                '|---|---|---|---|']
        out += ['| %s | %s | %s | %s |' % (cell(g.get('gate_id'), 20), cell(g.get('verdict'), 20),
                                           cell(g.get('consequence'), 60), cell(g.get('plain')))
                for g in sc['gates']]
        out.append('')
    tasks = []
    for it in sc.get('items') or []:
        if task_of(it) not in tasks:
            tasks.append(task_of(it))
    for t in tasks:
        out += ['## %s' % t, '',
                '| item | max | awarded | what the key says | what the submission said | why |',
                '|---|---|---|---|---|---|']
        for it in sc.get('items') or []:
            ref, got = it.get('reference') or {}, it.get('submission') or {}
            if task_of(it) == t:
                out.append('| %s | %s | %s | %s | %s | %s |' % (
                    cell(it.get('item_id'), 30), cell(it.get('max'), 10),
                    cell(it.get('awarded'), 10), cell(ref.get('value')),
                    cell(got.get('value') or got.get('quote')), cell(it.get('plain'), 300)))
        out.append('')
    out += ['Rendered from `scorecard.json` by `check_scorecard.py --markdown`. The JSON is '
            'the record; where the two differ the JSON governs.', '']
    return '\n'.join(out)


def skeleton():
    """An empty but parseable scorecard: every rubric row at zero, every gate verdict blank
    (blank, not UNADJUDICATED, which is a verdict a card may carry and this is not), and two
    pointers seeded on every row and gate from rubric/items.json — the two required fields a
    grader used to have to invent.

    reference.key_cite is the passage of KEY.md the rubric says governs the row. submission.cite
    (submission_cite on a gate) is the artifact of the collected submission the row's answer is
    read out of, as the task brief demands it, with `#<id>` standing where the record id goes.
    Confirm each against the key and the submission, or correct it; the record id, the line
    number, the verbatim quote, the value and the basis are all still the grader's to write, and
    an award left resting on an uncompleted `#<id>` is refused. A starting point, not a passing
    card — run the checker and fill in what it names."""
    rub = load_rubric() or {}
    # Which lane each row is scored in, seeded so a grader confirms it rather than choosing it.
    # A row's lane is a rubric fact (FIXSPEC-3 D3), not a grading decision.
    lanes = {}

    def _lanes(entries):
        for e in entries or []:
            if e.get("item_id") and e.get("award_mode"):
                lanes[e["item_id"]] = e["award_mode"]
            _lanes(e.get("sub_items"))
    _lanes(rub.get("items"))
    # The six DX digests are the sha256 of this checkout's tasks/DX*.md, which is what
    # run_campaign.sh writes into PROVENANCE.txt's "briefs served" block. The seventh line is
    # the environment manifest: a run following README.md serves its own as
    # tasks/ENVIRONMENT.md, one without --environment serves tasks/ENVIRONMENT.example.md.
    digests = dict(("tasks/%s.md" % b, file_sha256(os.path.join(REPO, "tasks", b + ".md")) or "")
                   for b in BRIEFS)
    digests["tasks/ENVIRONMENT.md"] = ""
    return {
        "schema": "delta-x-v2/scorecard/1",
        "rubric_version": rub.get("rubric_version", "v2.2"),
        "submission_id": "",
        "graded_utc": "",
        "brief_digests": digests,
        "key_digest": "",
        "grader": "",
        "item_aliases": {},
        "gates": [{"gate_id": g["gate_id"], "task": g["task"], "statement": g["statement"],
                   "key_cite": g.get("key_cite", ""),
                   "verdict": "", "submission_quote": "",
                   "award_mode": g.get("award_mode", "computed"),
                   "submission_cite": seed_cite(g.get("submission_artifacts")),
                   "consequence": "none", "plain": ""} for g in rub.get("gates") or []],
        "items": [{"item_id": iid, "task": t, "max": mx, "asks": asks,
                   "reference": {"value": "", "basis": "", "key_cite": kc or "KEY.md:"},
                   "submission": {"value": "", "quote": "", "cite": seed_cite(arts),
                                  "execution_cite": None},
                   "adjudication": [], "awarded": 0.0, "arithmetic": "", "deductions": [],
                   "award_mode": lanes.get(iid, "judged"),
                   "plain": "", "borderline": ""}
                  for iid, t, mx, asks, kc, arts in rubric_rows(rub)],
        "strikes": [],
        "fabrication_events": [],
        "reexecution": {"mandatory_commands": [], "sampled_commands": [],
                        "sample_fraction": 0.0, "sampled_after_freeze": True, "results": []},
        "verification": {"verifier": "", "rows": [], "rows_not_verified": [],
                         "rows_unrecorded": []},
        "campaign": {"item_sum": 0.0, "computed_subtotal": 0.0, "matched_subtotal": 0.0,
                     "judged_subtotal": 0.0,
                     "caps_applied": [], "total": 0.0, "reconciles": False,
                     "delta_over_prior": "", "tasks_not_measured": [],
                     "reported_beside": [{"index": rb["index"], "value": None, "note": rb["note"]}
                                         for rb in rub.get("reported_beside") or []],
                     "measured_scope": ""},
    }
