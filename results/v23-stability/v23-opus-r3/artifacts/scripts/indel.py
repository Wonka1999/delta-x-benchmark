#!/usr/bin/env python3
"""Gap-occupancy differential across ALL alignment columns (including columns the
occupancy filter drops), with the same within-subfamily split-half null.

This is the indel axis: columns where one subfamily carries residues and the other
does not. Reports contiguous blocks and, for the largest ones, the per-sequence
ungapped length of the block in each subfamily.

Usage: indel.py <alignment.fasta> <seed>
"""
import os, sys, json
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from columns import read_fasta, encode, IDX  # noqa: E402

NSPLIT = 200


def main():
    aln, seed = sys.argv[1], int(sys.argv[2])
    rng = np.random.default_rng(seed)
    recs = read_fasta(os.path.join(ROOT, aln))
    names = [r[0] for r in recs]
    arr = encode([r[1] for r in recs])
    L = arr.shape[1]
    ia = np.array([i for i, n in enumerate(names) if n.startswith("TDT|")])
    ib = np.array([i for i, n in enumerate(names) if n.startswith("POLM|")])
    occ = (arr != IDX["-"]) & (arr >= 0)
    oa, ob = occ[ia].mean(axis=0), occ[ib].mean(axis=0)
    obs = np.abs(oa - ob)

    null = np.zeros((2 * NSPLIT, L))
    for s in range(NSPLIT):
        for j, idxset in enumerate((ia, ib)):
            perm = rng.permutation(idxset)
            h = len(perm) // 2
            null[s * 2 + j] = np.abs(occ[perm[:h]].mean(axis=0)
                                     - occ[perm[h:2 * h]].mean(axis=0))
    q = (null < obs).mean(axis=0)
    nmean = null.mean(axis=0)

    rowmap = {n: i for i, n in enumerate(names)}

    def refmap(name):
        row = arr[rowmap[name]]
        pos, c = np.full(L, -1, int), 0
        for k in range(L):
            if row[k] != IDX["-"] and row[k] >= 0:
                c += 1
                pos[k] = c
        return pos

    pA, pB = refmap("mTdT|P09838"), refmap("hPolmu|Q9NP87")

    def nearest(pos, k, direction):
        j = k
        while 0 <= j < len(pos):
            if pos[j] > 0:
                return int(pos[j])
            j += direction
        return -1

    # contiguous blocks with a large, significant occupancy differential
    THR = 0.50
    mask = (obs >= THR) & (q >= 0.99)
    blocks, start = [], None
    for k in range(L):
        if mask[k] and start is None:
            start = k
        elif not mask[k] and start is not None:
            blocks.append((start, k - 1))
            start = None
    if start is not None:
        blocks.append((start, L - 1))
    blocks = [b for b in blocks if b[1] - b[0] + 1 >= 4]

    print(f"columns={L} blocks_thr{THR}_q0.99_minlen4={len(blocks)}")
    out = []
    for (s, e) in sorted(blocks, key=lambda b: -(b[1] - b[0])):
        w = e - s + 1
        la = occ[ia][:, s:e + 1].sum(axis=1)
        lb = occ[ib][:, s:e + 1].sum(axis=1)
        rec = {
            "aln_start": s + 1, "aln_end": e + 1, "aln_width": w,
            "mean_occ_A": round(float(oa[s:e + 1].mean()), 4),
            "mean_occ_B": round(float(ob[s:e + 1].mean()), 4),
            "mean_abs_diff": round(float(obs[s:e + 1].mean()), 4),
            "mean_null": round(float(nmean[s:e + 1].mean()), 4),
            "min_quantile": round(float(q[s:e + 1].min()), 4),
            "refA_start": nearest(pA, s, -1), "refA_end": nearest(pA, e, 1),
            "refB_start": nearest(pB, s, -1), "refB_end": nearest(pB, e, 1),
            "len_A_median": float(np.median(la)), "len_A_mean": round(float(la.mean()), 3),
            "len_A_sd": round(float(la.std(ddof=1)), 3), "len_A_iqr":
                round(float(np.percentile(la, 75) - np.percentile(la, 25)), 3),
            "len_B_median": float(np.median(lb)), "len_B_mean": round(float(lb.mean()), 3),
            "len_B_sd": round(float(lb.std(ddof=1)), 3), "len_B_iqr":
                round(float(np.percentile(lb, 75) - np.percentile(lb, 25)), 3),
        }
        out.append(rec)
        print(json.dumps(rec))

    np.savez(os.path.join(ROOT, "run/indel.npz"), obs=obs, q=q, oa=oa, ob=ob,
             pA=pA, pB=pB, nmean=nmean)
    with open(os.path.join(ROOT, "run/indel_blocks.json"), "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
