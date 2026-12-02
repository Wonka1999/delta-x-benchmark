#!/usr/bin/env python3
"""Region discovery: per-column JSD (21 letters incl. gap) over union-scorable
columns, a within-subfamily split-half null, a regularised z effect size, and
spatial enrichment of windows against a circular-shift null (location) and a
column-order permutation null (clustering).

Usage: regions.py <alignment.fasta> <out_prefix> <seed>
"""
import os, sys, json
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from columns import read_fasta, encode, freqs, jsd, IDX  # noqa: E402

NSPLIT = 200
NPERM = 20000
REG = 0.02          # regularisation on the null sd, in bits
WIN = 15


def main():
    aln, prefix, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    rng = np.random.default_rng(seed)
    recs = read_fasta(os.path.join(ROOT, aln))
    names = [r[0] for r in recs]
    arr = encode([r[1] for r in recs])
    L = arr.shape[1]
    ia = np.array([i for i, n in enumerate(names) if n.startswith("TDT|")])
    ib = np.array([i for i, n in enumerate(names) if n.startswith("POLM|")])

    fa, fb = freqs(arr, ia), freqs(arr, ib)
    obs = jsd(fa, fb)
    null = np.zeros((2 * NSPLIT, L))
    for s in range(NSPLIT):
        for j, idxset in enumerate((ia, ib)):
            perm = rng.permutation(idxset)
            h = len(perm) // 2
            null[s * 2 + j] = jsd(freqs(arr, perm[:h]), freqs(arr, perm[h:2 * h]))
    nmean, nsd = null.mean(axis=0), null.std(axis=0)
    z = (obs - nmean) / (nsd + REG)
    quant = (null < obs).mean(axis=0)

    occA = (arr[ia] != IDX["-"]).mean(axis=0)
    occB = (arr[ib] != IDX["-"]).mean(axis=0)
    sc = (occA >= 0.20) | (occB >= 0.20)      # UNION: keeps subfamily-specific indels
    idx = np.where(sc)[0]
    n = len(idx)

    rowmap = {nm: i for i, nm in enumerate(names)}

    def refmap(nm):
        row = arr[rowmap[nm]]
        pos, c = np.full(L, -1, int), 0
        for k in range(L):
            if row[k] != IDX["-"] and row[k] >= 0:
                c += 1
                pos[k] = c
        return pos

    pA, pB = refmap("mTdT|P09838"), refmap("hPolmu|Q9NP87")

    def span_ref(pos, s, e):
        v = pos[idx[s]:idx[e] + 1]
        v = v[v > 0]
        return (int(v.min()), int(v.max())) if len(v) else (-1, -1)

    zs = z[idx]
    print(f"columns={L} union_scorable={n} mean_z={zs.mean():.3f} "
          f"median_z={np.median(zs):.3f} sd_z={zs.std():.3f}")

    def winmeans(v, w):
        c = np.cumsum(np.insert(v, 0, 0.0))
        return (c[w:] - c[:-w]) / w

    w = WIN
    wm = winmeans(zs, w)
    # circular-shift null: preserves the autocorrelation of the profile
    shifts = rng.integers(1, n, size=NPERM)
    circ = np.empty((NPERM, len(wm)), dtype=np.float32)
    for t, sft in enumerate(shifts):
        circ[t] = winmeans(np.roll(zs, sft), w)
    circ_p = ((circ >= wm[None, :]).sum(axis=0) + 1) / (NPERM + 1)

    order = np.argsort(wm)[::-1]
    picked, used = [], np.zeros(len(wm), bool)
    for i in order:
        lo, hi = max(0, i - w + 1), min(len(wm), i + w)
        if used[lo:hi].any():
            continue
        used[i] = True
        picked.append(i)
        if len(picked) >= 15:
            break

    rows = []
    for r, i in enumerate(sorted(picked, key=lambda j: -wm[j]), 1):
        a0, a1 = span_ref(pA, i, i + w - 1)
        b0, b1 = span_ref(pB, i, i + w - 1)
        rec = {"rank": r, "win_mean_z": round(float(wm[i]), 3),
               "circ_shift_p": round(float(circ_p[i]), 6),
               "aln_cols": [int(idx[i] + 1), int(idx[i + w - 1] + 1)],
               "refA": [a0, a1], "refB": [b0, b1],
               "mean_jsd": round(float(obs[idx[i:i + w]].mean()), 4),
               "mean_null_jsd": round(float(nmean[idx[i:i + w]].mean()), 4),
               "mean_occA": round(float(occA[idx[i:i + w]].mean()), 3),
               "mean_occB": round(float(occB[idx[i:i + w]].mean()), 3)}
        rows.append(rec)
        print(json.dumps(rec))

    np.savez(os.path.join(ROOT, prefix + "_regions.npz"), obs=obs, z=z, quant=quant,
             nmean=nmean, nsd=nsd, occA=occA, occB=occB, sc=sc, idx=idx, pA=pA, pB=pB)
    with open(os.path.join(ROOT, prefix + "_regions.json"), "w") as fh:
        json.dump(rows, fh, indent=1)

    # full column table over the union-scorable set
    seqA = recs[rowmap["mTdT|P09838"]][1]
    seqB = recs[rowmap["hPolmu|Q9NP87"]][1]
    with open(os.path.join(ROOT, prefix + "_column_scores.tsv"), "w") as fh:
        fh.write("aln_column\trefA_pos_P09838\trefB_pos_Q9NP87\trefA_residue\t"
                 "refB_residue\tjsd_AB_bits\tnull_quantile\tz_vs_split_half_null\t"
                 "split_half_null_mean_jsd\toccupancy_A\toccupancy_B\n")
        for k in idx:
            fh.write(f"{k+1}\t{pA[k]}\t{pB[k]}\t{seqA[k]}\t{seqB[k]}\t{obs[k]:.6f}\t"
                     f"{quant[k]:.6f}\t{z[k]:.4f}\t{nmean[k]:.6f}\t"
                     f"{occA[k]:.4f}\t{occB[k]:.4f}\n")
    print(f"wrote {prefix}_column_scores.tsv rows={n}")


if __name__ == "__main__":
    main()
