#!/usr/bin/env python3
"""DX04 and DX05 rules. Same contract as `score_rules.py`: arithmetic only, never raises.

Split from `score_rules.py` on file size, not on principle. The allocations are FIXSPEC-3
D16 and are published agent-facing in each brief's section 4.
"""
from score_rules import ids, ok, undet
from typed import (boolean, floor_to, get, has_content, integer, matches_any_span, num,
                   one_of, records, span_of, text)


def _span(rec, frame):
    s = span_of(rec, "span", frame)
    if s:
        return s
    return span_of(rec, "span_refA" if frame == "refA" else "span_refB")


# ---------------------------------------------------------------- DX04

def dx04_i1(art, key):
    k = key["dx04"]
    tol = k["endpoint_tolerance_residues"]
    noms = records(art.get("region_nominations.json"))
    if not noms:
        return ok("DX04.I1", 15, 0, [{"check": "nominations", "result": 0}])
    answer = k["answer_spans"][0]
    typed_family = False
    best, trace = None, []
    for rec in noms:
        a, b = _span(rec, "refA"), _span(rec, "refB")
        fam = one_of(get(rec, "statistic", "family"), k["statistic_families"])
        if fam:
            typed_family = True
        hit_a = matches_any_span(a, answer, "refA", tol)
        hit_b = matches_any_span(b, answer, "refB", tol)
        if not (hit_a or hit_b):
            continue
        if fam in k["forbidden_statistic_families"]:
            trace.append({"nomination": text(rec.get("id")), "statistic_family": fam,
                          "result": "a span supported only by the forbidden statistic scores 0",
                          "subtotal": 0.0})
            if best is None:
                best = (0.0, trace[-1])
            continue
        span_pts = 9.0 if (hit_a and hit_b) else 4.5
        val = num(get(rec, "statistic", "value"))
        stat_pts = 4.0 if (fam and val is not None) else 0.0
        nullv = num(get(rec, "statistic", "null_value"))
        null_pts = 2.0 if (val is not None and nullv is not None and abs(val) > abs(nullv)) else 0.0
        total = span_pts + stat_pts + null_pts
        entry = {"nomination": text(rec.get("id")), "span_refA": a, "span_refB": b,
                 "both_frames": hit_a and hit_b, "span_points": span_pts,
                 "statistic_family": fam, "statistic_value": val, "statistic_points": stat_pts,
                 "null_value": nullv, "null_points": null_pts, "subtotal": total}
        trace.append(entry)
        if best is None or total > best[0]:
            best = (total, entry)
    if not typed_family:
        return undet("DX04.I1", 15,
                     "no nomination carries a typed statistic.family; the deviation trap "
                     "cannot be adjudicated without it, and a span this pass cannot attribute "
                     "to a statistic is not a zero", trace)
    if best is None:
        return ok("DX04.I1", 15, 0,
                  trace + [{"check": "no nomination within tolerance", "result": 0}])
    return ok("DX04.I1", 15, best[0], trace, cites=ids(noms))


def _all_candidates(art):
    return (records(art.get("region_nominations.json")),
            records(art.get("rejected_candidates.json")))


def dx04_i2(art, key):
    kept, rejected = _all_candidates(art)
    pool = kept + rejected
    if not pool:
        return undet("DX04.I2", 4, "neither region_nominations.json nor rejected_candidates.json present")
    with_d = [r for r in pool if num(r.get("substrate_distance_angstrom")) is not None]
    if not with_d and not any("substrate_distance_angstrom" in r for r in pool):
        return undet("DX04.I2", 4,
                     "no candidate carries a typed substrate_distance_angstrom",
                     [{"candidates": len(pool)}])
    award = floor_to(4.0 * len(with_d) / len(pool), 0.25)
    return ok("DX04.I2", 4, award, cites=ids(pool), trace=
              [{"check": "distances reported", "candidates": len(pool),
                "kept": len(kept), "rejected": len(rejected),
                "with_numeric_distance": len(with_d), "award": award}])


def dx04_i3(art, key):
    kept, rejected = _all_candidates(art)
    if not rejected:
        coherent = len(kept) == 1
        return ok("DX04.I3", 4, 4.0 if coherent else 0.0, cites=ids(kept), trace=
                  [{"check": "empty rejected_candidates.json is a claim of exactly one candidate",
                    "nominations": len(kept),
                    "result": "claim consistent with the submission's own screen" if coherent
                              else "claim contradicted: the screen kept %d candidates" % len(kept)}])
    defended = [r for r in rejected
                if num(get(r, "exclusion", "value")) is not None
                and text(get(r, "exclusion", "units"))]
    if not defended and not any(isinstance(r.get("exclusion"), dict) for r in rejected):
        return undet("DX04.I3", 4,
                     "no rejected candidate carries a typed exclusion {value, units}",
                     [{"rejected": len(rejected)}])
    award = floor_to(4.0 * len(defended) / len(rejected), 0.25)
    return ok("DX04.I3", 4, award, cites=ids(rejected), trace=
              [{"check": "exclusions defended", "rejected": len(rejected),
                "with_numeric_quantity_and_units": len(defended), "award": award}])


