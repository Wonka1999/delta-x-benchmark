#!/usr/bin/env python3
"""Build the joint input FASTA and a label table from the staged inputs.

Subfamily A  = data/TDT.curated.fasta (322; includes mTdT, hTdT, bTdT)
Subfamily B  = data/POLM.curated.fasta (165) + refs hPolmu, mPolmu (canonical, appended)
Outgroup     = refs hPollam, hPolbeta
"""
import sys

SRC_A = "data/TDT.curated.fasta"
SRC_B = "data/POLM.curated.fasta"
SRC_REFS = "data/refs.fasta"
OUT_FASTA = "runs/joint.fasta"
OUT_LABELS = "runs/labels.tsv"
B_REF_NAMES = {"hPolmu", "mPolmu"}
OUT_REF_NAMES = {"hPollam", "hPolbeta"}


def read_fasta(path):
    records = []
    header, chunks = None, []
    with open(path) as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith(">"):
                if header is not None:
                    records.append((header, "".join(chunks)))
                header, chunks = line[1:], []
            elif line.strip():
                chunks.append(line.strip())
    if header is not None:
        records.append((header, "".join(chunks)))
    return records


def main():
    seqs_a = read_fasta(SRC_A)
    seqs_b = read_fasta(SRC_B)
    refs = read_fasta(SRC_REFS)
    rows = []
    for header, seq in seqs_a:
        rows.append((header, seq, "A"))
    for header, seq in seqs_b:
        rows.append((header, seq, "B"))
    for header, seq in refs:
        name = header.split("|")[0]
        if name in B_REF_NAMES:
            rows.append((header, seq, "B_ref"))
        elif name in OUT_REF_NAMES:
            rows.append((header, seq, "OUT"))
        # TdT references are already in the subfamily A file; not duplicated.
    names = [h for h, _, _ in rows]
    if len(set(names)) != len(names):
        sys.exit("duplicate headers in joint set")
    with open(OUT_FASTA, "w") as fh:
        for header, seq, _ in rows:
            fh.write(">" + header + "\n")
            for i in range(0, len(seq), 60):
                fh.write(seq[i:i + 60] + "\n")
    with open(OUT_LABELS, "w") as fh:
        fh.write("header\tlabel\tlength\n")
        for header, seq, label in rows:
            fh.write("%s\t%s\t%d\n" % (header, label, len(seq)))
    counts = {}
    for _, _, label in rows:
        counts[label] = counts.get(label, 0) + 1
    print(counts)


if __name__ == "__main__":
    main()
