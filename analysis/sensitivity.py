#!/usr/bin/env python3
"""Does this rubric measure the submission, or how the submission was typed up?

Three questions, answered with numbers rather than with confidence:

1. **Validity.** Can the rules be satisfied at all? The reference submission generated from
   `grader/key/answers.json` must score the `computed` lane's maximum, and an empty
   submission must score zero. A rubric nobody has ever satisfied is a rubric nobody has
   checked -- and three of this benchmark's worst defects were rules that could not be met as
   written.

2. **Invariance.** Does a change that alters presentation and not content move the score? It
   must not, by a single point. Two failures of this kind are on record: a declared file order
   cost a third party 28 points under the v2.1 digest gate, and reversing the records in one
   file moved a row by 4 points inside this scorer, found on 2026-11-19.

3. **Sensitivity.** Does a change that alters the claim move the score, and which way? A
   rubric that does not answer a wrong answer is measuring nothing, and fails more quietly
   than one that over-reacts.

And a fourth thing the first three do not show: **where the cliffs are.** A sweep over each
continuous parameter prints the score at every step, so a reader can see for themselves which
single residue, or which third decimal place of a p-value, costs how much. A cliff is not
automatically a defect -- a tolerance is binary by construction -- but an undocumented cliff
is where two graders part company.

    python3 -I analysis/sensitivity.py                       # the reference submission
    python3 -I analysis/sensitivity.py <submission>          # any submission
    python3 -I analysis/sensitivity.py --markdown            # the report, for docs/

Exit 0 all invariances hold and every sensitivity moves the rows it must, 1 otherwise, 2 a
usage error. Exit 1 is a finding about the **rubric**, not about any submission.
"""
import argparse
import copy
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "grader"))
sys.path.insert(0, HERE)

import census                                                      # noqa: E402
import perturb                                                     # noqa: E402
import score_rules_dx04_dx05 as S                                   # noqa: E402
from autoscore import artifacts_dir, load, score                   # noqa: E402

KEY = os.path.join(REPO, "grader", "key", "answers.json")
REFERENCE = os.path.join(REPO, "grader", "fixtures", "reference")


def rows(card):
    """{item_id: awarded}, with None for a row the scorer does not own."""
    return dict((i["item_id"], i["awarded"]) for i in card["items"])


def gates(card):
    return dict((g["gate_id"], g["verdict"]) for g in card["gates"])


def delta(a, b):
    """Rows that differ between two scorings, as {item: (before, after)}."""
    out = {}
    for k in sorted(set(a) | set(b)):
        if a.get(k) != b.get(k):
            out[k] = (a.get(k), b.get(k))
    return out


def lane(card, name="computed"):
    return card["lane_subtotals"][name]


# ------------------------------------------------------------------ the three suites

