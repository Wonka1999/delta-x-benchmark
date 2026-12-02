#!/usr/bin/env python3
"""Parse an mmCIF entry: polymer entities, SEQRES, observed residues, and the
mapping from author numbering to the UniProt reference frame (by global
alignment of SEQRES to the reference sequence from data/refs.fasta).

Writes dx04/struct_<PDB>.json and pdb/<PDB>_<chain>_prot.pdb (protein chain only,
renumbered in the UniProt frame) for structural alignment.

Usage: parse_struct.py <PDB> <protein_chain> <uniprot_ref_name>
"""
import json, os, sys
from Bio.PDB import MMCIFParser, PDBIO, Select
from Bio.PDB.MMCIF2Dict import MMCIF2Dict
from Bio import Align

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AA3 = {"ALA":"A","ARG":"R","ASN":"N","ASP":"D","CYS":"C","GLN":"Q","GLU":"E",
       "GLY":"G","HIS":"H","ILE":"I","LEU":"L","LYS":"K","MET":"M","PHE":"F",
       "PRO":"P","SER":"S","THR":"T","TRP":"W","TYR":"Y","VAL":"V","MSE":"M"}


def read_fasta(p):
    recs, n, s = [], None, []
    for line in open(p):
        line = line.rstrip("\n")
        if line.startswith(">"):
            if n: recs.append((n, "".join(s)))
            n, s = line[1:], []
        elif line: s.append(line.strip())
    if n: recs.append((n, "".join(s)))
    return dict(recs)


def main():
    pid, chain, refname = sys.argv[1], sys.argv[2], sys.argv[3]
    cif = os.path.join(ROOT, f"pdb/{pid}.cif")
    d = MMCIF2Dict(cif)
    refs = read_fasta(os.path.join(ROOT, "data/refs.fasta"))
    ref = refs[refname]

    def lst(k):
        v = d.get(k, [])
        return v if isinstance(v, list) else [v]

    ent_ids = lst("_entity_poly.entity_id")
    ent_type = lst("_entity_poly.type")
    ent_seq = lst("_entity_poly.pdbx_seq_one_letter_code_can")
    ent_ch = lst("_entity_poly.pdbx_strand_id")
    entities = []
    for i, e in enumerate(ent_ids):
        entities.append({"entity_id": e, "type": ent_type[i],
                         "chains": ent_ch[i].split(","),
                         "seqres": ent_seq[i].replace("\n", "").replace(" ", "")})

    prot = next(e for e in entities if chain in e["chains"] and "polypeptide" in e["type"])
    seqres = prot["seqres"]

    aligner = Align.PairwiseAligner(mode="global", open_gap_score=-11,
                                    extend_gap_score=-1, substitution_matrix=None,
                                    match_score=2, mismatch_score=-1,
                                    target_end_gap_score=0, query_end_gap_score=0)
    aln = aligner.align(ref, seqres)[0]
    # map seqres index (0-based) -> uniprot position (1-based)
    s2u = {}
    ta, qa = aln.aligned
    for (rs, re_), (qs, qe) in zip(ta, qa):
        for k in range(re_ - rs):
            s2u[qs + k] = rs + k + 1
    ident = sum(1 for k, v in s2u.items() if seqres[k] == ref[v - 1])
    pct = 100.0 * ident / max(1, len(s2u))

    st = MMCIFParser(QUIET=True).get_structure(pid, cif)[0]
    ch = st[chain]
    # label_seq_id is the SEQRES index; Biopython gives auth numbering. Rebuild the
    # seqres index by matching the observed residue sequence into seqres.
    obs = [(r.id[1], AA3.get(r.get_resname().upper(), "X"), r)
           for r in ch if r.id[0] in (" ", "H_MSE") and AA3.get(r.get_resname().upper())]
    obs.sort(key=lambda t: t[0])
    obs_seq = "".join(t[1] for t in obs)
    a2 = aligner.align(seqres, obs_seq)[0]
    sa, oa = a2.aligned
    o2s = {}
    for (ss, se), (os_, oe) in zip(sa, oa):
        for k in range(se - ss):
            o2s[os_ + k] = ss + k
    auth2uni, uni2auth = {}, {}
    for i, (auth, aa, r) in enumerate(obs):
        si = o2s.get(i)
        if si is None: continue
        u = s2u.get(si)
        if u is None: continue
        auth2uni[auth] = u
        uni2auth[u] = auth

    seqres_uni = sorted(set(s2u.values()))
    obs_uni = sorted(uni2auth)
    missing = [u for u in seqres_uni if u not in uni2auth]

    def runs(v):
        out, s = [], None
        for i, x in enumerate(v):
            if s is None: s = x
            elif x != v[i-1] + 1:
                out.append([s, v[i-1]]); s = x
        if s is not None and v: out.append([s, v[-1]])
        return out

    na_chains = []
    for e in entities:
        if "ribonucleotide" in e["type"] or "deoxyribo" in e["type"]:
            na_chains.extend(e["chains"])

    rec = {"pdb_id": pid, "protein_chain": chain, "uniprot_ref": refname,
           "uniprot_accession": refname.split("|")[1],
           "entities": [{k: v for k, v in e.items() if k != "seqres"} |
                        {"seqres_len": len(e["seqres"])} for e in entities],
           "seqres_len": len(seqres),
           "seqres_uniprot_span": [min(seqres_uni), max(seqres_uni)] if seqres_uni else [-1, -1],
           "seqres_uniprot_runs": runs(seqres_uni),
           "coords_uniprot_span": [min(obs_uni), max(obs_uni)] if obs_uni else [-1, -1],
           "coords_uniprot_runs": runs(obs_uni),
           "n_observed_residues": len(obs_uni),
           "missing_from_coords_in_seqres_runs": runs(missing),
           "percent_identity_seqres_vs_uniprot": round(pct, 2),
           "n_aligned_seqres_positions": len(s2u),
           "nucleic_acid_chains": na_chains,
           "auth_to_uniprot": {str(k): v for k, v in sorted(auth2uni.items())}}
    out = os.path.join(ROOT, f"dx04/struct_{pid}_{chain}.json")
    json.dump(rec, open(out, "w"), indent=1)

    class P(Select):
        def accept_chain(self, c): return c.id == chain
        def accept_residue(self, r): return r.id[1] in auth2uni
        def accept_atom(self, a): return a.element != "H"
    io = PDBIO(); io.set_structure(st)
    tmp = os.path.join(ROOT, f"pdb/{pid}_{chain}_prot.pdb")
    io.save(tmp, P())
    # renumber to the UniProt frame
    lines = []
    for ln in open(tmp):
        if ln.startswith(("ATOM", "HETATM")):
            auth = int(ln[22:26])
            if auth not in auth2uni: continue
            ln = ln[:22] + f"{auth2uni[auth]:4d}" + ln[26:]
        lines.append(ln)
    open(tmp, "w").writelines(lines)
    print(json.dumps({k: rec[k] for k in
                      ("pdb_id","protein_chain","uniprot_accession","seqres_len",
                       "seqres_uniprot_span","coords_uniprot_span","n_observed_residues",
                       "missing_from_coords_in_seqres_runs",
                       "percent_identity_seqres_vs_uniprot","nucleic_acid_chains")}))


if __name__ == "__main__":
    main()