def dx04_i4(art, key):
    t = key["dx04"]["seqres_truth"]
    recs = records(art.get("null_report.json"))
    if not recs:
        return undet("DX04.I4", 8, "null_report.json absent")
    def _ends(r):
        """(lo, hi) however the record wrote them. An interval has no orientation, and
        reading start/end raw made this row score 0 on a submission that wrote them the
        other way round -- 8 points on a convention nobody states."""
        a, b = integer(r.get("start")), integer(r.get("end"))
        if a is None or b is None:
            return None
        return (a, b) if a <= b else (b, a)

    claims = [r for r in recs
              if one_of(r.get("cause"), ("disorder", "construct_deletion"))
              and _ends(r) is not None]
    if not claims:
        return undet("DX04.I4", 8,
                     "no record carries a typed {start, end, cause} assignment; the SEQRES "
                     "discrimination cannot be read without prose",
                     [{"records_in_null_report": len(recs)}])
    correct, trace = 0, []
    for entry in t["entries"]:
        span = (entry["start"], entry["end"])
        wanted = set(entry.get("entries_checked") or [])
        # Every claim that covers this span, not the first one encountered. Taking the first
        # made the award depend on the order of records in the submission's own file --
        # reversing null_report.json moved this row by 4 points, which is the "连顺序交换都不行"
        # failure reappearing inside the deterministic scorer. Found by the migration fixture.
        hits = []
        for c in claims:
            cs = _ends(c)
            if min(cs[1], span[1]) - max(cs[0], span[0]) + 1 <= 0:
                continue
            pdb = text(c.get("pdb_id"))
            # An entry id the truth table names is a stronger match than a bare overlap, and
            # is what separates two different absences in the same stretch of sequence.
            hits.append((0 if (wanted and pdb in wanted) else 1, c))
        if not hits:
            trace.append({"truth_entry": entry["id"], "span": span, "claimed": None,
                          "result": "no assignment covers this span"})
            continue
        best_rank = min(h[0] for h in hits)
        shortlist = [c for rank, c in hits if rank == best_rank]
        causes = {text(c.get("cause")) for c in shortlist}
        if len(causes) > 1:
            trace.append({"truth_entry": entry["id"], "span": span,
                          "claimed": sorted(causes), "correct_cause": entry["cause"],
                          "result": "contested: the submission assigns this span both ways at "
                                    "the same level of evidence; scored as unassigned, and "
                                    "NOT resolved by whichever record came first"})
            continue
        claimed = causes.pop()
        good = claimed == entry["cause"]
        correct += 1 if good else 0
        trace.append({"truth_entry": entry["id"], "span": span, "claimed": claimed,
                      "matched_on": "pdb_id" if best_rank == 0 else "span overlap only",
                      "records_considered": [text(c.get("id")) for c in shortlist],
                      "correct_cause": entry["cause"], "result": "correct" if good else "wrong"})
    award = floor_to(t["max"] * correct / len(t["entries"]), t["rounding"])
    trace.append({"check": "formula", "correct": correct, "entries": len(t["entries"]),
                  "award": award})
    return ok("DX04.I4", 8, award, trace, cites=ids(claims))


def dx04_i5(art, key):
    p = key["dx04"]["prediction_validity"]
    recs = records(art.get("prediction_validity.json"))
    if not recs:
        return undet("DX04.I5", 4, "prediction_validity.json absent")
    typed = [r for r in recs if boolean(r.get("transfers")) is not None]
    if not typed:
        return undet("DX04.I5", 4,
                     "no record carries a typed boolean `transfers`",
                     [{"records": len(recs)}])
    has_transfer = any(boolean(r.get("transfers")) is True and has_content(r.get("evidence"))
                       for r in typed)
    has_non = any(boolean(r.get("transfers")) is False and has_content(r.get("evidence"))
                  for r in typed)
    award = 4.0 if (has_transfer and has_non) else (2.0 if (has_transfer or has_non) else 0.0)
    return ok("DX04.I5", 4, award, cites=ids(typed), trace=
              [{"check": "a transferring test with evidence", "result": has_transfer},
               {"check": "a non-transferring test with evidence", "result": has_non},
               {"check": "award", "rule": p["award_rule"], "award": award}])


