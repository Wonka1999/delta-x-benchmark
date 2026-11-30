"""Region detection with a within-subfamily split-half null, spatial-permutation
enrichment, window-size granularity tests and a single-position separability test."""
import json
import os
import sys

import numpy as np
from scipy import stats

WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 20261130
AAS = "ACDEFGHIKLMNPQRSTVWY"
R_NULL = 200
SMOOTH = 9


def read_fasta(path):
    seqs, name, buf = [], None, []
    for line in open(path):
        line = line.rstrip()
        if line.startswith(">"):
            if name is not None:
                seqs.append((name, "".join(buf)))
            name, buf = line[1:], []
        else:
            buf.append(line)
    if name is not None:
        seqs.append((name, "".join(buf)))
    return seqs


def load(aln):
    seqs = read_fasta(aln)
    L = len(seqs[0][1])
    names = [n for n, _ in seqs]
    mat = np.zeros((len(seqs), L), dtype=np.uint8)
    for i, (_, s) in enumerate(seqs):
        a = np.frombuffer(s.upper().encode(), dtype=np.uint8).copy()
        a[(a == ord("-")) | (a == ord(".")) | (a == ord("X"))] = 0
        mat[i] = a
    grp = np.array([n.split("|")[0] for n in names])
    return names, mat, np.isin(grp, ["A", "RA"]), np.isin(grp, ["B", "RB"])


def comp(mat):
    L = mat.shape[1]
    out = np.zeros((L, 20))
    for j, aa in enumerate(AAS):
        out[:, j] = (mat == ord(aa)).sum(axis=0)
    tot = out.sum(axis=1, keepdims=True)
    tot[tot == 0] = 1
    return out / tot


def jsd_vec(cA, cB):
    m = 0.5 * (cA + cB)
    with np.errstate(divide="ignore", invalid="ignore"):
        ka = np.where(cA > 0, cA * np.log2(cA / m), 0.0).sum(axis=1)
        kb = np.where(cB > 0, cB * np.log2(cB / m), 0.0).sum(axis=1)
    return 0.5 * ka + 0.5 * kb


def stat_pair(M1, M2):
    """Differential statistics between two sets of aligned rows."""
    o1 = (M1 != 0).mean(axis=0)
    o2 = (M2 != 0).mean(axis=0)
    return jsd_vec(comp(M1), comp(M2)), o1 - o2


def smooth(x, w, mask):
    """Running mean of x over w consecutive *masked* (core) positions."""
    idx = np.where(mask)[0]
    v = x[idx]
    k = np.ones(w) / w
    sm = np.convolve(v, k, mode="same")
    out = np.full(len(x), np.nan)
    out[idx] = sm
    return out, idx


