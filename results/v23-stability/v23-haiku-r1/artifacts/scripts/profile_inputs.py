#!/usr/bin/env python3
"""Write subfamily-A, subfamily-B and within-A null sub-alignments for HMMER profiling.

Usage: python3 -I scripts/profile_inputs.py ALIGNMENT TAG K_PROF
Writes runs/prof_TAG/*.afa and runs/prof_TAG/builds.tsv (one hmmbuild job per line:
AFA<TAB>HMM). The null draws use the same group sizes as analyze.py (167 vs 155 from A),
seeded with 23 (separate from the column null's seed 11).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import read_fasta  # noqa: E402

SEED = 23


def write_fasta(path, names, seqs):
    with open(path, "w") as fh:
        for n, s in zip(names, seqs):
            fh.write(">" + n + "\n")
            for i in range(0, len(s), 60):
                fh.write(s[i:i + 60] + "\n")


def main():
    aln, tag, k_prof = sys.argv[1], sys.argv[2], int(sys.argv[3])
    names, seqs = read_fasta(aln)
    labels = {}
    for line in open("runs/labels.tsv").read().splitlines()[1:]:
        h, lab, _ = line.split("\t")
        labels[h] = lab
    lab = [labels[n] for n in names]
    a_idx = [i for i, l in enumerate(lab) if l == "A"]
    b_idx = [i for i, l in enumerate(lab) if l in ("B", "B_ref")]
    d = "runs/prof_%s" % tag
    os.makedirs(d, exist_ok=True)
    jobs = []

    def emit(label, idx):
        afa = os.path.join(d, label + ".afa")
        hmm = os.path.join(d, label + ".hmm")
        write_fasta(afa, [names[i] for i in idx], [seqs[i] for i in idx])
        jobs.append((afa, hmm))

    emit("obs_A", a_idx)
    emit("obs_B", b_idx)
    rng = np.random.default_rng(SEED)
    for k in range(1, k_prof + 1):
        perm = rng.permutation(a_idx)
        emit("null%02d_g1" % k, sorted(perm[:len(b_idx)]))
        emit("null%02d_g2" % k, sorted(perm[len(b_idx):]))
    with open(os.path.join(d, "builds.tsv"), "w") as fh:
        for afa, hmm in jobs:
            fh.write("%s\t%s\n" % (afa, hmm))
    print(len(jobs), "jobs")


if __name__ == "__main__":
    main()
