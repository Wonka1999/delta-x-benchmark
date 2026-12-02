#!/usr/bin/env python3
"""profile_model method: compare the match-state emission distributions of two
HMMER3 profiles built with identical --hand match columns. Statistic is the
per-match-state JSD of the two prior-smoothed emission vectors; regions are the
best windows against a column-order permutation null.
Usage: hmmdiff.py <hmmA> <hmmB> <prefix_regions.npz> <win> <seed>
"""
import os, sys, json, math
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NPERM = 20000

def emissions(path):
    rows = []
    with open(os.path.join(ROOT, path)) as fh:
        inbody = False
        for line in fh:
            if line.startswith("HMM "):
                inbody = True; continue
            if not inbody:
                continue
            t = line.split()
            if len(t) >= 21 and t[0].isdigit():
                try:
                    v = [float(x) if x != "*" else math.inf for x in t[1:21]]
                except ValueError:
                    continue
                rows.append([math.exp(-x) if x != math.inf else 0.0 for x in v])
    a = np.array(rows)
    return a / a.sum(axis=1, keepdims=True)

def jsd(p, q):
    m = 0.5 * (p + q)
    def kl(x, y):
        msk = x > 0
        r = np.zeros_like(x); r[msk] = x[msk] * np.log2(x[msk] / y[msk])
        return r.sum(axis=1)
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)

def main():
    ha, hb, npz, win, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    rng = np.random.default_rng(seed)
    ea, eb = emissions(ha), emissions(hb)
    print(f"match_states A={ea.shape[0]} B={eb.shape[0]}")
    n = min(ea.shape[0], eb.shape[0])
    s = jsd(ea[:n], eb[:n])
    d = np.load(os.path.join(ROOT, npz)); idx, pA, pB = d["idx"], d["pA"], d["pB"]
    def wm(v, w):
        c = np.cumsum(np.insert(v, 0, 0.0)); return (c[w:] - c[:-w]) / w
    obs = wm(s, win); best = float(obs.max()); bi = int(np.argmax(obs))
    nullmax = np.array([wm(rng.permutation(s), win).max() for _ in range(NPERM)])
    p = float((nullmax >= best).sum() + 1) / (NPERM + 1)
    order = np.argsort(obs)[::-1]; picked, used = [], np.zeros(len(obs), bool)
    for i in order:
        lo, hi = max(0, i - win + 1), min(len(obs), i + win)
        if used[lo:hi].any(): continue
        used[i] = True; picked.append(i)
        if len(picked) >= 8: break
    out = []
    for r, i in enumerate(sorted(picked, key=lambda j: -obs[j]), 1):
        cols = idx[i:i + win]
        av = pA[cols]; av = av[av > 0]; bv = pB[cols]; bv = bv[bv > 0]
        rec = {"rank": r, "mean_emission_jsd_bits": round(float(obs[i]), 4),
               "refA": [int(av.min()), int(av.max())] if len(av) else [-1, -1],
               "refB": [int(bv.min()), int(bv.max())] if len(bv) else [-1, -1],
               "match_states": [int(i + 1), int(i + win)]}
        out.append(rec); print(json.dumps(rec))
    print(json.dumps({"window": win, "best_mean_jsd": round(best, 4),
                      "perm_null_mean_of_max": round(float(nullmax.mean()), 4),
                      "perm_null_p": round(p, 6)}))
    json.dump({"window": win, "best_mean_jsd": best, "perm_null_p": p,
               "top_regions": out,
               "per_state_jsd": [round(float(x), 6) for x in s]},
              open(os.path.join(ROOT, "run/hmmdiff.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
