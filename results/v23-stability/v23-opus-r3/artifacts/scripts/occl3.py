#!/usr/bin/env python3
"""Template-strand-specific occlusion with its own window null, plus the
SEQRES/coordinate audit for every span absent from coordinates."""
import json, os, sys
import numpy as np
from Bio.PDB import MMCIFParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from structstats import prot_atoms_uniprot, span_atoms_of  # noqa: E402

def chain_atoms(pid, chains):
    st = MMCIFParser(QUIET=True).get_structure(pid, os.path.join(ROOT, f"pdb/{pid}.cif"))[0]
    return {c.id: np.array([a.coord for r in c for a in r if a.element != "H"], float)
            for c in st if c.id in chains}

def main():
    tdt, tmeta = prot_atoms_uniprot("4QZ9", "A")
    pm, pmeta = prot_atoms_uniprot("4M04", "A")
    T = chain_atoms("4M04", ["T"])["T"]
    M = [l.split() for l in open(os.path.join(ROOT,"dx04/TDT4QZ9_vs_POLM4M04.mat"))
         if l.strip() and l.split()[0] in ("0","1","2")]
    t = np.array([float(x[1]) for x in M]); R = np.array([[float(x[2]),float(x[3]),float(x[4])] for x in M])
    def cnt(lo,hi):
        W = span_atoms_of(tdt, lo, hi)
        if len(W)==0: return None, None, 0
        Wt = (R @ W.T).T + t
        d = np.sqrt(((Wt[:,None,:]-T[None,:,:])**2).sum(-1))
        return int((d.min(axis=1)<=4.0).sum()), float(d.min()), len(W)
    obs_n, obs_min, obs_at = cnt(377,395)
    keys = sorted(tdt); vals=[]
    for s in range(min(keys), max(keys)-18):
        c_,_,na_ = cnt(s, s+18)
        if na_ >= 50: vals.append(c_)
    v = np.array(vals)
    res = {"statistic":"n_TdT_heavy_atoms_within_4A_of_PolMu_template_strand_chain_T_after_TMalign_superposition",
           "span_refA":[377,395], "observed_count": obs_n, "observed_min_dist_angstrom": round(obs_min,3),
           "n_span_atoms": obs_at, "null_name":"all_19_residue_windows_of_TdT_4QZ9_same_transform_same_target_chain",
           "null_n_windows": int(len(v)), "null_mean_count": round(float(v.mean()),3),
           "null_p95_count": round(float(np.percentile(v,95)),3), "null_max_count": int(v.max()),
           "p_value": round(float(((v>=obs_n).sum()+1)/(len(v)+1)),6),
           "n_windows_with_count_ge_observed": int((v>=obs_n).sum())}
    print(json.dumps(res, indent=1))

    # SEQRES audit
    audit=[]
    for pid, ch, acc in [("4QZ9","A","P09838"),("4I27","A","P09838"),("5D49","A","P09838"),
                         ("1JMS","A","P09838"),("4M04","A","Q9NP87"),("4YD1","A","Q9NP87"),
                         ("4LZD","A","Q9NP87"),("2IHM","A","Q9JIW4"),("6GO3","A","P09838")]:
        m = json.load(open(os.path.join(ROOT, f"dx04/struct_{pid}_{ch}.json")))
        sr=set()
        for a,b in m["seqres_uniprot_runs"]: sr.update(range(a,b+1))
        full = {"P09838":510,"Q9NP87":494,"Q9JIW4":496}[acc]
        nterm = [u for u in range(1, m["seqres_uniprot_span"][0]) ]
        for a,b in m["missing_from_coords_in_seqres_runs"]:
            audit.append({"pdb_id":pid,"chain":ch,"uniprot":acc,"start":a,"end":b,
                          "in_coordinates":False,"in_seqres":True,"cause":"disorder",
                          "n_residues":b-a+1})
        if nterm:
            audit.append({"pdb_id":pid,"chain":ch,"uniprot":acc,"start":1,"end":nterm[-1],
                          "in_coordinates":False,"in_seqres":False,"cause":"construct_deletion",
                          "n_residues":len(nterm)})
        if m["seqres_uniprot_span"][1] < full:
            audit.append({"pdb_id":pid,"chain":ch,"uniprot":acc,
                          "start":m["seqres_uniprot_span"][1]+1,"end":full,
                          "in_coordinates":False,"in_seqres":False,"cause":"construct_deletion",
                          "n_residues":full-m["seqres_uniprot_span"][1]})
    print(f"\nAUDIT rows={len(audit)}")
    for a in audit: print(" ", json.dumps(a))
    json.dump({"template_occlusion":res,"seqres_audit":audit},
              open(os.path.join(ROOT,"dx04/occl3.json"),"w"), indent=1)

if __name__ == "__main__":
    main()
