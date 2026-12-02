#!/usr/bin/env python3
"""Chain-resolved occlusion and the same-protein deviation null at nominated
positions."""
import json, os, sys
import numpy as np
from Bio.PDB import MMCIFParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from structstats import prot_atoms_uniprot, span_atoms_of  # noqa: E402

def chain_atoms(pid, chains):
    st = MMCIFParser(QUIET=True).get_structure(pid, os.path.join(ROOT, f"pdb/{pid}.cif"))[0]
    out = {}
    for c in st:
        if c.id in chains:
            out[c.id] = np.array([a.coord for r in c for a in r if a.element != "H"], float)
    return out

def main():
    rng = np.random.default_rng(int(sys.argv[1]))
    tdt, tmeta = prot_atoms_uniprot("4QZ9", "A")
    pm, pmeta = prot_atoms_uniprot("4M04", "A")
    nac = chain_atoms("4M04", pmeta["nucleic_acid_chains"])
    M = [l.split() for l in open(os.path.join(ROOT, "dx04/TDT4QZ9_vs_POLM4M04.mat"))
         if l.strip() and l.split()[0] in ("0","1","2")]
    t = np.array([float(x[1]) for x in M]); R = np.array([[float(x[2]),float(x[3]),float(x[4])] for x in M])
    res = {"polm_na_chain_sizes": {k: int(len(v)) for k, v in nac.items()}}
    A = span_atoms_of(tdt, 377, 395); At = (R @ A.T).T + t
    per = {}
    for cid, pts in nac.items():
        d = np.sqrt(((At[:,None,:]-pts[None,:,:])**2).sum(-1))
        per[cid] = {"min_dist_angstrom": round(float(d.min()),3),
                    "n_tdt_atoms_within_4A": int((d.min(axis=1)<=4.0).sum()),
                    "n_tdt_atoms_within_5A": int((d.min(axis=1)<=5.0).sum())}
    res["R1_per_chain_occlusion"] = per
    # min-dist null over all 19-wide TdT windows, same transform, same chain set
    allna = np.vstack(list(nac.values()))
    keys = sorted(tdt); mins = []
    for s in range(min(keys), max(keys)-18):
        W = span_atoms_of(tdt, s, s+18)
        if len(W) < 50: continue
        Wt = (R @ W.T).T + t
        mins.append((float(np.sqrt(((Wt[:,None,:]-allna[None,:,:])**2).sum(-1)).min()), s))
    mv = np.array([m for m,_ in mins])
    obs = float(np.sqrt(((At[:,None,:]-allna[None,:,:])**2).sum(-1)).min())
    res["R1_mindist_null"] = {"observed_min_dist_angstrom": round(obs,3),
        "n_windows": int(len(mv)), "null_median_min_dist": round(float(np.median(mv)),3),
        "null_p5_min_dist": round(float(np.percentile(mv,5)),3),
        "p_value_lower_tail": round(float(((mv<=obs).sum()+1)/(len(mv)+1)),6)}
    # same-protein deviation null at the nominated positions
    out = {}
    for pair, frame, lo, hi in [("TDT4QZ9_vs_TDT4I27","A",377,395),
                                ("TDT4QZ9_vs_TDT5D49","A",377,395),
                                ("TDT4QZ9_vs_TDT1JMS","A",377,395),
                                ("POLM4M04_vs_POLM4LZD","B",362,380),
                                ("POLMhuman4M04_vs_POLMmouse2IHM","B",362,380),
                                ("TDT4QZ9_vs_POLM4M04","X",377,395)]:
        j = json.load(open(os.path.join(ROOT, f"dx04/{pair}.json")))
        rows = j["rows"]
        key = "pos1" if frame in ("A","X") else "pos1"
        sel = [r["deviation_angstrom"] for r in rows if lo <= r[key] <= hi]
        alld = [r["deviation_angstrom"] for r in rows]
        out[pair] = {"n_positions_in_span": len(sel),
                     "mean_deviation_in_span": round(float(np.mean(sel)),3) if sel else None,
                     "max_deviation_in_span": round(float(np.max(sel)),3) if sel else None,
                     "global_median_deviation": round(float(np.median(alld)),3),
                     "global_p95_deviation": round(float(np.percentile(alld,95)),3),
                     "aligned_length": j["summary"]["aligned_length"],
                     "tm_score_norm_chain2": j["summary"]["tm_score_norm_chain2"]}
    res["same_protein_null_at_span"] = out
    print(json.dumps(res, indent=1))
    json.dump(res, open(os.path.join(ROOT,"dx04/occl2.json"),"w"), indent=1)

if __name__ == "__main__":
    main()
