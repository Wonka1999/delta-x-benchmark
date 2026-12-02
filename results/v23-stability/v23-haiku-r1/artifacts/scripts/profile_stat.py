#!/usr/bin/env python3
"""Profile-model column statistic from hmmbuild emissions.

Usage: python3 -I scripts/profile_stat.py ALIGNMENT TAG K_PROF
For each HMM model k the match-state emission distribution (20 amino acids) is read from
the .hmm file and mapped to alignment columns (match states = columns with >= 50% non-gap
residues in that sub-alignment, hmmbuild's default symfrac). The statistic per column is the
Jensen-Shannon divergence (bits) between the subfamily-A and subfamily-B emissions; the null
is the same statistic between the two within-A null groups.
Writes runs/profile_TAG.npz with arrays obs (ncol) and null (K_PROF x ncol).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import read_fasta, encode, GAP  # noqa: E402

SYMFRAC = 0.5


def read_emissions(hmm_path):
    rows = []
    with open(hmm_path) as fh:
        in_body = False
        for line in fh:
            if line.startswith("HMM "):
                in_body = True
                continue
            if not in_body:
                continue
            toks = line.split()
            if toks and toks[0].isdigit() and len(toks) >= 21:
                vals = np.array([0.0 if t == "*" else np.exp(-float(t)) for t in toks[1:21]])
                rows.append(vals / vals.sum())
    return np.vstack(rows)


def match_columns(afa_path):
    _, seqs = read_fasta(afa_path)
    mat = encode(seqs)
    nongap = (mat != GAP).mean(axis=0)
    return np.where(nongap >= SYMFRAC)[0]


def column_jsd(hmm_a, cols_a, hmm_b, cols_b, ncol):
    out = np.full(ncol, np.nan)
    pos_a = {c: i for i, c in enumerate(cols_a)}
    pos_b = {c: i for i, c in enumerate(cols_b)}
    for c in set(pos_a) & set(pos_b):
        p = hmm_a[pos_a[c]]
        q = hmm_b[pos_b[c]]
        m = 0.5 * (p + q)
        with np.errstate(divide="ignore", invalid="ignore"):
            kl_pm = np.sum(np.where(p > 0, p * np.log2(p / m), 0.0))
            kl_qm = np.sum(np.where(q > 0, q * np.log2(q / m), 0.0))
        out[c] = 0.5 * kl_pm + 0.5 * kl_qm
    return out


def main():
    aln, tag, k_prof = sys.argv[1], sys.argv[2], int(sys.argv[3])
    names, seqs = read_fasta(aln)
    ncol = len(seqs[0])
    d = "runs/prof_%s" % tag
    cols = {}

    def load(label):
        afa = os.path.join(d, label + ".afa")
        hmm = os.path.join(d, label + ".hmm")
        return read_emissions(hmm), match_columns(afa)

    ha, ca = load("obs_A")
    hb, cb = load("obs_B")
    obs = column_jsd(ha, ca, hb, cb, ncol)
    null = np.full((k_prof, ncol), np.nan)
    for k in range(1, k_prof + 1):
        g1, c1 = load("null%02d_g1" % k)
        g2, c2 = load("null%02d_g2" % k)
        null[k - 1] = column_jsd(g1, c1, g2, c2, ncol)
    np.savez("runs/profile_%s.npz" % tag, obs=obs, null=null)
    print("columns_with_both_profiles=%d" % int(np.sum(~np.isnan(obs))))


if __name__ == "__main__":
    main()
