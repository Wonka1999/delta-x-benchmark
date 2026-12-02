#!/usr/bin/env python3
"""Per-column differential statistics, spatial window tests and single-position test.

Method 1 (column_divergence): per alignment column, JSD between subfamily A (all 325 incl. refs)
  and subfamily B (167 incl. refs) residue distributions; null = JSD between random halves of A
  (200 draws, seeded). statistic z = observed - null median; quantile = fraction of null < observed.
Method 2 (profile_model): per match column, JSD between hmmbuild emission distributions of the
  A and B HMMs; null = same JSD between the two halves of A from split_k (k = 1..5).

Window test: circular windows W in {5,10,15,20,30,50} over scorable columns; null = 1000 circular
  shifts of the z vector; p = (1 + #{null max >= observed max}) / 1001.

usage: analyze.py ALIGNMENT_FASTA   (seed 7 for all random draws)
"""
import json
import math
import sys

import numpy as np

SEED = 7
N_HALF = 200
N_SHIFT = 1000
WINDOWS = [5, 10, 15, 20, 30, 50]
AA = "ACDEFGHIKLMNPQRSTVWY"
OUT = "analysis"


def read_aln(path):
    names, seqs, name, seq = [], [], None, []
    with open(path) as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith(">"):
                if name is not None:
                    names.append(name)
                    seqs.append("".join(seq).upper())
                name, seq = line[1:], []
            elif line:
                seq.append(line.strip())
    if name is not None:
        names.append(name)
        seqs.append("".join(seq).upper())
    return names, np.array([list(s) for s in seqs])


def scorable(Ma, Mb):
    ga = (Ma == "-").mean(axis=0)
    gb = (Mb == "-").mean(axis=0)
    return (ga <= 0.5) & (gb <= 0.5)


def counts(M):
    return np.stack([(M == a).sum(axis=0) for a in AA], axis=1).astype(float)


def dist(c):
    return (c + 0.5) / (c.sum(axis=1, keepdims=True) + 10.0)


def jsd(P, Q):
    Mx = 0.5 * (P + Q)
    return 0.5 * (P * np.log2(P / Mx)).sum(axis=1) + 0.5 * (Q * np.log2(Q / Mx)).sum(axis=1)


def parse_hmm(path):
    rows, lines, i = [], open(path).read().splitlines(), 0
    while not lines[i].strip().startswith("COMPO"):
        i += 1
    i += 2  # COMPO line and begin-transition line
    while not lines[i].startswith("//"):
        tok = lines[i].split()
        if tok and tok[0].isdigit() and len(tok) >= 21:
            p = np.array([0.0 if v == "*" else math.exp(-float(v)) for v in tok[1:21]])
            rows.append(p / p.sum())
            i += 1  # transition line follows
        i += 1
    return np.array(rows)


def circ_means(z, W):
    S = len(z)
    ext = np.concatenate([z, z[: W - 1]])
    cs = np.concatenate([[0.0], np.cumsum(ext)])
    return (cs[W : W + S] - cs[:S]) / W


def window_test(z, shifts):
    res = {}
    for W in WINDOWS:
        obs = circ_means(z, W)
        s0 = int(np.argmax(obs))
        null_max = np.array([circ_means(np.roll(z, r), W).max() for r in shifts])
        p = (1 + (null_max >= obs[s0]).sum()) / (1 + len(shifts))
        res[W] = {"obs_max_mean": float(obs[s0]), "start_s": s0, "p": float(p)}
    return res


def single_d(z):
    """Each column's excess over the mean of its two circular neighbours."""
    return z - (np.roll(z, 1) + np.roll(z, -1)) / 2.0


def best_window(tests):
    best = min(tests.items(), key=lambda kv: (kv[1]["p"], -kv[1]["obs_max_mean"]))
    return int(best[0]), best[1]


