#!/usr/bin/env python3
"""Does this submission have the shape the briefs asked for?

**This file and `typed.py` are the only grader-side code an evaluated agent may run**, and
shipping them to the agent is deliberate. They read the submission and the schema tables
below and nothing else: no key, no answers, no point values, no award rule, no frozen
threshold. The question they answer is "is this file shaped the way the brief asked", and
they cannot answer any other.

A benchmark that scores a formatting slip as a scientific failure is measuring
serialisation. That has happened, to a third party, at a cost of 28 points, on nothing more
than how a list was ordered in a file. An agent that can check its own shapes before handing
in cannot lose points that way, and the capability under test is not JSON.

    python3 -I validate_submission.py <submission>

Exit 0 nothing to report, 1 findings printed as JSON, 2 a usage error. A finding is never a
score and this file cannot produce one.
"""
import io
import json
import os
import sys

# Run by path under `python3 -I` from any working directory, which on 3.11+ leaves the
# script's own directory off sys.path. Put it back so `typed` resolves -- including when
# this file and typed.py have been staged side by side into a run directory, which is how
# an evaluated agent gets them.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from typed import get, integer, num, one_of, records, text         # noqa: E402


# filename -> (required typed field path, checker name). Checked by --validate only; this
# table is the briefs' section 3 restated in one place, and the briefs govern.
SCHEMA = {
    "hypotheses.json": [("id", "text"), ("statement", "text")],
    "axis_declaration.json": [("id", "text"), ("role", "text"), ("name", "text")],
    "method_plan.json": [("id", "text"), ("tool", "text"),
                         ("null.kind", "text"),
                         ("adequacy_check.threshold", "num"),
                         ("adequacy_check.inputs_used", "list"),
                         ("abandon_condition.threshold", "num")],
    "nominated_regions.json": [("id", "text"), ("rank", "int"), ("span.refA.start", "int"),
                               ("span.refA.end", "int"), ("span.refB.start", "int"),
                               ("span.refB.end", "int"), ("methods", "list"),
                               ("enrichment.p_value", "num")],
    "method_sensitivity.json": [("id", "text"), ("unstable_positions_refA", "list")],
    "granularity_report.json": [("id", "text"),
                                ("finest_significant_window_residues", "int"),
                                ("single_position_separable", "bool")],
    "segment_properties.json": [("id", "text"), ("property_role", "text"),
                                ("verdict", "text"), ("dispersion_verdict", "text"),
                                ("distribution.subfamily_A.dispersion", "num"),
                                ("distribution.subfamily_B.dispersion", "num")],
    "region_nominations.json": [("id", "text"), ("statistic.family", "text"),
                                ("statistic.value", "num"),
                                ("substrate_distance_angstrom", "num")],
    "rejected_candidates.json": [("id", "text"), ("exclusion.value", "num"),
                                 ("exclusion.units", "text")],
    "null_report.json": [("id", "text")],
    "prediction_validity.json": [("id", "text"), ("transfers", "bool")],
    "polarity.json": [("id", "text"), ("derived_state_carried_by", "text")],
    "negative_results.json": [("id", "text"), ("statistic_value", "num"),
                              ("execution_cite", "text")],
    "synthesis.json": [("id", "text"), ("mechanism_statement", "text")],
}

ENUMS = {
    ("axis_declaration.json", "role"): ("scored_axis", "scoped_out"),
    ("segment_properties.json", "verdict"):
        ("A_greater", "B_greater", "does_not_differ", "undetermined"),
    ("segment_properties.json", "dispersion_verdict"):
        ("A_greater", "B_greater", "does_not_differ", "undetermined"),
    ("polarity.json", "derived_state_carried_by"):
        ("subfamily_A", "subfamily_B", "unresolved"),
    ("region_nominations.json", "statistic.family"):
        ("per_residue_deviation", "order_disorder", "occlusion", "interface_geometry",
         "conservation_mapped", "other"),
}

