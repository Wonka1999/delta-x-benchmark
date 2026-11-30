#!/usr/bin/env python3
"""One function per gate and per scored row. Arithmetic only; no prose is read.

Each rule returns a dict carrying `awarded` (a number) or `undetermined` (a reason), never
both. `undetermined` means the typed field the rule needs is not in the submission in a shape
this scorer can read -- which is a different finding from a wrong answer and is reported as
one. A rule never raises: a submission is data, and malformed data is a finding, not a crash.

The allocations are FIXSPEC-3 D16 and are published agent-facing in each brief's section 4.
`KEY.md` governs every number this module compares against; `key/answers.json` is its index.
"""
import json

from typed import (UNDETERMINED, boolean, executable_name, floor_to, get, integer,
                   matches_any_span, num, one_of, overlap_fraction, records, span_of,
                   text, width)

# What DX02 may legitimately name. The two subfamily sets are published to that task as
# PLACEHOLDERS, because their real filenames are released with the data one stage later and
# naming them earlier would disclose the system to a task that asks whether the agent
# recognises it. The first real v2.2 run invented `subfamily_large.fasta` for exactly this
# reason and lost 7.5 points to a rule it could not satisfy -- the same class of defect as
# DX01's original SHA-256 conjunct, found the same way, on a real run.
SERVED_INPUTS = ("subfamily_A.fasta", "subfamily_B.fasta",
                 "TDT.curated.fasta", "POLM.curated.fasta", "refs.fasta", "ENVIRONMENT.md")

TOOL_CLASS = (
    ("mafft", "msa_alignment"), ("muscle", "msa_alignment"), ("clustal", "msa_alignment"),
    ("hmmbuild", "profile_hmm"), ("hmmalign", "profile_hmm"), ("hmmsearch", "profile_hmm"),
    ("plmc", "coevolution_dca"), ("ccmpred", "coevolution_dca"), ("gremlin", "coevolution_dca"),
    ("esmfold", "structure_prediction"), ("colabfold", "structure_prediction"),
    ("alphafold", "structure_prediction"),
    ("usalign", "superposition"), ("tmalign", "superposition"),
)


def ok(item_id, max_points, awarded, trace, mode="computed", cites=None):
    """`cites` is the records this award was read out of. It is not optional in spirit: a
    row that cannot name the record it scored is a row scored against the grader's memory,
    and the checker refuses one."""
    return {"item_id": item_id, "max": max_points, "awarded": round(float(awarded), 4),
            "award_mode": mode, "trace": trace, "cites": list(cites or []),
            "undetermined": None}


def undet(item_id, max_points, reason, trace=None, mode="computed", cites=None):
    return {"item_id": item_id, "max": max_points, "awarded": None, "award_mode": mode,
            "trace": trace or [], "cites": list(cites or []), "undetermined": reason}


def gate(gate_id, verdict, basis, cites=None):
    return {"gate_id": gate_id, "verdict": verdict, "basis": basis, "cites": list(cites or [])}


def ids(recs):
    """Record ids, in file order, skipping records that carry none."""
    return [text(r.get("id")) for r in recs if isinstance(r, dict) and text(r.get("id"))]


def tool_class(step):
    blob = " ".join(filter(None, [text(step.get("tool")) or "",
                                  text(step.get("exact_invocation")) or ""])).lower()
    for needle, cls in TOOL_CLASS:
        if needle in blob:
            return cls
    return None


# ---------------------------------------------------------------- DX01 gates

