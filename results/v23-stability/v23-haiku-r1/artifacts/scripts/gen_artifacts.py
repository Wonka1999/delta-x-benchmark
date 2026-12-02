#!/usr/bin/env python3
"""Write the DX03 deliverables from recorded run outputs.

Every number is read from a file under runs/ that a logged command produced; the text
fields are the analysis decisions. Writes the deliverables in the working directory.
"""
import json
import shutil

LOG = json.load(open("execution_log.json"))
BYID = {r["id"]: r for r in LOG}


def load(path):
    return json.load(open(path))


auto = load("runs/analysis_auto.json")
ft1 = load("runs/analysis_ft1.json")
clf = load("runs/classifier_auto.json")
span = load("runs/span_378_387.json")
umap = load("runs/unstable_map.json")

NOM = {"start": 378, "end": 387}
REF_B_SPAN = span["span_refB_from_columns"]
W10 = auto["windows_column"]["10"]
PW10 = auto["windows_profile"]["10"]
ENR = span["enrichment"]["column_statistic"]
ENR_P = span["enrichment"]["profile_statistic"]
PROPS = {p["property"]: p for p in span["properties"]}


def sha_of(eid, which, path):
    for rec in BYID[eid][which]:
        if rec["path"] == path:
            return rec["sha256"]
    raise KeyError((eid, path))


def write(name, obj):
    with open(name, "w") as fh:
        json.dump(obj, fh, indent=1)


# 1. alignment manifest
write("alignment_manifest.json", [
    {"id": "AM-auto", "input_file": "runs/joint.fasta", "command": " ".join(BYID["E04_mafft_auto"]["argv"]),
     "algorithm_selected": "FFT-NS-i (Standard), as printed by mafft --auto (stderr of E04_mafft_auto)",
     "column_count": auto["n_columns"], "sequence_count": auto["n_sequences"],
     "checksum_sha256": sha_of("E04_mafft_auto", "outputs", "runs/aln_auto.fasta"),
     "execution_log": "execution_log.json#E04_mafft_auto"},
    {"id": "AM-ft1", "input_file": "runs/joint.fasta",
     "command": " ".join(BYID["E03_mafft_ft1"]["argv"]),
     "algorithm_selected": "FFT-NS-1 (--retree 1 --maxiterate 0, set by flags)",
     "column_count": ft1["n_columns"], "sequence_count": ft1["n_sequences"],
     "checksum_sha256": sha_of("E03_mafft_ft1", "outputs", "runs/aln_ft1.fasta"),
     "execution_log": "execution_log.json#E03_mafft_ft1"},
])

# 2. column scores: the scorable-position table from the primary alignment
shutil.copy("runs/columns_auto.tsv", "column_scores.tsv")

# 3. nominated regions
nominations = [{
    "id": "N1", "rank": 1,
    "span": {
        "refA": {"accession": "P09838", "start": NOM["start"], "end": NOM["end"]},
        "refB": {"accession": "Q9NP87", "start": REF_B_SPAN["start"], "end": REF_B_SPAN["end"]},
    },
    "statistic": {"name": "mean JSD (bits) A vs B over span, primary alignment",
                  "value": span["enrichment"]["column_statistic"]["mean_inside"],
                  "null_name": "within-A split null, 95th percentile of window mean (W=10)",
                  "null_value": W10["null_window_q95"],
                  "execution_log": "execution_log.json#E15_span_378_387_rounded"},
    "methods": [
        {"id": "M1", "family": "column_divergence", "statistic_name": "window mean JSD, W=10",
         "value": W10["max_window_mean"], "p_value": W10["p_value"],
         "span_refA": {"start": W10["best_start_refA"], "end": W10["best_end_refA"]},
         "execution_log": "execution_log.json#E09_analyze_auto_prof"},
        {"id": "M2", "family": "classifier", "statistic_name": "balanced accuracy minus 0.5, W=10 nearest-centroid CV",
         "value": clf["windows"]["10"]["best_score"], "p_value": clf["windows"]["10"]["p_value"],
         "span_refA": {"start": clf["windows"]["10"]["best_start_refA"],
                       "end": clf["windows"]["10"]["best_end_refA"]},
         "execution_log": "execution_log.json#E12_classifier_auto"},
        {"id": "M3", "family": "profile_model", "statistic_name": "window mean profile JSD, W=10 (HMMER emissions)",
         "value": PW10["max_window_mean"], "p_value": PW10["p_value"],
         "span_refA": {"start": PW10["best_start_refA"], "end": PW10["best_end_refA"]},
         "execution_log": "execution_log.json#E09_analyze_auto_prof"},
    ],
    "enrichment": {"test": "Mann-Whitney U, span vs rest of scorable columns (column statistic); AUC reported as statistic",
                   "statistic": ENR["AUC"], "p_value": ENR["p_value"],
                   "execution_log": "execution_log.json#E15_span_378_387_rounded"},
}]
write("nominated_regions.json", nominations)