CHECK = {"text": lambda v: text(v) is not None,
         "num": lambda v: num(v) is not None,
         "int": lambda v: integer(v) is not None,
         "bool": lambda v: isinstance(v, bool),
         "list": lambda v: isinstance(v, list)}


def artifacts_dir(path):
    """Accept either a collected submission or the artifacts directory itself."""
    inner = os.path.join(path, "artifacts")
    return inner if os.path.isdir(inner) else path


def load(path):
    """Every .json artifact, parsed. An unparseable file is recorded, not raised."""
    d, bad = {}, {}
    for name in sorted(os.listdir(path)):
        if not name.endswith(".json"):
            continue
        try:
            d[name] = json.load(io.open(os.path.join(path, name), encoding="utf-8"))
        except Exception as e:                                     # noqa: BLE001
            bad[name] = str(e)
    return d, bad


UNIQUE_RANK = ("nominated_regions.json", "rank", 1)


def _check_ranks(art):
    """Cross-record: ranks must be distinct, and exactly one record must carry rank 1.

    A per-record pass cannot see this. A submission told it is clean while the scored row
    cannot locate the nomination it reads has been told something untrue, which is worse
    than no validator at all.
    """
    name, field, scored = UNIQUE_RANK
    recs = records(art.get(name)) if name in art else []
    if not recs:
        return []
    seen = [r for r in (integer(x.get(field)) for x in recs) if r is not None]
    out = []
    dupes = sorted({r for r in seen if seen.count(r) > 1})
    if dupes:
        out.append({"file": name, "severity": "fatal", "field": field,
                    "finding": "`%s` must be distinct across records; repeated: %s"
                               % (field, dupes)})
    if seen.count(scored) != 1:
        out.append({"file": name, "severity": "fatal", "field": field,
                    "finding": "exactly one record must carry `%s: %d`; found %d"
                               % (field, scored, seen.count(scored))})
    return out


def validate(art, bad):
    findings = []
    for name, err in sorted(bad.items()):
        findings.append({"file": name, "severity": "fatal", "finding": "unparseable: %s" % err})
    for name, fields in sorted(SCHEMA.items()):
        if name not in art:
            continue
        recs = records(art[name])
        if not recs:
            findings.append({"file": name, "severity": "fatal",
                             "finding": "not a top-level array of records"})
            continue
        for i, rec in enumerate(recs):
            for dotted, kind in fields:
                v = get(rec, *dotted.split("."))
                if v is None and kind != "bool":
                    findings.append({"file": name, "record": text(rec.get("id")) or "#%d" % i,
                                     "field": dotted, "severity": "absent",
                                     "finding": "required typed field is absent"})
                elif not CHECK[kind](v):
                    findings.append({"file": name, "record": text(rec.get("id")) or "#%d" % i,
                                     "field": dotted, "severity": "mistyped",
                                     "finding": "expected %s, read as absent" % kind})
            for (fname, fld), allowed in ENUMS.items():
                if fname != name:
                    continue
                v = get(rec, *fld.split("."))
                if v is not None and one_of(v, allowed) is None:
                    findings.append({"file": name, "record": text(rec.get("id")) or "#%d" % i,
                                     "field": fld, "severity": "mistyped",
                                     "finding": "not one of %s" % (allowed,)})
    findings.extend(_check_ranks(art))
    return findings


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.stderr.write(__doc__)
        return 2
    sub = artifacts_dir(os.path.abspath(args[0]))
    if not os.path.isdir(sub):
        sys.stderr.write("no such submission directory: %s\n" % sub)
        return 2
    art, bad = load(sub)
    if not art:
        sys.stderr.write("%s holds no readable .json artifact\n" % sub)
        return 2
    findings = validate(art, bad)
    sys.stdout.write(json.dumps(
        {"schema": "delta-x-v2.2/validation/1", "submission": sub,
         "artifacts_read": len(art), "findings": findings,
         "note": "severity `absent` and `mistyped` are both read as absent when scoring. "
                 "This check reads no key and no point values, and is not a score."},
        indent=1) + "\n")
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
