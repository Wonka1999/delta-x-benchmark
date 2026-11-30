#!/usr/bin/env python3
"""Prepare one mmCIF entry: SEQRES->UniProt mapping, coordinate presence, CA-only PDB for USalign,
and per-residue minimum heavy-atom distance to the nucleic-acid chains in the same entry.

Usage: python3 -I prep.py REFS_FASTA REF_NAME CIF PDB_ID OUT_DIR
Outputs:
  OUT_DIR/<PDB_ID>.ca.pdb            CA-only protein chain (coordinates present), for USalign
  OUT_DIR/<PDB_ID>.residues.tsv      one row per SEQRES residue of the protein entity
  OUT_DIR/<PDB_ID>.summary.json      chain ids, SEQRES length, coordinate count, DNA chain info
Distances are heavy-atom Euclidean distances in Angstrom.
"""
import json
import math
import os
import sys

import numpy as np
from Bio.Align import PairwiseAligner
from Bio.PDB.MMCIF2Dict import MMCIF2Dict


def as_list(x):
    if x is None:
        return []
    return x if isinstance(x, list) else [x]


def read_fasta(path):
    names, seqs = [], []
    for line in open(path):
        line = line.rstrip()
        if line.startswith(">"):
            names.append(line[1:])
            seqs.append("")
        elif line:
            seqs[-1] += line
    return dict(zip(names, seqs))


