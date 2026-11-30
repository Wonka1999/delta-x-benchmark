"""Build the combined FASTA (A + B + refs) used for all joint alignments."""
import os
import sys

WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_fasta(path):
    seqs, name, buf = [], None, []
    for line in open(path):
        line = line.rstrip()
        if line.startswith(">"):
            if name is not None:
                seqs.append((name, "".join(buf)))
            name, buf = line[1:], []
        else:
            buf.append(line)
    if name is not None:
        seqs.append((name, "".join(buf)))
    return seqs


def main():
    A = read_fasta(os.path.join(WORK, "data/TDT.curated.fasta"))
    B = read_fasta(os.path.join(WORK, "data/POLM.curated.fasta"))
    R = read_fasta(os.path.join(WORK, "data/refs.fasta"))
    print("A=%d B=%d refs=%d" % (len(A), len(B), len(R)))
    for n, s in R:
        print("ref %s len=%d" % (n, len(s)))
    lensA = [len(s) for _, s in A]
    lensB = [len(s) for _, s in B]
    print("A len min/med/max %d %d %d" % (min(lensA), sorted(lensA)[len(lensA) // 2], max(lensA)))
    print("B len min/med/max %d %d %d" % (min(lensB), sorted(lensB)[len(lensB) // 2], max(lensB)))
    namesA = set(n for n, _ in A)
    namesB = set(n for n, _ in B)
    print("A/B header overlap:", len(namesA & namesB))

    # group assignment: refs 1-3 -> A, refs 4-5 -> B, refs 6-7 -> outgroup
    refgroup = {"mTdT|P09838": "A", "hTdT|P04053": "A", "bTdT|P06526": "A",
                "hPolmu|Q9NP87": "B", "mPolmu|Q9JIW4": "B",
                "hPollam|Q9UGP5": "OUT", "hPolbeta|P06746": "OUT"}
    out = open(os.path.join(WORK, "run/combined.fasta"), "w")
    groups = open(os.path.join(WORK, "run/groups.tsv"), "w")
    groups.write("name\tgroup\n")
    seen = set()
    for n, s in A:
        tag = "A|" + n
        out.write(">%s\n%s\n" % (tag, s))
        groups.write("%s\tA\n" % tag)
        seen.add(tag)
    for n, s in B:
        tag = "B|" + n
        out.write(">%s\n%s\n" % (tag, s))
        groups.write("%s\tB\n" % tag)
    for n, s in R:
        g = refgroup[n]
        tag = "R%s|%s" % (g, n)
        out.write(">%s\n%s\n" % (tag, s))
        groups.write("%s\tR%s\n" % (tag, g))
    out.close()
    groups.close()
    print("wrote run/combined.fasta")


if __name__ == "__main__":
    sys.exit(main())
