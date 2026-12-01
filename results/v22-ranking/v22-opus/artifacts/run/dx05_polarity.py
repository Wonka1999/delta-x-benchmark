"""Outgroup-rooted polarity for the nominated segment.

The two refs.fasta outgroup members (hPollam|Q9UGP5, hPolbeta|P06746) are already in the
primary alignment run/aln_auto.fasta under the ROUT| prefix. For the anchor-flanked segment
(alignment columns 955-989 interior, i.e. mTdT 378-398 / hPolmu 363-382) each outgroup's
segment properties are measured with the identical code path used for the subfamilies in
DX03, and each property is polarised by simple parsimony: the subfamily whose state the
outgroup does NOT share carries the derived state. Support is reported as the number of
outgroups agreeing and as the standardised distance of the outgroup value from each
subfamily mean.
"""
import json, os, sys
import numpy as np
W = os.getcwd()
sys.path.insert(0, os.path.join(W, "run"))
from s07_final import load, coords, tracks, ALNS, KD, CHG

names, mat, isA, isB = load(ALNS["auto_FFT-NS-i"])
A, B, js, docc, occA, occB, core, D = tracks(mat, isA, isB)
anc = json.load(open(os.path.join(W, "run/dx04/anchored.json"))) if os.path.exists(os.path.join(W,"run/dx04/anchored.json")) else json.load(open(os.path.join(W,"run/anchored.json")))
lo, hi = anc["anchor_left_col"], anc["anchor_right_col"] - 2
print("anchor columns: left=%d right=%d ; interior 0-based %d-%d" % (anc["anchor_left_col"], anc["anchor_right_col"], lo, hi))
print("anchor refA %s refB %s" % (anc["anchor_refA"], anc["anchor_refB"]))

def props(row):
    res = [chr(x) for x in row[lo:hi+1] if x != 0]
    if not res:
        return None
    return {"length": len(res),
            "net_charge": sum(CHG.get(c,0.0) for c in res),
            "hydropathy": float(np.mean([KD.get(c,0.0) for c in res])),
            "aromatic_fraction": sum(1 for c in res if c in "FWY")/len(res),
            "glycine_proline_fraction": sum(1 for c in res if c in "GP")/len(res),
            "sequence": "".join(res)}

def dist(M):
    out = {}
    vals = [props(r) for r in M]
    vals = [v for v in vals if v]
    for k in ("length","net_charge","hydropathy","aromatic_fraction","glycine_proline_fraction"):
        a = np.array([v[k] for v in vals], float)
        out[k] = {"n": len(a), "mean": float(a.mean()), "sd": float(a.std(ddof=1))}
    return out

dA, dB = dist(A), dist(B)
outg = {}
for i, n in enumerate(names):
    if n.startswith("ROUT|"):
        p = props(mat[i])
        outg[n.split("|",1)[1]] = p
        print("\noutgroup %s segment: %s" % (n, p["sequence"] if p else "NO RESIDUES IN SEGMENT"))

print("\nsubfamily means over the same columns:")
for k in dA:
    print("  %-26s A %8.4f +- %6.4f (n=%d) | B %8.4f +- %6.4f (n=%d)"
          % (k, dA[k]["mean"], dA[k]["sd"], dA[k]["n"], dB[k]["mean"], dB[k]["sd"], dB[k]["n"]))

res = {}
for og, p in outg.items():
    if not p:
        res[og] = None; continue
    r = {}
    for k in dA:
        za = abs(p[k]-dA[k]["mean"])/max(dA[k]["sd"],1e-9)
        zb = abs(p[k]-dB[k]["mean"])/max(dB[k]["sd"],1e-9)
        closer = "A" if za < zb else "B"
        r[k] = {"outgroup_value": p[k], "z_to_A": float(za), "z_to_B": float(zb),
                "closer_to": closer, "derived_in": "subfamily_B" if closer=="A" else "subfamily_A"}
    res[og] = r
    print("\n%s:" % og)
    for k, v in r.items():
        print("   %-26s value=%8.4f  |z|toA=%6.2f |z|toB=%6.2f -> ancestral-like in %s, derived state carried by %s"
              % (k, v["outgroup_value"], v["z_to_A"], v["z_to_B"], v["closer_to"], v["derived_in"]))

print("\nagreement across outgroups, per property:")
tally = {}
for k in dA:
    calls = [res[og][k]["derived_in"] for og in res if res[og]]
    agree = len(set(calls)) == 1
    tally[k] = {"calls": calls, "unanimous": agree,
                "call": calls[0] if agree else "unresolved",
                "n_outgroups": len(calls)}
    print("   %-26s calls=%s unanimous=%s" % (k, calls, agree))
json.dump({"anchor_columns": [anc["anchor_left_col"], anc["anchor_right_col"]],
           "anchor_refA": anc["anchor_refA"], "anchor_refB": anc["anchor_refB"],
           "subfamily_A": dA, "subfamily_B": dB, "outgroups": outg,
           "per_outgroup": res, "tally": tally},
          open(os.path.join(W, "run/polarity_measure.json"), "w"), indent=1)
