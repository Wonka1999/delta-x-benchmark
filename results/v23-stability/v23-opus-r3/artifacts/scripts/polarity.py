#!/usr/bin/env python3
"""Outgroup state at the nominated region, from the DX03 combined alignment.

For alignment columns 948-973 (= mTdT P09838 377-395 / hPolmu Q9NP87 362-380),
report for each outgroup in refs.fasta: ungapped residue count in the window, and
identity to the subfamily A consensus and to the subfamily B consensus over the
same columns. Also report the two subfamilies' own ungapped counts for scale.
"""
import os, sys, json, collections
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from columns import read_fasta  # noqa: E402

S, E = 948, 973
OUT = ["hPollam|Q9UGP5", "hPolbeta|P06746"]

def main():
    recs = read_fasta(os.path.join(ROOT, "run/aln_auto.fasta"))
    d = dict(recs)
    A = [s[S-1:E] for n, s in recs if n.startswith("TDT|")]
    B = [s[S-1:E] for n, s in recs if n.startswith("POLM|")]
    def cons(seqs):
        out = []
        for i in range(E-S+1):
            c = collections.Counter(s[i] for s in seqs)
            out.append(c.most_common(1)[0][0])
        return "".join(out)
    cA, cB = cons(A), cons(B)
    res = {"window_aln_cols": [S, E],
           "window_refA_P09838": [377, 395], "window_refB_Q9NP87": [362, 380],
           "consensus_A": cA, "consensus_B": cB,
           "consensus_identity_A_vs_B": round(sum(1 for x, y in zip(cA, cB) if x == y and x != "-")/(E-S+1), 4),
           "mean_ungapped_len_A": round(float(np.mean([sum(1 for c in s if c != "-") for s in A])), 3),
           "mean_ungapped_len_B": round(float(np.mean([sum(1 for c in s if c != "-") for s in B])), 3),
           "outgroups": {}}
    for o in OUT:
        if o not in d:
            res["outgroups"][o] = {"present": False}
            continue
        w = d[o][S-1:E]
        ng = sum(1 for c in w if c != "-")
        idA = sum(1 for x, y in zip(w, cA) if x == y and x != "-")
        idB = sum(1 for x, y in zip(w, cB) if x == y and x != "-")
        n_comp_A = sum(1 for x, y in zip(w, cA) if x != "-" and y != "-")
        n_comp_B = sum(1 for x, y in zip(w, cB) if x != "-" and y != "-")
        res["outgroups"][o] = {"present": True, "window_string": w,
            "ungapped_residues_in_window": ng,
            "identity_to_A_consensus": idA, "n_comparable_columns_A": n_comp_A,
            "identity_to_B_consensus": idB, "n_comparable_columns_B": n_comp_B,
            "pct_identity_to_A": round(100*idA/n_comp_A, 2) if n_comp_A else None,
            "pct_identity_to_B": round(100*idB/n_comp_B, 2) if n_comp_B else None}
    res["n_outgroup_sequences_available"] = sum(1 for o in OUT if d.get(o))
    print(json.dumps(res, indent=1))
    json.dump(res, open(os.path.join(ROOT, "dx04/polarity_outgroup.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
