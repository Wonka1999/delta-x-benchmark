#!/usr/bin/env python3
"""Split the primary alignment into group Stockholm files with a shared RF mask.

Scorable columns: gap fraction <= 0.5 within BOTH groups (A and B, refs included).
RF 'x' marks scorable columns so hmmbuild --hand gives identical match-state columns
for every HMM built from these files.

Writes analysis/aln_A.sto, analysis/aln_B.sto and, for k = 1..5, split k halves of
subfamily A (seeded, 20260000 + k): analysis/split_k_h1.sto, analysis/split_k_h2.sto.
usage: split.py ALIGNMENT_FASTA
"""
import os
import sys

import numpy as np

OUT = "analysis"
GAP_MAX = 0.5
N_SPLITS = 5


def read_aln(path):
    recs, name, seq = [], None, []
    with open(path) as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith(">"):
                if name is not None:
                    recs.append((name, "".join(seq).upper()))
                name, seq = line[1:], []
            elif line:
                seq.append(line.strip())
    if name is not None:
        recs.append((name, "".join(seq).upper()))
    return recs


def scorable_mask(a_seqs, b_seqs):
    L = len(a_seqs[0])
    mask = np.zeros(L, dtype=bool)
    for j in range(L):
        ga = sum(1 for s in a_seqs if s[j] == "-") / len(a_seqs)
        gb = sum(1 for s in b_seqs if s[j] == "-") / len(b_seqs)
        mask[j] = ga <= GAP_MAX and gb <= GAP_MAX
    return mask


def write_sto(path, recs, mask):
    rf = "".join("x" if m else "." for m in mask)
    width = max(max(len(n) for n, _ in recs), len("#=GC RF")) + 2
    with open(path, "w") as fh:
        fh.write("# STOCKHOLM 1.0\n\n")
        for name, seq in recs:
            fh.write(f"{name:<{width}}{seq}\n")
        fh.write(f"{'#=GC RF':<{width}}{rf}\n//\n")


def main():
    aln = read_aln(sys.argv[1])
    a = [(n, s) for n, s in aln if n.startswith("A") or n.startswith("RA_")]
    b = [(n, s) for n, s in aln if n.startswith("B") or n.startswith("RB_")]
    mask = scorable_mask([s for _, s in a], [s for _, s in b])
    os.makedirs(OUT, exist_ok=True)
    write_sto(os.path.join(OUT, "aln_A.sto"), a, mask)
    write_sto(os.path.join(OUT, "aln_B.sto"), b, mask)
    for k in range(1, N_SPLITS + 1):
        rng = np.random.default_rng(20260000 + k)
        order = rng.permutation(len(a))
        half = len(a) // 2
        h1 = [a[i] for i in order[:half]]
        h2 = [a[i] for i in order[half:]]
        write_sto(os.path.join(OUT, f"split_{k}_h1.sto"), h1, mask)
        write_sto(os.path.join(OUT, f"split_{k}_h2.sto"), h2, mask)
    print(f"columns={len(mask)} scorable={int(mask.sum())} A={len(a)} B={len(b)}")


if __name__ == "__main__":
    main()