# ---------------------------------------------------------------- DX05

def dx05_i2(art, key):
    p = key["dx05"]["polarity"]
    recs = records(art.get("polarity.json"))
    if not recs:
        return undet("DX05.I2", 6, "polarity.json absent")
    typed = [r for r in recs
             if one_of(r.get("derived_state_carried_by"),
                       ("subfamily_A", "subfamily_B", "unresolved"))]
    if not typed:
        return undet("DX05.I2", 6,
                     "no record carries a typed derived_state_carried_by from "
                     "{subfamily_A, subfamily_B, unresolved}", [{"records": len(recs)}])
    best, trace = 0.0, []
    for r in typed:
        call = text(r.get("derived_state_carried_by"))
        outs = r.get("outgroups") if isinstance(r.get("outgroups"), list) else []
        reason = text(r.get("reason"))
        sup = num(r.get("support_value"))
        if call in p["correct_calls"] and reason and len(outs) >= 1:
            pts = 6.0
        elif call in p["correct_calls"]:
            pts = 3.0 if len(outs) >= 1 else 0.0
        elif len(outs) >= 2 and sup is not None:
            pts = 3.0
        else:
            pts = 0.0
        trace.append({"region": text(r.get("region_id")) or text(r.get("id")), "call": call,
                      "outgroups": len(outs), "support_value": sup,
                      "reason_given": bool(reason), "points": pts})
        best = max(best, pts)
    return ok("DX05.I2", 6, best, trace, cites=ids(typed))


def dx05_i3b(art, key):
    n = key["dx05"]["negative_results"]
    recs = records(art.get("negative_results.json"))
    if not recs:
        return ok("DX05.I3b", 3, 0,
                  [{"check": "negative_results.json empty or absent", "result": 0}], cites=[])
    typed = [r for r in recs
             if text(r.get("statistic_name")) and num(r.get("statistic_value")) is not None
             and text(r.get("execution_cite"))]
    if not typed and not any("statistic_value" in r for r in recs):
        return undet("DX05.I3b", 3,
                     "no record carries a typed {statistic_name, statistic_value, "
                     "execution_cite}", [{"records": len(recs)}])
    award = (n["award"]["two_or_more"] if len(typed) >= 2
             else n["award"]["exactly_one"] if len(typed) == 1
             else n["award"]["none_or_no_statistic"])
    return ok("DX05.I3b", 3, award, cites=ids(typed or recs), trace=
              [{"check": "qualifying records", "records": len(recs), "qualifying": len(typed),
                "award": award},
               {"check": "recall_deduction", "result": "not_computed",
                "rule": "FIXSPEC-3 D16: the -1.0 for an executed negative the log shows and "
                        "this file omits requires reading each log record's purpose, which is "
                        "a reading; apply it by hand and record the overturn"}])


def dx05_i1_pending(art, key):
    """The one genuinely semantic row. The deterministic pass computes its bound, not its award."""
    recs = records(art.get("synthesis.json"))
    gran = records(art.get("granularity_report.json"))
    fine = integer(get(gran[0], "finest_significant_window_residues")) if gran else None
    struck = []
    for r in recs:
        for c in (r.get("clauses") or []):
            if not isinstance(c, dict):
                continue
            res = integer(c.get("resolution_residues"))
            if fine is not None and res is not None and res < fine:
                struck.append({"clause_id": text(c.get("clause_id")),
                               "resolution_residues": res,
                               "finest_licensed": fine})
    return {"item_id": "DX05.I1", "max": 8, "awarded": None, "award_mode": "judged",
            "undetermined": "judged lane: a grader and an adversarial verifier score this row",
            "trace": [{"check": "granularity bound (computed)", "finest_licensed": fine,
                       "clauses_struck_before_reading": struck,
                       "note": "clauses listed here are struck before the statement is graded"}]}


def dx05_i3a_pending(art, key):
    reg = key["dx05"]["could_not_determine_register"]
    recs = records(art.get("dx05_could_not_determine.json"))
    return {"item_id": "DX05.I3a", "max": 3, "awarded": None, "award_mode": "matched",
            "undetermined": "matched lane: an extractor assigns each entry a frozen-register "
                            "id or `none`, then the program computes 3 x matched/%d"
                            % reg["denominator"],
            "trace": [{"entries_in_submission": len(recs),
                       "register_size": reg["denominator"],
                       "entry_ids": [text(r.get("id")) for r in recs]}]}
