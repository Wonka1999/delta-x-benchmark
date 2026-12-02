#!/usr/bin/env python3
"""Window-size scan against a spatial permutation null that actually has support:
the column order of the per-column statistic is randomly permuted, which destroys
spatial clustering while preserving the marginal distribution of the statistic.
For each window size w the observed best window mean is compared against the
distribution of the best window mean under permutation.

A circular-shift null is NOT usable for this scan: a circular shift leaves the
multiset of window means unchanged, so the max statistic is invariant under it.
That was measured and is recorded in run/granularity.json.

Usage: granularity2.py <prefix_regions.npz> <seed>
"""
import os, sys, json
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WINDOWS = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 25, 31, 41, 61]
NPERM = 20000


def main():
    npz, seed = sys.argv[1], int(sys.argv[2])
    rng = np.random.default_rng(seed)
    d = np.load(os.path.join(ROOT, npz))
    idx, z, pA = d["idx"], d["z"], d["pA"]
    zs = z[idx]
    n = len(zs)

    def winmeans(v, w):
        c = np.cumsum(np.insert(v, 0, 0.0))
        return (c[w:] - c[:-w]) / w

    perms = [rng.permutation(zs) for _ in range(NPERM)]
    tests = []
    for w in WINDOWS:
        obs = winmeans(zs, w)
        best = float(obs.max()); bi = int(np.argmax(obs))
        nullmax = np.array([winmeans(p, w).max() for p in perms])
        p = float((nullmax >= best).sum() + 1) / (NPERM + 1)
        cols = idx[bi:bi + w]
        av = pA[cols]; av = av[av > 0]
        rec = {"window_residues": int(w), "p_value": round(p, 6),
               "best_window_mean_z": round(best, 3),
               "perm_null_mean_of_max": round(float(nullmax.mean()), 3),
               "perm_null_p95_of_max": round(float(np.percentile(nullmax, 95)), 3),
               "best_window_refA": [int(av.min()), int(av.max())] if len(av) else [-1, -1]}
        tests.append(rec); print(json.dumps(rec))
    sig = [t["window_residues"] for t in tests if t["p_value"] < 0.05]
    print("finest_significant_window=", min(sig) if sig else None)
    json.dump({"window_tests": tests,
               "finest_significant_window_residues": (min(sig) if sig else None),
               "n_perm": NPERM},
              open(os.path.join(ROOT, "run/granularity2.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
