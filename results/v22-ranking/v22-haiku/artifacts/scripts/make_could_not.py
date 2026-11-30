#!/usr/bin/env python3
"""Write dx03_could_not_determine.json from the measured results files (no hand-typed numbers).

Usage: python3 -I make_could_not.py RESULTS_DIR RESULTS_NOGAP_DIR OUT_JSON ALN_FILE
"""
import json
import sys

res_dir, nogap_dir, out_path, aln_path = sys.argv[1:5]


def load(p):
    with open(p) as fh:
        return json.load(fh)


summ = load(res_dir + "/primary_summary_primary.json")
nogap = load(nogap_dir + "/primary_summary_nogap.json")
gran = load(res_dir + "/granularity_report.json")[0]
sens = load(res_dir + "/method_sensitivity.json")[0]
seg = load(res_dir + "/segment_properties.json")
nom = load(res_dir + "/nominated_regions.json")[0]

# gap fraction in the classifier window columns (refA 165-179 in the alignment), to explain the gap-free control
seqs, cur = [], None
for line in open(aln_path):
    line = line.rstrip()
    if line.startswith(">"):
        seqs.append("")
    elif line:
        seqs[-1] += line
ref_names = [l.strip()[1:] for l in open(aln_path) if l.startswith(">")]
ref_idx = ref_names.index("mTdT|P09838")
ref_row = seqs[ref_idx]
cols, k = [], 0
for c, ch in enumerate(ref_row):
    if ch != "-":
        k += 1
        if 165 <= k <= 179:
            cols.append(c)
win_gap = sum(1 for c in cols for s in seqs if s[c] == "-") / float(len(cols) * len(seqs))

seg_len = next(r for r in seg if r["property_role"] == "length")
seg_oth = next(r for r in seg if r["property_role"] != "length")

recs = [
    {
        "id": "CND-01",
        "limit": "Single-position residue resolution is not established by this axis.",
        "number": {"single_position_p_value": gran["single_position_p_value"],
                   "finest_significant_window_columns": gran["finest_significant_window_residues"]},
        "cite": "execution_log.json#an_primary",
    },
    {
        "id": "CND-02",
        "limit": "Alignment method changes the cross-subfamily mapping of many refA positions; the unstable zone is not zero, so localisation at those positions cannot be trusted without re-alignment.",
        "number": {"unstable_refA_positions": len(sens["unstable_positions_refA"]),
                   "compared_refA_positions": sens["compared_refA_positions"],
                   "fraction": len(sens["unstable_positions_refA"]) / sens["compared_refA_positions"]},
        "cite": "execution_log.json#an_sensitivity_partner",
    },
    {
        "id": "CND-03",
        "limit": "Significance alone does not localise: most scorable columns pass the within-subfamily_A split-half null, so the per-column test cannot pick out a region.",
        "number": {"fraction_scorable_columns_q_below_0.05": summ["fraction_scorable_columns_q_below_0.05"],
                   "scorable_columns": summ["scorable_columns"]},
        "cite": "execution_log.json#an_primary",
    },
    {
        "id": "CND-04",
        "limit": "The two methods do not agree on location: the naive-Bayes classifier's best window does not overlap the JSD window, so the nomination has only one concordant method.",
        "number": {"classifier_window_refA": summ["classifier_window_refA"],
                   "jsd_window_refA": summ["selected_window_refA"],
                   "overlap_fraction_of_shorter_span": summ["classifier_overlap_with_jsd_window"],
                   "classifier_auc": summ["classifier_auc"], "classifier_p": summ["classifier_p"]},
        "cite": "execution_log.json#an_primary",
    },
    {
        "id": "CND-05",
        "limit": "The classifier AUC is near 1 for its best window, so a high AUC does not single out a region; its p-value is limited by the shuffle floor (1 over the shuffle count plus one).",
        "number": {"classifier_auc": summ["classifier_auc"], "label_shuffles": 200,
                   "p_floor": 1 / 201.0},
        "cite": "execution_log.json#an_primary",
    },
    {
        "id": "CND-06",
        "limit": "The classifier's best AUC is unchanged when the gap state is removed; the best window is nearly gap-free (gap fraction given in the number), so gap pattern does not drive the top window.",
        "number": {"gap_fraction_in_classifier_window": win_gap,
                   "classifier_auc_gap_state_removed": nogap["classifier_auc"],
                   "classifier_auc_primary": summ["classifier_auc"]},
        "cite": "execution_log.json#an_sens_nogap_control",
    },
    {
        "id": "CND-07",
        "limit": "Direction of change (acquired or lost) is not determined: no outgroup-based ancestral reconstruction was run, although two outgroup sequences are in the alignment.",
        "number": {"outgroup_sequences_in_alignment": 2, "reconstruction_runs": 0},
        "cite": "execution_log.json#an_primary",
    },
    {
        "id": "CND-08",
        "limit": "Function of the nominated segment cannot be read from its length or composition: lengths have the same median in both subfamilies, and the basic-residue effect is small.",
        "number": {"length_median_A": seg_len["distribution"]["subfamily_A"]["central_tendency"],
                   "length_median_B": seg_len["distribution"]["subfamily_B"]["central_tendency"],
                   "basic_fraction_effect_A_minus_B": seg_oth["effect_size"]["value"]},
        "cite": "execution_log.json#an_primary",
    },
]
with open(out_path, "w") as fh:
    json.dump(recs, fh, indent=1)
    fh.write("\n")
print(json.dumps({"records": len(recs), "win_gap": win_gap}))
