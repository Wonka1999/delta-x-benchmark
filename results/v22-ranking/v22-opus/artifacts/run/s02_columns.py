"""Per-column differential statistics on the primary alignment, with a
within-subfamily split-half null. Writes column_scores.tsv and run/cols.npz."""
import json
import os
import sys

import numpy as np

WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 20261130
AAS = "ACDEFGHIKLMNPQRSTVWY"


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


def occupancy(mat):
    """mat: (n, L) uint8 of ord codes; 0 == gap."""
    return (mat != 0).mean(axis=0)


def jsd(pA, pB):
    m = 0.5 * (pA + pB)
    def kl(p, q):
        mask = p > 0
        return float((p[mask] * np.log2(p[mask] / q[mask])).sum())
    return 0.5 * kl(pA, m) + 0.5 * kl(pB, m)


def comp(mat):
    """Per-column amino-acid frequency over non-gap rows. Returns (L,20)."""
    L = mat.shape[1]
    out = np.zeros((L, 20))
    for j, aa in enumerate(AAS):
        out[:, j] = (mat == ord(aa)).sum(axis=0)
    tot = out.sum(axis=1, keepdims=True)
    tot[tot == 0] = 1
    return out / tot


def main():
    aln_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WORK, "run/aln_auto.fasta")
    seqs = read_fasta(aln_path)
    L = len(seqs[0][1])
    names = [n for n, _ in seqs]
    mat = np.zeros((len(seqs), L), dtype=np.uint8)
    for i, (_, s) in enumerate(seqs):
        a = np.frombuffer(s.upper().encode(), dtype=np.uint8).copy()
        a[(a == ord("-")) | (a == ord(".")) | (a == ord("X"))] = 0
        mat[i] = a
    grp = np.array([n.split("|")[0] for n in names])
    isA = np.isin(grp, ["A", "RA"])
    isB = np.isin(grp, ["B", "RB"])
    print("alignment %s  L=%d  nA=%d  nB=%d" % (os.path.basename(aln_path), L, isA.sum(), isB.sum()))

    A, B = mat[isA], mat[isB]
    occA, occB = occupancy(A), occupancy(B)
    docc = occA - occB
    cA, cB = comp(A), comp(B)
    js = np.array([jsd(cA[i], cB[i]) for i in range(L)])

    # ---- within-subfamily split-half null -------------------------------
    rng = np.random.default_rng(SEED)
    R = 200
    null_docc = np.zeros((2 * R, L))
    for r in range(R):
        for k, M in enumerate((A, B)):
            idx = rng.permutation(M.shape[0])
            h = M.shape[0] // 2
            null_docc[r * 2 + k] = occupancy(M[idx[:h]]) - occupancy(M[idx[h:2 * h]])
    absnull = np.abs(null_docc)
    q = np.array([(absnull[:, i] < abs(docc[i])).mean() for i in range(L)])
    null99 = np.quantile(absnull, 0.99, axis=0)
    null_global99 = float(np.quantile(absnull, 0.99))
    null_global95 = float(np.quantile(absnull, 0.95))
    print("split-half |d_occ| global 95th=%.4f 99th=%.4f max=%.4f"
          % (null_global95, null_global99, float(absnull.max())))

    # JSD null, same split-half construction
    null_js = np.zeros((2 * R // 4, L))
    for r in range(R // 4):
        for k, M in enumerate((A, B)):
            idx = rng.permutation(M.shape[0])
            h = M.shape[0] // 2
            c1, c2 = comp(M[idx[:h]]), comp(M[idx[h:2 * h]])
            null_js[r * 2 + k] = [jsd(c1[i], c2[i]) for i in range(L)]
    js_q = np.array([(null_js[:, i] < js[i]).mean() for i in range(L)])
    print("split-half JSD global 95th=%.4f 99th=%.4f"
          % (float(np.quantile(null_js, 0.95)), float(np.quantile(null_js, 0.99))))

    # ---- reference coordinate frames ------------------------------------
    def ref_row(tag):
        i = names.index(tag)
        return mat[i]

    rA = ref_row("RA|mTdT|P09838")
    rB = ref_row("RB|hPolmu|Q9NP87")

    def coords(row):
        pos = np.zeros(L, dtype=int)
        c = 0
        for i in range(L):
            if row[i] != 0:
                c += 1
                pos[i] = c
        return pos

    pA, pB = coords(rA), coords(rB)
    print("refA ungapped length=%d  refB ungapped length=%d" % (pA.max(), pB.max()))

    scorable = (rA != 0) | (rB != 0)
    print("scorable columns (non-gap in at least one reference): %d" % scorable.sum())

    with open(os.path.join(WORK, "column_scores.tsv"), "w") as fh:
        fh.write("alignment_column\trefA_pos_P09838\trefB_pos_Q9NP87\trefA_residue\t"
                 "refB_residue\tocc_A\tocc_B\td_occ\tabs_d_occ\tjsd\t"
                 "null_quantile_d_occ\tnull_quantile_jsd\tsplithalf_null_99th_d_occ\n")
        for i in range(L):
            if not scorable[i]:
                continue
            fh.write("%d\t%d\t%d\t%s\t%s\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\n" % (
                i + 1, pA[i] if rA[i] else 0, pB[i] if rB[i] else 0,
                chr(rA[i]) if rA[i] else "-", chr(rB[i]) if rB[i] else "-",
                occA[i], occB[i], docc[i], abs(docc[i]), js[i], q[i], js_q[i], null99[i]))

    np.savez(os.path.join(WORK, "run/cols.npz"), docc=docc, occA=occA, occB=occB, jsd=js,
             q=q, js_q=js_q, pA=pA, pB=pB, rA=rA, rB=rB, scorable=scorable,
             null99=null99, null_global99=null_global99, null_global95=null_global95,
             absnull_mean=absnull.mean(axis=0))
    json.dump({"L": int(L), "nA": int(isA.sum()), "nB": int(isB.sum()),
               "null_global95": null_global95, "null_global99": null_global99,
               "splithalf_replicates": 2 * R, "seed": SEED,
               "jsd_null95": float(np.quantile(null_js, 0.95)),
               "jsd_null99": float(np.quantile(null_js, 0.99)),
               "scorable_columns": int(scorable.sum()),
               "refA_len": int(pA.max()), "refB_len": int(pB.max())},
              open(os.path.join(WORK, "run/cols_meta.json"), "w"), indent=1)

    # ---- quick look: top differential blocks ----------------------------
    thr = max(null_global99, 0.0)
    hot = np.abs(docc) > thr
    runs, s = [], None
    for i in range(L):
        if hot[i] and s is None:
            s = i
        elif not hot[i] and s is not None:
            runs.append((s, i - 1))
            s = None
    if s is not None:
        runs.append((s, L - 1))
    runs = [(a, b) for a, b in runs if b - a + 1 >= 3]
    runs.sort(key=lambda ab: -np.abs(docc[ab[0]:ab[1] + 1]).sum())
    print("\ntop occupancy-difference blocks (|d_occ| > %.3f, >=3 cols):" % thr)
    for a, b in runs[:15]:
        print("  cols %d-%d  w=%d  meanD=%+.3f  refA %d-%d  refB %d-%d" % (
            a + 1, b + 1, b - a + 1, float(docc[a:b + 1].mean()),
            pA[a], pA[b], pB[a], pB[b]))


if __name__ == "__main__":
    main()
