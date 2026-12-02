#!/usr/bin/env python3
"""Segment properties for one window (not nominated): residue length and charged fraction per sequence.

Columns of the window are taken from analysis/column_scores.tsv (data rows s0..s0+W-1, 0-based).
Tests: Mann-Whitney U (scipy), effect = rank-biserial correlation (A vs B).
Null: 1000 random label permutations (seed 7); null value = 95th percentile of |effect|.
usage: segments.py ALIGNMENT_FASTA S0 W
"""
import json
import sys

import numpy as np
from scipy.stats import mannwhitneyu

SEED = 7
N_PERM = 1000
CHARGED = set("DEKR")


def read_aln(path):
    recs, name, seq = [], None, []
    with open(path) as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith(">"):
                if name is not None:
                    recs.append((name, "".join(seq).upper()))
                name, seq = line[1:], []
            elif line:
                seq.append(line.strip())
    if name is not None:
        recs.append((name, "".join(seq).upper()))
    return recs


def rank_biserial(x, y):
    u = mannwhitneyu(x, y, alternative="two-sided").statistic
    return 2.0 * u / (len(x) * len(y)) - 1.0, mannwhitneyu(x, y, alternative="two-sided").pvalue


def iqr(v):
    q1, q3 = np.percentile(v, [25, 75])
    return float(q3 - q1)


def main():
    aln_path, s0, W = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    rows = []
    with open("analysis/column_scores.tsv") as fh:
        next(fh)
        for line in fh:
            rows.append(int(line.split("\t")[0]))
    cols = rows[s0 : s0 + W]
    c0, c1 = cols[0] - 1, cols[-1]
    recs = read_aln(aln_path)
    groups = {"A": [], "B": []}
    for name, seq in recs:
        g = "A" if name.startswith("A") or name.startswith("RA_") else "B"
        win = seq[c0:c1]
        res = [c for c in win if c.isalpha()]
        if not res:
            continue
        groups[g].append((len(res), sum(c in CHARGED for c in res) / len(res)))
    L_A = np.array([x[0] for x in groups["A"]], float)
    L_B = np.array([x[0] for x in groups["B"]], float)
    C_A = np.array([x[1] for x in groups["A"]], float)
    C_B = np.array([x[1] for x in groups["B"]], float)
    rng = np.random.default_rng(SEED)
    out = {"window_s0": s0, "window_W": W, "alignment_cols": [c0 + 1, c1], "n_A": len(L_A), "n_B": len(L_B),
           "properties": {}}
    for prop, xa, xb in [("residue_length", L_A, L_B), ("charged_fraction", C_A, C_B)]:
        eff, p = rank_biserial(xa, xb)
        pooled = np.concatenate([xa, xb])
        null = []
        for _ in range(N_PERM):
            perm = rng.permutation(len(pooled))
            e, _ = rank_biserial(pooled[perm[: len(xa)]], pooled[perm[len(xa):]])
            null.append(abs(e))
        out["properties"][prop] = {
            "A": {"n": len(xa), "median": float(np.median(xa)), "iqr": iqr(xa), "mean": float(xa.mean())},
            "B": {"n": len(xb), "median": float(np.median(xb)), "iqr": iqr(xb), "mean": float(xb.mean())},
            "effect_rank_biserial": float(eff), "mannwhitney_p": float(p),
            "null_95pct_abs_effect": float(np.percentile(null, 95)),
        }
    with open("analysis/segment_properties_raw.json", "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
