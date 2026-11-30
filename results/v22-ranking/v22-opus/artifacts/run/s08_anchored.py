"""Anchor-flanked segment length (not reference-anchored, so not circular), plus a
refined single-position separability test that also requires mapping stability."""
import json, os, sys
import numpy as np
from scipy import stats
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(W, "run"))
from s07_final import load, coords, tracks, ALNS, KD, CHG
SEED = 20261130
names, mat, isA, isB = load(ALNS["auto_FFT-NS-i"])
A, B, js, docc, occA, occB, core, D = tracks(mat, isA, isB)
L = mat.shape[1]
rA = mat[names.index("RA|mTdT|P09838")]; rB = mat[names.index("RB|hPolmu|Q9NP87")]
pA, pB = coords(rA), coords(rB)

NOM = (381, 398)   # refA span of the rank-1 nomination
c0 = min(i for i in range(L) if rA[i] and pA[i] == NOM[0])
c1 = max(i for i in range(L) if rA[i] and pA[i] == NOM[1])
print("nomination columns %d-%d" % (c0+1, c1+1))

def anchor(start, step):
    i = start
    while 0 <= i < L:
        if occA[i] >= 0.95 and occB[i] >= 0.95 and js[i] <= 0.05:
            return i
        i += step
    return None
aL = anchor(c0-1, -1); aR = anchor(c1+1, +1)
print("left anchor col %d refA %d (%s) refB %d (%s) occA=%.2f occB=%.2f jsd=%.3f"
      % (aL+1, pA[aL], chr(rA[aL]), pB[aL], chr(rB[aL]), occA[aL], occB[aL], js[aL]))
print("right anchor col %d refA %d (%s) refB %d (%s) occA=%.2f occB=%.2f jsd=%.3f"
      % (aR+1, pA[aR], chr(rA[aR]), pB[aR], chr(rB[aR]), occA[aR], occB[aR], js[aR]))
print("refA segment between anchors: %d-%d (%d res) ; refB: %d-%d (%d res)"
      % (pA[aL]+1, pA[aR]-1, pA[aR]-pA[aL]-1, pB[aL]+1, pB[aR]-1, pB[aR]-pB[aL]-1))

def seglen(M):
    sub = M[:, aL+1:aR]
    return np.array([(row != 0).sum() for row in sub], dtype=float)
la, lb = seglen(A), seglen(B)
u, p = stats.mannwhitneyu(la, lb, alternative="two-sided")
cliff = 2.0*u/(len(la)*len(lb)) - 1.0
lev = stats.levene(la, lb, center="median")
print("\nANCHORED LENGTH  A: n=%d mean=%.3f sd=%.3f median=%.1f min=%d max=%d"
      % (len(la), la.mean(), la.std(ddof=1), np.median(la), la.min(), la.max()))
print("                 B: n=%d mean=%.3f sd=%.3f median=%.1f min=%d max=%d"
      % (len(lb), lb.mean(), lb.std(ddof=1), np.median(lb), lb.min(), lb.max()))
print("  cliffs_delta=%+.4f  mannwhitney p=%.4g  levene W=%.3f p=%.4g" % (cliff, p, lev.statistic, lev.pvalue))
print("  A length histogram:", dict(zip(*[x.tolist() for x in np.unique(la, return_counts=True)])))
print("  B length histogram:", dict(zip(*[x.tolist() for x in np.unique(lb, return_counts=True)])))

rng = np.random.default_rng(SEED)
nullc, nulld = [], []
for r in range(300):
    for M in (A, B):
        idx = rng.permutation(M.shape[0]); h = M.shape[0]//2
        v1, v2 = seglen(M[idx[:h]]), seglen(M[idx[h:2*h]])
        uu, _ = stats.mannwhitneyu(v1, v2, alternative="two-sided")
        nullc.append(abs(2.0*uu/(len(v1)*len(v2))-1.0))
        nulld.append(abs(v1.std(ddof=1)-v2.std(ddof=1)))