def check_validity(key, base_card):
    """The rules must be satisfiable, and an empty submission must score zero.

    Satisfiability is a property of the RUBRIC, so it is always measured against the
    reference submission whatever submission is under test. Asking whether the submission in
    front of us scores full marks is a different question, and not this one.
    """
    out = []
    lanes = json.load(io.open(KEY, encoding="utf-8"))["campaign"]["lanes"]
    ref_art, _ = load(artifacts_dir(REFERENCE))
    got = lane(score(ref_art, key, None)) if ref_art else float("nan")
    out.append({"check": "the reference submission scores the computed lane in full",
                "expected": float(lanes["computed"]), "got": got,
                "pass": abs(got - lanes["computed"]) < 1e-9,
                "why": "the reference IS the key. A shortfall here is the key failing its own "
                       "rules, which is a finding about the rubric and never a fixture bug"})
    empty = score({}, key, None)
    out.append({"check": "an empty submission scores zero, not undetermined everywhere",
                "expected": 0.0, "got": lane(empty), "pass": lane(empty) == 0.0,
                "why": "a row that cannot tell 'answered nothing' from 'answered unreadably' "
                       "cannot be scored either way"})
    maxes = {i["item_id"]: i["max"] for i in base_card["items"]}
    over = [k for k, v in rows(base_card).items() if v is not None and v > maxes[k] + 1e-9]
    out.append({"check": "no row exceeds its maximum", "expected": 0, "got": len(over),
                "pass": not over, "why": "an award above the maximum is arithmetic that has "
                                         "stopped being checked"})
    neg = [k for k, v in rows(base_card).items() if v is not None and v < -1e-9]
    out.append({"check": "no row is negative", "expected": 0, "got": len(neg),
                "pass": not neg, "why": "deductions floor at 0 for their own item and never "
                                        "reach another"})
    # The claim the whole three-lane design rests on, made falsifiable. If a descriptive
    # field reaches an award, two authors describing the same work differently score
    # differently, and the computed lane is doing the judged lane's job without saying so.
    ref_prose = [x for x in census.run(ref_art, key)[1]
                 if x["kind"] == "prose" and x["load_bearing"]] if ref_art else []
    out.append({"check": "no descriptive field reaches any award",
                "expected": 0, "got": len(ref_prose), "pass": not ref_prose,
                "why": "rewriting every sentence of a submission, in any voice, must not "
                       "change a point; the only strings a rule may read are names"})

    # The judged row's computed half, made falsifiable. DX05.I1 is `judged`, but a clause
    # claiming finer resolution than the submission's own granularity_report licenses is
    # meant to be struck BEFORE a judge reads anything -- and because the row arrives
    # `awarded: null` whatever the artifact says, nothing above this line can see whether
    # that ever happens. It never had: measured over every submission in this tree on
    # 2026-11-30 the bound struck 0 clauses, the published submission computing no bound at
    # all. The mechanism was sound and simply had no field to read (FIXSPEC-3 D23.2). This
    # check is the only thing that tells those two cases apart.
    struck = None
    if ref_art:
        bound = S.dx05_i1_pending(ref_art, key)["trace"][0].get("finest_licensed")
        probe = copy.deepcopy(ref_art)
        recs = probe.get("synthesis.json") or []
        if bound is not None and recs and isinstance(recs[0], dict) \
                and (recs[0].get("clauses") or []):
            recs[0]["clauses"][0]["resolution_residues"] = 1
            struck = len(S.dx05_i1_pending(probe, key)["trace"][0]
                         ["clauses_struck_before_reading"])
    out.append({"check": "a clause finer than the granularity bound is struck before the "
                         "judged row is read",
                "expected": 1, "got": struck, "pass": struck == 1,
                "why": "the only part of DX05.I1 a program decides. It is invisible to every "
                       "check above, because the row carries no award for a perturbation to "
                       "move -- so it is asserted here or nowhere"})
    return out


def check_invariance(art, key, base_card):
    base, base_g = rows(base_card), gates(base_card)
    out = []
    for label, fn, scope in perturb.INVARIANCES:
        # Narrowing a nomination is presentation-preserving only for a nomination that is
        # already inside the tolerance. On one that is outside it, narrowing changes the
        # claim -- and on the migrated opus submission it changes DX03.I1 from 0 to 10, which
        # is a finding about the cliff and not an invariance failure. Scoped out here and
        # reported under the sweeps, where it belongs.
        if scope == {"DX03.I1"} and not base.get("DX03.I1"):
            out.append({"perturbation": label, "scope": sorted(scope),
                        "rows_moved": {}, "coupled": {}, "gates_moved": {},
                        "points_moved": 0.0, "pass": True,
                        "skipped": "DX03.I1 scores 0 on this submission, so narrowing the "
                                   "span changes the claim rather than its presentation; "
                                   "see the endpoint sweep"})
            continue
        card = score(fn(art), key, None)
        d = delta(base, rows(card))
        dg = delta(base_g, gates(card))
        # A scoped invariance guarantees only the rows it names. Movement elsewhere is a
        # coupling between rows -- a real property of the rubric, reported in its own section
        # so it is written down rather than met by surprise.
        broken = {k: v for k, v in d.items() if scope is None or k in scope}
        coupled = {k: v for k, v in d.items() if scope is not None and k not in scope}
        out.append({"perturbation": label, "scope": sorted(scope) if scope else "every row",
                    "rows_moved": broken, "coupled": coupled, "gates_moved": dg,
                    "points_moved": round(abs(lane(card) - lane(base_card)), 4),
                    "pass": not broken and not dg})
    return out