def main():
    refs_path, ref_name, cif, pdb_id, out = sys.argv[1:6]
    os.makedirs(out, exist_ok=True)
    refs = read_fasta(refs_path)
    ref_seq = refs[ref_name]
    d = MMCIF2Dict(cif)

    ent_type = {e: t for e, t in zip(as_list(d["_entity.id"]), as_list(d["_entity.type"]))}
    poly_type = {e: t for e, t in zip(as_list(d["_entity_poly.entity_id"]), as_list(d["_entity_poly.type"]))}
    seqres = {e: s.replace("\n", "") for e, s in
              zip(as_list(d["_entity_poly.entity_id"]), as_list(d["_entity_poly.pdbx_seq_one_letter_code_can"]))}
    prot_ents = [e for e, t in poly_type.items() if "polypeptide" in t]
    na_ents = [e for e, t in poly_type.items() if "polydeoxy" in t or "polyribo" in t]
    prot = prot_ents[0]
    prot_seq = seqres[prot]

    # coordinates
    ent = as_list(d["_atom_site.label_entity_id"])
    grp = as_list(d["_atom_site.group_PDB"])
    model = as_list(d["_atom_site.pdbx_PDB_model_num"])
    asym = as_list(d["_atom_site.auth_asym_id"])
    seqid = as_list(d["_atom_site.auth_seq_id"])
    ins = as_list(d["_atom_site.pdbx_PDB_ins_code"])
    atom = as_list(d["_atom_site.auth_atom_id"])
    elem = as_list(d["_atom_site.type_symbol"])
    resn = as_list(d["_atom_site.auth_comp_id"])
    xs = np.array([float(v) for v in as_list(d["_atom_site.Cartn_x"])])
    ys = np.array([float(v) for v in as_list(d["_atom_site.Cartn_y"])])
    zs = np.array([float(v) for v in as_list(d["_atom_site.Cartn_z"])])

    prot_chain = None
    ca = {}
    prot_res_chain = {}
    na_mask = np.zeros(len(ent), dtype=bool)
    prot_mask = np.zeros(len(ent), dtype=bool)
    for i in range(len(ent)):
        if model[i] != "1" or grp[i] not in ("ATOM", "HETATM"):
            continue
        if ent[i] in na_ents and elem[i] != "H":
            na_mask[i] = True
        if ent[i] == prot:
            prot_mask[i] = True
            if prot_chain is None:
                prot_chain = asym[i]
            if asym[i] == prot_chain and atom[i] == "CA" and ins[i] in (".", "?"):
                ca.setdefault(seqid[i], (xs[i], ys[i], zs[i], resn[i]))
    observed = set(seqid[i] for i in range(len(ent)) if prot_mask[i] and asym[i] == prot_chain)

    na_xyz = np.stack([xs[na_mask], ys[na_mask], zs[na_mask]], axis=1) if na_mask.any() else None

    # SEQRES -> UniProt mapping, and seq_id -> auth_seq_num from poly_seq_scheme
    al = PairwiseAligner(mode="global")
    al.match_score, al.mismatch_score = 2, -1
    al.open_gap_score, al.extend_gap_score = -3, -0.5
    al.target_end_gap_score = 0
    al.query_end_gap_score = 0
    best = al.align(prot_seq.replace("X", "A"), ref_seq)[0]
    seq_to_uni = {}
    for (s1, e1), (s2, e2) in zip(*best.aligned):
        for k in range(e1 - s1):
            seq_to_uni[s1 + k + 1] = s2 + k + 1  # 1-based SEQRES index -> 1-based UniProt position

    ps_ent = as_list(d["_pdbx_poly_seq_scheme.entity_id"])
    ps_seq = as_list(d["_pdbx_poly_seq_scheme.seq_id"])
    ps_auth = as_list(d["_pdbx_poly_seq_scheme.auth_seq_num"])
    ps_mon = as_list(d["_pdbx_poly_seq_scheme.mon_id"])
    ps_strand = as_list(d["_pdbx_poly_seq_scheme.pdb_strand_id"])
    rows = []
    summary_na = []
    for e in na_ents:
        summary_na.append({"entity": e, "seqres": seqres[e]})
    n_present = 0
    for i in range(len(ps_ent)):
        if ps_ent[i] != prot:
            continue
        sidx = int(ps_seq[i])
        auth = ps_auth[i]
        uni = seq_to_uni.get(sidx)
        in_coords = auth in observed
        key = (auth, )
        if in_coords:
            n_present += 1
        c = ca.get(auth) if in_coords else None
        dna_min = None
        if in_coords and na_xyz is not None:
            # min heavy-atom distance from all heavy atoms of this residue to DNA
            idx = [j for j in range(len(ent)) if prot_mask[j] and asym[j] == prot_chain and seqid[j] == auth]
            if idx:
                P = np.stack([xs[idx], ys[idx], zs[idx]], axis=1)
                diff = P[:, None, :] - na_xyz[None, :, :]
                dna_min = float(np.sqrt((diff ** 2).sum(-1)).min())
        rows.append({
            "seqres_index": sidx, "auth_seq_num": auth, "mon_id": ps_mon[i],
            "uniprot_pos": uni if uni is not None else "NA",
            "in_coordinates": in_coords,
            "ca_xyz": None if c is None else [round(c[0], 3), round(c[1], 3), round(c[2], 3)],
            "min_dna_heavy_dist_A": None if dna_min is None else round(dna_min, 3),
        })
    tsv = os.path.join(out, pdb_id + ".residues.tsv")
    with open(tsv, "w") as fh:
        fh.write("seqres_index\tauth_seq_num\tmon_id\tuniprot_pos\tin_coordinates\tca_x\tca_y\tca_z\tmin_dna_heavy_dist_A\n")
        for r in rows:
            cx = "NA" if r["ca_xyz"] is None else "%.3f\t%.3f\t%.3f" % tuple(r["ca_xyz"])
            dd = "NA" if r["min_dna_heavy_dist_A"] is None else "%.3f" % r["min_dna_heavy_dist_A"]
            fh.write("%d\t%s\t%s\t%s\t%s\t%s\t%s\n" % (r["seqres_index"], r["auth_seq_num"], r["mon_id"],
                                                      r["uniprot_pos"], str(r["in_coordinates"]).lower(), cx, dd))

    # CA-only PDB of the protein chain (coordinates present), for USalign
    pdb = os.path.join(out, pdb_id + ".ca.pdb")
    with open(pdb, "w") as fh:
        serial = 1
        for auth in sorted(ca, key=lambda s: int(s) if s.lstrip("-").isdigit() else 10**9):
            x, y, z, rn = ca[auth]
            fh.write("ATOM  %5d  CA  %3s A%4s    %8.3f%8.3f%8.3f  1.00  0.00           C\n" %
                     (serial, rn[:3], auth, x, y, z))
            serial += 1
        fh.write("END\n")

    summary = {
        "pdb_id": pdb_id, "file": cif, "protein_entity": prot, "protein_chain_auth": prot_chain,
        "protein_seqres_length": len(prot_seq), "ref": ref_name,
        "seqres_residues_with_coordinates": n_present,
        "ca_atoms_written": len(ca), "nucleic_acid_entities": summary_na,
        "nucleic_acid_heavy_atoms": int(na_mask.sum()),
        "alignment_identity_to_ref_over_seqres": round(
            sum(1 for (s1, e1), (s2, e2) in zip(*best.aligned) for k in range(e1 - s1)
                if prot_seq[s1 + k].replace("X", "A") == ref_seq[s2 + k]) / max(1, len(prot_seq)), 4),
    }
    with open(os.path.join(out, pdb_id + ".summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1)
        fh.write("\n")
    print(json.dumps({k: summary[k] for k in ("pdb_id", "protein_chain_auth", "protein_seqres_length",
                                               "seqres_residues_with_coordinates", "ca_atoms_written",
                                               "nucleic_acid_heavy_atoms", "alignment_identity_to_ref_over_seqres")}))


if __name__ == "__main__":
    main()
