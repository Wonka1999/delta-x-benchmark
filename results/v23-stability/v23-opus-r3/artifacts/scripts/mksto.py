#!/usr/bin/env python3
"""Write per-subfamily Stockholm alignments sharing one #=GC RF line, so that
hmmbuild --hand gives both subfamily profiles identical match-state indexing.
Usage: mksto.py <alignment.fasta> <prefix_regions.npz>
"""
import os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from columns import read_fasta  # noqa: E402

def main():
    aln, npz = sys.argv[1], sys.argv[2]
    d = np.load(os.path.join(ROOT, npz))
    sc = d["sc"].astype(bool)
    recs = read_fasta(os.path.join(ROOT, aln))
    L = len(recs[0][1])
    rf = "".join("x" if sc[k] else "." for k in range(L))
    for tag, pref in (("A", "TDT|"), ("B", "POLM|")):
        sub = [(n, s) for n, s in recs if n.startswith(pref)]
        p = os.path.join(ROOT, f"run/sub{tag}.sto")
        with open(p, "w") as fh:
            fh.write("# STOCKHOLM 1.0\n")
            for n, s in sub:
                fh.write(f"{n.replace(' ','_')}\t{s}\n")
            fh.write(f"#=GC RF\t{rf}\n//\n")
        print(f"{p} n={len(sub)} cols={L} match_cols={int(sc.sum())}")

if __name__ == "__main__":
    main()