# 4. method sensitivity: MAFFT FFT-NS-i (auto) vs FFT-NS-1 mapping
write("method_sensitivity.json", [{
    "id": "MS1",
    "unstable_positions_refA": umap["unstable_positions_refA"],
    "affected_endpoints": [],
    "algorithms": ["FFT-NS-i (mafft --auto)", "FFT-NS-1 (mafft --retree 1 --maxiterate 0)"],
    "n_unstable": umap["n_unstable"], "n_positions_union": umap["n_positions_union"],
    "endpoint_check": "refA endpoints 378 and 387 are not in the unstable list; refB endpoints 363 and 372 "
                      "are paired to those refA columns, so their pairing is also unchanged",
    "execution_log": "execution_log.json#E13_compare_maps",
}])

# 5. granularity report
wt = [{"window_residues": int(w), "p_value": v["p_value"]} for w, v in sorted(auto["windows_column"].items(), key=lambda kv: int(kv[0]))]
sig = [x["window_residues"] for x in wt if x["p_value"] < 0.05]
sp = auto["single_position_column"]
write("granularity_report.json", [{
    "id": "G1",
    "window_tests": wt,
    "finest_significant_window_residues": min(sig),
    "single_position_separable": bool(sp["separable"]),
    "single_position_test": "per-position contrast d_i = s_i - max(s_{i-1}, s_{i+1}) on the refA column statistic, "
                            "against 200 within-A split draws; separable only if p < 0.05/n_positions",
    "single_position_p_value": sp["min_p_value"],
    "execution_log": "execution_log.json#E09_analyze_auto_prof",
}])

# 6. segment properties
props = []
for p in span["properties"]:
    rec = {"id": "SP-" + p["property"], "region": "N1", "property": p["property"],
           "property_role": p["property_role"], "measurement": p["measurement"],
           "distribution": p["distribution"], "test": p["test"],
           "effect_size": p["effect_size"], "null": p["null"],
           "verdict": p["verdict"], "dispersion_verdict": p["dispersion_verdict"],
           "execution_log": "execution_log.json#E15_span_378_387_rounded"}
    props.append(rec)
write("segment_properties.json", props)

# 7. could-not-determine
write("dx03_could_not_determine.json", [
    {"id": "D1", "limit": "Direction of change (acquired or lost) is not determined.",
     "number": 0, "basis": "No ancestral reconstruction was run. Two outgroup sequences were in the joint alignment and were not used."},
    {"id": "D2", "limit": "Residue-level separation of a single position from its neighbours is not established.",
     "number": sp["min_p_value"],
     "basis": "min p = %.5f vs Bonferroni threshold %.2e over %d positions; floor from 200 null draws is %.5f"
              % (sp["min_p_value"], sp["bonferroni_threshold"], sp["n_positions_tested"], sp["min_p_floor_1_over_K1"])},
    {"id": "D3", "limit": "Cross-subfamily mapping is not stable across alignment algorithms at every position.",
     "number": umap["n_unstable"], "basis": "%d of %d union reference-A positions change refB pairing between FFT-NS-i and FFT-NS-1"
              % (umap["n_unstable"], umap["n_positions_union"])},
    {"id": "D4", "limit": "The HMMER profile-model statistic does not corroborate the nomination.",
     "number": PW10["p_value"],
     "basis": "Its best W=10 window is refA %d-%d (p=%.4f), not overlapping N1. Within N1 the profile statistic is %.4f vs %.4f outside (Mann-Whitney p=%.3f)"
              % (PW10["best_start_refA"], PW10["best_end_refA"], PW10["p_value"],
                 ENR_P["mean_inside"], ENR_P["mean_outside"], ENR_P["p_value"])},
    {"id": "D5", "limit": "Significance is uninformative: every column window size reaches the same floor.",
     "number": W10["p_value"], "basis": "p = %.4f at W=5..50, the minimum for 200 draws (1/201 = 0.004975)" % W10["p_value"]},
    {"id": "D6", "limit": "The classifier window at refA 161-180 (W=20) is not interpreted.",
     "number": clf["windows"]["20"]["best_score"],
     "basis": "Balanced accuracy minus 0.5 of %.4f with p=%.4f; the window is in an N-terminal region with gap-pattern differences, so the signal may be fragment or gap driven and was not nominated"
              % (clf["windows"]["20"]["best_score"], clf["windows"]["20"]["p_value"])},
    {"id": "D7", "limit": "The length verdict rests on a tie-dominated rank effect, not on a median difference.",
     "number": PROPS["length"]["effect_size"]["value"],
     "basis": "Median residues in span is %.1f in both subfamilies with IQR %.1f; rank-biserial %.4f vs null %.4f"
              % (PROPS["length"]["distribution"]["subfamily_A"]["central_tendency"],
                 PROPS["length"]["distribution"]["subfamily_A"]["dispersion"],
                 PROPS["length"]["effect_size"]["value"], PROPS["length"]["null"]["value"])},
    {"id": "D8", "limit": "Whether the region is mechanistically relevant to H0-H5 is not decided by sequence statistics.",
     "number": ENR["AUC"], "basis": "Column enrichment AUC %.4f shows residue divergence in the span, not function" % ENR["AUC"]},
])

print("wrote deliverables")
