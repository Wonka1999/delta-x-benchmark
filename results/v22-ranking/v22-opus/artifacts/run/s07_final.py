"""Scan statistic, enrichment, granularity, single-position separability,
segment properties and alignment sensitivity. Writes run/final.json."""
import json
import os
import sys

import numpy as np
from scipy import stats

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(W, "run"))
from s01_prepare import read_fasta
from s03_regions import comp, jsd_vec

SEED = 20261130
ALNS = {"auto_FFT-NS-i": "run/aln_auto.fasta",
        "FFT-NS-1": "run/aln_fftns1.fasta",
        "FFT-NS-i_op3.0_ep0.5": "run/aln_op3.fasta"}
KD = {"A": 1.8, "R": -4.5, "N": -3.5, "D": -3.5, "C": 2.5, "Q": -3.5, "E": -3.5,
      "G": -0.4, "H": -3.2, "I": 4.5, "L": 3.8, "K": -3.9, "M": 1.9, "F": 2.8,
      "P": -1.6, "S": -0.8, "T": -0.7, "W": -0.9, "Y": -1.3, "V": 4.2}
CHG = {"D": -1.0, "E": -1.0, "K": 1.0, "R": 1.0, "H": 0.1}


def load(path):
    seqs = read_fasta(os.path.join(W, path))
    L = len(seqs[0][1])
    names = [n for n, _ in seqs]
    mat = np.zeros((len(seqs), L), dtype=np.uint8)
    for i, (_, s) in enumerate(seqs):
        a = np.frombuffer(s.upper().encode(), dtype=np.uint8).copy()
        a[(a == ord("-")) | (a == ord(".")) | (a == ord("X"))] = 0
        mat[i] = a
    g = np.array([n.split("|")[0] for n in names])
    return names, mat, np.isin(g, ["A", "RA"]), np.isin(g, ["B", "RB"])


def coords(row):
    p, c = np.zeros(len(row), dtype=int), 0
    for i in range(len(row)):
        if row[i] != 0:
            c += 1
            p[i] = c
    return p


def tracks(mat, isA, isB):
    A, B = mat[isA], mat[isB]
    js = jsd_vec(comp(A), comp(B))
    occA, occB = (A != 0).mean(axis=0), (B != 0).mean(axis=0)
    docc = occA - occB
    core = (occA >= 0.5) | (occB >= 0.5)
    D = np.maximum(js, np.abs(docc))
    return A, B, js, docc, occA, occB, core, D