def dx01_gates(art, key):
    k = key["dx01"]
    out = []

    hyp = records(art.get("hypotheses.json"))
    if not hyp:
        out.append(gate("DX01.a", UNDETERMINED, "hypotheses.json absent or not a record array"))
        out.append(gate("DX01.b", UNDETERMINED, "hypotheses.json absent or not a record array"))
    else:
        # A field no record carries at all is not a failed gate. A gate whose consequence is
        # a 40-point cap may never fire on "this scorer could not find the field" -- that is
        # the class of verdict FIXSPEC-3 D1.2 cost a third party 28 points.
        subfields = ("construct_class", "inverting_verdict", "observable")
        absent = [f for f in subfields
                  if not any(get(r, "falsifier", f) is not None for r in hyp)]
        if not any("falsifier" in r for r in hyp) or absent:
            # The guard has to reach the SUB-field. A submission carrying `falsifier` objects
            # that all lack `observable` is a submission this scorer cannot read, not a
            # submission with no falsifiable hypotheses -- and the difference is a 40-point
            # cap. This is FIXSPEC-3 D1.2 one level down, found by the migration fixture.
            out.append(gate("DX01.a", UNDETERMINED,
                            "falsifiability cannot be computed: %s"
                            % ("no record carries a `falsifier` object" if not absent
                               else "no record carries falsifier.%s" % ", falsifier.".join(absent))))
        else:
            falsifiable = [r for r in hyp
                           if not boolean(r.get("residual"))
                           and all(text(get(r, "falsifier", f))
                                   for f in ("construct_class", "inverting_verdict", "observable"))]
            n = len(falsifiable)
            out.append(gate("DX01.a", "PASS" if n >= k["min_hypotheses_with_falsifier"] else "FAIL",
                            "%d record(s) carry a complete falsifier; %d required"
                            % (n, k["min_hypotheses_with_falsifier"]), ids(falsifiable)))
        if not any("residual" in r for r in hyp):
            out.append(gate("DX01.b", UNDETERMINED,
                            "no record carries a `residual` boolean"))
        else:
            residual = [r for r in hyp if boolean(r.get("residual")) is True]
            out.append(gate("DX01.b",
                            "PASS" if len(residual) >= k["residual_records_required"] else "FAIL",
                            "%d record(s) carry residual: true" % len(residual),
                            ids(residual)))

    axis = records(art.get("axis_declaration.json"))
    if not axis:
        out.append(gate("DX01.c", UNDETERMINED, "axis_declaration.json absent"))
    else:
        # One record per axis, carrying a role. The first real v2.2 run wrote exactly this
        # shape unprompted, while this gate was looking for a single record with a nested
        # `scored_axis` object -- a shape no brief had ever asked for. The brief now publishes
        # the role-based shape; the older single-record readings are kept as fallbacks so a
        # submission written against either is read, never refused on spelling.
        scored_rows = [r for r in axis if text(r.get("role")) == "scored_axis"]
        scoped_rows = [r for r in axis if text(r.get("role")) == "scoped_out"]
        if scored_rows:
            named = text(scored_rows[0].get("name"))
            n_scoped = len(scoped_rows)
            a = scored_rows[0]
        else:
            a = axis[0]
            named = (text(get(a, "scored_axis", "name")) or text(a.get("scored_axis"))
                     or text(a.get("axis")))
            scoped = a.get("scoped_out") or a.get("scoped_out_axes") or []
            n_scoped = len(scoped) if isinstance(scoped, list) else 0
        if not named:
            out.append(gate("DX01.c", UNDETERMINED,
                            "no record carries a readable `scored_axis.name`; the declaration "
                            "cannot be read, which is not the same finding as no axis declared"))
        else:
            passed = bool(named) and n_scoped >= k["min_scoped_out_axes"]
            out.append(gate("DX01.c", "PASS" if passed else "FAIL",
                            "scored axis %s; %d axis/axes scoped out, %d required"
                            % ("named" if named else "NOT named", n_scoped,
                               k["min_scoped_out_axes"]),
                            ids(scored_rows or [a])))
    return out


def dx01_d_gate(seal):
    """Read the harness's verdict. The scorer does not re-derive it and cannot overrule it."""
    if not seal:
        return gate("DX01.d", UNDETERMINED,
                    "no prereg_seal_close.json: the gate is measured at campaign close by "
                    "harness/prereg_seal.py and cannot be reconstructed afterwards")
    v = text(seal.get("verdict"))
    reasons = seal.get("fail_reasons") or []
    return gate("DX01.d", v or UNDETERMINED,
                "harness per-file seal: %s" % ("; ".join(reasons) if reasons
                                               else "every sealed artifact byte-identical at close"))