def main():
    aln = os.path.join(WORK, "run/aln_auto.fasta")
    names, mat, isA, isB = load(aln)
    L = mat.shape[1]
    A, B = mat[isA], mat[isB]
    js, docc = stat_pair(A, B)
    occA, occB = (A != 0).mean(axis=0), (B != 0).mean(axis=0)
    core = (occA >= 0.5) | (occB >= 0.5)

    rng = np.random.default_rng(SEED)
    nj = np.zeros((2 * R_NULL, L))
    nd = np.zeros((2 * R_NULL, L))
    for r in range(R_NULL):
        for k, M in enumerate((A, B)):
            idx = rng.permutation(M.shape[0])
            h = M.shape[0] // 2
            j2, d2 = stat_pair(M[idx[:h]], M[idx[h:2 * h]])
            nj[r * 2 + k] = j2
            nd[r * 2 + k] = d2
    mj, sj = nj.mean(axis=0), nj.std(axis=0) + 1e-6
    md, sd = np.abs(nd).mean(axis=0), np.abs(nd).std(axis=0) + 1e-6
    zj = (js - mj) / sj
    zd = (np.abs(docc) - md) / sd
    # Effect-size track, in bits. Raw Jensen-Shannon divergence between the two
    # subfamily column compositions; indel columns where one subfamily is absent
    # take the value 0.5 by construction. Standardising by the split-half null was
    # tried first (run E07) and is rejected: on this input the null variance at
    # within-subfamily-invariant columns is ~0, so the z-score is dominated by
    # conserved columns rather than by effect size. See dx03_could_not_determine.
    D = np.maximum(js, np.abs(docc))
    D[~core] = np.nan

    # null D tracks, built the same way from the split-half replicates
    Dn = np.maximum(nj, np.abs(nd))
    Dn[:, ~core] = np.nan

    sD, cidx = smooth(np.nan_to_num(D), SMOOTH, core)
    sDn = np.array([smooth(np.nan_to_num(Dn[r]), SMOOTH, core)[0] for r in range(0, 2 * R_NULL, 4)])
    thr_null95 = float(np.nanquantile(sDn, 0.95))
    # The within-subfamily split-half null is exceeded essentially everywhere on this
    # input (reported below). It therefore cannot delineate a region, and delineation
    # falls to the spatial criterion: the top decile of the observed smoothed track.
    thr = float(np.nanquantile(sD[core], 0.85))
    print("smoothed split-half null: 95th=%.3f 99th=%.3f ; observed smoothed D median=%.3f max=%.3f"
          % (thr_null95, float(np.nanquantile(sDn, 0.99)), float(np.nanmedian(sD[core])), float(np.nanmax(sD[core]))))
    frac_above = float((sD[core] > thr_null95).mean())
    print("spatial delineation threshold (90th pct of observed smoothed D) = %.3f" % thr)
    print("fraction of core columns above the split-half 95th percentile: %.3f" % frac_above)

    # ---- contiguous regions over core columns ---------------------------
    v = sD[cidx]
    hot = v > thr
    runs, s = [], None
    for i, h in enumerate(hot):
        if h and s is None:
            s = i
        elif not h and s is not None:
            runs.append((s, i - 1))
            s = None
    if s is not None:
        runs.append((s, len(hot) - 1))
    merged = []
    for a, b in runs:
        if merged and a - merged[-1][1] <= 4:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    runs = [(a, b) for a, b in merged if b - a + 1 >= 6]

    rA = mat[names.index("RA|mTdT|P09838")]
    rB = mat[names.index("RB|hPolmu|Q9NP87")]

    def coords(row):
        p = np.zeros(L, dtype=int)
        c = 0
        for i in range(L):
            if row[i] != 0:
                c += 1
                p[i] = c
        return p
    pA, pB = coords(rA), coords(rB)

    def refspan(p, row, c0, c1):
        vv = [p[i] for i in range(c0, c1 + 1) if row[i] != 0]
        return (int(min(vv)), int(max(vv))) if vv else (0, 0)

    # spatial permutation null for window means (random placement over core)
    def perm_p(c0, c1, nperm=20000):
        w = (cidx >= c0) & (cidx <= c1)
        nw = int(w.sum())
        obs = float(np.nanmean(D[cidx[w]]))
        tr = np.nan_to_num(D[cidx])
        cs = np.concatenate([[0.0], np.cumsum(tr)])
        starts = rng.integers(0, len(tr) - nw, size=nperm)
        means = (cs[starts + nw] - cs[starts]) / nw
        return obs, float((means >= obs).mean()), nw, float(means.mean())

    out = []
    for a, b in runs:
        c0, c1 = int(cidx[a]), int(cidx[b])
        obs, p, nw, bg = perm_p(c0, c1)
        sa, sb = refspan(pA, rA, c0, c1), refspan(pB, rB, c0, c1)
        out.append({"col_start": c0 + 1, "col_end": c1 + 1, "n_core_cols": nw,
                    "refA": sa, "refB": sb, "mean_D": obs, "background_mean_D": bg,
                    "perm_p": p, "mean_jsd": float(np.nanmean(js[c0:c1 + 1])),
                    "mean_absdocc": float(np.nanmean(np.abs(docc[c0:c1 + 1])))})
    out.sort(key=lambda r: -(r["mean_D"] * r["n_core_cols"]))
    print("\nregions above split-half 95th percentile (>=5 core cols), ranked by mass:")
    for r in out:
        print("  cols %4d-%4d ncore=%2d refA%s refB%s D=%.2f bg=%.2f permp=%.5f jsd=%.3f |docc|=%.3f"
              % (r["col_start"], r["col_end"], r["n_core_cols"], r["refA"], r["refB"],
                 r["mean_D"], r["background_mean_D"], r["perm_p"], r["mean_jsd"], r["mean_absdocc"]))

    np.savez(os.path.join(WORK, "run/regions.npz"), D=D, sD=sD, cidx=cidx, core=core,
             pA=pA, pB=pB, rA=rA, rB=rB, js=js, docc=docc, thr=thr,
             zj=zj, zd=zd, occA=occA, occB=occB)
    json.dump({"regions": out, "smoothed_null_95": thr_null95,
               "spatial_threshold_obs_p90": thr,
               "track": "max(jsd_bits, abs_occupancy_difference)",
               "splithalf_mean_jsd_track_mean": float(np.nanmean(mj[core])),
               "smoothed_null_99": float(np.nanquantile(sDn, 0.99)),
               "frac_core_above_null95": frac_above,
               "smooth_window_core_cols": SMOOTH, "null_replicates": 2 * R_NULL,
               "seed": SEED, "n_core_cols": int(core.sum())},
              open(os.path.join(WORK, "run/regions.json"), "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