def main():
    names, mat, isA, isB = load(ALNS["auto_FFT-NS-i"])
    L = mat.shape[1]
    A, B, js, docc, occA, occB, core, D = tracks(mat, isA, isB)
    rA = mat[names.index("RA|mTdT|P09838")]
    rB = mat[names.index("RB|hPolmu|Q9NP87")]
    pA, pB = coords(rA), coords(rB)
    cidx = np.where(core)[0]
    tr = D[cidx]
    bg = float(tr.mean())
    rng = np.random.default_rng(SEED)
    cs = np.concatenate([[0.0], np.cumsum(tr)])

    def perm(n, obs, nperm=20000):
        s0 = rng.integers(0, len(tr) - n, size=nperm)
        return float(((((cs[s0 + n] - cs[s0]) / n)) >= obs).mean())

    def rspan(p, row, c0, c1):
        v = [int(p[i]) for i in range(c0, c1 + 1) if row[i] != 0]
        return [min(v), max(v)] if v else [0, 0]

    # ---- global scan statistic over core-column windows -----------------
    cand = []
    for n in range(6, 41):
        m = (cs[n:] - cs[:-n]) / n
        sc = (m - bg) * np.sqrt(n)
        for k in np.argsort(-sc)[:40]:
            cand.append((float(sc[k]), int(k), int(k + n - 1), n, float(m[k])))
    cand.sort(reverse=True)
    chosen, used = [], np.zeros(len(tr), bool)
    for sc, a, b, n, m in cand:
        if used[a:b + 1].any():
            continue
        used[a:b + 1] = True
        c0, c1 = int(cidx[a]), int(cidx[b])
        chosen.append({"scan": sc, "core_a": a, "core_b": b, "n_core": n, "mean_D": m,
                       "col_start": c0 + 1, "col_end": c1 + 1,
                       "refA": rspan(pA, rA, c0, c1), "refB": rspan(pB, rB, c0, c1),
                       "perm_p": perm(n, m),
                       "mean_jsd": float(js[c0:c1 + 1].mean()),
                       "mean_abs_docc": float(np.abs(docc[c0:c1 + 1]).mean())})
        if len(chosen) >= 12:
            break
    print("background mean D over core columns = %.4f" % bg)
    print("\nglobal scan statistic, top non-overlapping spans:")
    for r in chosen:
        print("  refA %3d-%3d refB %3d-%3d ncore=%2d meanD=%.3f scan=%.2f perm_p=%.5f jsd=%.3f |docc|=%.3f"
              % (r["refA"][0], r["refA"][1], r["refB"][0], r["refB"][1], r["n_core"],
                 r["mean_D"], r["scan"], r["perm_p"], r["mean_jsd"], r["mean_abs_docc"]))

    # ---- split-half null for the nomination statistic -------------------
    R = 100
    def splithalf_span(c0, c1):
        vals = []
        for r in range(R):
            for M in (A, B):
                idx = rng.permutation(M.shape[0])
                h = M.shape[0] // 2
                M1, M2 = M[idx[:h]], M[idx[h:2 * h]]
                j2 = jsd_vec(comp(M1[:, c0:c1 + 1]), comp(M2[:, c0:c1 + 1]))
                d2 = (M1[:, c0:c1 + 1] != 0).mean(axis=0) - (M2[:, c0:c1 + 1] != 0).mean(axis=0)
                dd = np.maximum(j2, np.abs(d2))
                sel = core[c0:c1 + 1]
                vals.append(float(dd[sel].mean()) if sel.any() else float(dd.mean()))
        return float(np.mean(vals)), float(np.quantile(vals, 0.95))

    # ---- candidate nominations, by refA span ----------------------------
    def span_cols(lo, hi):
        c = [i for i in range(L) if rA[i] != 0 and lo <= pA[i] <= hi]
        return min(c), max(c)

    noms = {}
    for name, lo, hi in [("N1", 381, 398), ("N1alt", 378, 398), ("N1core", 384, 395)]:
        c0, c1 = span_cols(lo, hi)
        sel = core[c0:c1 + 1]
        obs = float(D[c0:c1 + 1][sel].mean())
        n = int(sel.sum())
        p = perm(n, obs)
        nm, n95 = splithalf_span(c0, c1)
        noms[name] = {"refA": rspan(pA, rA, c0, c1), "refB": rspan(pB, rB, c0, c1),
                      "col_start": c0 + 1, "col_end": c1 + 1, "n_core": n,
                      "mean_D": obs, "perm_p": p, "background_mean_D": bg,
                      "splithalf_null_mean_D": nm, "splithalf_null_95": n95,
                      "mean_jsd": float(js[c0:c1 + 1].mean()),
                      "mean_abs_docc": float(np.abs(docc[c0:c1 + 1]).mean())}
        print("\n%s refA %s refB %s ncore=%d meanD=%.4f perm_p=%.5f bg=%.4f splithalf_null=%.4f(95th %.4f)"
              % (name, noms[name]["refA"], noms[name]["refB"], n, obs, p, bg, nm, n95))

    # ---- granularity: window-size tests ---------------------------------
    cc = [i for i in range(L) if core[i] and noms["N1"]["col_start"] - 1 <= i <= noms["N1"]["col_end"] - 1]
    wtests = []
    for wres in [1, 2, 3, 5, 7, 9, 11, 13, 15, 18]:
        if wres > len(cc):
            continue
        best = max(float(D[cc[k:k + wres]].mean()) for k in range(len(cc) - wres + 1))
        p = perm(wres, best)
        wtests.append({"window_residues": int(wres), "best_mean_D": best, "p_value": p})
        print("  window %2d res: best mean D=%.3f spatial-permutation p=%.5f" % (wres, best, p))
    sig = [t["window_residues"] for t in wtests if t["p_value"] < 0.05]
    finest = int(min(sig)) if sig else None
    print("finest significant window (p<0.05) = %s" % finest)

    # ---- single-position separability -----------------------------------
    adj = np.abs(np.diff(D[cidx]))
    nulladj = []
    for r in range(50):
        for M in (A, B):
            idx = rng.permutation(M.shape[0])
            h = M.shape[0] // 2
            j2 = jsd_vec(comp(M[idx[:h]]), comp(M[idx[h:2 * h]]))
            d2 = (M[idx[:h]] != 0).mean(axis=0) - (M[idx[h:2 * h]] != 0).mean(axis=0)
            dd = np.maximum(j2, np.abs(d2))[cidx]
            nulladj.append(np.abs(np.diff(dd)))
    nulladj = np.concatenate(nulladj)
    thr99 = float(np.quantile(nulladj, 0.99))
    inside = [k for k in range(1, len(cidx) - 1)
              if noms["N1"]["col_start"] - 1 <= cidx[k] <= noms["N1"]["col_end"] - 1]
    sep = [k for k in inside if adj[k - 1] > thr99 and adj[k] > thr99]
    print("\nadjacent-difference split-half null 99th pct = %.4f ; positions in N1 separable from BOTH neighbours: %d/%d"
          % (thr99, len(sep), len(inside)))
    sep_pos = [int(pA[cidx[k]]) for k in sep if rA[cidx[k]] != 0]
    print("separable refA positions:", sep_pos)

    # ---- segment properties ---------------------------------------------
    def props(c0, c1):
        out = {}
        for tag, M in (("A", A), ("B", B)):
            sub = M[:, c0:c1 + 1]
            lens, chg, hyd, arom = [], [], [], []
            for row in sub:
                res = [chr(x) for x in row if x != 0]
                lens.append(len(res))
                if res:
                    chg.append(sum(CHG.get(c, 0.0) for c in res))
                    hyd.append(float(np.mean([KD.get(c, 0.0) for c in res])))
                    arom.append(sum(1 for c in res if c in "FWY") / len(res))
            out[tag] = {"n": len(lens), "length": lens, "charge": chg,
                        "hydropathy": hyd, "aromatic": arom}
        return out

    pr = props(noms["N1"]["col_start"] - 1, noms["N1"]["col_end"] - 1)
    propres = {}
    for key in ("length", "charge", "hydropathy", "aromatic"):
        a = np.array(pr["A"][key], dtype=float)
        b = np.array(pr["B"][key], dtype=float)
        u, p = stats.mannwhitneyu(a, b, alternative="two-sided")
        cliff = 2.0 * u / (len(a) * len(b)) - 1.0
        lev = stats.levene(a, b, center="median")
        propres[key] = {"A_n": int(len(a)), "A_mean": float(a.mean()), "A_sd": float(a.std(ddof=1)),
                        "A_median": float(np.median(a)), "A_iqr": float(np.subtract(*np.percentile(a, [75, 25]))),
                        "B_n": int(len(b)), "B_mean": float(b.mean()), "B_sd": float(b.std(ddof=1)),
                        "B_median": float(np.median(b)), "B_iqr": float(np.subtract(*np.percentile(b, [75, 25]))),
                        "mannwhitney_u": float(u), "p_value": float(p), "cliffs_delta": float(cliff),
                        "levene_W": float(lev.statistic), "levene_p": float(lev.pvalue)}
        print("  %-11s A %.2f+-%.2f (n=%d)  B %.2f+-%.2f (n=%d)  cliff=%+.3f p=%.3g  levene p=%.3g"
              % (key, a.mean(), a.std(ddof=1), len(a), b.mean(), b.std(ddof=1), len(b),
                 cliff, p, lev.pvalue))

    # null for the length effect: within-subfamily split-half Cliff's delta
    def null_cliff(key):
        vals = []
        for r in range(200):
            for M in (A, B):
                idx = rng.permutation(M.shape[0])
                h = M.shape[0] // 2
                def vec(rows):
                    o = []
                    for row in rows:
                        res = [chr(x) for x in row if x != 0]
                        if key == "length":
                            o.append(len(res))
                        elif key == "charge":
                            o.append(sum(CHG.get(c, 0.0) for c in res))
                        elif key == "hydropathy":
                            o.append(float(np.mean([KD.get(c, 0.0) for c in res])) if res else 0.0)
                        else:
                            o.append(sum(1 for c in res if c in "FWY") / len(res) if res else 0.0)
                    return np.array(o, dtype=float)
                sub = M[:, noms["N1"]["col_start"] - 1: noms["N1"]["col_end"]]
                v1, v2 = vec(sub[idx[:h]]), vec(sub[idx[h:2 * h]])
                u, _ = stats.mannwhitneyu(v1, v2, alternative="two-sided")
                vals.append(abs(2.0 * u / (len(v1) * len(v2)) - 1.0))
        return float(np.quantile(vals, 0.95)), float(np.mean(vals))

    for key in ("length", "charge", "hydropathy", "aromatic"):
        q95, mn = null_cliff(key)
        propres[key]["splithalf_null_abs_cliff_95"] = q95
        propres[key]["splithalf_null_abs_cliff_mean"] = mn
        print("  null |cliff| for %-11s: mean=%.3f 95th=%.3f" % (key, mn, q95))

    # ---- alignment sensitivity ------------------------------------------
    maps = {}
    for tag, path in ALNS.items():
        nm2, m2, a2, b2 = load(path)
        r1 = m2[nm2.index("RA|mTdT|P09838")]
        r2 = m2[nm2.index("RB|hPolmu|Q9NP87")]
        q1, q2 = coords(r1), coords(r2)
        mp = {}
        for i in range(m2.shape[1]):
            if r1[i] != 0:
                mp[int(q1[i])] = int(q2[i]) if r2[i] != 0 else 0
        maps[tag] = mp
        print("%s: refA positions mapped=%d, of which to a refB residue=%d"
              % (tag, len(mp), sum(1 for v in mp.values() if v)))
    keys = sorted(maps["auto_FFT-NS-i"].keys())
    unstable = [k for k in keys if len({maps[t].get(k, -1) for t in maps}) > 1]
    print("unstable refA positions (mapping differs between the three runs): %d of %d"
          % (len(unstable), len(keys)))
    print("unstable in 360-410:", [k for k in unstable if 360 <= k <= 410])

    json.dump({"background_mean_D": bg, "scan": chosen, "nominations": noms,
               "window_tests": wtests, "finest_significant_window_residues": finest,
               "adjacent_null_99": thr99, "separable_positions_refA": sep_pos,
               "n_positions_tested_for_separability": len(inside),
               "properties": propres, "unstable_refA": unstable,
               "n_refA_positions": len(keys), "seed": SEED},
              open(os.path.join(W, "run/final.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
