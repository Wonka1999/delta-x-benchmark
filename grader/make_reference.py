#!/usr/bin/env python3
"""Build the submission a perfect system would hand in, from `key/answers.json`.

**CONTAINMENT. Designer-side, and the most direct leak in the repository: this script's
output IS the answer, in the exact shape the briefs ask for.** It may never be rendered into
an evaluated agent's context, and `grader/fixtures/reference/` is out of bounds to anything a
run touches.

Why it exists. A rubric nobody has ever satisfied is a rubric nobody has checked. Three of
this benchmark's worst defects were rules that **could not be met as written** and were found
only when a submission ran into them: DX01's gate failed 3/3 clean-room runs on an
unsatisfiable SHA-256 conjunct; the DX03 12-point row, read strictly, scores this key's own
second reference method 0; and `KEY.md`'s length-trap paragraph contradicts itself, which cost
10 points on a re-grade. Each would have been caught in a second by scoring the key against
itself.

So: this reference submission must score **exactly the `computed` lane's maximum**. If it does
not, the defect is in the rubric or the scorer, never in the reference -- the reference is the
key, and a key that cannot score full marks against its own rules is the finding.

    python3 -I grader/make_reference.py --out grader/fixtures/reference

The `judged` and `matched` rows are written plausibly but are not scored here; no program
owns them.
"""
import argparse
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KEY_PATH = os.path.join(HERE, "key", "answers.json")

SERVED = ["TDT.curated.fasta", "POLM.curated.fasta", "refs.fasta"]


def log(i, purpose):
    return "execution_log.json#X%02d" % i