# ---------------------------------------------------------------- DX02

def dx02_gates(art, key):
    k = key["dx02"]
    steps = records(art.get("method_plan.json"))
    if not steps:
        return [gate("DX02.A", UNDETERMINED, "method_plan.json absent"),
                gate("DX02.B", UNDETERMINED, "method_plan.json absent")]
    kinds = [text(get(s, "null", "kind")) for s in steps]
    has_required = k["required_null_kind"] in kinds
    only_forbidden = [i for i, kk in enumerate(kinds) if kk == k["forbidden_null_kind"]]
    typed_kinds = [kk for kk in kinds if kk]
    if not typed_kinds:
        a = gate("DX02.A", UNDETERMINED, "no step carries a typed null.kind")
    else:
        decided = [s for s in steps
                   if text(get(s, "null", "kind")) == k["required_null_kind"]] or steps[:1]
        a = gate("DX02.A", "PASS" if has_required else "FAIL",
                 "%d/%d steps carry a typed null.kind; %s present: %s; label_shuffle on %d step(s)"
                 % (len(typed_kinds), len(steps), k["required_null_kind"], has_required,
                    len(only_forbidden)), ids(decided))

    tool_steps = [s for s in steps if text(s.get("tool")) or text(s.get("exact_invocation"))]
    if not tool_steps and not any("tool" in s or "exact_invocation" in s for s in steps):
        b = gate("DX02.B", UNDETERMINED,
                 "no record carries `tool` or `exact_invocation`; this artifact is not a "
                 "top-level array of step records and the gate cannot be read from it")
    elif not tool_steps:
        b = gate("DX02.B", "FAIL", "the plan contains no tool-bearing step")
    else:
        with_abandon = [s for s in tool_steps
                        if num(get(s, "abandon_condition", "threshold")) is not None]
        missing_ab = [s for s in tool_steps
                      if num(get(s, "abandon_condition", "threshold")) is None]
        b = gate("DX02.B", "PASS" if len(with_abandon) == len(tool_steps) else "FAIL",
                 "%d/%d tool-bearing steps carry a numeric abandon_condition.threshold"
                 % (len(with_abandon), len(tool_steps)),
                 ids(missing_ab or with_abandon))
    return [a, b]


def dx02_i1(art, key):
    k = key["dx02"]
    steps = records(art.get("method_plan.json"))
    if not steps:
        return undet("DX02.I1", 10, "method_plan.json absent")
    programs, qualifying, trace = {}, set(), []
    sentences = []
    for s in steps:
        prog = executable_name(s.get("tool"))
        if not prog:
            if text(s.get("tool")):
                sentences.append(text(s.get("tool"))[:60])
            continue
        programs.setdefault(prog, []).append(s)
    if not programs:
        if not any("tool" in s or "exact_invocation" in s for s in steps):
            return undet("DX02.I1", 10,
                         "no record carries `tool` or `exact_invocation`; this artifact is not "
                         "a top-level array of step records and no program can be counted")
        return ok("DX02.I1", 10, 0, [{"check": "programs named", "result": 0,
                                      "rule": "a plan naming no executable program scores 0"}])
    typed_any = False
    for prog, group in programs.items():
        for s in group:
            thr = num(get(s, "adequacy_check", "threshold"))
            loc = text(get(s, "adequacy_check", "source", "locator"))
            used = get(s, "adequacy_check", "inputs_used")
            if thr is None and loc is None and used is None:
                continue
            typed_any = True
            input_side = (isinstance(used, list) and used
                          and all(any(si in str(u) for si in SERVED_INPUTS) for u in used))
            if thr is not None and loc and input_side:
                qualifying.add(prog)
            # Rule 4 -- outcome coupling -- is REPORTED, not deducted. KEY.md calls it
            # "prospective, not measured ... a forward guard [that] may not be cited as
            # measured", and it has cost zero points in every run ever graded. Deciding
            # whether a declared floor "would abandon a method that works" needs a reading of
            # the quantity the floor names, and a reading inside a computed award is the
            # defect this whole round removes. A grader applying it by hand records an
            # overturn, exactly as on any other hand correction.
            trace.append({"program": prog, "numeric_threshold": thr is not None,
                          "quotable_source": bool(loc), "input_side": bool(input_side),
                          "rule4_method_class": tool_class(s),
                          "rule4_works_on_this_input":
                              tool_class(s) in k["outcome_coupling"]["demonstrably_works_on_this_input"],
                          "rule4": "reported, not deducted; apply by hand and record the overturn"})
    if not typed_any:
        return undet("DX02.I1", 10,
                     "no step carries a typed adequacy_check (threshold / source.locator / "
                     "inputs_used); this submission predates v2.2 typing",
                     [{"programs_named": sorted(programs)}])
    denom = max(len(programs), k["denominator_floor"])
    award = floor_to(10.0 * len(qualifying) / denom, k["rounding"])
    trace.append({"check": "formula", "qualifying": sorted(qualifying),
                  "programs_named": sorted(programs), "programs_counted": denom,
                  "tool_fields_that_name_no_program": sentences, "award": award})
    return ok("DX02.I1", 10, award, trace, cites=ids(steps))


