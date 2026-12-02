import sys, torch, esm
names = {"mTdT": "mTdT|P09838", "hPolmu": "hPolmu|Q9NP87"}
seqs = {}
name = None
for ln in open("data/refs.fasta"):
    ln = ln.strip()
    if ln.startswith(">"):
        name = ln[1:]
    elif name:
        seqs[name] = seqs.get(name, "") + ln
model = esm.pretrained.esmfold_v1().eval().cuda()
model.set_chunk_size(128)
for short, full in names.items():
    s = seqs[full]
    with torch.no_grad():
        pdb = model.infer_pdb(s)
    out = f"predictions/{short}_esmfold.pdb"
    open(out, "w").write(pdb)
    with torch.no_grad():
        plddt = model.infer(s)["plddt"][0].mean().item()
    print(short, len(s), "mean_pLDDT", round(plddt, 2), "torch", torch.__version__, "cuda", torch.cuda.is_available())
