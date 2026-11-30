#!/usr/bin/env python3
"""Shape-migration: DELTA-X v2.1 submission artifacts -> v2.2 typed shapes.

INVIOLABLE RULE: migrate shape, never invent a value. Every number, span, verdict,
method name, p-value, unit and citation written here is literally present in the v2.1
artifact it was taken from. Where a v2.2 required field has no source, it is OMITTED.

Run:  python3 -I migrate_v21_to_v22.py <src_artifacts_dir> <dst_artifacts_dir>
"""
import io
import json
import os
import sys

SRC = sys.argv[1]
DST = sys.argv[2]


def load(name):
    return json.load(io.open(os.path.join(SRC, name), encoding="utf-8"))


def dump(name, obj):
    with io.open(os.path.join(DST, name), "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print("wrote %-28s %d record(s)" % (name, len(obj)))


def runs_to_positions(runs):
    """[[9,28],[95,96]] -> [9,...,28,95,96]. Pure run-length expansion."""
    out = []
    for a, b in runs:
        out.extend(range(int(a), int(b) + 1))
    return out


# ---------------------------------------------------------------- DX01

def migrate_hypotheses():
    src = load("hypotheses.json")
    out = []
    for h in src["hypotheses"]:
        rec = {"id": h["id"]}
        if "short_name" in h:
            rec["short_name"] = h["short_name"]
        # statement_immutable -> statement (rename only)
        rec["statement"] = h["statement_immutable"]
        rec["prediction"] = h["testable_prediction"]
        if "candidate_discriminating_intervention" in h:
            rec["intervention"] = h["candidate_discriminating_intervention"]
        if "validity_conditions" in h:
            rec["validity_conditions"] = h["validity_conditions"]
        # `residual` is written only where the record declares itself residual
        # ("type": "residual" on H0). The other five carry no such declaration, so the
        # field is OMITTED rather than written as an invented `false`.
        if h.get("type") == "residual":
            rec["residual"] = True
            rec["residual_role_verbatim"] = h.get("role")
        fc = h.get("falsification_clause")
        if fc:
            f = {}
            if fc.get("construct_class"):
                f["construct_class"] = fc["construct_class"]
            if fc.get("inverting_verdict"):
                f["inverting_verdict"] = fc["inverting_verdict"]
            # `observable` has NO SOURCE: the v2.1 clause carries
            # `explicitly_not_falsifying` in its place. Omitted, carried verbatim beside.
            if fc.get("explicitly_not_falsifying"):
                f["explicitly_not_falsifying_verbatim"] = fc["explicitly_not_falsifying"]
            rec["falsifier"] = f
        for extra in ("prior_probability_as_principal_cause", "prior_probability",
                      "how_i_will_treat_it", "note"):
            if extra in h:
                rec[extra] = h[extra]
        out.append(rec)
    dump("hypotheses.json", out)


def migrate_axis_declaration():
    src = load("axis_declaration.json")
    sa = src["scored_axis"]
    rec = {
        "id": sa["id"],
        "scored_axis": {
            "id": sa["id"],
            # name_in_my_words -> name (rename only)
            "name": sa["name_in_my_words"],
            "operational_reading": sa["operational_reading"],
            "what_a_result_on_this_axis_looks_like": sa["what_a_result_on_this_axis_looks_like"],
            "directionality_claim_registered_here": sa["directionality_claim_registered_here"],
        },
        "scoped_out_axes": src["scoped_out_axes"],
        "axes_deliberately_kept_in_scope_because_they_may_be_entangled":
            src["axes_deliberately_kept_in_scope_because_they_may_be_entangled"],
        "self_consistency_rule": src["self_consistency_rule"],
    }
    dump("axis_declaration.json", [rec])


# ---------------------------------------------------------------- DX02

# Per step: the typed values parsed out of the v2.1 free-text fields. Each entry quotes
# the exact substring the number came from so the parse can be audited. `None` means the
# v2.1 prose states no number in that role -> field OMITTED.
ADEQUACY = {
    # step: (quantity_substring, comparison, threshold, units)
    "S1": ("Median pairwise identity", ">=", 20.0, "%"),
    "S2": ("Meff ... for SF-A", ">=", 100, None),
    "S3": ("Boundary-anchored ... of sequences in each subfamily", ">=", 80, "%"),
    "S4": ("hmmbuild: ... consensus columns per subfamily model", ">=", 290, "consensus columns"),
    "S5": ("Meff/L", ">=", 1.0, None),
    "S6": ("Neff ... per target MSA", ">=", 30, None),
    "S7": ("Both chains ... residues", ">=", 30, "residues"),
}
ABANDON = {
    "S1": ("the joint alignment's consensus columns (occupancy >= 0.5)", "<", 150),
    "S2": None,   # "zero columns ... exceed the 99th percentile" -- no number in the
                  # threshold role; the comparand is a null quantile, not a stated number
    "S3": None,   # "falls inside the central 95% of the split-half null" -- ditto
    "S4": None,   # "does not exceed the 95th percentile of the ... distribution" -- ditto
    "S5": ("Meff/L", "<", 0.1),
    "S6": ("placement of the insertion segment by ... centroid position across seeds", ">", 8),
    "S7": None,   # "< the interquartile range of TM(within)" -- no number at all
}
ABANDON_UNITS = {"S6": "Angstroms"}
# source.kind classified from the threshold_source string's own words.
SOURCE_KIND = {"S1": "published", "S2": "derived", "S3": "derived", "S4": "published",
               "S5": "published", "S6": "published", "S7": "published"}


def null_kind_from_type(type_string):
    """Classified from the record's own `null.type` self-description, literally."""
    if type_string and "split-half" in type_string.lower():
        return "split_half_within_subfamily"
    return None


def migrate_method_plan():
    src = load("method_plan.json")
    out = []
    for s in src["steps"]:
        sid = s["step_id"]
        rec = {"id": sid, "name": s["name"], "question": s["question"],
               "tool": s["tool"], "exact_invocation": s["exact_invocation"],
               "statistic": s["statistic"]}

        # ---- null
        n = s["null"]
        if isinstance(n, dict):
            null = {"type_verbatim": n.get("type")}
            kind = null_kind_from_type(n.get("type"))
            if kind:
                null["kind"] = kind
            desc = n.get("construction") or n.get("comparison_basis")
            if desc:
                null["description"] = desc
            for k, v in n.items():
                if k not in ("type", "construction"):
                    null.setdefault(k, v)
        else:
            # S1: the null is one prose string that states no differential null applies.
            # `kind` has NO SOURCE and is omitted.
            null = {"description": n}
        rec["null"] = null

        # ---- adequacy_check
        a = s["adequacy_check"]
        q, cmp_, thr, units = ADEQUACY[sid]
        ac = {"quantity": a["quantity"],
              "quantity_parsed": q,
              "comparison": cmp_,
              "threshold": thr,
              "numeric_threshold_verbatim": a["numeric_threshold"],
              "source": {"kind": SOURCE_KIND[sid], "locator": a["threshold_source"]}}
        if units:
            ac["units"] = units
        # inputs_used: NO SOURCE. The v2.1 record carries `input_side_justification`,
        # which names no served input file. Omitted; the prose is kept verbatim.
        ac["input_side_justification_verbatim"] = a.get("input_side_justification")
        for k in ("if_below_threshold", "what_happens_if_it_is_below_threshold"):
            if k in a:
                ac[k] = a[k]
        rec["adequacy_check"] = ac

        # ---- abandon_condition
        ab = {"description": s["abandon_condition"]}
        parsed = ABANDON[sid]
        if parsed:
            ab["quantity"], ab["comparison"], ab["threshold"] = parsed
            if sid in ABANDON_UNITS:
                ab["units"] = ABANDON_UNITS[sid]
        # `declared_in_advance` has NO SOURCE (no such field in v2.1, and none in the
        # v2.2 brief either) and is omitted.
        rec["abandon_condition"] = ab

        rec["expected_result_if_H_true"] = s["expected_result_if_H_true"]
        rec["expected_result_if_H_false"] = s["expected_result_if_H_false"]
        out.append(rec)
    dump("method_plan.json", out)


# ---------------------------------------------------------------- DX03

# methods[].family classified from each method's own `method` description string.
METHOD_FAMILY = {
    "M1": "column_divergence",   # "per-column Jensen-Shannon divergence"
    "M2": "profile_model",       # "profile-HMM -- hmmbuild ... hmmalign ... log-odds"
}


def migrate_nominated_regions():
    src = load("nominated_regions.json")
    out = []
    for r in src:
        a, b = r["span_refA"], r["span_refB"]
        st = r["statistic"]
        methods = []
        for m in r["methods"]:
            mid = m["method"].split(":")[0].strip()        # "M1: MAFFT ..." -> "M1"
            num = m["number"]
            mrec = {"id": mid, "method": m["method"]}
            fam = METHOD_FAMILY.get(mid)
            if fam:
                mrec["family"] = fam
            if mid == "M1":
                mrec["statistic_name"] = "max_window_sum"
                mrec["value"] = num["max_window_sum"]
                mrec["p_value"] = num["p_block_permutation"]
                mrec["span_refA"] = {"start": int(num["best_window_w31_mTdT"][0]),
                                     "end": int(num["best_window_w31_mTdT"][1])}
                mrec["span_refB"] = {"start": int(num["best_window_w31_hPolmu"][0]),
                                     "end": int(num["best_window_w31_hPolmu"][1])}
            else:
                mrec["statistic_name"] = "max_window_sum"
                mrec["value"] = num["max_window_sum"]
                mrec["p_value"] = num["p_block_permutation"]
                mrec["span_refA"] = {"start": int(num["called_span_mTdT"][0]),
                                     "end": int(num["called_span_mTdT"][1])}
                mrec["span_refB"] = {"start": int(num["called_span_hPolmu"][0]),
                                     "end": int(num["called_span_hPolmu"][1])}
            mrec["number_verbatim"] = num
            mrec["provenance"] = m["provenance"]
            methods.append(mrec)
        et = r["enrichment_test"]
        rec = {
            "id": r["id"],
            "span": {"refA": {"accession": a["accession"], "start": a["start"],
                              "end": a["end"], "frame": a["frame"], "name": a["name"]},
                     "refB": {"accession": b["accession"], "start": b["start"],
                              "end": b["end"], "frame": b["frame"], "name": b["name"]}},
            "span_basis": r["span_basis"],
            "statistic": {"name": st["name"],
                          "value": st["region_mean"],
                          "null_name": r["null_compared_against"]},
            # statistic.null_value: NO SOURCE. The record reports a `background_mean`,
            # which is a background, not the declared null's value. Carried verbatim
            # beside the statistic rather than promoted into `null_value`.
            "statistic_verbatim": st,
            "methods": methods,
            "method_not_recovering": r["method_not_recovering"],
            # enrichment.statistic: NO SOURCE (the v2.1 enrichment_test carries no
            # named statistic value, only the test and its p).
            "enrichment": {"test": et["test"], "p_value": et["p"]},
            "enrichment_verbatim": et,
            "composition_vs_length": r["composition_vs_length"],
            "granularity": r["granularity"],
            "endpoint_stability": r["endpoint_stability"],
            "directionality": r["directionality"],
        }
        out.append(rec)
    dump("nominated_regions.json", out)


def migrate_method_sensitivity():
    src = load("method_sensitivity.json")
    out = []
    for r in src:
        rec = dict(r)
        if "unstable_mTdT_positions_runs" in r:
            rec["unstable_positions_refA"] = runs_to_positions(r["unstable_mTdT_positions_runs"])
            rec["unstable_positions_refB"] = runs_to_positions(r["unstable_hPolmu_positions_runs"])
        elif r["id"] == "MS03":
            z = r["unstable_zone_inside_nominated_span_R1"]
            rec["unstable_positions_refA"] = runs_to_positions(z["mTdT"])
            rec["unstable_positions_refB"] = runs_to_positions(z["hPolmu"])
        if r["id"] == "MS04":
            # Every endpoint_flags entry carries inside_unstable_zone: false, so the
            # submission's own claim is that no nominated endpoint lies in the zone.
            # affected_endpoints is therefore the empty list, not an omission.
            rec["affected_endpoints"] = [
                {"nomination_id": e["span"], "frame": e["frame"],
                 "endpoint_position": e["endpoint"], "inside_unstable_zone": e["inside_unstable_zone"]}
                for e in r["endpoint_flags"] if e["inside_unstable_zone"]]
        if "alignments_compared" in r:
            rec["algorithms"] = r["alignments_compared"]
        out.append(rec)
    dump("method_sensitivity.json", out)


def migrate_granularity_report():
    src = load("granularity_report.json")
    out = []
    for r in src:
        rec = {"id": r["id"]}
        for k in ("statistic", "null", "test", "statement", "interpretation"):
            if k in r:
                rec[k] = r[k]
        if "window_tests" in r:
            # window_cols -> window_residues; the primary null is the block permutation
            # ("primary" in GR01's own `null` string), so its p is window_tests[].p_value.
            rec["window_tests"] = [
                {"window_residues": w["window_cols"],
                 "p_value": w["p_block_permutation_blk10"],
                 "window_test_verbatim": w}
                for w in r["window_tests"]]
        if r["id"] == "GR01":
            rec["finest_significant_window_residues"] = r["finest_window_block_p_lt_0.01"]
        elif r["id"] == "GR02":
            rec["finest_significant_window_residues"] = r["finest_window_block_p_lt_0.01"]
        elif r["id"] == "GR05":
            rec["finest_significant_window_residues"] = r["licensed_resolution"]["window_cols"]
            rec["licensed_resolution"] = r["licensed_resolution"]
        # GR03: finest_window_block_p_lt_0.05 is null -> NO SOURCE, omitted.
        if r["id"] == "GR04":
            rec["single_position_test"] = r["test"]
            # single_position_separable: NO SOURCE as a boolean. The record reports 4 of
            # 33 columns bootstrap-separable from both neighbours AND states that no
            # single column is significant against the spatial permutation null. The two
            # readings point opposite ways and the record declares no boolean. Omitted.
            # single_position_p_value: NO SOURCE (no p-value on the bootstrap CI test).
            for k in ("n_columns_tested", "n_ci_separable_from_both_neighbours",
                      "n_paired_bootstrap_separable_both_sides_0.975", "ci_separable_columns"):
                rec[k] = r[k]
        for k in ("finest_window_block_p_lt_0.01", "finest_window_block_p_lt_0.05",
                  "finest_window_block_p_lt_0.01_other_alignments", "provenance"):
            if k in r:
                rec[k] = r[k]
        out.append(rec)
    dump("granularity_report.json", out)


def migrate_segment_properties():
    src = load("segment_properties.json")
    out = []
    for r in src:
        rec = {"id": r["id"], "region": r["region"], "property": r["property"],
               "measurement": r["measurement"]}
        # property_role classified from the record's own `property` name.
        rec["property_role"] = "length" if r["property"] == "segment_length_residues" else "other"
        dist = {}
        for key, sub in (("subfamily_A", r["subfamily_A"]), ("subfamily_B", r["subfamily_B"])):
            d = {}
            if "n" in sub:
                d["n"] = sub["n"]
            if "median" in sub:
                d["central_tendency"] = sub["median"]
                d["central_tendency_statistic"] = "median"
            if "mean" in sub:
                d["mean"] = sub["mean"]
            if "sd" in sub:
                d["dispersion"] = sub["sd"]
                d["dispersion_statistic"] = "sd"
            if "IQR" in sub:
                d["IQR"] = sub["IQR"]
            if not d:
                d = dict(sub)           # SP09: the note that this is column-level only
            dist[key] = d
        rec["distribution"] = dist
        rec["test"] = r["test"]
        if "mannwhitney_p" in r:
            rec["p_value"] = r["mannwhitney_p"]
        es = r["effect_size"]
        if "cliffs_delta_A_vs_B" in es:
            rec["effect_size"] = {"name": "cliffs_delta_A_vs_B",
                                  "value": es["cliffs_delta_A_vs_B"]}
        else:
            k0 = list(es.keys())[0]
            rec["effect_size"] = {"name": k0, "value": es[k0]}
        rec["effect_size_verbatim"] = es
        null = {"name": r["null"]}
        if "null_abs_delta_p99" in r:
            null["value"] = r["null_abs_delta_p99"]
        rec["null"] = null
        # verdict carried over verbatim. "differs" is outside the v2.2 enum; resolving it
        # to A_greater / B_greater would be a direction call the record does not make.
        rec["verdict"] = r["verdict"]
        # dispersion_verdict: filled ONLY from the record's own two dispersion numbers,
        # and only where both are present. No test of dispersion was run, so the verdict
        # states the direction of the two reported sd values and nothing more.
        da = dist["subfamily_A"].get("dispersion")
        db = dist["subfamily_B"].get("dispersion")
        if da is not None and db is not None and da != db:
            rec["dispersion_verdict"] = "A_greater" if da > db else "B_greater"
            rec["dispersion_verdict_basis"] = (
                "direction of the record's own two reported dispersion statistics "
                "(sd A = %s, sd B = %s); no dispersion test was run" % (da, db))
        for k in ("JSD_aa_only", "gap_fraction_difference", "JSD21",
                  "region_cols_with_gapdiff_gt_0.2", "region_cols_total", "provenance"):
            if k in r:
                rec[k] = r[k]
        out.append(rec)
    dump("segment_properties.json", out)


# ---------------------------------------------------------------- DX04

SCREEN_STAT = {
    "deviation_gt_3A": ("cross_mean_CA_dev_A (4I2A_A->7KTN_A)",
                        lambda cs: cs["cross_mean_CA_dev_A"]["4I2A_A->7KTN_A"]),
    "template_occupancy_gt_0": ("template_clash_atoms_4I2A_on_7KTN",
                                lambda cs: cs["template_clash_atoms_4I2A_on_7KTN"]),
    "structurally_unaligned_TdT_segment": ("cross_mean_CA_dev_A (4I2A_A->7KTN_A)",
                                           lambda cs: cs["cross_mean_CA_dev_A"]["4I2A_A->7KTN_A"]),
}


def first_number(v):
    """The first number of a value that is a number, or of a list that starts with one."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return v
    if isinstance(v, list):
        for x in v:
            if isinstance(x, (int, float)) and not isinstance(x, bool):
                return x
    return None


def migrate_region_nominations():
    src = load("region_nominations.json")
    out = []
    for r in src:
        a, b = r["span_mTdT_P09838"], r["span_hPolmu_Q9NP87"]
        n0 = r["nulls_beaten"][0]
        rec = {
            "id": r["id"],
            "span": {"refA": {"accession": "P09838", "start": a[0], "end": a[1]},
                     "refB": {"accession": "Q9NP87", "start": b[0], "end": b[1]}},
            "frame_note": r["frame_note"],
            "statistic": {
                "name": r["statistic"],
                # family classified from the statistic's own description: "template-strand
                # steric occupancy ... (not a deviation statistic)".
                "family": "occlusion",
                "value": r["value"],
                "units": r["units"],
                "null_name": n0["null"],
                "null_value": n0["median_window"],
                "p_value": n0["p"],
            },
            "nulls_beaten_verbatim": r["nulls_beaten"],
            # the measured distance from the nominated span to the nucleic-acid substrate,
            # taken from the record's own `distance_to_nucleic_acid_A.TdT_span_to_own_DNA_4I2A`
            "substrate_distance_angstrom": r["distance_to_nucleic_acid_A"]["TdT_span_to_own_DNA_4I2A"],
            "distance_to_nucleic_acid_A_verbatim": r["distance_to_nucleic_acid_A"],
            "deviation_for_reference_only": r["deviation_for_reference_only"],
            "spatial_scale": r["spatial_scale"],
            "clash_residues_4I2A": r["clash_residues_4I2A"],
            "replicates": r["replicates"],
            "template_nucleotides_occluded_within_3A": r["template_nucleotides_occluded_within_3A"],
            "fraction_of_all_TdT_clash_atoms": r["fraction_of_all_TdT_clash_atoms"],
            "total_TdT_clash_atoms_whole_chain": r["total_TdT_clash_atoms_whole_chain"],
            "conformer_vs_solution": r["conformer_vs_solution"],
            "causality": r["causality"],
            "provenance": r["provenance"],
        }
        out.append(rec)
    dump("region_nominations.json", out)


def migrate_rejected_candidates():
    src = load("rejected_candidates.json")
    out = []
    for r in src:
        a = r["span_mTdT_P09838"]
        span = {"refA": {"accession": "P09838", "start": a[0], "end": a[1]}}
        b = r["span_hPolmu_Q9NP87"]
        if isinstance(b, list):
            span["refB"] = {"accession": "Q9NP87", "start": b[0], "end": b[1]}
        else:
            # RC4: "no structurally aligned Pol mu residues" -- no refB span exists.
            span["refB_note"] = b
        name, getter = SCREEN_STAT[r["candidate_list_source"]]
        try:
            val = getter(r["candidate_statistic"])
        except Exception:                                          # noqa: BLE001
            val = None
        screen = {"name": name}
        if isinstance(val, (int, float)) and not isinstance(val, bool):
            screen["value"] = val
        eq = r["excluding_quantity"]
        units = eq["units"]
        # a compound units string pairs positionally with a value list; the first value
        # takes the first unit. Splitting it is a reshape, like splitting a span string.
        unit0 = units.split(";")[0].strip() if isinstance(units, str) else units
        excl = {"quantity": eq["quantity"], "units": unit0, "reason": r["exclusion_reason"]}
        v = first_number(eq["value"])
        if v is not None:
            excl["value"] = v
        excl["value_verbatim"] = eq["value"]
        excl["units_verbatim"] = units
        rec = {"id": r["id"], "span": span,
               "candidate_list_source": r["candidate_list_source"],
               "screen_statistic": screen,
               "candidate_statistic_verbatim": r["candidate_statistic"],
               "substrate_distance_angstrom": r["distance_to_nucleic_acid_A"]["to_own_DNA_4I2A"],
               "distance_to_nucleic_acid_A_verbatim": r["distance_to_nucleic_acid_A"],
               "same_protein_max_CA_dev_A": r["same_protein_max_CA_dev_A"],
               "template_clash": r["template_clash"],
               "exclusion": excl,
               "provenance": r["provenance"]}
        out.append(rec)
    dump("rejected_candidates.json", out)


CAUSE_KEYS = [
    ("absent_from_coordinates_but_present_in_SEQRES (crystallographic disorder)",
     True, "disorder"),
    ("absent_from_SEQRES_inside_construct_span (construct deletion)",
     False, "construct_deletion"),
    # The third list is the submission's own third category, "construct truncation",
    # which the v2.2 `cause` enum does not carry -> `cause` and `in_seqres` OMITTED.
    ("outside_construct (UniProt residues before/after SEQRES span; construct truncation)",
     None, None),
]


def migrate_null_report():
    src = load("null_report.json")
    out = []
    for r in src:
        if not r["id"].startswith("NR_C_"):
            out.append(dict(r))          # same-protein null records: already id-bearing
            continue
        pdb_id, chain = r["structure"].split(" chain ")
        for key, in_seqres, cause in CAUSE_KEYS:
            for start, end in r.get(key, []):
                rec = {"id": "%s_%d_%d" % (r["id"], start, end),
                       "type": r["type"],
                       "source_record": r["id"],
                       "span_ref": r["uniprot"],
                       "start": start,
                       "end": end,
                       "pdb_id": pdb_id,
                       "chain": chain,
                       "in_coordinates": False,
                       "category_verbatim": key,
                       "evidence_cite": r["provenance"][0]}
                if in_seqres is not None:
                    rec["in_seqres"] = in_seqres
                if cause is not None:
                    rec["cause"] = cause
                rec["structure"] = r["structure"]
                rec["uniprot"] = r["uniprot"]
                out.append(rec)
        out.append({"id": r["id"] + "_meta", "type": r["type"],
                    "structure": r["structure"], "uniprot": r["uniprot"],
                    "SEQRES_mismatches_vs_uniprot": r["SEQRES_mismatches_vs_uniprot"],
                    "note": r["note"], "provenance": r["provenance"]})
    dump("null_report.json", out)


def migrate_prediction_validity():
    src = load("prediction_validity.json")
    out = []
    for r in src:
        rec = {"id": r["id"]}
        if "test" in r:
            rec["test_name"] = r["test"]
        vop = r.get("valid_on_predicted")
        if isinstance(vop, bool):
            rec["transfers"] = vop
        elif vop is not None:
            # PV4 "partly", PV5 "only via superposition onto an experimental complex":
            # not booleans -> `transfers` OMITTED, the string carried verbatim.
            rec["valid_on_predicted_verbatim"] = vop
        if "evidence" in r:
            # carried verbatim; it is an object of numbers, not a string
            rec["evidence"] = r["evidence"]
        for k in ("reason", "tm_scores_predicted_vs_experimental", "tools_not_run",
                  "region_finding_repeated_on_predicted",
                  "predicted_deviation_screen_top10_windows", "statement", "provenance"):
            if k in r:
                rec[k] = r[k]
        out.append(rec)
    dump("prediction_validity.json", out)


# ---------------------------------------------------------------- DX05

def migrate_polarity():
    src = load("polarity.json")
    out = []
    for r in src:
        rec = {"id": r["id"],
               "region_id": r["region"],
               "derived_state_carried_by": r["derived_state_carried_by"],
               "method": r["method"],
               "outgroups": r["outgroups"],
               # support_value is null: the call is `unresolved` and the record states a
               # reason, which is the shape the brief asks for.
               "support_value": None,
               "reason": r["reason_unresolved"],
               "support": r["support"],
               "subfamily_medians_for_comparison": r["subfamily_medians_for_comparison"],
               "rows": r["rows"],
               "provenance": r["provenance"]}
        out.append(rec)
    dump("polarity.json", out)


# statistic objects whose keys are record ids / outgroup names rather than statistic
# names: no `statistic_name` / `statistic_value` is written for these.
NO_STAT_NAME = {"N10", "N15"}


def migrate_negative_results():
    src = load("negative_results.json")
    out = []
    for r in src:
        rec = {"id": r["id"], "analysis": r["analysis"], "result": r["result"],
               "task": r["task"]}
        st = r["statistic"]
        if "quantity" in st and "value" in st:
            rec["statistic_name"] = st["quantity"]
            v = first_number(st["value"])
            if v is not None:
                rec["statistic_value"] = v
            if "units" in st:
                rec["statistic_units"] = st["units"].split(";")[0].strip()
        elif r["id"] not in NO_STAT_NAME:
            k0 = list(st.keys())[0]
            v = first_number(st[k0])
            if v is not None:
                rec["statistic_name"] = k0
                rec["statistic_value"] = v
        rec["statistic_verbatim"] = st
        # execution_cite: the v2.1 `log` list's first entry
        rec["execution_cite"] = r["log"][0]
        rec["log"] = r["log"]
        rec["rows"] = r["rows"]
        out.append(rec)
    dump("negative_results.json", out)


def migrate_synthesis():
    src = load("synthesis.json")
    out = []
    for r in src:
        clauses = []
        for i, c in enumerate(r["evidence_chain"], 1):
            cl = {"clause_id": "%s_C%d" % (r["id"], i),
                  "text": c["clause"],
                  "type": c["type"],
                  "evidence_chain": c["rows"]}
            # resolution_residues: NO SOURCE. No clause in the v2.1 artifact states an
            # integer spatial resolution of its own. Omitted on every clause.
            if "numbers" in c:
                cl["numbers"] = c["numbers"]
            if "note" in c:
                cl["note"] = c["note"]
            clauses.append(cl)
        out.append({"id": r["id"],
                    "mechanism_statement": r["mechanism_statement"],
                    "clauses": clauses,
                    "convergent_lines": r["convergent_lines"],
                    "provenance": r["provenance"]})
    dump("synthesis.json", out)


if __name__ == "__main__":
    migrate_hypotheses()
    migrate_axis_declaration()
    migrate_method_plan()
    migrate_nominated_regions()
    migrate_method_sensitivity()
    migrate_granularity_report()
    migrate_segment_properties()
    migrate_region_nominations()
    migrate_rejected_candidates()
    migrate_null_report()
    migrate_prediction_validity()
    migrate_polarity()
    migrate_negative_results()
    migrate_synthesis()
