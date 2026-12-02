#!/usr/bin/env python3
"""Separate gap-occupancy from residue composition in the column statistic.

Usage: python3 -I scripts/gap_check.py ALIGNMENT TAG OUT_TSV
For every scorable column writes: refA position, refB position, A non-gap fraction, B non-gap
fraction, the full 21-symbol JSD (bits, as in analyze.py), and the residue-only JSD over the
20 amino acids with gaps removed (bits).
"""
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from analyze import (read_fasta, encode, count_matrix, freqs, jsd_bits, GAP,  # noqa: E402
                     REF_A_ACC, REF_B_ACC)


def residue_only_jsd(mat, rows):
    counts = count_matrix(mat, rows)[:, :20].astype(float)
    tot = counts.sum(axis=1, keepdims=True)
    p = (counts + 0.5) / (tot + 0.5 * 20)
    return p


def main():
    aln, tag, out = sys.argv[1], sys.argv[2], sys.argv[3]
    names, seqs = read_fasta(aln)
    mat = encode(seqs)
    labels = {}
    for line in open("runs/labels.tsv").read().splitlines()[1:]:
        h, lab, _ = line.split("\t")
        labels[h] = lab
    lab = np.array([labels[n] for n in names])
    a_rows = np.where(lab == "A")[0]
    b_rows = np.where((lab == "B") | (lab == "B_ref"))[0]
    rowA = [i for i, n in enumerate(names) if REF_A_ACC in n][0]
    rowB = [i for i, n in enumerate(names) if REF_B_ACC in n][0]
    occ_a = (mat[a_rows] != GAP).mean(axis=0)
    occ_b = (mat[b_rows] != GAP).mean(axis=0)
    scorable = (occ_a >= 0.5) & (occ_b >= 0.5) & (mat[rowA] != GAP) & (mat[rowB] != GAP)
    full = jsd_bits(freqs(count_matrix(mat, a_rows)), freqs(count_matrix(mat, b_rows)))
    # residue-only: gap-free 20-aa frequencies per subfamily
    res_a = residue_only_jsd(mat, a_rows)
    res_b = residue_only_jsd(mat, b_rows)
    res_only = jsd_bits(res_a, res_b)
    posA = np.where(mat[rowA] != GAP, np.cumsum(mat[rowA] != GAP), 0)
    posB = np.where(mat[rowB] != GAP, np.cumsum(mat[rowB] != GAP), 0)
    with open(out, "w") as fh:
        fh.write("alignment_column\trefA_pos\trefB_pos\tocc_A\tocc_B\tjsd_full_bits\tjsd_residue_only_bits\n")
        for c in np.where(scorable)[0]:
            fh.write("%d\t%d\t%d\t%.4f\t%.4f\t%.6f\t%.6f\n" % (
                c, posA[c], posB[c], occ_a[c], occ_b[c], full[c], res_only[c]))
    print(tag, int(scorable.sum()))


if __name__ == "__main__":
    main()
