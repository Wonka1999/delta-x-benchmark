"""ESMFold predictions for the two reference catalytic domains, in UniProt numbering."""
import os, sys, time
import torch
sys.path.insert(0, os.path.join(os.getcwd(), "run"))
from s01_prepare import read_fasta
W = os.getcwd()
torch.manual_seed(20261130)
refs = dict(read_fasta(os.path.join(W, "data/refs.fasta")))
JOBS = [("mTdT_P09838_132_510", refs["mTdT|P09838"][131:510], 132),
        ("hPolmu_Q9NP87_132_494", refs["hPolmu|Q9NP87"][131:494], 132)]
from transformers import AutoTokenizer, EsmForProteinFolding
tok = AutoTokenizer.from_pretrained("facebook/esmfold_v1")
model = EsmForProteinFolding.from_pretrained("facebook/esmfold_v1", low_cpu_mem_usage=True)
model = model.eval().cuda()
model.trunk.set_chunk_size(64)
for name, seq, start in JOBS:
    t0 = time.time()
    with torch.no_grad():
        inp = tok([seq], return_tensors="pt", add_special_tokens=False)["input_ids"].cuda()
        out_t = model(inp)
        pdb = model.output_to_pdb(out_t)[0]
    # renumber to UniProt coordinates
    out = []
    for line in pdb.splitlines():
        if line.startswith("ATOM"):
            n = int(line[22:26]) + start - 1
            line = line[:22] + "%4d" % n + line[26:]
        out.append(line)
    p = os.path.join(W, "pdb", "pred_%s.pdb" % name)
    open(p, "w").write("\n".join(out) + "\n")
    plddt = [float(l[60:66]) for l in out if l.startswith("ATOM") and l[12:16].strip() == "CA"]
    print("%s len=%d -> %s  mean pLDDT=%.2f  %.1fs" % (name, len(seq), os.path.basename(p),
          sum(plddt)/len(plddt), time.time()-t0))
