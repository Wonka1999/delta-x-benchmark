#!/usr/bin/env python3
"""Per-column cross-subfamily divergence with a within-subfamily split-half null.

Statistic: Jensen-Shannon divergence (bits) between the subfamily A and subfamily B
symbol distributions at each alignment column, over a 21-letter alphabet (20 amino
acids + gap). Null: the same JSD computed between two random halves of ONE subfamily,
which calibrates how much two groups of these sequences differ for no functional
reason. Reported per column as a z-score against that null and as the null quantile.

Usage: columns.py <alignment.fasta> <out_prefix> <seed>
"""
import json, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALPHA = "ACDEFGHIKLMNPQRSTVWY-"
IDX = {c: i for i, c in enumerate(ALPHA)}
NSPLIT = 200


def read_fasta(p):
    recs, name, seq = [], None, []
    for line in open(p):
        line = line.rstrip("\n")
        if line.startswith(">"):
            if name is not None:
                recs.append((name, "".join(seq)))
            name, seq = line[1:], []
        elif line:
            seq.append(line.strip())
    if name is not None:
        recs.append((name, "".join(seq)))
    return recs


def encode(seqs):
    n, L = len(seqs), len(seqs[0])
    arr = np.full((n, L), -1, dtype=np.int8)
    for i, s in enumerate(seqs):
        arr[i] = [IDX.get(c.upper(), -1) for c in s]
    return arr


def freqs(arr, rows):
    """rows x L int8 -> L x 21 frequency matrix, missing symbols dropped."""
    sub = arr[rows]
    L = sub.shape[1]
    out = np.zeros((L, 21))
    for k in range(21):
        out[:, k] = (sub == k).sum(axis=0)
    tot = out.sum(axis=1, keepdims=True)
    tot[tot == 0] = 1.0
    return out / tot


def jsd(p, q):
    m = 0.5 * (p + q)
    def kl(a, b):
        mask = a > 0
        r = np.zeros_like(a)
        r[mask] = a[mask] * np.log2(a[mask] / b[mask])
        return r.sum(axis=1)
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def main():
    aln_path, prefix, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    rng = np.random.default_rng(seed)
    recs = read_fasta(os.path.join(ROOT, aln_path))
    names = [r[0] for r in recs]
    arr = encode([r[1] for r in recs])
    L = arr.shape[1]

    ia = np.array([i for i, n in enumerate(names) if n.startswith("TDT|")])
    ib = np.array([i for i, n in enumerate(names) if n.startswith("POLM|")])
    refrow = {n: i for i, n in enumerate(names)}
    print(f"alignment={aln_path} columns={L} nA={len(ia)} nB={len(ib)}")

    fa, fb = freqs(arr, ia), freqs(arr, ib)
    obs = jsd(fa, fb)

    # within-subfamily split-half null
    null = np.zeros((2 * NSPLIT, L))
    for s in range(NSPLIT):
        for j, idxset in enumerate((ia, ib)):
            perm = rng.permutation(idxset)
            h = len(perm) // 2
            null[s * 2 + j] = jsd(freqs(arr, perm[:h]), freqs(arr, perm[h:2 * h]))
    nmean, nsd = null.mean(axis=0), null.std(axis=0)
    nsd_safe = np.where(nsd < 1e-9, 1e-9, nsd)
    z = (obs - nmean) / nsd_safe
    quant = (null < obs).mean(axis=0)

    # occupancy
    occA = (arr[ia] != IDX["-"]).mean(axis=0)
    occB = (arr[ib] != IDX["-"]).mean(axis=0)
    scorable = (occA >= 0.20) & (occB >= 0.20)

    # reference coordinate maps: alignment column -> 1-based residue index
    def refmap(name):
        row = arr[refrow[name]]
        pos = np.full(L, -1, dtype=int)
        c = 0
        for k in range(L):
            if row[k] != IDX["-"] and row[k] >= 0:
                c += 1
                pos[k] = c
        return pos

    pA = refmap("mTdT|P09838")
    pB = refmap("hPolmu|Q9NP87")
    seqA = recs[refrow["mTdT|P09838"]][1]
    seqB = recs[refrow["hPolmu|Q9NP87"]][1]

    np.savez(os.path.join(ROOT, prefix + ".npz"), obs=obs, z=z, quant=quant,
             occA=occA, occB=occB, scorable=scorable, pA=pA, pB=pB,
             nmean=nmean, nsd=nsd, ia=ia, ib=ib)

    tsv = os.path.join(ROOT, prefix + "_column_scores.tsv")
    with open(tsv, "w") as fh:
        fh.write("aln_column\trefA_pos_P09838\trefB_pos_Q9NP87\trefA_residue\t"
                 "refB_residue\tjsd_AB_bits\tnull_quantile\tz_vs_split_half_null\t"
                 "occupancy_A\toccupancy_B\n")
        n = 0
        for k in range(L):
            if not scorable[k]:
                continue
            n += 1
            fh.write(f"{k+1}\t{pA[k]}\t{pB[k]}\t{seqA[k]}\t{seqB[k]}\t"
                     f"{obs[k]:.6f}\t{quant[k]:.6f}\t{z[k]:.4f}\t"
                     f"{occA[k]:.4f}\t{occB[k]:.4f}\n")
    print(f"scorable_columns={n} written={tsv}")
    print(f"median_jsd={np.median(obs[scorable]):.4f} "
          f"max_jsd={obs[scorable].max():.4f} "
          f"frac_quantile_ge_0.99={(quant[scorable]>=0.99).mean():.4f}")
    print(f"refA_len={int(pA.max())} refB_len={int(pB.max())}")


if __name__ == "__main__":
    main()
