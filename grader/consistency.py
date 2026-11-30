#!/usr/bin/env python3
"""Does the submission agree with itself?

The numeric census (`analysis/census.py`) found that of 114 numbers in a complete submission,
**28 reach an award by value and 86 do not**. The second group is not idle: the briefs demand
every one of them and a human reader uses them. But a scorer that reads a `verdict` enum and
never looks at the numbers underneath it is scoring a *label*, and a label is free to write.

The fix is not to compare those numbers against the key. That would turn a derivation
benchmark into a lookup, and the whole design is that naming the answer is worth zero. The
fix is to check the submission against **itself**: a record whose typed claim contradicts its
own measurements cannot support an award, whatever the claim says.

This reuses a mechanism the rubric already has and already documents. `GRADING.md` pass 2
strikes a number no `execution_log.json` record licenses, *before scoring, right or wrong*.
A self-contradictory record is struck on exactly that footing and for the same reason: it is
evidence that cannot be relied on, and striking it is not a deduction.

Every check here reads one record and nothing else. None of them consults `KEY.md`,
`answers.json`, or any other record. That is what makes them safe to state in the briefs --
"your numbers must agree with your own verdict" discloses nothing about what the numbers are.
"""
from typed import get, num, one_of, records, text

PLAUSIBLE_ANGSTROM = (0.0, 200.0)


def _strike(fid, rid, rule, detail):
    # `reason` is the field SCORECARD.md fixes for a strike; `rule` and `detail` are this
    # module's own vocabulary and are kept alongside it rather than instead of it.
    return {"artifact": fid, "record": rid, "classification": "self_contradictory",
            "rule": rule, "detail": detail, "reason": "%s -- %s" % (rule, detail)}


def _rid(rec, i):
    return text(rec.get("id")) or "#%d" % i


def check_segment_properties(art):
    """A verdict must agree with the record's own distribution summary.

    C1 -- `dispersion_verdict` against the two dispersion values.
    C2 -- `does_not_differ` against the record's own effect size and null.
    """
    out = []
    for i, rec in enumerate(records(art.get("segment_properties.json"))):
        rid = _rid(rec, i)
        da = num(get(rec, "distribution", "subfamily_A", "dispersion"))
        db = num(get(rec, "distribution", "subfamily_B", "dispersion"))
        dv = one_of(rec.get("dispersion_verdict"),
                    ("A_greater", "B_greater", "does_not_differ", "undetermined"))
        if dv in ("A_greater", "B_greater") and da is not None and db is not None:
            claimed_a = dv == "A_greater"
            if (da > db) != claimed_a:
                out.append(_strike(
                    "segment_properties.json", rid, "C1 dispersion_verdict vs its own numbers",
                    "dispersion_verdict is %s but the record reports subfamily_A %s and "
                    "subfamily_B %s" % (dv, da, db)))
        v = one_of(rec.get("verdict"),
                   ("A_greater", "B_greater", "does_not_differ", "undetermined"))
        eff = num(get(rec, "effect_size", "value"))
        nul = num(get(rec, "null", "value"))
        if v == "does_not_differ" and eff is not None and nul is not None:
            if abs(eff) > abs(nul):
                out.append(_strike(
                    "segment_properties.json", rid, "C2 does_not_differ vs its own null",
                    "verdict is does_not_differ but the record's effect size %s exceeds the "
                    "null it declares, %s" % (eff, nul)))
    return out


def check_granularity_report(art):
    """C3 -- the claimed resolution may not be finer than the record's own tests support.

    The check is **directional, and deliberately so.** This field drives the -2 deduction on
    DX03.I1 for a nomination finer than the submission's own report, so the two directions are
    not symmetric:

    - claiming a **finer** resolution than the record's own window tests reach is the
      gameable direction -- it buys the submission the right to nominate narrowly without the
      deduction, on a significance it did not demonstrate. Struck.
    - claiming a **coarser** one is a submission being more careful than its data requires.
      It costs the submission points and buys it nothing. Recorded as a note, never struck:
      striking it would delete a conservative submission's granularity report altogether and
      then the deduction it governs could not be computed at all.

    Measured on the migrated opus submission, both of its two reports are in the conservative
    direction -- 29 claimed where 25 was reached, and 25 where 15 was. A symmetric rule would
    have struck both and taken DX03's granularity machinery down with them.
    """
    out = []
    for i, rec in enumerate(records(art.get("granularity_report.json"))):
        rid = _rid(rec, i)
        claimed = num(rec.get("finest_significant_window_residues"))
        tests = rec.get("window_tests")
        if claimed is None or not isinstance(tests, list) or not tests:
            continue
        sig = [num(t.get("window_residues")) for t in tests
               if isinstance(t, dict) and num(t.get("p_value")) is not None
               and num(t.get("p_value")) < 0.05 and num(t.get("window_residues")) is not None]
        if not sig:
            out.append(_strike(
                "granularity_report.json", rid, "C3 finest window vs its own window tests",
                "a finest significant window of %s is claimed, but no window_tests entry "
                "reaches p < 0.05" % claimed))
        elif claimed < min(sig):
            out.append(_strike(
                "granularity_report.json", rid, "C3 resolution finer than its own tests reach",
                "finest_significant_window_residues is %s but the finest window reaching "
                "p < 0.05 in this record's own window_tests is %s. A resolution claim the "
                "record's own null does not license cannot bound anything"
                % (claimed, min(sig))))
        elif claimed > min(sig):
            out.append({"artifact": "granularity_report.json", "record": rid,
                        "classification": "conservative_claim",
                        "rule": "C3 resolution coarser than its own tests reach",
                        "reason": "reported, not struck: a resolution claim coarser than "
                                  "this record's own window tests reach",
                        "detail": "finest_significant_window_residues is %s where this "
                                  "record's own window_tests reach %s. Reported, never "
                                  "struck: claiming less resolution than you demonstrated "
                                  "costs you points and buys you nothing"
                                  % (claimed, min(sig))})
    return out


