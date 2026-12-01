"""Polarity, second metric: absolute distance of the outgroup value to each subfamily mean,
reported beside the dispersion-standardised |z| of run/polarity_measure.json. The two metrics
are reported separately because subfamily B's dispersion is up to 8x subfamily A's on these
properties, which makes a |z| comparison a systematically wider target on the B side."""
import json, os
import numpy as np
W = os.getcwd()
P = json.load(open(os.path.join(W, "run/polarity_measure.json")))
dA, dB, og = P["subfamily_A"], P["subfamily_B"], P["outgroups"]
rows, tally = [], {}
for k in dA:
    calls_abs, calls_z = [], []
    for name, p in og.items():
        if not p: continue
        va, vb = abs(p[k]-dA[k]["mean"]), abs(p[k]-dB[k]["mean"])
        za, zb = va/max(dA[k]["sd"],1e-9), vb/max(dB[k]["sd"],1e-9)
        c_abs = "subfamily_B" if va < vb else "subfamily_A"   # closer to A => A ancestral => derived in B
        c_z   = "subfamily_B" if za < zb else "subfamily_A"
        calls_abs.append(c_abs); calls_z.append(c_z)
        rows.append({"property":k,"outgroup":name,"outgroup_value":p[k],
                     "abs_to_A":va,"abs_to_B":vb,"z_to_A":za,"z_to_B":zb,
                     "derived_by_abs":c_abs,"derived_by_z":c_z,
                     "sd_ratio_B_over_A": dB[k]["sd"]/max(dA[k]["sd"],1e-9)})
        print("%-26s %-18s value=%8.4f | absA=%7.4f absB=%7.4f -> %s | zA=%6.2f zB=%6.2f -> %s"
              %(k,name,p[k],va,vb,c_abs,za,zb,c_z))
    allc = calls_abs + calls_z
    unan = len(set(allc))==1
    tally[k] = {"n_tests":len(allc),"unanimous":unan,
                "call": allc[0] if unan else "unresolved",
                "n_subfamily_A": allc.count("subfamily_A"),
                "n_subfamily_B": allc.count("subfamily_B"),
                "support": max(allc.count("subfamily_A"),allc.count("subfamily_B"))/len(allc),
                "calls_abs":calls_abs,"calls_z":calls_z}
print("\nper-property, both metrics x both outgroups (4 tests each):")
for k,v in tally.items():
    print("  %-26s A=%d B=%d -> %-14s support=%.2f" % (k,v["n_subfamily_A"],v["n_subfamily_B"],v["call"],v["support"]))
# how much of the segment the outgroups even occupy
for name,p in og.items():
    if p: print("  outgroup %-18s occupies %d of the %d segment positions (%.2f)" % (name,p["length"],21,p["length"]/21))
json.dump({"rows":rows,"tally":tally}, open(os.path.join(W,"run/polarity_metrics.json"),"w"), indent=1)
