#!/usr/bin/env python3
"""Single-position separability requiring BOTH (a) the bootstrap 95% CI of the
column's JSD to exclude both neighbours' point estimates in >=95% of resamples,
and (b) the position's cross-subfamily mapping to be identical under all three
alignment algorithms. Resolution needs both; reproducibility alone is not enough.
"""
import os, sys, json
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from columns import read_fasta, encode, freqs, jsd  # noqa: E402
NBOOT = 500

def main():
    rng = np.random.default_rng(int(sys.argv[1]))
    d = np.load(os.path.join(ROOT, "run/auto_regions.npz"))
    idx, pA, obs = d["idx"], d["pA"], d["obs"]
    recs = read_fasta(os.path.join(ROOT, "run/aln_auto.fasta"))
    names = [n for n, _ in recs]
    arr = encode([s for _, s in recs])
    ia = np.array([i for i, n in enumerate(names) if n.startswith("TDT|")])
    ib = np.array([i for i, n in enumerate(names) if n.startswith("POLM|")])
    boot = np.zeros((NBOOT, len(idx)))
    for t in range(NBOOT):
        boot[t] = jsd(freqs(arr, rng.choice(ia, len(ia), True)),
                      freqs(arr, rng.choice(ib, len(ib), True)))[idx]
    pt = obs[idx]
    lo, hi = np.percentile(boot, 2.5, 0), np.percentile(boot, 97.5, 0)
    unstable = set(json.load(open(os.path.join(ROOT, "run/sensitivity.json")))["unstable_positions_refA"])
    nboth = ntested = 0
    best = (None, 0.0)
    for k in range(1, len(idx) - 1):
        ap = int(pA[idx[k]])
        if ap <= 0:
            continue
        ntested += 1
        ci = (lo[k] > pt[k-1] and lo[k] > pt[k+1]) or (hi[k] < pt[k-1] and hi[k] < pt[k+1])
        above = (boot[:, k] > pt[k-1]) & (boot[:, k] > pt[k+1])
        below = (boot[:, k] < pt[k-1]) & (boot[:, k] < pt[k+1])
        frac = float((above | below).mean())
        stable = ap not in unstable
        if ci and frac >= 0.95 and stable:
            nboth += 1
            if frac > best[1]:
                best = (ap, frac)
    print(json.dumps({"n_refA_columns_tested": ntested,
                      "n_separable_both_criteria": nboth,
                      "frac": round(nboth / ntested, 4),
                      "best_refA_pos": best[0],
                      "best_sep_frac": round(best[1], 4),
                      "p_value_best": round(1.0 - best[1], 6),
                      "n_boot": NBOOT}))

if __name__ == "__main__":
    main()