print("  split-half null |cliff|: mean=%.4f 95th=%.4f 99th=%.4f" % (np.mean(nullc), np.quantile(nullc,0.95), np.quantile(nullc,0.99)))
print("  split-half null |sd difference|: mean=%.4f 95th=%.4f" % (np.mean(nulld), np.quantile(nulld,0.95)))
print("  observed |sd difference| = %.4f" % abs(la.std(ddof=1)-lb.std(ddof=1)))

# ---- refined single-position separability ----
cidx = np.where(core)[0]
adj = np.abs(np.diff(D[cidx]))
nulladj = []
for r in range(60):
    for M in (A, B):
        idx = rng.permutation(M.shape[0]); h = M.shape[0]//2
        _, _, j2, d2, _, _, _, DD = (None,)*2 + tracks(np.vstack([M[idx[:h]], M[idx[h:2*h]]]),
                                                       np.arange(2*h) < h, np.arange(2*h) >= h)[2:]
        nulladj.append(np.abs(np.diff(DD[cidx])))
nulladj = np.concatenate(nulladj)
fin = json.load(open(os.path.join(W, "run/final.json")))
unstable = set(fin["unstable_refA"])
inside = [k for k in range(1, len(cidx)-1) if c0 <= cidx[k] <= c1]
rows = []
for k in inside:
    m = min(adj[k-1], adj[k])
    pv = float((nulladj >= m).mean())
    pos = int(pA[cidx[k]]) if rA[cidx[k]] else 0
    rows.append((pv, pos, float(m), pos in unstable))
rows.sort()
print("\nsingle-position separability inside the nomination (lower p = more separable):")
for pv, pos, m, uns in rows[:8]:
    print("   refA %s min-adjacent-delta=%.3f p=%.5f alignment_unstable=%s" % (pos or "-", m, pv, uns))
stable_rows = [r for r in rows if r[1] and not r[3]]
print("best p among positions that are ALSO stable across the three alignments: %s"
      % ("%.5f at refA %d" % (stable_rows[0][0], stable_rows[0][1]) if stable_rows else "none"))
print("n positions tested=%d ; passing p<0.05 =%d ; passing p<0.05 AND stable =%d"
      % (len(rows), sum(1 for r in rows if r[0] < 0.05), sum(1 for r in stable_rows if r[0] < 0.05)))
json.dump({"anchor_left_col": int(aL+1), "anchor_right_col": int(aR+1),
           "anchor_refA": [int(pA[aL]), int(pA[aR])], "anchor_refB": [int(pB[aL]), int(pB[aR])],
           "A": {"n": int(len(la)), "mean": float(la.mean()), "sd": float(la.std(ddof=1)),
                 "median": float(np.median(la)), "min": int(la.min()), "max": int(la.max())},
           "B": {"n": int(len(lb)), "mean": float(lb.mean()), "sd": float(lb.std(ddof=1)),
                 "median": float(np.median(lb)), "min": int(lb.min()), "max": int(lb.max())},
           "cliffs_delta": float(cliff), "mannwhitney_p": float(p),
           "levene_W": float(lev.statistic), "levene_p": float(lev.pvalue),
           "null_abs_cliff_95": float(np.quantile(nullc, 0.95)),
           "null_abs_cliff_mean": float(np.mean(nullc)),
           "null_abs_sd_diff_95": float(np.quantile(nulld, 0.95)),
           "obs_abs_sd_diff": float(abs(la.std(ddof=1)-lb.std(ddof=1))),
           "sep_rows": [{"p": r[0], "refA": r[1], "delta": r[2], "unstable": r[3]} for r in rows],
           "best_stable_p": float(stable_rows[0][0]) if stable_rows else None,
           "best_any_p": float(rows[0][0])},
          open(os.path.join(W, "run/anchored.json"), "w"), indent=1)