def main():
    names, M = read_aln(sys.argv[1])
    idx = {n: i for i, n in enumerate(names)}
    A_rows = [i for i, n in enumerate(names) if n.startswith("A") or n.startswith("RA_")]
    B_rows = [i for i, n in enumerate(names) if n.startswith("B") or n.startswith("RB_")]
    sc = scorable(M[A_rows], M[B_rows])
    col_idx = np.where(sc)[0]
    S = len(col_idx)
    MA, MB = M[A_rows][:, sc], M[B_rows][:, sc]

    rng = np.random.default_rng(SEED)
    PA, PB = dist(counts(MA)), dist(counts(MB))
    obs_j = jsd(PA, PB)
    null_j = np.empty((N_HALF, S))
    for r in range(N_HALF):
        perm = rng.permutation(len(A_rows))
        h = len(A_rows) // 2
        null_j[r] = jsd(dist(counts(MA[perm[:h]])), dist(counts(MA[perm[h:]])))
    z_j = obs_j - np.median(null_j, axis=0)
    q_j = (null_j < obs_j).mean(axis=0)

    PH_A = parse_hmm(f"{OUT}/hmm_A.hmm")
    PH_B = parse_hmm(f"{OUT}/hmm_B.hmm")
    assert PH_A.shape[0] == S and PH_B.shape[0] == S, (PH_A.shape, S)
    obs_h = jsd(PH_A, PH_B)
    null_h = np.empty((5, S))
    for k in range(1, 6):
        null_h[k - 1] = jsd(parse_hmm(f"{OUT}/split_{k}_h1.hmm"), parse_hmm(f"{OUT}/split_{k}_h2.hmm"))
    z_h = obs_h - np.median(null_h, axis=0)
    q_h = (null_h < obs_h).mean(axis=0)

    shifts = rng.integers(0, S, size=N_SHIFT)
    summary = {"alignment": sys.argv[1], "n_columns": int(M.shape[1]), "n_scorable": int(S),
               "n_A_rows": len(A_rows), "n_B_rows": len(B_rows), "seed": SEED, "methods": {}}
    per_method = {}
    for key, z in [("column_divergence", z_j), ("profile_model", z_h)]:
        tests = window_test(z, shifts)
        bW, bt = best_window(tests)
        d = single_d(z)
        # Circular shifts leave max(d) unchanged (they only rotate d), so the single-position
        # null permutes column order instead, destroying all spatial structure.
        d_null = np.array([single_d(rng.permutation(z)).max() for _ in range(N_SHIFT)])
        sp_p = (1 + (d_null >= d.max()).sum()) / (1 + len(shifts))
        top = int(np.argmax(d))
        summary["methods"][key] = {
            "window_tests": tests,
            "best_W": bW, "best_start_s": bt["start_s"], "best_p": bt["p"],
            "best_obs_max_mean": bt["obs_max_mean"],
            "single_position": {"max_d": float(d.max()), "argmax_s": top,
                                "argmax_alignment_col": int(col_idx[top]) + 1,
                                "p": float(sp_p)},
        }
        per_method[key] = z

    with open(f"{OUT}/column_scores.tsv", "w") as fh:
        fh.write("alignment_column\trefA_pos\trefB_pos\tresidue_refA\tresidue_refB\t"
                 "statistic_jsd_z\tnull_quantile_jsd\tstatistic_hmm_z\tnull_quantile_hmm\n")
        ra = M[idx["RA_mTdT"]]
        rb = M[idx["RB_hPolmu"]]
        pa = np.cumsum(ra != "-")
        pb = np.cumsum(rb != "-")
        for s, c in enumerate(col_idx):
            rA = "NA" if ra[c] == "-" else str(int(pa[c]))
            rB = "NA" if rb[c] == "-" else str(int(pb[c]))
            fh.write(f"{c + 1}\t{rA}\t{rB}\t{ra[c]}\t{rb[c]}\t{z_j[s]:.6f}\t{q_j[s]:.4f}\t"
                     f"{z_h[s]:.6f}\t{q_h[s]:.4f}\n")
    with open(f"{OUT}/window_tests.tsv", "w") as fh:
        fh.write("method\twindow_scorable_cols\tobs_max_mean_z\tstart_s\tp\n")
        for key in per_method:
            for W, t in summary["methods"][key]["window_tests"].items():
                fh.write(f"{key}\t{W}\t{t['obs_max_mean']:.6f}\t{t['start_s']}\t{t['p']:.4f}\n")
    summary["scorable_alignment_cols"] = [int(c) + 1 for c in col_idx[[0, -1]]]
    summary["ref_frames_note"] = "column_scores.tsv refA_pos = mTdT residue index; refB_pos = hPolmu residue index"
    with open(f"{OUT}/analysis_summary.json", "w") as fh:
        json.dump(summary, fh, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
