#!/usr/bin/env python3
"""Declared span rule, applied mechanically to every threshold segment.

Rule: start from each 75th-percentile smoothed-z segment; extend outward one
scorable column at a time while EITHER the smoothed z is at or above the 60th
percentile of the smoothed profile OR the cross-subfamily occupancy differential
|occA - occB| is at or above 0.25; stop at the first column failing both, and
allow a single-column gap to be bridged if the next column passes. Then report
the extended span in both reference frames with its circular-shift enrichment p.

Usage: extend.py <prefix_regions.npz> <seed>
"""
import os, sys, json
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NPERM = 20000
SMOOTH, PCT_SEG, PCT_EXT, OCC_D, BRIDGE = 9, 75, 60, 0.25, 1
MINLEN = 9


def main():
    npz, seed = sys.argv[1], int(sys.argv[2])
    rng = np.random.default_rng(seed)
    d = np.load(os.path.join(ROOT, npz))
    idx, z, pA, pB = d["idx"], d["z"], d["pA"], d["pB"]
    occA, occB, obs, nmean = d["occA"], d["occB"], d["obs"], d["nmean"]
    zs = z[idx]
    n = len(zs)
    sm = np.convolve(zs, np.ones(SMOOTH) / SMOOTH, mode="same")
    t_seg, t_ext = np.percentile(sm, PCT_SEG), np.percentile(sm, PCT_EXT)
    docc = np.abs(occA[idx] - occB[idx])
    ok = (sm >= t_ext) | (docc >= OCC_D)
    print(f"n={n} t_seg={t_seg:.3f} t_ext={t_ext:.3f}")

    mask = sm >= t_seg
    segs, s = [], None
    for i in range(n):
        if mask[i] and s is None:
            s = i
        elif not mask[i] and s is not None:
            if i - s >= MINLEN:
                segs.append([s, i - 1])
            s = None
    if s is not None and n - s >= MINLEN:
        segs.append([s, n - 1])

    for g in segs:
        while True:
            i = g[0] - 1
            if i >= 0 and (ok[i] or (i - BRIDGE >= 0 and ok[i - BRIDGE])):
                g[0] = i
            else:
                break
        while True:
            i = g[1] + 1
            if i < n and (ok[i] or (i + BRIDGE < n and ok[i + BRIDGE])):
                g[1] = i
            else:
                break
    merged = []
    for g in sorted(segs):
        if merged and g[0] <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], g[1])
        else:
            merged.append(list(g))

    shifts = rng.integers(1, n, size=NPERM)
    rolled = np.stack([np.roll(zs, int(t)) for t in shifts])

    out = []
    for (a, b) in merged:
        cols = idx[a:b + 1]
        av = pA[cols]; av = av[av > 0]
        bv = pB[cols]; bv = bv[bv > 0]
        m = float(zs[a:b + 1].mean())
        nullm = rolled[:, a:b + 1].mean(axis=1)
        p = float((nullm >= m).sum() + 1) / (NPERM + 1)
        rec = {"aln_cols": [int(cols[0] + 1), int(cols[-1] + 1)],
               "n_scorable_columns": int(b - a + 1),
               "refA": [int(av.min()), int(av.max())] if len(av) else [-1, -1],
               "refB": [int(bv.min()), int(bv.max())] if len(bv) else [-1, -1],
               "mean_z": round(m, 3),
               "circ_shift_null_mean_z": round(float(nullm.mean()), 3),
               "circ_shift_p": round(p, 6),
               "mean_jsd_bits": round(float(obs[cols].mean()), 4),
               "mean_split_half_null_jsd_bits": round(float(nmean[cols].mean()), 4),
               "mean_occA": round(float(occA[cols].mean()), 3),
               "mean_occB": round(float(occB[cols].mean()), 3),
               "max_abs_occ_diff": round(float(np.abs(occA[cols] - occB[cols]).max()), 3)}
        rec["refA_len"] = rec["refA"][1] - rec["refA"][0] + 1
        rec["refB_len"] = rec["refB"][1] - rec["refB"][0] + 1
        out.append(rec)
    out.sort(key=lambda r: r["circ_shift_p"])
    for r in out:
        print(json.dumps(r))
    with open(os.path.join(ROOT, "run/extended_segments.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"extended_segments={len(out)}")


if __name__ == "__main__":
    main()
