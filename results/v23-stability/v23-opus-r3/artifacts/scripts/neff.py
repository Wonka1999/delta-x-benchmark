#!/usr/bin/env python3
"""Effective sequence number at an identity threshold (Henikoff-style 1/n_similar
weighting) for each subfamily, over the union-scorable columns, plus Neff/L."""
import os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from columns import read_fasta, encode  # noqa: E402

def main():
    aln, npz, thr = sys.argv[1], sys.argv[2], float(sys.argv[3])
    d = np.load(os.path.join(ROOT, npz)); idx = d["idx"]
    recs = read_fasta(os.path.join(ROOT, aln))
    names = [n for n, _ in recs]
    arr = encode([s for _, s in recs])[:, idx]
    for tag, pref in (("A", "TDT|"), ("B", "POLM|")):
        rows = np.array([i for i, n in enumerate(names) if n.startswith(pref)])
        X = arr[rows]
        n, L = X.shape
        same = np.zeros(n)
        for i in range(n):
            eq = (X[i][None, :] == X).mean(axis=1)
            same[i] = (eq >= thr).sum()
        neff = float((1.0 / same).sum())
        print(f"subfamily={tag} n={n} columns={L} identity_threshold={thr} "
              f"Neff={neff:.2f} Neff_per_column={neff/L:.4f}")

if __name__ == "__main__":
    main()
