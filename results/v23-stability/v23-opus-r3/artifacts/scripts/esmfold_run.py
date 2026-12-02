#!/usr/bin/env python3
"""ESMFold prediction of the two reference catalytic domains."""
import os, sys, json, torch, esm
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def read_fasta(p):
    r, n, s = {}, None, []
    for l in open(p):
        l = l.rstrip("\n")
        if l.startswith(">"):
            if n: r[n] = "".join(s)
            n, s = l[1:], []
        elif l: s.append(l.strip())
    if n: r[n] = "".join(s)
    return r

def main():
    torch.manual_seed(int(sys.argv[1]))
    refs = read_fasta(os.path.join(ROOT, "data/refs.fasta"))
    jobs = [("mTdT_P09838_148_510", refs["mTdT|P09838"][147:510]),
            ("hPolmu_Q9NP87_137_494", refs["hPolmu|Q9NP87"][136:494])]
    model = esm.pretrained.esmfold_v1().eval().cuda()
    model.set_chunk_size(128)
    out = {}
    for name, seq in jobs:
        with torch.no_grad():
            pdb = model.infer_pdb(seq)
        p = os.path.join(ROOT, f"pdb/pred_{name}.pdb")
        open(p, "w").write(pdb)
        pl = [float(l[60:66]) for l in pdb.splitlines()
              if l.startswith("ATOM") and l[12:16].strip() == "CA"]
        out[name] = {"length": len(seq), "path": f"pdb/pred_{name}.pdb",
                     "mean_plddt": round(sum(pl)/len(pl), 3), "n_ca": len(pl)}
        print(json.dumps({name: out[name]}), flush=True)
    json.dump(out, open(os.path.join(ROOT, "dx04/esmfold.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
