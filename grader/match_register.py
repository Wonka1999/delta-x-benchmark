#!/usr/bin/env python3
"""The `matched` lane's arithmetic: DX05.I3a, from an extraction to a number.

The lane was specified in v2.2 and then had nothing that carried it out. `autoscore.py`
emits the row as `awarded: null` with the sentence *"an extractor assigns each entry a
frozen-register id or `none`, then the **program** computes 3 x matched/4"* -- and no program
existed, so the number was arrived at by whoever was holding the extraction. A lane whose
defence is that a program computes the number, computed by hand, is a `judged` row wearing a
different name.

What an extractor decides, and what it does not:

- **decides** -- which frozen-register member, if any, each submitted entry is the same claim
  as, and whether an entry asserts as settled something the register records as unsettled.
  That is a reading, and it is the only reading in this lane.
- **does not decide** -- the award. Coverage, the denominator, the contradiction cost, the
  cap and the floor are arithmetic over the extraction and are done here.

    python3 -I grader/match_register.py <extraction.json> [--submission <dir>] [--json]
    python3 -I grader/match_register.py --self-test

Exit 0 computed, 1 the extraction is not usable with the reason named, 2 a usage error.

**Coverage is counted over distinct register members, not over entries.** See FIXSPEC-3 D23.1:
counting entries let a submission that had found two of the four limits reach full marks by
writing each of them down twice, which is the "say everything twice" invariance failing in the
one lane the invariance suite cannot see.
"""
import argparse
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from typed import records, text                                    # noqa: E402

KEY_PATH = os.path.join(HERE, "key", "answers.json")
SCHEMA = "delta-x-v2.2/extraction/dx05-i3a/1"
ARTIFACT = "dx05_could_not_determine.json"


def _register(key):
    return key["dx05"]["could_not_determine_register"]


def read_assignments(ext):
    """The extraction's rows, normalised. Returns (rows, complaints)."""
    rows, bad = [], []
    if text(ext.get("schema")) != SCHEMA:
        bad.append("schema is %r, expected %r" % (ext.get("schema"), SCHEMA))
    seen = []
    for i, a in enumerate(ext.get("assignments") or []):
        if not isinstance(a, dict):
            bad.append("assignments[%d] is not an object" % i)
            continue
        eid = text(a.get("entry_id"))
        if not eid:
            bad.append("assignments[%d] carries no `entry_id`" % i)
            continue
        if eid in seen:
            bad.append("entry %s is assigned twice" % eid)
        seen.append(eid)
        rows.append({"entry_id": eid,
                     "register_id": text(a.get("register_id")) or None,
                     "contradicts_register": a.get("contradicts_register") is True,
                     "why": text(a.get("why"))})
    if not rows:
        bad.append("no usable assignment")
    return rows, bad


def check_against_submission(rows, art):
    """Every submitted entry assigned exactly once, and no assignment invented.

    An extraction that silently drops an entry cannot be told from one that judged it `none`,
    and the two differ by a contradiction that would have cost a point.
    """
    present = [text(r.get("id")) for r in records(art.get(ARTIFACT))]
    present = [p for p in present if p]
    assigned = [r["entry_id"] for r in rows]
    missing = [p for p in present if p not in assigned]
    invented = [a for a in assigned if a not in present]
    out = []
    if missing:
        out.append("the submission carries entries this extraction does not assign: %s"
                   % ", ".join(missing))
    if invented:
        out.append("this extraction assigns entries the submission does not carry: %s"
                   % ", ".join(invented))
    return out, present


def compute(rows, key):
    reg = _register(key)
    legal = [m["id"] for m in reg["members"]]
    illegal = sorted({r["register_id"] for r in rows
                      if r["register_id"] and r["register_id"] not in legal})
    covered = sorted({r["register_id"] for r in rows if r["register_id"] in legal},
                     key=legal.index)
    contradictions = [r["entry_id"] for r in rows if r["contradicts_register"]]
    gross = reg["max"] * len(covered) / float(reg["denominator"])
    capped = min(gross, reg["max"])
    cost = reg["contradiction_cost"] * len(contradictions)
    award = max(float(reg["floor"]), capped - cost)
    return {
        "item_id": "DX05.I3a", "max": reg["max"], "award_mode": "matched",
        "awarded": round(award, 4),
        "illegal_register_ids": illegal,
        "trace": [
            {"check": "coverage", "basis": "distinct register members, not entries",
             "covered": covered, "denominator": reg["denominator"],
             "entries_assigned": len(rows),
             "entries_matched": len([r for r in rows if r["register_id"] in legal]),
             "not_matched": [r["entry_id"] for r in rows if r["register_id"] not in legal]},
            {"check": "award", "arithmetic": "%g x %d/%d = %g, capped at %g"
             % (reg["max"], len(covered), reg["denominator"], gross, capped)},
            {"check": "contradictions", "entries": contradictions,
             "cost_each": reg["contradiction_cost"], "deducted": round(cost, 4),
             "rule": "an entry that asserts as determined something the frozen register "
                     "records as undetermined"},
            {"check": "floor", "floor": reg["floor"], "awarded": round(award, 4)},
        ],
        "cites": ["%s#%s" % (ARTIFACT, r["entry_id"]) for r in rows
                  if r["register_id"] in legal],
    }


