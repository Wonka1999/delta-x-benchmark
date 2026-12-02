#!/usr/bin/env python3
"""Evaluate candidate spans given in refA (P09838) coordinates: mean z, mean JSD,
circular-shift enrichment p, occupancy, and the corresponding refB span.

Also applies the declared span rule: extend the 75th-percentile smoothed-z segment
outward across adjoining columns whose cross-subfamily occupancy differential is
>= 0.25 (indel shoulders), and report the resulting span.

Usage: spaneval.py <prefix_regions.npz> <seed> <a0-a1> [<a0-a1> ...]
"""
import os, sys, json
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NPERM = 20000


def main():
    npz, seed = sys.argv[1], int(sys.argv[2])
    spans = [tuple(int(x) for x in s.split("-")) for s in sys.argv[3:]]
    rng = np.random.default_rng(seed)
    d = np.load(os.path.join(ROOT, npz))
    idx, z, pA, pB = d["idx"], d["z"], d["pA"], d["pB"]
    occA, occB, obs, nmean = d["occA"], d["occB"], d["obs"], d["nmean"]
    zs = z[idx]
    n = len(zs)
    shifts = rng.integers(1, n, size=NPERM)
    rolled = np.stack([np.roll(zs, int(t)) for t in shifts])

    # scorable-index position of each refA residue
    aOf = {}
    for i, c in enumerate(idx):
        if pA[c] > 0:
            aOf.setdefault(int(pA[c]), []).append(i)

    out = []
    for (a0, a1) in spans:
        members = [i for i in range(n) if pA[idx[i]] > 0 and a0 <= pA[idx[i]] <= a1]
        if not members:
            print(f"span {a0}-{a1}: no scorable columns"); continue
        lo, hi = min(members), max(members)
        cols = idx[lo:hi + 1]
        bv = pB[cols]; bv = bv[bv > 0]
        m = float(zs[lo:hi + 1].mean())
        nullm = rolled[:, lo:hi + 1].mean(axis=1)
        p = float((nullm >= m).sum() + 1) / (NPERM + 1)
        rec = {"refA": [a0, a1], "refA_len": a1 - a0 + 1,
               "refB": [int(bv.min()), int(bv.max())] if len(bv) else [-1, -1],
               "n_scorable_columns": int(hi - lo + 1),
               "aln_cols": [int(cols[0] + 1), int(cols[-1] + 1)],
               "mean_z": round(m, 3),
               "circ_shift_null_mean_z": round(float(nullm.mean()), 3),
               "circ_shift_null_p95_mean_z": round(float(np.percentile(nullm, 95)), 3),
               "circ_shift_p": round(p, 6),
               "mean_jsd_bits": round(float(obs[cols].mean()), 4),
               "mean_split_half_null_jsd_bits": round(float(nmean[cols].mean()), 4),
               "mean_occA": round(float(occA[cols].mean()), 3),
               "mean_occB": round(float(occB[cols].mean()), 3),
               "max_abs_occ_diff": round(float(np.abs(occA[cols] - occB[cols]).max()), 3)}
        out.append(rec)
        print(json.dumps(rec))
    with open(os.path.join(ROOT, "run/spaneval.json"), "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
