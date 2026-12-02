#!/usr/bin/env python3
"""Spatial enrichment of the per-column statistic: sliding windows against a
column-order permutation null (clustering) and a circular-shift null (location).

Usage: windows.py <prefix.npz> <seed>
"""
import os, sys, json
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WINDOWS = [3, 5, 7, 9, 11, 15, 21, 31, 41, 61]
NPERM = 10000


def main():
    npz, seed = sys.argv[1], int(sys.argv[2])
    rng = np.random.default_rng(seed)
    d = np.load(os.path.join(ROOT, npz))
    sc = d["scorable"].astype(bool)
    z = d["z"][sc]
    pA, pB = d["pA"][sc], d["pB"][sc]
    cols = np.where(sc)[0] + 1
    n = len(z)
    print(f"scorable_n={n} mean_z={z.mean():.3f} sd_z={z.std():.3f}")

    def winmeans(v, w):
        c = np.cumsum(np.insert(v, 0, 0.0))
        return (c[w:] - c[:-w]) / w

    results = {}
    for w in WINDOWS:
        if w > n:
            continue
        obs = winmeans(z, w)
        best_i = int(np.argmax(obs))
        best = float(obs[best_i])
        # clustering null: permute column order, recompute max window mean
        nullmax = np.empty(NPERM)
        for t in range(NPERM):
            nullmax[t] = winmeans(rng.permutation(z), w).max()
        p = float((nullmax >= best).sum() + 1) / (NPERM + 1)
        results[w] = {
            "window_residues": w,
            "best_window_mean_z": round(best, 4),
            "best_window_scorable_index": best_i,
            "best_window_aln_cols": [int(cols[best_i]), int(cols[best_i + w - 1])],
            "best_window_refA": [int(pA[best_i]), int(pA[best_i + w - 1])],
            "best_window_refB": [int(pB[best_i]), int(pB[best_i + w - 1])],
            "perm_null_mean_of_max": round(float(nullmax.mean()), 4),
            "perm_null_p": round(p, 6),
        }
        print(json.dumps(results[w]))

    # top windows at w=21 for region discovery
    w = 21
    obs = winmeans(z, w)
    order = np.argsort(obs)[::-1]
    picked, used = [], np.zeros(n, bool)
    for i in order:
        if used[i:i + w].any():
            continue
        used[i:i + w] = True
        picked.append(i)
        if len(picked) >= 12:
            break
    print("\nTOP non-overlapping w=21 windows (rank, mean_z, alncols, refA, refB):")
    for r, i in enumerate(sorted(picked, key=lambda j: -obs[j]), 1):
        print(f"{r}\t{obs[i]:.3f}\tcols {cols[i]}-{cols[i+w-1]}\t"
              f"refA {pA[i]}-{pA[i+w-1]}\trefB {pB[i]}-{pB[i+w-1]}")

    with open(os.path.join(ROOT, "run/window_tests.json"), "w") as fh:
        json.dump(list(results.values()), fh, indent=1)


if __name__ == "__main__":
    main()
