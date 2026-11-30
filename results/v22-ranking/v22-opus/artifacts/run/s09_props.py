"""All segment properties measured on the anchor-flanked segment (columns strictly
between the two flanking invariant anchors), each with a within-subfamily split-half
null for both the central-tendency difference and the dispersion difference."""
import json, os, sys
import numpy as np
from scipy import stats
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(W, "run"))
from s07_final import load, coords, tracks, ALNS, KD, CHG
SEED = 20261130
names, mat, isA, isB = load(ALNS["auto_FFT-NS-i"])
A, B, js, docc, occA, occB, core, D = tracks(mat, isA, isB)
anc = json.load(open(os.path.join(W, "run/anchored.json")))
c0, c1 = anc["anchor_left_col"], anc["anchor_right_col"] - 2   # 0-based inclusive interior
lo, hi = c0, c1
print("interior columns (0-based) %d-%d" % (lo, hi))

def vec(M, key):
    out = []
    for row in M[:, lo:hi + 1]:
        res = [chr(x) for x in row if x != 0]
        if key == "length":
            out.append(len(res))
        elif key == "net_charge":
            out.append(sum(CHG.get(c, 0.0) for c in res))
        elif key == "hydropathy":
            out.append(float(np.mean([KD.get(c, 0.0) for c in res])) if res else np.nan)
        elif key == "aromatic_fraction":
            out.append(sum(1 for c in res if c in "FWY") / len(res) if res else np.nan)
        elif key == "basic_fraction":
            out.append(sum(1 for c in res if c in "KR") / len(res) if res else np.nan)
        elif key == "glycine_proline_fraction":
            out.append(sum(1 for c in res if c in "GP") / len(res) if res else np.nan)
    return np.array(out, dtype=float)

rng = np.random.default_rng(SEED)
res = {}
for key in ("length", "net_charge", "hydropathy", "aromatic_fraction",
            "basic_fraction", "glycine_proline_fraction"):
    a, b = vec(A, key), vec(B, key)
    a, b = a[~np.isnan(a)], b[~np.isnan(b)]
    u, p = stats.mannwhitneyu(a, b, alternative="two-sided")
    cliff = 2.0 * u / (len(a) * len(b)) - 1.0
    lev = stats.levene(a, b, center="median")
    dmean = float(a.mean() - b.mean())
    dsd = float(a.std(ddof=1) - b.std(ddof=1))
    nm, ns, nc = [], [], []
    for r in range(300):
        for M in (A, B):
            idx = rng.permutation(M.shape[0]); h = M.shape[0] // 2
            v1, v2 = vec(M[idx[:h]], key), vec(M[idx[h:2 * h]], key)
            v1, v2 = v1[~np.isnan(v1)], v2[~np.isnan(v2)]
            nm.append(abs(v1.mean() - v2.mean()))
            ns.append(abs(v1.std(ddof=1) - v2.std(ddof=1)))
            uu, _ = stats.mannwhitneyu(v1, v2, alternative="two-sided")
            nc.append(abs(2.0 * uu / (len(v1) * len(v2)) - 1.0))
    res[key] = {"A_n": int(len(a)), "A_mean": float(a.mean()), "A_sd": float(a.std(ddof=1)),
                "A_median": float(np.median(a)), "A_iqr": float(np.subtract(*np.percentile(a, [75, 25]))),
                "B_n": int(len(b)), "B_mean": float(b.mean()), "B_sd": float(b.std(ddof=1)),
                "B_median": float(np.median(b)), "B_iqr": float(np.subtract(*np.percentile(b, [75, 25]))),
                "mean_difference_A_minus_B": dmean, "sd_difference_A_minus_B": dsd,
                "cliffs_delta": float(cliff), "mannwhitney_p": float(p),
                "levene_W": float(lev.statistic), "levene_p": float(lev.pvalue),
                "null_abs_mean_diff_95": float(np.quantile(nm, 0.95)),
                "null_abs_mean_diff_mean": float(np.mean(nm)),
                "null_abs_sd_diff_95": float(np.quantile(ns, 0.95)),
                "null_abs_cliff_95": float(np.quantile(nc, 0.95))}
    r = res[key]
    print("%-24s A %.4f+-%.4f (n=%d) | B %.4f+-%.4f (n=%d) | dmean=%+.4f (null95 %.4f) | dsd=%+.4f (null95 %.4f) | cliff=%+.3f (null95 %.3f) | MW p=%.3g levene p=%.3g"
          % (key, r["A_mean"], r["A_sd"], r["A_n"], r["B_mean"], r["B_sd"], r["B_n"],
             dmean, r["null_abs_mean_diff_95"], dsd, r["null_abs_sd_diff_95"],
             cliff, r["null_abs_cliff_95"], p, lev.pvalue))
json.dump(res, open(os.path.join(W, "run/props.json"), "w"), indent=1)
