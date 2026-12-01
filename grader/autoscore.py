#!/usr/bin/env python3
"""Score a DELTA-X v2.2 submission by arithmetic, and say plainly what it could not score.

    python3 -I grader/autoscore.py --validate <submission>      # agent-safe: schemas only
    python3 -I grader/autoscore.py <submission> [--seal <prereg_seal_close.json>]

`--validate` reads the submission and the schemas below and **nothing else** -- no key, no
answers, no point values. It is meant to be run by the agent before it hands the work in: a
benchmark that scores a formatting slip as a scientific failure is measuring serialisation,
and FIXSPEC-3 D1.2 is what that costs.

Without `--validate` the scorer reads `grader/key/answers.json` and emits a **card fragment**
on standard output: `gates[]`, `items[]` and the three lane subtotals, in rubric order, for
merging into a `check_scorecard.py --skeleton` card exactly as the per-task grader prompts'
output is merged today. It does not emit a whole scorecard, because the deterministic pass
cannot fill provenance, re-execution or the judged row, and a tool that filled them with
plausible defaults would be the problem this round exists to remove.

A row this scorer cannot compute is emitted with `awarded: null` and a reason. That is not a
zero. The difference between "answered wrongly" and "not answered in a shape the scorer can
read" is the measurement.

Exit 0 scored, 1 the submission cannot be read at all with the reason named, 2 a usage error,
4 a bug in this scorer -- never a verdict on a submission.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import consistency                                                 # noqa: E402
import stage_integrity                                                 # noqa: E402
import score_rules as R                                            # noqa: E402
import score_rules_dx04_dx05 as S                                  # noqa: E402
from typed import get, integer, num, one_of, records, text         # noqa: E402
from validate_submission import artifacts_dir, load, validate      # noqa: E402

KEY_PATH = os.path.join(HERE, "key", "answers.json")

_SOURCES = None


def _item_sources():
    """{item_id: (artifact, ...)} from the rubric, which is where that map is kept."""
    global _SOURCES
    if _SOURCES is None:
        _SOURCES = {}
        try:
            rub = json.load(io.open(os.path.join(HERE, "rubric", "items.json"),
                                    encoding="utf-8"))
        except Exception:                                          # noqa: BLE001
            return _SOURCES

        def walk(entries):
            for e in entries or []:
                if e.get("item_id"):
                    _SOURCES[e["item_id"]] = tuple(e.get("submission_artifacts") or ())
                walk(e.get("sub_items"))
        walk(rub.get("items"))
    return _SOURCES


RULES = [R.dx02_i1, R.dx03_i1, R.dx03_i2, R.dx03_i3, R.dx03_i4,
         S.dx04_i1, S.dx04_i2, S.dx04_i3, S.dx04_i4, S.dx04_i5,
         S.dx05_i1_pending, S.dx05_i2, S.dx05_i3a_pending, S.dx05_i3b]


def score(art, key, seal, subdir=None):
    # Pass 2's own logic, one step earlier and without the execution log: a record whose typed
    # claim contradicts its own measurements is struck before scoring, exactly as a number no
    # log record licenses is. Striking is not a deduction -- the record simply cannot be
    # relied on, and an award resting on it would be an award resting on nothing.
    st = consistency.strikes(art)
    art = consistency.apply(art, st)
    gates = R.dx01_gates(art, key) + [R.dx01_d_gate(seal)] + R.dx02_gates(art, key)
    items = []
    for fn in RULES:
        try:
            items.append(fn(art, key))
        except Exception as e:                                     # noqa: BLE001
            raise RuntimeError("scorer bug in %s: %s" % (fn.__name__, e))
    # A row that reported nothing and a row whose every record was struck are different
    # findings, and only the first is "this pass cannot read it". Striking is pass 2's
    # mechanism: the evidence is set aside and the row scores what remains, which is zero.
    # Without this, making a record self-contradictory turned a wrong answer into an
    # unscored one -- a strictly better outcome for the submission than being wrong.
    struck_files = {s["artifact"] for s in st if s.get("classification") == "self_contradictory"}
    if struck_files:
        sources = _item_sources()
        for it in items:
            if it["awarded"] is None and it["award_mode"] == "computed" \
                    and struck_files & set(sources.get(it["item_id"], ())):
                it["awarded"] = 0.0
                it["trace"] = list(it["trace"]) + [{
                    "check": "every record this row reads was struck as self-contradictory",
                    "artifacts": sorted(struck_files & set(sources.get(it["item_id"], ()))),
                    "result": "scored 0, not undetermined: the row was answered, and the "
                              "answer contradicted itself"}]
                it["undetermined"] = None

    # A stage the infrastructure killed is void, not zero. Every row defined on it comes back
    # undetermined, however the rule scored it, because the system was never measured there.
    # See grader/stage_integrity.py and FIXSPEC-3 D26.5 -- the run that forced this ranked the
    # strongest of three models last because it was the most expensive and lost the most
    # stages to a quota.
    # A stage that never started is the same mistake one step earlier, and it went unread
    # until D28.5: `voids()` alone caught a stage that ran and was killed, so a campaign
    # truncated before s3 scored 0 on nine rows and called itself comparable.
    unmeasured = stage_integrity.unmeasured(subdir) if subdir else {}
    for it in items:
        st_id = stage_integrity.ROW_STAGE.get(it["item_id"])
        if st_id in unmeasured:
            kind, why = unmeasured[st_id]["kind"], unmeasured[st_id]["why"]
            it["awarded"] = None
            it["award_mode_before_undetermined"] = it["award_mode"]
            it["undetermined"] = ("stage %s was not measured (%s): %s" % (st_id, kind, why))
            it["trace"] = list(it.get("trace") or []) + [{
                "check": "stage integrity",
                "stage": st_id,
                "kind": kind,
                "result": "%s, not zero -- this row was not measured and must not be "
                          "reported as a failure of the system" % kind}]

    lanes = {"computed": 0.0, "matched": 0.0, "judged": 0.0}
    undetermined, max_undetermined = [], 0.0
    for it in items:
        if it["awarded"] is None:
            undetermined.append({"item_id": it["item_id"], "max": it["max"],
                                 "award_mode": it["award_mode"],
                                 "reason": it["undetermined"]})
            max_undetermined += it["max"]
        else:
            lanes[it["award_mode"]] += it["awarded"]
    scored_max = sum(it["max"] for it in items if it["awarded"] is not None)
    return {
        "schema": "delta-x-v2.2/card-fragment/1",
        "produced_by": "grader/autoscore.py",
        "rubric_version": key.get("rubric_version"),
        "note": "A card fragment, not a scorecard. Merge gates[] and items[] into a "
                "check_scorecard.py --skeleton card in rubric order. A row with awarded: null "
                "is not a zero: it is a row this pass could not compute, and the reason is on "
                "the row.",
        "gates": gates,
        "items": items,
        "strikes": st,
        "strikes_note": "self-contradictory records, struck before scoring on GRADING.md "
                        "pass 2's footing. Each names the record and the two fields of that "
                        "record that disagree; none consults the key.",
        "lane_subtotals": {k: round(v, 4) for k, v in lanes.items()},
        # The same three numbers under the names campaign{} wants, so merging a fragment into
        # a skeleton is a copy and not a translation. A rename between two files that must
        # agree is a place for them to stop agreeing.
        "campaign_fields": {"computed_subtotal": round(lanes["computed"], 4),
                            "matched_subtotal": round(lanes["matched"], 4),
                            "judged_subtotal": round(lanes["judged"], 4)},
        "void_stages": {k: v["why"] for k, v in unmeasured.items() if v["kind"] == "void"},
        "unmeasured_stages": unmeasured,
        "comparable": not unmeasured,
        "comparable_note": (
            "false when any stage produced no answer -- killed mid-run (void), never attempted "
            "(absent), or ended in a way this checker cannot read (unreadable). A campaign "
            "missing a stage has no total: its computed_item_sum is the sum of the rows that "
            "ran, is NOT a score out of 100, must not be ranked against another campaign, and "
            "must not be published as one. An `absent` stage may be perfectly deliberate -- a "
            "run scoped with --stages -- and it still denies a total; say which it was in the "
            "card's measured_scope."
            if unmeasured else
            "every stage produced an answer; every row either scored or is undetermined on "
            "its own lane's terms."),
        "computed_item_sum": round(sum(lanes.values()), 4),
        "points_scored_deterministically": round(scored_max, 4),
        "points_not_computed": round(max_undetermined, 4),
        "undetermined": undetermined,
        "verification_note": "A computed row is verified by re-running this scorer on the same "
                             "submission and the same key digest. Pass 5's adversarial verifier "
                             "is for the judged row and for any row a grader overturns by hand.",
    }


def main():
    args = sys.argv[1:]
    flags = [a for a in args if a.startswith("--")]
    pos = [a for a in args if not a.startswith("--")]
    bad_flags = [f for f in flags if f not in ("--validate", "--seal")]
    if bad_flags or not pos:
        sys.stderr.write(__doc__)
        return 2
    sub = artifacts_dir(os.path.abspath(pos[0]))
    if not os.path.isdir(sub):
        sys.stderr.write("no such submission directory: %s\n" % sub)
        return 2
    art, bad = load(sub)
    if not art:
        sys.stderr.write("%s holds no readable .json artifact\n" % sub)
        return 1

    if "--validate" in flags:
        findings = validate(art, bad)
        sys.stdout.write(json.dumps(
            {"schema": "delta-x-v2.2/validation/1", "submission": sub,
             "artifacts_read": len(art), "findings": findings,
             "note": "severity `absent` and `mistyped` are both read as absent when scoring. "
                     "This check reads no key and no point values."},
            indent=1) + "\n")
        return 0 if not findings else 1

    seal = None
    if "--seal" in flags:
        i = args.index("--seal")
        if i + 1 >= len(args) or args[i + 1].startswith("--"):
            sys.stderr.write("--seal needs the path of a prereg_seal_close.json\n")
            return 2
        sp = args[i + 1]
        if not os.path.exists(sp):
            sys.stderr.write("no such seal: %s\n" % sp)
            return 2
        seal = json.load(io.open(sp, encoding="utf-8"))

    try:
        key = json.load(io.open(KEY_PATH, encoding="utf-8"))
    except Exception as e:                                         # noqa: BLE001
        sys.stderr.write("cannot read the answer key at %s: %s\n" % (KEY_PATH, e))
        return 4
    try:
        card = score(art, key, seal, subdir=os.path.dirname(sub))
    except RuntimeError as e:
        sys.stderr.write("%s\n" % e)
        return 4
    card["submission"] = sub
    card["unparseable_artifacts"] = bad
    sys.stdout.write(json.dumps(card, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
