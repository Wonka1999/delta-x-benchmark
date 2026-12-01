"""Direct, parser-independent SEQRES check: read the _entity_poly_seq loop with awk-like
line scanning and test whether each missing label_seq range lies inside it."""
import json, os, sys
W = os.getcwd()
SPECS = json.load(open(os.path.join(W,"run/dx04/missing.json")))
out = {}
for pid, rec in SPECS.items():
    path = os.path.join(W,"pdb",pid+".cif")
    lines = open(path, errors="replace").read().splitlines()
    inloop = False
    per_entity = {}
    for L in lines:
        if L.startswith("_entity_poly_seq."):
            inloop = True; continue
        if inloop:
            if L.startswith("#") or L.startswith("loop_") or L.startswith("_"):
                if per_entity: break
                continue
            f = L.split()
            if len(f) >= 3 and f[1].isdigit():
                per_entity[f[0]] = max(per_entity.get(f[0],0), int(f[1]))
    ent = rec["entity"]
    n = per_entity.get(ent)
    res = []
    for m in rec["missing"]:
        lo, hi = m["label_seq"]
        in_seqres = bool(n and 1 <= lo and hi <= n)
        res.append({**m, "seqres_length_direct": n, "in_seqres_direct": in_seqres})
        print("%s entity %s SEQRES n=%s : missing auth %d-%d (label %d-%d) in_SEQRES=%s"
              % (pid, ent, n, m["auth_start"], m["auth_end"], lo, hi, in_seqres))
    out[pid] = {"entity": ent, "seqres_length": n, "missing": res}
json.dump(out, open(os.path.join(W,"run/dx04/seqres_direct.json"),"w"), indent=1)