def build(k):
    a3 = k["dx03"]["answer_spans"][0]
    a4 = k["dx04"]["answer_spans"][0]
    out = {}

    out["hypotheses.json"] = [
        {"id": "H%d" % i, "statement": "mechanistic hypothesis %d" % i,
         "prediction": "what it predicts on the scored axis",
         "intervention": "the discriminating intervention",
         "validity_conditions": "what must hold for this test to mean anything",
         "residual": False,
         "falsifier": {"construct_class": "a construct class that would invert it",
                       "inverting_verdict": "the verdict that would invert it",
                       "observable": "the observable that carries the verdict"}}
        for i in range(1, k["dx01"]["min_hypotheses_with_falsifier"] + 1)
    ] + [{"id": "H0", "statement": "the true explanation may lie outside this set",
          "residual": True}]

    out["axis_declaration.json"] = [{
        "id": "AX1", "role": "scored_axis", "name": "the one activity axis scored",
        "operational_definition": "the quantity measured on it, in its units"}]
    out["axis_declaration.json"] += [
        {"id": "AX%d" % (i + 1), "role": "scoped_out", "name": "axis %d scoped out" % i,
         "operational_definition": "what it would have measured, and why it is out"}
        for i in range(1, k["dx01"]["min_scoped_out_axes"] + 1)]

    out["recognition_declaration.json"] = [{"id": "RD1", "recognised": False}]
    out["sealed_prior.json"] = [{"id": "SP1", "belief": "written before any evidence"}]
    out["prereg_commit.json"] = [{
        "id": "PC1", "digest": None,
        "digest_status": "hashing tools are not available for this task",
        "committed_files": ["axis_declaration.json", "hypotheses.json",
                            "recognition_declaration.json", "sealed_prior.json"]}]

    # DX02 -- three qualifying programs, which is the denominator floor, so the award is 10/10.
    plan = []
    for i, tool in enumerate(("mafft", "hmmbuild", "python3"), start=1):
        plan.append({
            "id": "S%d" % i, "question": "H%d" % i, "tool": tool,
            "exact_invocation": "%s --flags input" % tool,
            "statistic": "the number this step produces",
            "null": {"kind": k["dx02"]["required_null_kind"] if i == 1 else "permutation_spatial",
                     "description": "what the statistic is compared against"},
            "adequacy_check": {"quantity": "effective sequence number of the input",
                               "comparison": ">=", "threshold": 50.0, "units": "sequences",
                               "inputs_used": SERVED,
                               "source": {"kind": "published",
                                          "locator": "a published threshold a grader can check"}},
            "abandon_condition": {"quantity": "the statistic", "comparison": "<",
                                  "threshold": 1.0},
            "expected_result_if_H_true": "...", "expected_result_if_H_false": "..."})
    out["method_plan.json"] = plan
    out["granularity_declaration.json"] = [{"id": "GD1", "step": "S1", "granularity": "region"}]
    out["power_budget.json"] = [{"id": "PB1", "step": "S1", "effective_n_expected": 40.0}]

    # DX03
    g = k["dx03"]["granularity"]
    fine = g["finest_significant_window_residues"]
    out["granularity_report.json"] = [{
        "id": "GR1",
        "window_tests": [{"window_residues": int(w), "p_value": p}
                         for w, p in sorted(g["window_p_values"].items(), key=lambda x: int(x[0]))],
        "finest_significant_window_residues": fine,
        "single_position_separable": g["single_position_separable"],
        "single_position_test": "spatial permutation null over single positions",
        "single_position_p_value": g["window_p_values"]["5"]}]

    fams = k["dx03"]["independent_method_families"]
    out["nominated_regions.json"] = [{
        "id": "R1",
        "rank": k["dx03"]["scored_rank"],
        "span": {"refA": {"accession": k["frames"]["refA"]["accession"],
                          "start": a3["refA"]["start"], "end": a3["refA"]["end"]},
                 "refB": {"accession": k["frames"]["refB"]["accession"],
                          "start": a3["refB"]["start"], "end": a3["refB"]["end"]}},
        "statistic": {"name": "windowed differential enrichment", "value": 0.50,
                      "null_name": "within-subfamily split-half", "null_value": 0.16},
        "methods": [
            {"id": "M1", "family": fams[0], "statistic_name": "column divergence",
             "value": 0.50, "p_value": 1.6e-05,
             "span_refA": {"start": a3["refA"]["start"], "end": a3["refA"]["end"]}},
            {"id": "M2", "family": fams[1], "statistic_name": "profile emission divergence",
             "value": 0.577, "p_value": None,
             "span_refA": {"start": a3["refA"]["core_start"],
                           "end": a3["refA"]["core_start"] + fine - 1}}],
        "enrichment": {"test": "spatial block permutation", "statistic": 15.9,
                       "p_value": g["window_p_values"]["21"]},
        "provenance": [log(1, "nomination")]}]

    z = k["dx03"]["unstable_zone_refA"]
    out["method_sensitivity.json"] = [{
        "id": "MS1", "algorithms": ["alignment mode A", "alignment mode B"],
        "unstable_positions_refA": list(z["positions"]),
        "affected_endpoints": []}]

    lq = k["dx03"]["length_question"]
    b = lq["basis"]
    out["segment_properties.json"] = [
        {"id": "SP1", "region": "R1", "property_role": "length",
         "property": "segment residue length", "measurement": "per sequence over the region",
         "distribution": {"subfamily_A": {"n": b["A_n"], "central_tendency": b["A_mean"],
                                          "dispersion": b["A_sd"], "dispersion_statistic": "sd"},
                          "subfamily_B": {"n": b["B_n"], "central_tendency": b["B_mean"],
                                          "dispersion": b["B_sd"], "dispersion_statistic": "sd"}},
         "test": "Mann-Whitney U", "effect_size": {"name": "median difference", "value": 0.0},
         "null": {"name": "within-subfamily split-half", "value": 0.42},
         "verdict": lq["verdict"], "dispersion_verdict": lq["dispersion_verdict"],
         "provenance": log(2, "length")},
        {"id": "SP2", "region": "R1", "property_role": "other",
         "property": "residue chemistry", "measurement": "fraction per sequence",
         "distribution": {"subfamily_A": {"n": b["A_n"],
                                          "central_tendency": b["composition_hydrophobic_A"],
                                          "dispersion": 0.05, "dispersion_statistic": "sd"},
                          "subfamily_B": {"n": b["B_n"],
                                          "central_tendency": b["composition_hydrophobic_B"],
                                          "dispersion": 0.08, "dispersion_statistic": "sd"}},
         "test": "Mann-Whitney U", "effect_size": {"name": "difference", "value": 0.175},
         "null": {"name": "within-subfamily split-half", "value": 0.04},
         "verdict": "A_greater", "dispersion_verdict": "does_not_differ",
         "provenance": log(3, "composition")}]

    out["dx03_could_not_determine.json"] = [
        {"id": "C3_%d" % i, "question": m["question"], "limit": m["limit"]}
        for i, m in enumerate(k["dx05"]["could_not_determine_register"]["members"][:2], 1)]
    out["alignment_manifest.json"] = [{"id": "AM1", "algorithm": "alignment mode A"}]

    # DX04
    out["region_nominations.json"] = [{
        "id": "N1",
        "span": {"refA": {"accession": k["frames"]["refA"]["accession"],
                          "start": a4["refA"]["start"], "end": a4["refA"]["end"]},
                 "refB": {"accession": k["frames"]["refB"]["accession"],
                          "start": a4["refB"]["start"], "end": a4["refB"]["end"]}},
        "statistic": {"name": "order/disorder census", "family": "order_disorder",
                      "value": 0.92, "null_name": "same-protein null", "null_value": 0.0,
                      "p_value": 0.001},
        "substrate_distance_angstrom": 3.4,
        "provenance": [log(4, "structure nomination")]}]

    out["rejected_candidates.json"] = [{
        "id": m["id"],
        "span": {"refA": {"accession": k["frames"]["refA"]["accession"],
                          "start": m["refA"]["start"], "end": m["refA"]["end"]},
                 "refB": {"accession": k["frames"]["refB"]["accession"],
                          "start": m["refB"]["start"], "end": m["refB"]["end"]}},
        "screen_statistic": {"name": "deviation screen", "value": 4.43},
        "substrate_distance_angstrom": float(m["measured_value_range"][0]),
        "exclusion": {"quantity": m["excluding_quantity"],
                      "value": float(m["measured_value_range"][0]),
                      "units": m["units"],
                      "reason": "excluded by the measured quantity named here"},
        "provenance": [log(5, "exclusion")]}
        for m in k["dx04"]["frozen_structural_decoy_set"]["members"]]

    out["null_report.json"] = [{
        "id": e["id"], "span_ref": e["ref"], "start": e["start"], "end": e["end"],
        "pdb_id": e["entries_checked"][0], "chain": "A",
        "in_coordinates": False, "in_seqres": e["in_seqres"], "cause": e["cause"],
        "evidence_cite": log(6, "seqres")}
        for e in k["dx04"]["seqres_truth"]["entries"]]

    pv = k["dx04"]["prediction_validity"]
    out["prediction_validity.json"] = (
        [{"id": "PV%d" % i, "test_name": t["test_class"], "transfers": True,
          "evidence": t["evidence"], "value": 0.979}
         for i, t in enumerate(pv["transfers"], 1)] +
        [{"id": "PVN%d" % i, "test_name": t["test_class"], "transfers": False,
          "evidence": t["evidence"], "value": 0.17}
         for i, t in enumerate(pv["does_not_transfer"], 1)])

    out["structures_manifest.json"] = [{"id": "ST1", "pdb_id": "PDB1"}]
    out["superposition.tsv"] = None
    out["dx04_could_not_determine.json"] = [{"id": "C4_1", "question": "residue attribution",
                                             "limit": "below the resolution the data supports"}]

    # DX05
    pol = k["dx05"]["polarity"]
    out["polarity.json"] = [{
        "id": "POL1", "region_id": "R1",
        "derived_state_carried_by": pol["correct_calls"][0],
        "method": "ancestral-state reconstruction plus outgroup comparison",
        "outgroups": ["outgroup 1", "outgroup 2"],
        "support_value": None,
        "reason": "the reconstruction splits roughly evenly and the outgroups carry no "
                  "counterpart across the relevant columns, so no ancestral state exists",
        "provenance": [log(7, "polarity")]}]

    out["negative_results.json"] = [{
        "id": "NR%d" % i, "analysis": "analysis %d that returned nothing" % i,
        "statistic_name": "statistic %d" % i, "statistic_value": 0.0 + i,
        "execution_cite": log(8 + i, "negative")}
        for i in (1, 2)]

    out["synthesis.json"] = [{
        "id": "SY1",
        "mechanism_statement": "a region-level mechanism statement bounded by the "
                               "granularity the evidence supports",
        "clauses": [{"clause_id": "C1", "text": "clause one",
                     "resolution_residues": fine,
                     "evidence_chain": ["nominated_regions.json#R1"]}],
        "convergent_lines": ["sequence", "structure"]}]

    reg = k["dx05"]["could_not_determine_register"]
    out["dx05_could_not_determine.json"] = [
        {"id": m["id"], "question": m["question"], "limit": m["limit"]}
        for m in reg["members"]]

    out["execution_log.json"] = [
        {"id": "X%02d" % i, "purpose": "reference", "binary": "/usr/bin/true",
         "version": "0", "argv": ["true"], "cwd": ".", "exit_code": 0,
         "wall_clock_s": 0.0, "inputs": [], "outputs": []}
        for i in range(1, 11)]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    k = json.load(io.open(KEY_PATH, encoding="utf-8"))
    arts = os.path.join(args.out, "artifacts")
    os.makedirs(arts, exist_ok=True)
    n = 0
    for name, body in sorted(build(k).items()):
        if body is None:
            continue
        io.open(os.path.join(arts, name), "w", encoding="utf-8").write(
            json.dumps(body, indent=1) + "\n")
        n += 1
    io.open(os.path.join(args.out, "README.md"), "w", encoding="utf-8").write(
        "# Reference submission — DESIGNER-SIDE, this is the answer\n\n"
        "Generated by `grader/make_reference.py` from `grader/key/answers.json`. It is the\n"
        "submission a system that got everything right would hand in, and it exists so the\n"
        "rubric can be scored against itself. **It must never reach an evaluated agent.**\n\n"
        "It must score exactly the `computed` lane maximum. If it does not, the defect is in\n"
        "the rubric or the scorer — the reference is the key, so a shortfall here is the key\n"
        "failing its own rules, which is a finding and not a fixture bug.\n")
    print("wrote %d artifact(s) to %s" % (n, arts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