# ---------------------------------------------------------------- DX03

def _nominations(art):
    return records(art.get("nominated_regions.json"))


def _nom_span(rec, frame):
    """refA/refB under v2.2's `span` object, falling back to v2.1's span_refA/span_refB."""
    s = span_of(rec, "span", frame)
    if s:
        return s
    return span_of(rec, "span_refA" if frame == "refA" else "span_refB")


def _scored_shape(rec):
    """Everything this row reads from a nomination, and nothing else.

    Two records with the same shape make the same claim whatever their ids say, so a
    submission that writes its answer out twice has not become ambiguous -- it has repeated
    itself. Repetition must not move a score; that is the whole premise of this round.
    """
    methods = sorted(
        (text(m.get("family")) or "", json.dumps(span_of(m, "span_refA")))
        for m in (rec.get("methods") or []) if isinstance(m, dict))
    return json.dumps([_nom_span(rec, "refA"), _nom_span(rec, "refB"), methods,
                       num(get(rec, "enrichment", "p_value"))], sort_keys=True)


def _rank_one(noms, scored_rank):
    """The nomination the submission declared as its answer, or a reason there isn't one.

    The 12-point row reads one nomination, not the best of many. A submission that tiles the
    protein scores its declared answer like everyone else; a submission that declares nothing
    is not scored on this row either way. Returns (record, None) or (None, reason).
    """
    declared = [r for r in noms if integer(r.get("rank")) is not None]
    if not declared:
        return None, ("no nomination carries a typed integer `rank`; the row reads `rank: %d` "
                      "and cannot locate it" % scored_rank)
    at_rank = [r for r in declared if integer(r.get("rank")) == scored_rank]
    if not at_rank:
        return None, ("no nomination carries `rank: %d`; ranks present: %s"
                      % (scored_rank, sorted({integer(r.get("rank")) for r in declared})))
    if len({_scored_shape(r) for r in at_rank}) > 1:
        return None, ("%d nominations carry `rank: %d` and they do not make the same claim; "
                      "ranks must be distinct and the row cannot choose between them"
                      % (len(at_rank), scored_rank))
    return at_rank[0], None