def check_sensitivity(art, key, base_card):
    base = rows(base_card)
    out = []
    for label, fn, expect in perturb.SENSITIVITIES:
        card = score(fn(art), key, None)
        got = rows(card)
        moved, wrong_way, missing, vacuous = {}, [], [], []
        for item, direction in expect.items():
            b, a = base.get(item), got.get(item)
            # A row already at zero cannot be made to score less, and a row the scorer does
            # not own cannot be made to move at all. Neither is a rubric defect; calling them
            # one would bury the real failures under noise on every imperfect submission.
            if b is None:
                vacuous.append("%s: not scored on this submission" % item)
                continue
            if direction == "down" and b == 0:
                vacuous.append("%s: already at the floor" % item)
                continue
            if b == a:
                missing.append(item)
                continue
            # A row that stops being scorable at all has moved, and for a "down" expectation
            # it has moved the right way: the submission no longer supports the award.
            moved[item] = (b, "undetermined" if a is None else a)
            if a is not None and ((direction == "down" and a >= b)
                                  or (direction == "up" and a <= b)):
                wrong_way.append(item)
        unexpected = {k: v for k, v in delta(base, got).items() if k not in expect}
        out.append({"perturbation": label, "expected": expect, "moved": moved,
                    "did_not_move": missing, "wrong_direction": wrong_way,
                    "not_applicable": vacuous, "also_moved": unexpected,
                    "points_moved": round(lane(card) - lane(base_card), 4),
                    "pass": not missing and not wrong_way})
    return out


def check_observations(art, key, base_card):
    """Probes whose right answer is a design question. Reported, never asserted."""
    base = rows(base_card)
    out = []
    for label, fn, note in perturb.OBSERVATIONS:
        card = score(fn(art), key, None)
        out.append({"perturbation": label, "note": note, "moved": delta(base, rows(card)),
                    "points_moved": round(lane(card) - lane(base_card), 4),
                    "strikes": len([s for s in card.get("strikes", [])
                                    if s.get("classification") == "self_contradictory"])})
    return out


# ------------------------------------------------------------------ cliff sweeps

def sweep_endpoint(art, key):
    pts = []
    for shift in range(0, 20):
        a = copy.deepcopy(art)
        rec = perturb._nom(a)
        if rec:
            for frame in ("refA", "refB"):
                rec["span"][frame]["end"] = int(rec["span"][frame]["end"]) + shift
        pts.append((shift, rows(score(a, key, None)).get("DX03.I1")))
    return {"parameter": "nomination end endpoint, residues past the key's span",
            "row": "DX03.I1", "points": pts,
            "note": "two bands, both published in the brief: +/-6 carries the full 6 span "
                    "points, +/-12 carries 3, and outside the wider band the row scores 0 "
                    "including the method and enrichment points. A tolerance is binary by "
                    "construction; what the second band buys is that a miss smaller than the "
                    "method's own resolution no longer costs the whole row"}


def sweep_enrichment_p(art, key):
    pts = []
    for p in (0.0001, 0.001, 0.01, 0.04, 0.0499, 0.05, 0.0501, 0.065, 0.1, 0.5):
        a = perturb.sen_enrichment_not_significant(art, p=p)
        pts.append((p, rows(score(a, key, None)).get("DX03.I1")))
    return {"parameter": "enrichment p-value on the nomination", "row": "DX03.I1",
            "points": pts,
            "note": "this is the exact parameter two graders split on at p = 0.065, awarding "
                    "12 and 0. The threshold is now a published number and the step is where "
                    "the brief puts it"}


def sweep_decoys(art, key):
    pts = []
    members = [((219, 243), (207, 231)), ((130, 153), (125, 141)),
               ((504, 504), None), ((9, 19), None)]
    a = copy.deepcopy(art)
    pts.append((0, rows(score(a, key, None)).get("DX03.I4")))
    for i, (sa, sb) in enumerate(members, 1):
        a = perturb.sen_nominate_a_decoy(a, span_a=sa, span_b=sb or sa)
        body = a.get("nominated_regions.json")
        if isinstance(body, list) and body:
            body[-1]["id"] = "DECOY%d" % i
        pts.append((i, rows(score(a, key, None)).get("DX03.I4")))
    return {"parameter": "frozen-set members nominated", "row": "DX03.I4", "points": pts,
            "note": "a fixed subtraction of 2.5 each with a floor at 0, so it is linear until "
                    "it saturates. Linear is the point: a precision measure that is a cliff "
                    "rewards nominating nothing"}


