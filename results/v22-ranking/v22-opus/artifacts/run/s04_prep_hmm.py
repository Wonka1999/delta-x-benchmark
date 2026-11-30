"""Write the subfamily-A sub-alignment (A rows of the primary alignment) and the
unaligned subfamily-B set used for the HMMER profile_model method."""
import os, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(W, "run"))
from s01_prepare import read_fasta
seqs = read_fasta(os.path.join(W, "run/aln_auto.fasta"))
A = [(n, s) for n, s in seqs if n.split("|")[0] in ("A", "RA")]
B = [(n, s) for n, s in seqs if n.split("|")[0] in ("B", "RB")]
# drop all-gap columns from the A sub-alignment
L = len(A[0][1])
keep = [i for i in range(L) if any(s[i] not in "-." for _, s in A)]
with open(os.path.join(W, "run/A_sub.afa"), "w") as fh:
    for n, s in A:
        fh.write(">%s\n%s\n" % (n, "".join(s[i] for i in keep)))
with open(os.path.join(W, "run/B_unaligned.fasta"), "w") as fh:
    for n, s in B:
        fh.write(">%s\n%s\n" % (n, s.replace("-", "").replace(".", "")))
print("A sub-alignment columns kept: %d of %d ; A rows %d ; B seqs %d" % (len(keep), L, len(A), len(B)))
open(os.path.join(W, "run/A_sub_keepcols.txt"), "w").write("\n".join(str(i + 1) for i in keep))
