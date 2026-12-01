"""SEQRES vs observed-coordinate coverage per protein chain, in UniProt numbering."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cif import read, THREE2ONE
W = os.getcwd()
out = {}
for pid in sys.argv[1:]:
    p = os.path.join(W, "pdb", pid + ".cif")
    d = read(p, ["_entity_poly_seq", "_atom_site", "_struct_ref_seq", "_struct_ref", "_entity_poly"])
    refs = []
    acc_by_ref = {}
    for r in d["_struct_ref"]:
        acc_by_ref[r.get("id")] = r.get("pdbx_db_accession")
    for r in d["_struct_ref_seq"]:
        refs.append({"entity_id": r.get("ref_id"), "chain": r.get("pdbx_strand_id"),
                     "seq_beg": r.get("seq_align_beg"), "seq_end": r.get("seq_align_end"),
                     "db_beg": r.get("db_align_beg"), "db_end": r.get("db_align_end"),
                     "accession": r.get("pdbx_db_accession") or acc_by_ref.get(r.get("ref_id")),
                     "auth_beg": r.get("pdbx_auth_seq_align_beg"),
                     "auth_end": r.get("pdbx_auth_seq_align_end")})
    poly = {}
    for r in d["_entity_poly_seq"]:
        poly.setdefault(r["entity_id"], []).append((int(r["num"]), r["mon_id"]))
    chains_of_entity = {}
    for r in d["_entity_poly"]:
        chains_of_entity[r["entity_id"]] = r.get("pdbx_strand_id", "")
    obs = {}
    for a in d["_atom_site"]:
        if a.get("group_PDB") != "ATOM" and a.get("group_PDB") != "HETATM":
            continue
        ch = a.get("auth_asym_id")
        comp = a.get("label_comp_id")
        if comp not in THREE2ONE:
            continue
        try:
            ls = int(a.get("label_seq_id"))
        except Exception:
            continue
        obs.setdefault((a.get("label_entity_id"), ch), set()).add(ls)
    out[pid] = {"struct_ref_seq": refs, "entity_chains": chains_of_entity,
                "seqres_len": {k: len(v) for k, v in poly.items()},
                "seqres": {k: "".join(THREE2ONE.get(m, "X") for _, m in sorted(v)) for k, v in poly.items()},
                "observed_label_seq": {("%s|%s" % k): sorted(v) for k, v in obs.items()}}
    print("=== %s" % pid)
    for r in refs:
        print("   ref entity=%s chain=%s uniprot=%s seq %s-%s -> db %s-%s auth %s-%s" % (
            r["entity_id"], r["chain"], r["accession"], r["seq_beg"], r["seq_end"],
            r["db_beg"], r["db_end"], r["auth_beg"], r["auth_end"]))
    for k, v in sorted(obs.items()):
        ent, ch = k
        sl = out[pid]["seqres_len"].get(ent)
        miss = sorted(set(range(1, (sl or 0) + 1)) - v) if sl else []
        runs = []
        for x in miss:
            if runs and x == runs[-1][1] + 1:
                runs[-1][1] = x
            else:
                runs.append([x, x])
        print("   chain %s (entity %s): seqres=%s observed=%d missing_label_seq_runs=%s" % (
            ch, ent, sl, len(v), ["%d-%d" % (a, b) for a, b in runs]))
json.dump(out, open("run/dx04/seqres.json", "w"), indent=1)
