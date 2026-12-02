#!/usr/bin/env python3
"""Per-sequence properties of a nominated region, by subfamily, with a
within-subfamily split-half null on the same statistic.
Usage: props.py <alignment.fasta> <aln_start> <aln_end> <label> <seed>
"""
import os, sys, json
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from columns import read_fasta  # noqa: E402

NSPLIT = 2000
KD = dict(A=1.8,R=-4.5,N=-3.5,D=-3.5,C=2.5,Q=-3.5,E=-3.5,G=-0.4,H=-3.2,I=4.5,
          L=3.8,K=-3.9,M=1.9,F=2.8,P=-1.6,S=-0.8,T=-0.7,W=-0.9,Y=-1.3,V=4.2)
POS, NEG, AROM = set("KR"), set("DE"), set("FWY")

def summarise(v):
    v = np.asarray(v, float)
    return dict(n=int(v.size), central_tendency=float(np.median(v)),
                mean=float(round(v.mean(), 4)),
                dispersion=float(round(v.std(ddof=1), 4)),
                iqr=float(round(np.percentile(v, 75) - np.percentile(v, 25), 4)))

def main():
    aln, s0, s1, label, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
    rng = np.random.default_rng(seed)
    recs = read_fasta(os.path.join(ROOT, aln))
    A = [s[s0-1:s1] for n, s in recs if n.startswith("TDT|")]
    B = [s[s0-1:s1] for n, s in recs if n.startswith("POLM|")]
    def props(seqs):
        out = {k: [] for k in ("length","net_charge","mean_kd","frac_aromatic","frac_gap","frac_GP")}
        for s in seqs:
            r = [c for c in s.upper() if c.isalpha()]
            L = len(r)
            out["length"].append(L)
            out["net_charge"].append(sum(1 for c in r if c in POS) - sum(1 for c in r if c in NEG))
            out["mean_kd"].append(float(np.mean([KD.get(c, 0.0) for c in r])) if L else 0.0)
            out["frac_aromatic"].append(sum(1 for c in r if c in AROM)/L if L else 0.0)
            out["frac_gap"].append(1.0 - L/(s1-s0+1))
            out["frac_GP"].append(sum(1 for c in r if c in "GP")/L if L else 0.0)
        return out
    pa, pb = props(A), props(B)
    res = {"label": label, "aln_span": [s0, s1], "n_A": len(A), "n_B": len(B), "properties": {}}
    for k in pa:
        va, vb = np.array(pa[k], float), np.array(pb[k], float)
        obs = float(np.median(va) - np.median(vb))
        allv = {"A": va, "B": vb}
        null = []
        for _ in range(NSPLIT):
            for key in ("A", "B"):
                v = allv[key]; p = rng.permutation(len(v)); h = len(v)//2
                null.append(abs(np.median(v[p[:h]]) - np.median(v[p[h:2*h]])))
        null = np.array(null)
        sp = np.sqrt(((len(va)-1)*va.var(ddof=1) + (len(vb)-1)*vb.var(ddof=1))/(len(va)+len(vb)-2))
        d = float((va.mean()-vb.mean())/sp) if sp > 0 else 0.0
        # dispersion null: split-half difference in sd
        dnull = []
        for _ in range(NSPLIT):
            for key in ("A", "B"):
                v = allv[key]; p = rng.permutation(len(v)); h = len(v)//2
                dnull.append(abs(v[p[:h]].std(ddof=1) - v[p[h:2*h]].std(ddof=1)))
        dnull = np.array(dnull)
        res["properties"][k] = {
            "A": summarise(va), "B": summarise(vb),
            "median_diff_A_minus_B": round(obs, 4),
            "cohens_d": round(d, 4),
            "split_half_null_median_abs_diff_p95": round(float(np.percentile(null, 95)), 4),
            "split_half_null_mean_abs_diff": round(float(null.mean()), 4),
            "p_median_diff": round(float(((null >= abs(obs)).sum()+1)/(len(null)+1)), 6),
            "sd_diff_A_minus_B": round(float(va.std(ddof=1)-vb.std(ddof=1)), 4),
            "split_half_null_sd_abs_diff_p95": round(float(np.percentile(dnull, 95)), 4),
            "p_sd_diff": round(float(((dnull >= abs(va.std(ddof=1)-vb.std(ddof=1))).sum()+1)/(len(dnull)+1)), 6),
        }
        print(k, json.dumps(res["properties"][k]))
    json.dump(res, open(os.path.join(ROOT, f"run/props_{label}.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
