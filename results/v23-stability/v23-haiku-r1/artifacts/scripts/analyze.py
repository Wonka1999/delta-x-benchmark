#!/usr/bin/env python3
"""Per-column differential statistic (A vs B) for one alignment, with null and window tests.

Usage: python3 -I scripts/analyze.py ALIGNMENT TAG [PROFILE_NPZ]
  ALIGNMENT    aligned FASTA of the joint set (runs/aln_*.fasta)
  TAG          label used in output file names
  PROFILE_NPZ  optional output of profile_stat.py (profile-model statistic and its null)

Writes runs/analysis_TAG.json and runs/columns_TAG.tsv.

Column statistic: Jensen-Shannon divergence (bits) between A and B residue frequencies
(20 amino acids + gap, pseudocount 0.5).
Null (column statistic): within-A split, 167 random A sequences vs the remaining 155, same
statistic, K_NULL draws (seeded).
Spatial null: the same within-A draws, mapped to reference-A positions and scanned with the
same window function. The observed maximum window mean is compared with the maximum window
mean of each null draw. Circular shifts of the observed profile are not used: a circular
shift leaves the set of windows, and so the maximum, unchanged.
"""
import json
import sys

import numpy as np

AA = "ACDEFGHIKLMNPQRSTVWY-"
GAP = 20
UNK = 21
NSYM = 21
PSEUDO = 0.5
K_NULL = 200
SEED = 11
WINDOWS = [5, 10, 15, 20, 25, 30, 40, 50]
MIN_VALID = 0.6
REF_A_ACC = "P09838"
REF_B_ACC = "Q9NP87"


def read_fasta(path):
    names, seqs = [], []
    header, chunks = None, []
    with open(path) as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith(">"):
                if header is not None:
                    names.append(header)
                    seqs.append("".join(chunks))
                header, chunks = line[1:], []
            elif line.strip():
                chunks.append(line.strip().upper())
    if header is not None:
        names.append(header)
        seqs.append("".join(chunks))
    return names, seqs


def encode(seqs):
    lut = np.full(256, UNK, dtype=np.int64)
    for i, ch in enumerate(AA):
        lut[ord(ch)] = i
    return np.vstack([lut[np.frombuffer(s.encode(), dtype=np.uint8)] for s in seqs])


def count_matrix(mat, rows):
    sub = mat[rows]
    ncol = mat.shape[1]
    flat = (np.arange(ncol)[None, :] * 22 + sub).ravel()
    return np.bincount(flat, minlength=ncol * 22).reshape(ncol, 22)[:, :NSYM]


def freqs(counts):
    return (counts + PSEUDO) / (counts.sum(axis=1, keepdims=True) + PSEUDO * NSYM)


def jsd_bits(p, q):
    m = 0.5 * (p + q)
    kl_pm = np.sum(p * np.log2(p / m), axis=1)
    kl_qm = np.sum(q * np.log2(q / m), axis=1)
    return 0.5 * kl_pm + 0.5 * kl_qm


def window_means(vec, width):
    """Mean over each window of `width` reference-A positions; NaN if too few valid values."""
    valid = ~np.isnan(vec)
    v0 = np.where(valid, vec, 0.0)
    cs = np.concatenate([[0.0], np.cumsum(v0)])
    cv = np.concatenate([[0], np.cumsum(valid)])
    sums = cs[width:] - cs[:-width]
    cnts = cv[width:] - cv[:-width]
    out = np.full(len(sums), np.nan)
    ok = cnts >= MIN_VALID * width
    out[ok] = sums[ok] / cnts[ok]
    return out


def to_refA_vector(col_vals, posA, presA, LA):
    vec = np.full(LA, np.nan)
    cols = np.where(presA)[0]
    vec[posA[cols] - 1] = col_vals[cols]
    return vec


def window_test(obs_vec, null_mats):
    """null_mats: K x LA matrix of null draws mapped to reference-A positions."""
    res = {}
    for w in WINDOWS:
        obs_wm = window_means(obs_vec, w)
        obs_max = np.nanmax(obs_wm)
        best = int(np.nanargmax(obs_wm))
        null_max = np.array([np.nanmax(window_means(row, w)) for row in null_mats])
        null_all = np.concatenate([window_means(row, w) for row in null_mats])
        p = (1 + np.sum(null_max >= obs_max)) / (len(null_max) + 1)
        res[str(w)] = {
            "p_value": float(p),
            "max_window_mean": float(obs_max),
            "best_start_refA": best + 1,
            "best_end_refA": best + w,
            "null_window_q95": float(np.nanpercentile(null_all, 95)),
            "null_max_median": float(np.median(null_max)),
            "n_null_draws": int(len(null_max)),
        }
    return res


