"""ESMFold predictions for the two full-length references (needed for candidate spans that
lie outside every deposited construct)."""
import os, sys, time
import torch
sys.path.insert(0, os.path.join(os.getcwd(), "run"))
from s01_prepare import read_fasta
W = os.getcwd()
torch.manual_seed(20261130)
refs = dict(read_fasta(os.path.join(W, "data/refs.fasta")))
JOBS = [("mTdT_P09838_full", refs["mTdT|P09838"], 1),
        ("hPolmu_Q9NP87_full", refs["hPolmu|Q9NP87"], 1)]
from transformers import AutoTokenizer, EsmForProteinFolding
tok = AutoTokenizer.from_pretrained("facebook/esmfold_v1")
model = EsmForProteinFolding.from_pretrained("facebook/esmfold_v1", low_cpu_mem_usage=True)
model = model.eval().cuda()
model.trunk.set_chunk_size(64)
for name, seq, start in JOBS:
    t0 = time.time()
    with torch.no_grad():
        inp = tok([seq], return_tensors="pt", add_special_tokens=False)["input_ids"].cuda()
        pdb = model.output_to_pdb(model(inp))[0]
    out = []
    for line in pdb.splitlines():
        if line.startswith("ATOM"):
            line = line[:22] + "%4d" % (int(line[22:26]) + start - 1) + line[26:]
        out.append(line)
    p = os.path.join(W, "pdb", "pred_%s.pdb" % name)
    open(p, "w").write("\n".join(out) + "\n")
    ca = [(int(l[22:26]), float(l[60:66])) for l in out if l.startswith("ATOM") and l[12:16].strip()=="CA"]
    plddt = [v for _, v in ca]
    print("%s len=%d -> %s mean pLDDT=%.3f  %.1fs" % (name, len(seq), os.path.basename(p), sum(plddt)/len(plddt), time.time()-t0))
    for lo, hi in [(2,20),(89,100),(128,142),(378,398),(414,420)]:
        sel = [v for n, v in ca if lo <= n <= hi]
        if sel:
            print("    span %3d-%3d mean pLDDT=%.3f" % (lo, hi, sum(sel)/len(sel)))
