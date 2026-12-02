#!/usr/bin/env python3
"""Enrichment and segment-property tests for one candidate span (reference-A frame).

Usage: python3 -I scripts/span_tests.py ALIGNMENT TAG START END PROFILE_NPZ OUT_JSON
  START, END   1-based reference-A positions (inclusive)
  PROFILE_NPZ  profile statistic file from profile_stat.py (or 'none')

Enrichment: Mann-Whitney U (one-sided, span greater than the rest) on the scorable columns,
for the column statistic and for the profile statistic.
Segment properties, for the reference-A span:
  - length: non-gap residues of each sequence falling in the span (A: 322, B: 165 sequences)
  - hydrophobic: fraction of those residues in AILMFVWY
Test: rank-biserial effect (2*AUC - 1), null = 95th percentile of |effect| under 1000
random relabelings of subfamily membership (seed 31). Dispersion: IQR of each subfamily,
verdict by which IQR is larger.
"""
import json
import os
import sys

import numpy as np
from scipy.stats import mannwhitneyu

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import read_fasta, encode, count_matrix, freqs, jsd_bits, GAP, REF_A_ACC, REF_B_ACC, AA  # noqa: E402

HYDRO = set("AILMFVWY")
SEED = 31
N_RELABEL = 1000


def rank_biserial(x, y):
    u, _ = mannwhitneyu(x, y, alternative="two-sided")
    return 2.0 * u / (len(x) * len(y)) - 1.0


def summarize(values):
    v = np.asarray(values, dtype=float)
    q1, q3 = np.percentile(v, [25, 75])
    return {"n": int(len(v)), "central_tendency": round(float(np.median(v)), 6),
            "dispersion": round(float(q3 - q1), 6), "dispersion_statistic": "IQR"}


def property_test(name, measure_a, measure_b, role):
    a = np.asarray(measure_a, dtype=float)
    b = np.asarray(measure_b, dtype=float)
    _, p = mannwhitneyu(a, b, alternative="two-sided")
    effect = rank_biserial(a, b)
    rng = np.random.default_rng(SEED)
    pooled = np.concatenate([a, b])
    na = len(a)
    null_abs = np.empty(N_RELABEL)
    for k in range(N_RELABEL):
        perm = rng.permutation(pooled)
        null_abs[k] = abs(rank_biserial(perm[:na], perm[na:]))
    null95 = float(np.percentile(null_abs, 95))
    sa, sb = summarize(a), summarize(b)
    if abs(effect) <= null95:
        verdict = "does_not_differ"
    else:
        verdict = "A_greater" if effect > 0 else "B_greater"
    if sa["dispersion"] > sb["dispersion"]:
        disp = "A_greater"
    elif sb["dispersion"] > sa["dispersion"]:
        disp = "B_greater"
    else:
        disp = "does_not_differ"
    return {
        "property": name,
        "property_role": role,
        "measurement": "per-sequence residues in the reference-A span" if name == "length"
        else "per-sequence hydrophobic fraction (AILMFVWY) of the residues in the span",
        "distribution": {"subfamily_A": sa, "subfamily_B": sb},
        "test": "Mann-Whitney U two-sided, p=%.3g; rank-biserial effect" % p,
        "effect_size": {"name": "rank_biserial", "value": float(effect)},
        "null": {"name": "95th percentile of |rank_biserial| under 1000 label relabelings",
                 "value": null95},
        "verdict": verdict,
        "dispersion_verdict": disp,
        "dispersion_test": "IQR per subfamily; larger IQR named",
    }


def main():
    aln, tag, start, end = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    prof_npz, out_path = sys.argv[5], sys.argv[6]
    names, seqs = read_fasta(aln)
    mat = encode(seqs)
    labels = {}
    for line in open("runs/labels.tsv").read().splitlines()[1:]:
        h, lab, _ = line.split("\t")
        labels[h] = lab
    lab = np.array([labels[n] for n in names])
    a_rows = np.where(lab == "A")[0]
    b_rows = np.where(lab == "B")[0]
    rowA = [i for i, n in enumerate(names) if REF_A_ACC in n][0]
    rowB = [i for i, n in enumerate(names) if REF_B_ACC in n][0]
    ncol = mat.shape[1]
    occ_a = (mat[a_rows] != GAP).mean(axis=0)
    occ_b = (mat[np.where((lab == "B") | (lab == "B_ref"))[0]] != GAP).mean(axis=0)
    scorable = (occ_a >= 0.5) & (occ_b >= 0.5) & (mat[rowA] != GAP) & (mat[rowB] != GAP)
    posA = np.where(mat[rowA] != GAP, np.cumsum(mat[rowA] != GAP), 0)
    posB = np.where(mat[rowB] != GAP, np.cumsum(mat[rowB] != GAP), 0)
    in_span = (posA >= start) & (posA <= end) & (mat[rowA] != GAP)
    cols_in = np.where(in_span)[0]
    refb_cols = cols_in[mat[rowB, cols_in] != GAP]
    span_b = {"start": int(posB[refb_cols].min()), "end": int(posB[refb_cols].max())} if len(refb_cols) else None

    obs = jsd_bits(freqs(count_matrix(mat, a_rows)),
                   freqs(count_matrix(mat, np.where((lab == "B") | (lab == "B_ref"))[0])))
    enrich = {}
    for name, vals in [("column_statistic", obs)] + (
            [("profile_statistic", np.load(prof_npz)["obs"])] if prof_npz != "none" else []):
        v = vals
        inside = v[in_span & scorable]
        outside = v[(~in_span) & scorable & ~np.isnan(v)]
        inside = inside[~np.isnan(inside)]
        u, p = mannwhitneyu(inside, outside, alternative="greater")
        enrich[name] = {"n_inside": int(len(inside)), "n_outside": int(len(outside)),
                        "mean_inside": float(np.mean(inside)), "mean_outside": float(np.mean(outside)),
                        "AUC": float(u / (len(inside) * len(outside))), "p_value": float(p),
                        "test": "Mann-Whitney U, span greater than rest of scorable columns"}

    span_cols = cols_in
    residues_a = []
    residues_b = []
    hyd_a = []
    hyd_b = []
    for rows, res_list, hyd_list in [(a_rows, residues_a, hyd_a), (b_rows, residues_b, hyd_b)]:
        for r in rows:
            chars = [AA[mat[r, c]] for c in span_cols if mat[r, c] != GAP]
            res_list.append(len(chars))
            hyd_list.append(sum(ch in HYDRO for ch in chars) / len(chars) if chars else 0.0)
    props = [property_test("length", residues_a, residues_b, "length"),
             property_test("hydrophobic_fraction", hyd_a, hyd_b, "other")]
    out = {"span_refA": {"start": start, "end": end}, "span_refB_from_columns": span_b,
           "n_columns_in_span": int(len(span_cols)),
           "enrichment": enrich, "properties": props,
           "alignment": aln}
    json.dump(out, open(out_path, "w"), indent=1)
    print(json.dumps({"span": [start, end], "refB": span_b,
                      "col_p": enrich["column_statistic"]["p_value"]}))


if __name__ == "__main__":
    main()
