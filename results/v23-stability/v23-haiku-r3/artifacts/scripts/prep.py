#!/usr/bin/env python3
"""Build the alignment input: subfamily A (322) + A refs (3), subfamily B (165) + B refs (2).

Outgroup references (hPollam, hPolbeta) are excluded from the differential analysis.
Writes analysis/all_input.fasta and analysis/membership.tsv (label, group, original header).
"""
import os

DATA = "data"
OUT = "analysis"
A_REFS = ["mTdT|P09838", "hTdT|P04053", "bTdT|P06526"]
B_REFS = ["hPolmu|Q9NP87", "mPolmu|Q9JIW4"]


def read_fasta(path):
    recs, name, seq = [], None, []
    with open(path) as fh:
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
    os.makedirs(OUT, exist_ok=True)
    rows = []
    a_recs = read_fasta(os.path.join(DATA, "TDT.curated.fasta"))
    b_recs = read_fasta(os.path.join(DATA, "POLM.curated.fasta"))
    refs = dict(read_fasta(os.path.join(DATA, "refs.fasta")))
    for i, (h, s) in enumerate(a_recs, 1):
        rows.append((f"A{i:03d}", "A", h, s))
    for i, (h, s) in enumerate(b_recs, 1):
        rows.append((f"B{i:03d}", "B", h, s))
    for acc in A_REFS:
        rows.append((f"RA_{acc.split('|')[0]}", "A", acc, refs[acc]))
    for acc in B_REFS:
        rows.append((f"RB_{acc.split('|')[0]}", "B", acc, refs[acc]))
    with open(os.path.join(OUT, "all_input.fasta"), "w") as fh:
        for label, _, _, s in rows:
            fh.write(f">{label}\n{s}\n")
    with open(os.path.join(OUT, "membership.tsv"), "w") as fh:
        fh.write("label\tgroup\toriginal_header\tlength\n")
        for label, grp, h, s in rows:
            fh.write(f"{label}\t{grp}\t{h}\t{len(s)}\n")
    nA = sum(1 for r in rows if r[1] == "A")
    nB = sum(1 for r in rows if r[1] == "B")
    print(f"A={nA} B={nB} total={len(rows)}")


if __name__ == "__main__":
    main()
