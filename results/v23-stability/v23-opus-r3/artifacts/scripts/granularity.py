#!/usr/bin/env python3
"""Granularity: (a) window-size scan against a circular-shift spatial permutation
null; (b) a direct test of whether any single column is separable from its two
immediate neighbours, by bootstrap resampling of sequences within each subfamily.

Usage: granularity.py <alignment.fasta> <prefix_regions.npz> <seed>
"""
import os, sys, json
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from columns import read_fasta, encode, freqs, jsd, IDX  # noqa: E402

WINDOWS = [1, 3, 5, 7, 9, 11, 15, 19, 21, 31, 41]
NPERM = 20000
NBOOT = 500


def main():
    aln, npz, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    rng = np.random.default_rng(seed)
    d = np.load(os.path.join(ROOT, npz))
    idx, z, pA, pB = d["idx"], d["z"], d["pA"], d["pB"]
    zs = z[idx]
    n = len(zs)

    def winmeans(v, w):
        c = np.cumsum(np.insert(v, 0, 0.0))
        return (c[w:] - c[:-w]) / w

    shifts = rng.integers(1, n, size=NPERM)
    rolledz = [np.roll(zs, int(t)) for t in shifts]

    tests = []
    for w in WINDOWS:
        obs = winmeans(zs, w)
        best = float(obs.max())
        bi = int(np.argmax(obs))
        nullmax = np.array([winmeans(r, w).max() for r in rolledz])
        p = float((nullmax >= best).sum() + 1) / (NPERM + 1)
        cols = idx[bi:bi + w]
        av = pA[cols]; av = av[av > 0]
        rec = {"window_residues": int(w), "p_value": round(p, 6),
               "best_window_mean_z": round(best, 3),
               "null_mean_of_max": round(float(nullmax.mean()), 3),
               "best_window_refA": [int(av.min()), int(av.max())] if len(av) else [-1, -1]}
        tests.append(rec)
        print(json.dumps(rec))

    sig = [t["window_residues"] for t in tests if t["p_value"] < 0.05]
    finest = min(sig) if sig else None
    print(f"finest_significant_window={finest}")

    # ---- single-position separability, by bootstrap over sequences ----
    recs = read_fasta(os.path.join(ROOT, aln))
    names = [r[0] for r in recs]
    arr = encode([r[1] for r in recs])
    ia = np.array([i for i, nm in enumerate(names) if nm.startswith("TDT|")])
    ib = np.array([i for i, nm in enumerate(names) if nm.startswith("POLM|")])

    boot = np.zeros((NBOOT, len(idx)))
    for t in range(NBOOT):
        ra = rng.choice(ia, size=len(ia), replace=True)
        rb = rng.choice(ib, size=len(ib), replace=True)
        boot[t] = jsd(freqs(arr, ra), freqs(arr, rb))[idx]
    point = d["obs"][idx]

    lo = np.percentile(boot, 2.5, axis=0)
    hi = np.percentile(boot, 97.5, axis=0)
    sep_frac = np.zeros(len(idx))
    for k in range(1, len(idx) - 1):
        # fraction of resamples in which column k exceeds BOTH neighbour point
        # estimates, or falls below both — i.e. is ordered apart from them
        above = (boot[:, k] > point[k - 1]) & (boot[:, k] > point[k + 1])
        below = (boot[:, k] < point[k - 1]) & (boot[:, k] < point[k + 1])
        sep_frac[k] = (above | below).mean()
    # separable requires the 95% CI to exclude both neighbour point estimates
    ci_excl = np.zeros(len(idx), bool)
    for k in range(1, len(idx) - 1):
        ci_excl[k] = ((lo[k] > point[k - 1] and lo[k] > point[k + 1]) or
                      (hi[k] < point[k - 1] and hi[k] < point[k + 1]))
    strict = ci_excl & (sep_frac >= 0.95)
    nstrict = int(strict.sum())
    best_k = int(np.argmax(sep_frac))
    p_single = float(1.0 - sep_frac[best_k])
    print(f"n_columns_tested={len(idx)-2} n_strictly_separable={nstrict} "
          f"frac={nstrict/(len(idx)-2):.4f}")
    print(f"best_single_position_refA={int(pA[idx[best_k]])} "
          f"sep_frac={sep_frac[best_k]:.4f} p_single={p_single:.6f}")

    out = {"window_tests": tests, "finest_significant_window_residues": finest,
           "n_columns_tested": int(len(idx) - 2),
           "n_strictly_separable": nstrict,
           "best_single_position_refA": int(pA[idx[best_k]]),
           "best_single_position_sep_frac": round(float(sep_frac[best_k]), 6),
           "single_position_p_value": round(p_single, 6),
           "n_boot": NBOOT, "n_perm": NPERM}
    with open(os.path.join(ROOT, "run/granularity.json"), "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
