#!/usr/bin/env python3
"""Alignment-method sensitivity: for each residue of reference A (mTdT|P09838),
record which reference B (hPolmu|Q9NP87) residue it is aligned to under each
alignment algorithm. A refA position is UNSTABLE when that partner differs
between any two runs (including gap-vs-residue changes).

Usage: sensitivity.py <aln1> <aln2> [<aln3> ...]
"""
import os, sys, json
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from columns import read_fasta, IDX  # noqa: E402

REFA, REFB = "mTdT|P09838", "hPolmu|Q9NP87"


def partner_map(path):
    recs = dict(read_fasta(os.path.join(ROOT, path)))
    a, b = recs[REFA], recs[REFB]
    m, ca, cb = {}, 0, 0
    for x, y in zip(a, b):
        if x != "-":
            ca += 1
        if y != "-":
            cb += 1
        if x != "-":
            m[ca] = cb if y != "-" else -1   # -1 = aligned to a gap in refB
    return m


def main():
    alns = sys.argv[1:]
    maps = [partner_map(p) for p in alns]
    keys = sorted(set().union(*[set(m) for m in maps]))
    unstable, detail = [], []
    for k in keys:
        vals = [m.get(k, -2) for m in maps]
        if len(set(vals)) > 1:
            unstable.append(int(k))
            detail.append({"refA_pos": int(k), "partners": vals})
    print(f"alignments={len(alns)} refA_positions={len(keys)} "
          f"unstable={len(unstable)} frac={len(unstable)/len(keys):.4f}")
    runs, s = [], None
    for i, k in enumerate(keys):
        isu = k in set(unstable)
        if isu and s is None:
            s = k
        elif not isu and s is not None:
            runs.append((s, keys[i - 1])); s = None
    if s is not None:
        runs.append((s, keys[-1]))
    runs = [r for r in runs if r[1] - r[0] >= 2]
    print("unstable runs (len>=3):", runs)
    json.dump({"alignments": alns, "unstable_positions_refA": unstable,
               "n_refA_positions": len(keys), "detail": detail,
               "unstable_runs": [[int(a), int(b)] for a, b in runs]},
              open(os.path.join(ROOT, "run/sensitivity.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