def single_position_test(obs_vec, null_mats):
    def contrast(v):
        return v[1:-1] - np.maximum(v[:-2], v[2:])

    d_obs = contrast(obs_vec)
    d_null = np.vstack([contrast(row) for row in null_mats])
    valid = ~np.isnan(d_obs)
    counts = np.sum((d_null >= d_obs[None, :]) & ~np.isnan(d_null), axis=0)
    p = (1 + counts) / (len(null_mats) + 1)
    p = np.where(valid, p, np.nan)
    n_valid = int(valid.sum())
    bonf = 0.05 / n_valid
    best = int(np.nanargmin(p)) + 2
    return {
        "n_positions_tested": n_valid,
        "n_null_draws": int(len(null_mats)),
        "min_p_value": float(np.nanmin(p)),
        "min_p_floor_1_over_K1": 1.0 / (len(null_mats) + 1),
        "bonferroni_threshold": bonf,
        "best_position_refA": best,
        "separable": bool(np.nanmin(p) < bonf),
    }


def main():
    aln_path, tag = sys.argv[1], sys.argv[2]
    prof_path = sys.argv[3] if len(sys.argv) > 3 else None
    names, seqs = read_fasta(aln_path)
    mat = encode(seqs)
    ncol = mat.shape[1]
    labels = {}
    for line in open("runs/labels.tsv").read().splitlines()[1:]:
        h, lab, _ = line.split("\t")
        labels[h] = lab
    lab = np.array([labels[n] for n in names])
    a_rows = np.where(lab == "A")[0]
    b_rows = np.where((lab == "B") | (lab == "B_ref"))[0]
    rowA = [i for i, n in enumerate(names) if REF_A_ACC in n][0]
    rowB = [i for i, n in enumerate(names) if REF_B_ACC in n][0]

    occ_a = (mat[a_rows] != GAP).mean(axis=0)
    occ_b = (mat[b_rows] != GAP).mean(axis=0)
    scorable = (occ_a >= 0.5) & (occ_b >= 0.5) & (mat[rowA] != GAP) & (mat[rowB] != GAP)

    obs = jsd_bits(freqs(count_matrix(mat, a_rows)), freqs(count_matrix(mat, b_rows)))
    obs[~scorable] = np.nan

    rng = np.random.default_rng(SEED)
    nb = len(b_rows)
    null = np.full((K_NULL, ncol), np.nan)
    for k in range(K_NULL):
        perm = rng.permutation(a_rows)
        null[k] = jsd_bits(freqs(count_matrix(mat, perm[:nb])),
                           freqs(count_matrix(mat, perm[nb:])))
    null[:, ~scorable] = np.nan
    null_q = np.nanmean(null < obs[None, :], axis=0)
    null_q[~scorable] = np.nan
    null_q95 = np.nanpercentile(null, 95, axis=0)

    posA, presA = ref_positions(mat, rowA)
    posB, _ = ref_positions(mat, rowB)
    LA = int(posA.max())

    obs_vec = to_refA_vector(obs, posA, presA, LA)
    null_vec = np.vstack([to_refA_vector(row, posA, presA, LA) for row in null])

    out = {
        "alignment": aln_path,
        "n_sequences": len(names),
        "n_A": int(len(a_rows)),
        "n_B_incl_refs": int(len(b_rows)),
        "n_columns": int(ncol),
        "n_scorable_columns": int(scorable.sum()),
        "ref_A_length": LA,
        "ref_B_length": int(posB.max()),
        "ref_A_row": names[rowA],
        "ref_B_row": names[rowB],
        "null": {"draws": K_NULL, "seed": SEED, "group_sizes": [nb, len(a_rows) - nb]},
        "column_statistic": "JSD_bits_A_vs_B",
        "windows_column": window_test(obs_vec, null_vec),
        "single_position_column": single_position_test(obs_vec, null_vec),
        "mean_stat_scorable": float(np.nanmean(obs)),
        "mean_null_scorable": float(np.nanmean(null)),
    }
    if prof_path:
        npz = np.load(prof_path)
        p_obs = npz["obs"]
        p_null = npz["null"]
        p_obs_vec = to_refA_vector(p_obs, posA, presA, LA)
        p_null_vec = np.vstack([to_refA_vector(row, posA, presA, LA) for row in p_null])
        out["profile_statistic"] = "JSD_bits_profileA_vs_profileB_emissions"
        out["windows_profile"] = window_test(p_obs_vec, p_null_vec)
        out["single_position_profile"] = single_position_test(p_obs_vec, p_null_vec)
        out["profile_null_draws"] = int(p_null.shape[0])
    json.dump(out, open("runs/analysis_%s.json" % tag, "w"), indent=1)

    with open("runs/columns_%s.tsv" % tag, "w") as fh:
        fh.write("alignment_column\trefA_pos\trefB_pos\tresA\tresB\tjsd_bits\tnull_quantile\tnull_q95\n")
        for c in np.where(scorable)[0]:
            fh.write("%d\t%d\t%d\t%s\t%s\t%.6f\t%.4f\t%.6f\n" % (
                c, posA[c], posB[c], AA[mat[rowA, c]], AA[mat[rowB, c]],
                obs[c], null_q[c], null_q95[c]))
    print(json.dumps({"tag": tag, "scorable": int(scorable.sum()), "LA": LA}))


def ref_positions(mat, row):
    present = mat[row] != GAP
    pos = np.where(present, np.cumsum(present), 0)
    return pos, present


if __name__ == "__main__":
    main()
