#!/usr/bin/env python3
"""Window classifier: can a window of alignment columns separate subfamily A from B?

Usage: python3 -I scripts/classifier.py ALIGNMENT TAG K_SHUFFLE OUT_JSON
For each window of W reference-A positions (W in {10, 20}), features are one-hot residue
(21 symbols incl. gap) per column in the window. A nearest-centroid classifier is evaluated by
stratified 5-fold cross-validation; the score is balanced accuracy minus 0.5. The spatial null
is the maximum window score under K_SHUFFLE random relabelings of subfamily membership (A vs B),
seeded with 41. p = (1 + #(null max >= observed max)) / (K + 1).
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import read_fasta, encode, GAP, REF_A_ACC, REF_B_ACC  # noqa: E402

WIDTHS = [10, 20]
SEED = 41
N_FOLDS = 5


def one_hot(mat_cols):
    onehot = np.zeros((mat_cols.shape[0], mat_cols.shape[1] * 21), dtype=np.float32)
    for c in range(mat_cols.shape[1]):
        onehot[np.arange(mat_cols.shape[0]), c * 21 + np.minimum(mat_cols[:, c], 21 - 1)] = 1.0
    return onehot


def balanced_cv_accuracy(x, y, folds, classes=(0, 1)):
    accs = []
    for test_idx in folds:
        train = np.ones(len(y), bool)
        train[test_idx] = False
        cents = {c: x[train & (y == c)].mean(axis=0) for c in classes}
        d = {c: ((x[test_idx] - cents[c]) ** 2).sum(axis=1) for c in classes}
        pred = np.where(d[0] <= d[1], 0, 1)
        per_class = [np.mean(pred[y[test_idx] == c] == c) for c in classes if np.any(y[test_idx] == c)]
        accs.append(np.mean(per_class))
    return float(np.mean(accs))


def make_folds(y, rng):
    folds = [[] for _ in range(N_FOLDS)]
    for c in (0, 1):
        idx = np.where(y == c)[0]
        rng.shuffle(idx)
        for i, j in enumerate(idx):
            folds[i % N_FOLDS].append(j)
    return [np.array(f) for f in folds]


def window_scores(x_by_pos, y, rng, width, LA):
    scores = np.full(LA - width + 1, np.nan)
    folds = make_folds(y, rng)
    for s in range(LA - width + 1):
        x = x_by_pos[s]
        if x is None:
            continue
        scores[s] = balanced_cv_accuracy(x, y, folds) - 0.5
    return scores


def main():
    aln, tag, k_shuffle, out_path = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    names, seqs = read_fasta(aln)
    mat = encode(seqs)
    labels = {}
    for line in open("runs/labels.tsv").read().splitlines()[1:]:
        h, lab, _ = line.split("\t")
        labels[h] = lab
    lab = np.array([labels[n] for n in names])
    rows = np.where((lab == "A") | (lab == "B") | (lab == "B_ref"))[0]
    y_all = np.array([0 if lab[i] == "A" else 1 for i in rows])
    rowA = [i for i, n in enumerate(names) if REF_A_ACC in n][0]
    posA = np.where(mat[rowA] != GAP, np.cumsum(mat[rowA] != GAP), 0)
    LA = int(posA.max())
    # map each reference-A position to the alignment column it occupies
    col_of_pos = {int(posA[c]): c for c in np.where(mat[rowA] != GAP)[0]}
    rng = np.random.default_rng(SEED)
    result = {"alignment": aln, "n_A": int(np.sum(y_all == 0)), "n_B_incl_refs": int(np.sum(y_all == 1)),
              "null": {"draws": k_shuffle, "seed": SEED, "statistic": "max window balanced-accuracy minus 0.5"},
              "features": "one-hot residue per alignment column (21 symbols)", "cv": "stratified 5-fold, nearest centroid",
              "windows": {}}
    m = mat[rows]
    for w in WIDTHS:
        # features for window starting at ref-A position s (1-based) covering s..s+w-1
        x_by_pos = [None] * (LA - w + 1)
        for s in range(1, LA - w + 2):
            cols = [col_of_pos[p] for p in range(s, s + w) if p in col_of_pos]
            if len(cols) == w:
                x_by_pos[s - 1] = one_hot(m[:, cols])
        obs = window_scores(x_by_pos, y_all, np.random.default_rng(SEED + w), w, LA)
        best = int(np.nanargmax(obs))
        null_max = []
        for k in range(k_shuffle):
            y_perm = rng.permutation(y_all)
            s_k = window_scores(x_by_pos, y_perm, np.random.default_rng(SEED + 1000 * k + w), w, LA)
            null_max.append(float(np.nanmax(s_k)))
        null_max = np.array(null_max)
        p = (1 + np.sum(null_max >= obs[best])) / (k_shuffle + 1)
        result["windows"][str(w)] = {
            "p_value": float(p),
            "best_score": float(obs[best]),
            "best_start_refA": best + 1,
            "best_end_refA": best + w,
            "null_max_median": float(np.median(null_max)),
            "null_max_q95": float(np.percentile(null_max, 95)),
            "n_windows": int(np.sum(~np.isnan(obs)))}
    json.dump(result, open(out_path, "w"), indent=1)
    print(json.dumps({w: (v["best_start_refA"], v["best_end_refA"], round(v["best_score"], 3), v["p_value"])
                      for w, v in result["windows"].items()}))


if __name__ == "__main__":
    main()