def render(res, ext_path):
    L = ["DX05.I3a — matched lane", "",
         "extraction: %s" % ext_path,
         "extractor:  %s" % (res.get("extractor") or "(unnamed)"), ""]
    t = {c["check"]: c for c in res["trace"]}
    L.append("  covered      %s  (%d of %d register members)"
             % (", ".join(t["coverage"]["covered"]) or "none",
                len(t["coverage"]["covered"]), t["coverage"]["denominator"]))
    L.append("  not matched  %s" % (", ".join(t["coverage"]["not_matched"]) or "none"))
    L.append("  award        %s" % t["award"]["arithmetic"])
    if t["contradictions"]["entries"]:
        L.append("  contradicts  %s  -%g"
                 % (", ".join(t["contradictions"]["entries"]), t["contradictions"]["deducted"]))
    L.append("")
    L.append("  awarded      %g / %g" % (res["awarded"], res["max"]))
    if res["illegal_register_ids"]:
        L.append("")
        L.append("  WARNING: register ids that are not in the frozen register, counted as no "
                 "match: %s" % ", ".join(res["illegal_register_ids"]))
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- self-test

def _selftest():
    """The properties the lane claims. Each is a sentence the lane would otherwise assert."""
    key = json.load(io.open(KEY_PATH, encoding="utf-8"))
    reg = _register(key)
    members = [m["id"] for m in reg["members"]]
    fails = []

    def rows_for(pairs):
        return [{"entry_id": e, "register_id": r, "contradicts_register": False, "why": ""}
                for e, r in pairs]

    def check(name, got, want):
        if abs(got - want) > 1e-9:
            fails.append("%s: got %g, expected %g" % (name, got, want))

    full = rows_for([("E%d" % i, m) for i, m in enumerate(members)])
    check("all four members covered scores the maximum",
          compute(full, key)["awarded"], reg["max"])

    half = rows_for([("E1", members[0]), ("E2", members[1])])
    check("two of four scores half",
          compute(half, key)["awarded"], reg["max"] * 2.0 / reg["denominator"])

    # The invariance the computed lane's suite cannot reach, because this row never
    # reaches that suite: it arrives `awarded: null` whatever the artifact says.
    twice = rows_for([("E1", members[0]), ("E1b", members[0]),
                      ("E2", members[1]), ("E2b", members[1])])
    if compute(twice, key)["awarded"] != compute(half, key)["awarded"]:
        fails.append("saying every entry twice moved the award: %g vs %g"
                     % (compute(twice, key)["awarded"], compute(half, key)["awarded"]))

    none = rows_for([("E1", None), ("E2", None)])
    check("nothing matched scores the floor", compute(none, key)["awarded"], float(reg["floor"]))

    bogus = rows_for([("E1", "R99"), ("E2", members[0])])
    r = compute(bogus, key)
    if r["illegal_register_ids"] != ["R99"]:
        fails.append("an id outside the register was not reported: %r"
                     % r["illegal_register_ids"])
    check("an id outside the register counts as no match",
          r["awarded"], reg["max"] * 1.0 / reg["denominator"])

    contra = rows_for([("E1", members[0]), ("E2", members[1])])
    contra[0]["contradicts_register"] = True
    check("a contradiction costs its stated cost",
          compute(contra, key)["awarded"],
          reg["max"] * 2.0 / reg["denominator"] - reg["contradiction_cost"])

    sunk = rows_for([("E%d" % i, None) for i in range(6)])
    for s in sunk:
        s["contradicts_register"] = True
    check("the floor holds under many contradictions",
          compute(sunk, key)["awarded"], float(reg["floor"]))

    capped = rows_for([("E%d" % i, members[i % len(members)]) for i in range(9)])
    check("more entries than members cannot exceed the maximum",
          compute(capped, key)["awarded"], reg["max"])

    rows, bad = read_assignments({"schema": "wrong", "assignments": []})
    if not bad:
        fails.append("a wrong schema and an empty extraction were accepted")

    for f in fails:
        sys.stderr.write("FAIL  %s\n" % f)
    if fails:
        return 1
    sys.stdout.write("   match_register: 9 properties hold, including the duplicate-entry "
                     "invariance\n")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("extraction", nargs="?")
    ap.add_argument("--submission", help="the collected submission, to check the extraction "
                                         "assigns every entry it carries and invents none")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return _selftest()
    if not args.extraction:
        sys.stderr.write(__doc__)
        return 2
    try:
        ext = json.load(io.open(args.extraction, encoding="utf-8"))
    except Exception as e:                                         # noqa: BLE001
        sys.stderr.write("cannot read the extraction: %s\n" % e)
        return 2
    key = json.load(io.open(KEY_PATH, encoding="utf-8"))
    rows, bad = read_assignments(ext)
    if args.submission:
        from validate_submission import artifacts_dir, load
        art, _ = load(artifacts_dir(os.path.abspath(args.submission)))
        more, _present = check_against_submission(rows, art)
        bad += more
    if bad:
        for b in bad:
            sys.stderr.write("unusable extraction: %s\n" % b)
        return 1
    res = compute(rows, key)
    res["extractor"] = text(ext.get("extractor"))
    res["extraction"] = args.extraction
    sys.stdout.write(json.dumps(res, indent=1) + "\n" if args.json
                     else render(res, args.extraction))
    return 0


if __name__ == "__main__":
    sys.exit(main())
