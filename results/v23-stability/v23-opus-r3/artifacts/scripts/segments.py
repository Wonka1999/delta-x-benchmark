#!/usr/bin/env python3
"""Delineate differential segments by a threshold rule on the smoothed z profile,
then test each segment's spatial enrichment against a circular-shift null.

Segment rule (fixed before inspection of any particular region):
  smooth z with a centred 9-column boxcar over the union-scorable columns;
  a segment is a maximal run of >= 9 consecutive scorable columns whose smoothed
  z is at or above the 75th percentile of the smoothed profile.
Enrichment: mean raw z over the segment vs the same quantity under 20000 random
circular shifts of the z profile (preserves the profile's own autocorrelation and
marginal distribution; tests location, not scale).

Usage: segments.py <prefix_regions.npz> <seed>
"""
import os, sys, json
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NPERM = 20000
SMOOTH = 9
MINLEN = 9
PCT = 75


def main():
    npz, seed = sys.argv[1], int(sys.argv[2])
    rng = np.random.default_rng(seed)
    d = np.load(os.path.join(ROOT, npz))
    idx, z, pA, pB = d["idx"], d["z"], d["pA"], d["pB"]
    occA, occB, obs, nmean = d["occA"], d["occB"], d["obs"], d["nmean"]
    zs = z[idx]
    n = len(zs)

    k = np.ones(SMOOTH) / SMOOTH
    sm = np.convolve(zs, k, mode="same")
    thr = np.percentile(sm, PCT)
    print(f"n={n} smooth={SMOOTH} pct{PCT}_threshold={thr:.4f}")

    mask = sm >= thr
    segs, s = [], None
    for i in range(n):
        if mask[i] and s is None:
            s = i
        elif not mask[i] and s is not None:
            if i - s >= MINLEN:
                segs.append((s, i - 1))
            s = None
    if s is not None and n - s >= MINLEN:
        segs.append((s, n - 1))

    shifts = rng.integers(1, n, size=NPERM)
    rolled = np.stack([np.roll(zs, int(t)) for t in shifts])

    def refspan(pos, a, b):
        v = pos[idx[a]:idx[b] + 1]
        v = v[v > 0]
        return (int(v.min()), int(v.max())) if len(v) else (-1, -1)

    out = []
    for (a, b) in segs:
        w = b - a + 1
        m = float(zs[a:b + 1].mean())
        nullm = rolled[:, a:b + 1].mean(axis=1)
        p = float((nullm >= m).sum() + 1) / (NPERM + 1)
        a0, a1 = refspan(pA, a, b)
        b0, b1 = refspan(pB, a, b)
        cols = idx[a:b + 1]
        rec = {
            "seg_scorable_index": [int(a), int(b)],
            "aln_cols": [int(idx[a] + 1), int(idx[b] + 1)],
            "n_scorable_columns": int(w),
            "refA": [a0, a1], "refA_len": a1 - a0 + 1,
            "refB": [b0, b1], "refB_len": b1 - b0 + 1,
            "mean_z": round(m, 3),
            "circ_shift_null_mean_z": round(float(nullm.mean()), 3),
            "circ_shift_p": round(p, 6),
            "mean_jsd_bits": round(float(obs[cols].mean()), 4),
            "mean_split_half_null_jsd_bits": round(float(nmean[cols].mean()), 4),
            "mean_occA": round(float(occA[cols].mean()), 3),
            "mean_occB": round(float(occB[cols].mean()), 3),
            "min_occA": round(float(occA[cols].min()), 3),
            "min_occB": round(float(occB[cols].min()), 3),
        }
        out.append(rec)

    out.sort(key=lambda r: -r["mean_z"])
    for r in out:
        print(json.dumps(r))
    with open(os.path.join(ROOT, "run/segments.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"segments={len(out)}")


if __name__ == "__main__":
    main()