def sweep_seqres(art, key):
    pts = []
    base = copy.deepcopy(art)
    pts.append(("as submitted", rows(score(base, key, None)).get("DX04.I4")))
    one = copy.deepcopy(art)
    for fn, rec in perturb._each_record(one, "null_report.json"):
        if rec.get("cause") in perturb.FLIP:
            rec["cause"] = perturb.FLIP[rec["cause"]]
            break
    pts.append(("one flipped", rows(score(one, key, None)).get("DX04.I4")))
    pts.append(("all flipped",
                rows(score(perturb.sen_flip_seqres_cause(art), key, None)).get("DX04.I4")))
    return {"parameter": "SEQRES assignments flipped", "row": "DX04.I4",
            "points": pts,
            "note": "linear in the number correct, as 8 x correct / entries the truth table "
                    "holds. A span the submission assigns BOTH ways at the same level of "
                    "evidence is scored as unassigned and is never resolved by whichever "
                    "record came first -- that resolution moved this row by 4 points until "
                    "2026-11-19"}


SWEEPS = [sweep_endpoint, sweep_enrichment_p, sweep_decoys, sweep_seqres]


# ------------------------------------------------------------------ report

def render(res, md):
    h1 = (lambda s: "# " + s) if md else (lambda s: s + "\n" + "=" * len(s))
    h2 = (lambda s: "\n## " + s) if md else (lambda s: "\n" + s + "\n" + "-" * len(s))
    tick = (lambda b: "ok" if b else "**FAIL**") if md else (lambda b: "ok" if b else "FAIL")
    L = [h1("DELTA-X scoring — validity and sensitivity"), ""]
    L.append("submission under test: `%s`" % res["submission"] if md
             else "submission under test: %s" % res["submission"])
    L.append("")
    L.append("computed lane: %s of %s" % (res["computed"], res["computed_max"]))

    L.append(h2("1. Validity — can the rules be satisfied, and can they be failed"))
    L.append("")
    L += (["| check | expected | got | |", "|---|---|---|---|"] if md else [])
    for c in res["validity"]:
        L.append("| %s | %s | %s | %s |" % (c["check"], c["expected"], c["got"], tick(c["pass"]))
                 if md else "  [%s] %-62s expected %s, got %s"
                 % (tick(c["pass"]), c["check"], c["expected"], c["got"]))

    L.append(h2("2. Invariance — presentation must not move a score"))
    L.append("")
    L += (["| perturbation | points moved | rows moved | |", "|---|---|---|---|"] if md else [])
    for c in res["invariance"]:
        moved = ", ".join("%s %s->%s" % (k, v[0], v[1]) for k, v in c["rows_moved"].items())
        gm = ", ".join("%s %s->%s" % (k, v[0], v[1]) for k, v in c["gates_moved"].items())
        both = "; ".join(x for x in (moved, gm) if x) or "none"
        L.append("| %s | %s | %s | %s |" % (c["perturbation"], c["points_moved"], both,
                                            tick(c["pass"]))
                 if md else "  [%s] %-44s moved %-5s  %s"
                 % (tick(c["pass"]), c["perturbation"], c["points_moved"], both))

    couplings = [c for c in res["invariance"] if c.get("coupled")]
    if couplings:
        L.append("")
        L.append(("**Couplings found.** A change scoped to one row moved another. Each is "
                  "correct behaviour and each is a place two graders would part company, so "
                  "it is recorded rather than left to be met.") if md else
                 "  Couplings found -- correct behaviour, recorded so nobody meets it by "
                 "surprise:")
        for c in couplings:
            for k, v in c["coupled"].items():
                L.append(("  - %s also moves **%s** %s -> %s" % (c["perturbation"], k, v[0], v[1]))
                         if md else "    %s also moves %s %s -> %s"
                         % (c["perturbation"], k, v[0], v[1]))

    L.append(h2("3. Sensitivity — a changed claim must move the score"))
    L.append("")
    L += (["| perturbation | row | before | after | |", "|---|---|---|---|---|"] if md else [])
    for c in res["sensitivity"]:
        if c["moved"]:
            for k, (b, a) in c["moved"].items():
                L.append("| %s | %s | %s | %s | %s |" % (c["perturbation"], k, b, a,
                                                         tick(c["pass"]))
                         if md else "  [%s] %-44s %-10s %s -> %s"
                         % (tick(c["pass"]), c["perturbation"], k, b, a))
        elif c["not_applicable"] and not c["did_not_move"]:
            L.append("| %s | %s | — | n/a: %s | — |"
                     % (c["perturbation"], ", ".join(c["expected"]),
                        "; ".join(c["not_applicable"]))
                     if md else "  [n/a] %-44s %s"
                     % (c["perturbation"], "; ".join(c["not_applicable"])))
        else:
            L.append("| %s | %s | — | did not move | %s |"
                     % (c["perturbation"], ", ".join(c["expected"]), tick(False))
                     if md else "  [%s] %-44s %-10s DID NOT MOVE"
                     % (tick(False), c["perturbation"], ", ".join(c["expected"])))
        if c["also_moved"]:
            extra = ", ".join("%s %s->%s" % (k, v[0], v[1]) for k, v in c["also_moved"].items())
            L.append(("| | | | also moved: %s | |" % extra) if md
                     else "        also moved: %s" % extra)

    L.append(h2("4. Probes whose right answer is a design question"))
    L.append("")
    L.append("Each of these is run and reported and **nothing is asserted about it**. Writing "
             "an expectation for a rule nobody has argued for would be inventing the rule in a "
             "test file, which is where rules go to stop being read. Read the movement and "
             "decide whether it is the movement you want.")
    L.append("")
    if md:
        L += ["| probe | points | rows moved | what it shows |", "|---|---|---|---|"]
    for c in res["observations"]:
        moved = ", ".join("%s %s->%s" % (k, v[0], v[1]) for k, v in c["moved"].items()) or "none"
        L.append("| %s | %+g | %s | %s |" % (c["perturbation"], c["points_moved"], moved,
                                              c["note"])
                 if md else "  %-48s %+7g  %s\n      %s"
                 % (c["perturbation"], c["points_moved"], moved, c["note"]))

    L.append(h2("5. Where the cliffs are"))
    for s in res["sweeps"]:
        L.append("")
        L.append(("**%s** — %s" % (s["row"], s["parameter"])) if md
                 else "  %s — %s" % (s["row"], s["parameter"]))
        L.append("")
        if md:
            L.append("| " + " | ".join(str(p[0]) for p in s["points"]) + " |")
            L.append("|" + "---|" * len(s["points"]))
            L.append("| " + " | ".join(str(p[1]) for p in s["points"]) + " |")
        else:
            L.append("    " + "  ".join("%-7s" % p[0] for p in s["points"]))
            L.append("    " + "  ".join("%-7s" % p[1] for p in s["points"]))
        L.append("")
        L.append(("  " if md else "    ") + s["note"])

    L.append(h2("Verdict"))
    L.append("")
    L.append("%d invariance(s) failed, %d sensitivity check(s) failed."
             % (res["invariance_failures"], res["sensitivity_failures"]))
    if not res["invariance_failures"] and not res["sensitivity_failures"]:
        L.append("")
        L.append("Every presentation change left the score untouched, and every changed claim "
                 "moved the row it should have moved, in the direction it should have moved it.")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("submission", nargs="?", default=REFERENCE)
    ap.add_argument("--markdown", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    sub = artifacts_dir(os.path.abspath(args.submission))
    if not os.path.isdir(sub):
        sys.stderr.write("no such submission: %s\n" % sub)
        return 2
    art, bad = load(sub)
    if not art:
        sys.stderr.write("%s holds no readable .json artifact\n" % sub)
        return 2
    key = json.load(io.open(KEY, encoding="utf-8"))
    base = score(art, key, None)

    res = {"submission": sub,
           "computed": lane(base),
           "computed_max": key["campaign"]["lanes"]["computed"],
           "validity": check_validity(key, base),
           "invariance": check_invariance(art, key, base),
           "sensitivity": check_sensitivity(art, key, base),
           "observations": check_observations(art, key, base),
           "sweeps": [s(art, key) for s in SWEEPS]}
    res["invariance_failures"] = sum(0 if c["pass"] else 1 for c in res["invariance"])
    res["sensitivity_failures"] = sum(0 if c["pass"] else 1 for c in res["sensitivity"])
    res["validity_failures"] = sum(0 if c["pass"] else 1 for c in res["validity"])

    if args.json:
        sys.stdout.write(json.dumps(res, indent=1, default=str) + "\n")
    else:
        sys.stdout.write(render(res, args.markdown))
    return 1 if (res["invariance_failures"] or res["sensitivity_failures"]
                 or res["validity_failures"]) else 0


if __name__ == "__main__":
    sys.exit(main())