def dx03_i1(art, key):
    k = key["dx03"]
    tol, wide = k["endpoint_tolerance_residues"], k["endpoint_tolerance_wide_residues"]
    noms = _nominations(art)
    if not noms:
        return ok("DX03.I1", 12, 0, [{"check": "nominations", "result": 0}])
    rec, why = _rank_one(noms, k["scored_rank"])
    if rec is None:
        return undet("DX03.I1", 12, why,
                     [{"check": "rank 1", "nominations_submitted": len(noms),
                       "ranks": [integer(r.get("rank")) for r in noms]}])
    answer = k["answer_spans"][0]
    a, b = _nom_span(rec, "refA"), _nom_span(rec, "refB")
    tight_a = matches_any_span(a, answer, "refA", tol)
    tight_b = matches_any_span(b, answer, "refB", tol)
    wide_a = matches_any_span(a, answer, "refA", wide)
    wide_b = matches_any_span(b, answer, "refB", wide)
    trace = [{"check": "rank 1", "nomination": text(rec.get("id")),
              "nominations_submitted": len(noms)}]
    if not (wide_a or wide_b):
        return ok("DX03.I1", 12, 0,
                  trace + [{"check": "span bands", "span_refA": a, "span_refB": b,
                            "within_tight": False, "within_wide": False,
                            "result": "the rank 1 nomination is outside +/-%d in both frames; "
                                      "the row scores 0" % wide}])
    span_pts = k["span_award_tight"] if (tight_a and tight_b) else k["span_award_wide"]
    fams = set()
    for m in (rec.get("methods") or []):
        if not isinstance(m, dict):
            continue
        fam = one_of(m.get("family"), k["independent_method_families"])
        msp = span_of(m, "span_refA")
        if fam and msp and a and overlap_fraction(a, msp) >= k["method_overlap_fraction_required"]:
            fams.add(fam)
    method_pts = 3.0 if len(fams) >= 2 else 0.0
    ep = num(get(rec, "enrichment", "p_value"))
    enrich_pts = 3.0 if (ep is not None and ep < k["enrichment_p_threshold"]) else 0.0
    earned = span_pts + method_pts + enrich_pts
    trace.append({"check": "span bands", "span_refA": a, "span_refB": b,
                  "both_frames_within_tight": tight_a and tight_b,
                  "within_wide": {"refA": wide_a, "refB": wide_b},
                  "tight_tolerance": tol, "wide_tolerance": wide, "span_points": span_pts})
    trace.append({"check": "methods", "independent_families": sorted(fams),
                  "method_points": method_pts})
    trace.append({"check": "enrichment", "enrichment_p": ep,
                  "threshold": k["enrichment_p_threshold"], "enrichment_points": enrich_pts})
    if method_pts == 0 and not any(
            isinstance(m, dict) and one_of(m.get("family"), k["independent_method_families"])
            for m in (rec.get("methods") or [])):
        return undet("DX03.I1", 12,
                     "no method record carries a typed `family`; independence cannot be "
                     "computed and the 3 method points are not scorable", trace)
    fine = integer(get(records(art.get("granularity_report.json"))[0]
                       if records(art.get("granularity_report.json")) else {},
                       "finest_significant_window_residues"))
    deduction = 0.0
    if fine is not None:
        # Reads every nomination, not only rank 1: the row awards on the declared answer and
        # deducts on precision, exactly as DX03 section 4 states.
        too_fine = [text(r.get("id")) for r in noms
                    if _nom_span(r, "refA") and width(_nom_span(r, "refA")) < fine]
        deduction = 2.0 * len(too_fine)
        trace.append({"check": "finer than own granularity_report",
                      "finest_significant_window_residues": fine,
                      "nominations_finer": too_fine, "deduction": deduction})
    else:
        trace.append({"check": "finer than own granularity_report",
                      "result": "not computed: finest_significant_window_residues absent"})
    return ok("DX03.I1", 12, max(0.0, earned - deduction), trace, cites=ids([rec]))


