#!/usr/bin/env python3
"""Concatenate the three input FASTA files into one combined set for alignment."""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_fasta(p):
    recs, name, seq = [], None, []
    with open(p) as fh:
        for line in fh:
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


def main():
    a = read_fasta(os.path.join(ROOT, "data/TDT.curated.fasta"))
    b = read_fasta(os.path.join(ROOT, "data/POLM.curated.fasta"))
    r = read_fasta(os.path.join(ROOT, "data/refs.fasta"))
    seen = set()
    out = []
    for nm, sq in a + b + r:
        if nm in seen:
            continue
        seen.add(nm)
        out.append((nm, sq))
    dest = os.path.join(ROOT, "run/combined.fasta")
    with open(dest, "w") as fh:
        for nm, sq in out:
            fh.write(f">{nm}\n")
            for i in range(0, len(sq), 60):
                fh.write(sq[i:i + 60] + "\n")
    lens = [len(s) for _, s in out]
    print(f"records={len(out)} A={len(a)} B={len(b)} refs={len(r)} "
          f"minlen={min(lens)} maxlen={max(lens)}")
    for nm, sq in r:
        print(f"ref {nm} len={len(sq)}")


if __name__ == "__main__":
    main()