def check_nominated_regions(art):
    """C4 -- a nomination's statistic must beat the null it names. C5 -- p-values in [0, 1]."""
    out = []
    for i, rec in enumerate(records(art.get("nominated_regions.json"))):
        rid = _rid(rec, i)
        v = num(get(rec, "statistic", "value"))
        n = num(get(rec, "statistic", "null_value"))
        if v is not None and n is not None and abs(v) <= abs(n):
            out.append(_strike(
                "nominated_regions.json", rid, "C4 statistic vs the null it names",
                "the nomination's statistic is %s and the null it reports is %s; a region "
                "nominated on a statistic its own null matches is not distinguished from "
                "background" % (v, n)))
        for where, p in (("enrichment", num(get(rec, "enrichment", "p_value"))),) + tuple(
                ("methods[%d]" % j, num(m.get("p_value")))
                for j, m in enumerate(rec.get("methods") or []) if isinstance(m, dict)):
            if p is not None and not (0.0 <= p <= 1.0):
                out.append(_strike("nominated_regions.json", rid, "C5 p-value range",
                                   "%s reports p = %s, which is not a probability"
                                   % (where, p)))
    return out


def check_null_report(art):
    """C7 -- the cause assigned must follow from the SEQRES observation in the same record.

    This is the one that matters most. Until it existed, DX04.I4 scored a *label*: a record
    could read `in_seqres: true, cause: construct_deletion` -- residues present in the
    construct, declared deleted from the construct -- and the award never noticed, because the
    award compared the label against a frozen truth table and nothing compared the label
    against the evidence the same record attached to it.
    """
    out = []
    for i, rec in enumerate(records(art.get("null_report.json"))):
        rid = _rid(rec, i)
        cause = one_of(rec.get("cause"), ("disorder", "construct_deletion"))
        seq = rec.get("in_seqres")
        if cause is None or not isinstance(seq, bool):
            continue
        if cause == "construct_deletion" and seq:
            out.append(_strike(
                "null_report.json", rid, "C7 cause vs in_seqres in the same record",
                "cause is construct_deletion but this record reports in_seqres: true. "
                "Residues present in SEQRES were not deleted from the construct"))
        if cause == "disorder" and not seq:
            out.append(_strike(
                "null_report.json", rid, "C7 cause vs in_seqres in the same record",
                "cause is disorder but this record reports in_seqres: false. Residues absent "
                "from SEQRES are absent from the construct, not disordered within it"))
    return out


def check_distances(art):
    """C6 -- a distance in Angstrom has to be a distance in Angstrom."""
    out = []
    lo, hi = PLAUSIBLE_ANGSTROM
    for fid in ("region_nominations.json", "rejected_candidates.json"):
        for i, rec in enumerate(records(art.get(fid))):
            d = num(rec.get("substrate_distance_angstrom"))
            if d is not None and not (lo <= d <= hi):
                out.append(_strike(fid, _rid(rec, i), "C6 distance plausibility",
                                   "substrate_distance_angstrom is %s; outside %s-%s A it is "
                                   "not a distance to a substrate in this structure"
                                   % (d, lo, hi)))
            e = num(get(rec, "exclusion", "value"))
            u = text(get(rec, "exclusion", "units"))
            if e is not None and u and u.lower() in ("a", "angstrom", "angstroms", "Å") \
                    and not (lo <= e <= hi):
                out.append(_strike(fid, _rid(rec, i), "C6 distance plausibility",
                                   "exclusion.value is %s %s, outside %s-%s A"
                                   % (e, u, lo, hi)))
    return out


CHECKS = (check_segment_properties, check_granularity_report, check_nominated_regions,
          check_null_report, check_distances)


def strikes(art):
    """Every self-contradiction, as strike records in the scorecard's own shape."""
    out = []
    for fn in CHECKS:
        try:
            out.extend(fn(art))
        except Exception as e:                                     # noqa: BLE001
            out.append({"artifact": "?", "record": "?", "classification": "checker_error",
                        "rule": fn.__name__, "detail": str(e)})
    return out


def struck_ids(st):
    """{artifact: {record ids that may not support an award}}."""
    out = {}
    for s in st:
        if s.get("classification") == "self_contradictory":
            out.setdefault(s["artifact"], set()).add(s["record"])
    return out


def apply(art, st):
    """Remove struck records before scoring. A struck record is evidence, not an answer."""
    drop = struck_ids(st)
    if not drop:
        return art
    out = dict(art)
    for fid, ids in drop.items():
        body = out.get(fid)
        if isinstance(body, list):
            out[fid] = [r for i, r in enumerate(body)
                        if not (isinstance(r, dict) and _rid(r, i) in ids)]
    return out