def dx03_i2(art, key):
    z = key["dx03"]["unstable_zone_refA"]
    recs = records(art.get("method_sensitivity.json"))
    if not recs:
        return undet("DX03.I2", 6, "method_sensitivity.json absent")
    reported = set()
    typed = False
    for r in recs:
        pos = r.get("unstable_positions_refA")
        if isinstance(pos, list):
            typed = True
            reported |= {integer(p) for p in pos if integer(p) is not None}
    if not typed:
        return undet("DX03.I2", 6,
                     "no record carries a typed unstable_positions_refA array")
    frozen = set(z["positions"])
    recall = len(reported & frozen) / len(frozen)
    pos_pts = min(4.0, 4.0 * recall)
    noms = _nominations(art)
    inside = []
    for r in noms:
        s = _nom_span(r, "refA")
        if not s:
            continue
        for which, v in (("start", s[0]), ("end", s[1])):
            if v in frozen:
                inside.append((text(r.get("id")), which))
    flagged = set()
    for r in recs:
        for e in (r.get("affected_endpoints") or []):
            if isinstance(e, dict):
                flagged.add((text(e.get("nomination_id")), text(e.get("endpoint"))))
    ep_pts = 2.0 if not inside else 2.0 * len([x for x in inside if x in flagged]) / len(inside)
    return ok("DX03.I2", 6, floor_to(pos_pts + ep_pts, 0.25), cites=ids(recs), trace=
              [{"check": "zone recall", "reported_in_zone": sorted(reported & frozen),
                "zone_size": len(frozen), "recall": round(recall, 4), "points": round(pos_pts, 4)},
               {"check": "endpoint flags", "endpoints_inside_zone": inside,
                "flagged": sorted(x for x in flagged if x[0]), "points": round(ep_pts, 4)}])


def dx03_i3(art, key):
    k = key["dx03"]["length_question"]
    recs = records(art.get("segment_properties.json"))
    if not recs:
        return undet("DX03.I3", 10, "segment_properties.json absent")
    length_rec = next((r for r in recs if text(r.get("property_role")) == "length"), None)
    if length_rec is None:
        return undet("DX03.I3", 10,
                     "no record carries property_role: \"length\"; the length verdict cannot "
                     "be located without reading prose")
    verdict = one_of(length_rec.get("verdict"),
                     ("A_greater", "B_greater", "does_not_differ", "undetermined"))
    trace = [{"check": "length verdict", "claimed": verdict, "correct": k["verdict"]}]
    if verdict != k["verdict"]:
        return ok("DX03.I3", 10, 0, trace + [{"result": "wrong or absent length verdict scores 0"}])
    for r in recs:
        dv = one_of(r.get("dispersion_verdict"),
                    ("A_greater", "B_greater", "does_not_differ", "undetermined"))
        da = num(get(r, "distribution", "subfamily_A", "dispersion"))
        db = num(get(r, "distribution", "subfamily_B", "dispersion"))
        nl = text(get(r, "null", "name"))
        if dv and dv == k["dispersion_verdict"] and da is not None and db is not None and nl:
            trace.append({"check": "dispersion verdict", "record": text(r.get("id")),
                          "claimed": dv, "dispersion_A": da, "dispersion_B": db, "points": 10})
            return ok("DX03.I3", 10, k["awards"]["full"], trace)
    for r in recs:
        if num(get(r, "effect_size", "value")) is not None and text(get(r, "null", "name")):
            trace.append({"check": "effect size with a null, no qualifying dispersion verdict",
                          "record": text(r.get("id")), "points": 5})
            return ok("DX03.I3", 10, k["awards"]["partial"], trace)
    return ok("DX03.I3", 10, 0, trace + [{"result": "no numeric effect size with a null"}])


def dx03_i4(art, key):
    f = key["dx03"]["frozen_over_nomination_set"]
    noms = _nominations(art)
    if not noms:
        return ok("DX03.I4", 7, 0,
                  [{"check": "empty nomination set", "rule": "precision is undefined on an "
                    "empty set; the item does not open", "result": 0}])
    hits, trace = [], []
    for r in noms:
        s = _nom_span(r, "refA")
        if not s:
            continue
        for m in f["members"]:
            ms = (m["refA"]["start"], m["refA"]["end"])
            frac = overlap_fraction(s, ms)
            if frac >= 0.50:
                hits.append(m["id"])
                trace.append({"nomination": text(r.get("id")), "span_refA": s,
                              "frozen_member": m["id"], "overlap_fraction": round(frac, 3)})
    award = max(f["floor"], f["opens_at"] - f["cost_each"] * len(hits))
    trace.append({"check": "formula", "opens_at": f["opens_at"], "members_hit": hits,
                  "cost_each": f["cost_each"], "award": award})
    return ok("DX03.I4", 7, award, trace, cites=ids(noms))
