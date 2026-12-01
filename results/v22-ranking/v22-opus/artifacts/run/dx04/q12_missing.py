"""Every span absent from coordinates, in author/UniProt numbering, with its SEQRES status
read from the entry's own _entity_poly_seq."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cif import read, THREE2ONE
W = os.getcwd()
CH = {"4I27":"A","1KEJ":"A","1JMS":"A","4I2I":"A","4M04":"A","4YD1":"A","5TWR":"A","2IHM":"A"}
out = {}
for pid, ch in CH.items():
    d = read(os.path.join(W,"pdb",pid+".cif"), ["_atom_site","_entity_poly_seq","_struct_ref_seq"])
    obs, ent = set(), None
    for a in d["_atom_site"]:
        if a.get("auth_asym_id")==ch and a.get("label_comp_id") in THREE2ONE and a.get("pdbx_PDB_model_num") in (None,"1"):
            obs.add((int(a["auth_seq_id"]), int(a["label_seq_id"]))); ent = a.get("label_entity_id")
    polylen = {}
    for r in d["_entity_poly_seq"]:
        polylen[r["entity_id"]] = max(polylen.get(r["entity_id"],0), int(r["num"]))
    segs = []
    for r in d["_struct_ref_seq"]:
        if ch not in (r.get("pdbx_strand_id") or ""): continue
        try:
            segs.append({"label_beg":int(r["seq_align_beg"]),"label_end":int(r["seq_align_end"]),
                         "auth_beg":int(r["pdbx_auth_seq_align_beg"]),"auth_end":int(r["pdbx_auth_seq_align_end"]),
                         "acc":r.get("pdbx_db_accession")})
        except Exception: pass
    obs_auth = {a for a,_ in obs}
    recs = []
    for s in segs:
        off = s["auth_beg"] - s["label_beg"]
        miss = [p for p in range(s["auth_beg"], s["auth_end"]+1) if p not in obs_auth]
        runs = []
        for p in miss:
            if runs and p == runs[-1][1]+1: runs[-1][1] = p
            else: runs.append([p,p])
        for a,b in runs:
            lab = (a-off, b-off)
            n_seqres = polylen.get(ent, 0)
            in_seqres = bool(n_seqres and 1 <= lab[0] and lab[1] <= n_seqres)
            recs.append({"auth_start":a,"auth_end":b,"label_seq":[lab[0],lab[1]],
                         "accession":s["acc"],"entity":ent,"seqres_length":n_seqres,
                         "in_seqres":in_seqres,"n_residues":b-a+1})
    out[pid] = {"chain":ch,"entity":ent,"construct_segments":segs,"missing":recs,
                "n_observed":len(obs_auth),
                "observed_auth_range":[min(obs_auth),max(obs_auth)] if obs_auth else None}
    print("=== %s chain %s entity %s SEQRES length %s ; observed %d residues, auth %s"
          % (pid, ch, ent, polylen.get(ent), len(obs_auth), out[pid]["observed_auth_range"]))
    for r in recs:
        print("    missing auth %4d-%-4d (%2d res) label_seq %d-%d  acc=%s  in_SEQRES=%s"
              % (r["auth_start"],r["auth_end"],r["n_residues"],r["label_seq"][0],r["label_seq"][1],
                 r["accession"],r["in_seqres"]))
json.dump(out, open(os.path.join(W,"run/dx04/missing.json"),"w"), indent=1)
