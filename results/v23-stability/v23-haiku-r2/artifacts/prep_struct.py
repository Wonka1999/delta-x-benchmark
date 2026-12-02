"""Parse mmCIF entries: map protein chain to UniProt numbering, SEQRES presence,
coordinate presence, heavy-atom distance to nucleic acid, and write CA-only PDBs."""
import json, sys
import numpy as np
from Bio.PDB import MMCIFParser
from Bio.PDB.MMCIF2Dict import MMCIF2Dict
from Bio import Align
from Bio.SeqUtils import seq1

NUC = {"DA", "DC", "DG", "DT", "DU", "A", "C", "G", "U", "DI"}
ENTRIES = [
    ("4I2A", "mTdT|P09838", "P09838"),
    ("4I2C", "mTdT|P09838", "P09838"),
    ("2COE", "hTdT|P04053", "P04053"),
    ("5W4E", "hTdT|P04053", "P04053"),
    ("4M04", "hPolmu|Q9NP87", "Q9NP87"),
    ("4YD1", "hPolmu|Q9NP87", "Q9NP87"),
    ("2IHM", "mPolmu|Q9JIW4", "Q9JIW4"),
]


def read_refs(path):
    out, name, buf = {}, None, []
    for ln in open(path):
        ln = ln.strip()
        if ln.startswith(">"):
            if name:
                out[name] = "".join(buf)
            name, buf = ln[1:], []
        elif ln:
            buf.append(ln)
    out[name] = "".join(buf)
    return out


def aligner():
    a = Align.PairwiseAligner()
    a.mode = "global"
    a.match_score = 2.0
    a.mismatch_score = -1.0
    a.open_gap_score = -6.0
    a.extend_gap_score = -0.5
    return a


def listify(v):
    return v if isinstance(v, list) else [v]


def process(eid, ref_name, refs, al):
    path = f"structures/{eid}.cif"
    struct = MMCIFParser(QUIET=True).get_structure(eid, path)[0]
    d = MMCIF2Dict(path)
    res_type = {}
    scheme = list(zip(*[listify(d[k]) for k in
                        ["_pdbx_poly_seq_scheme.pdb_strand_id", "_pdbx_poly_seq_scheme.seq_id",
                         "_pdbx_poly_seq_scheme.mon_id", "_pdbx_poly_seq_scheme.auth_seq_num"]]))
    by_chain = {}
    for chain, seqid, mon, auth in scheme:
        by_chain.setdefault(chain, []).append((int(seqid), mon, auth))
    ref = refs[ref_name]
    best = None
    for chain, rows in by_chain.items():
        seq = "".join(seq1(m, custom_map={"MSE": "M"}) if len(m) == 3 else "X" for _, m, _ in rows)
        aln = al.align(seq, ref)[0]
        ident = sum(1 for (qs, qe), (ts, te) in zip(*aln.aligned)
                    for k in range(qe - qs) if seq[qs + k] == ref[ts + k])
        cand = (ident, chain, rows, aln)
        if best is None or cand[0] > best[0]:
            best = cand
    ident, chain, rows, aln = best
    chain_obj = struct[chain] if chain in [c.id for c in struct] else None
    coord = {}
    if chain_obj is not None:
        for r in chain_obj:
            if r.id[0] == " ":
                coord[r.id[1]] = r
    mapping = {}
    for (qs, qe), (ts, te) in zip(*aln.aligned):
        for k in range(qe - qs):
            si = qs + k
            _, mon, auth = rows[si]
            u = ts + k + 1
            auth_int = int(auth) if auth.lstrip("-").isdigit() else None
            mapping[u] = {"seqres_index": rows[si][0], "auth_seq_id": auth_int,
                          "in_seqres": True,
                          "in_coordinates": auth_int is not None and auth_int in coord}
    # DNA atoms
    dna = []
    for c in struct:
        for r in c:
            if r.id[0] == " " and r.get_resname().strip() in NUC:
                dna.extend(a.coord for a in r if a.element != "H")
    dna = np.array(dna) if dna else np.zeros((0, 3))
    residues = []
    ca_lines = []
    for u in range(1, len(ref) + 1):
        m = mapping.get(u)
        rec = {"uniprot_pos": u, "in_seqres": bool(m), "in_coordinates": False,
               "auth_seq_id": None, "min_dist_to_NA_A": None, "resname": None}
        if m and m["in_coordinates"]:
            r = coord[m["auth_seq_id"]]
            rec["in_coordinates"] = True
            rec["auth_seq_id"] = m["auth_seq_id"]
            rec["resname"] = r.get_resname()
            atoms = np.array([a.coord for a in r if a.element != "H"])
            if len(dna):
                dmin = np.min(np.linalg.norm(atoms[:, None, :] - dna[None, :, :], axis=2))
                rec["min_dist_to_NA_A"] = float(dmin)
            ca = r["CA"].coord if "CA" in r else None
            if ca is not None:
                ca_lines.append((u, r.get_resname(), ca))
        residues.append(rec)
    with open(f"ca_{eid}.pdb", "w") as fh:
        for i, (u, rn, ca) in enumerate(ca_lines, 1):
            fh.write("ATOM  %5d  CA  %3s A%4d    %8.3f%8.3f%8.3f  1.00  0.00           C\n"
                     % (i, rn, i, ca[0], ca[1], ca[2]))
    with open(f"ca_{eid}.map.tsv", "w") as fh:
        fh.write("pdb_ca_index\tuniprot_pos\n")
        for i, (u, _, _) in enumerate(ca_lines, 1):
            fh.write("%d\t%d\n" % (i, u))
    seqres_len = len(rows)
    ref_cov = sum(1 for u, m in mapping.items() if m)
    dna_chains = sorted({c.id for c in struct for r in c if r.id[0] == " " and r.get_resname().strip() in NUC})
    return {"entry": eid, "protein_chain": chain, "dna_chains": dna_chains,
            "reference_frame": ref_name, "reference_length": len(ref),
            "seqres_length_chain": seqres_len,
            "identical_aligned_residues": ident,
            "aligned_ref_positions": ref_cov,
            "ref_positions_in_coordinates": sum(1 for x in residues if x["in_coordinates"]),
            "ref_positions_in_seqres_not_in_coordinates": sum(1 for x in residues if x["in_seqres"] and not x["in_coordinates"]),
            "ref_positions_absent_from_seqres": sum(1 for x in residues if not x["in_seqres"]),
            "ca_atoms_written": len(ca_lines), "residues": residues}


def main():
    refs = read_refs("data/refs.fasta")
    al = aligner()
    out = {}
    for eid, ref_name, _ in ENTRIES:
        out[eid] = process(eid, ref_name, refs, al)
        o = out[eid]
        print(eid, o["protein_chain"], o["dna_chains"], "coords", o["ref_positions_in_coordinates"],
              "seqres_not_coords", o["ref_positions_in_seqres_not_in_coordinates"],
              "absent_seqres", o["ref_positions_absent_from_seqres"], "CA", o["ca_atoms_written"])
    json.dump(out, open("struct_parsed.json", "w"), indent=1)


if __name__ == "__main__":
    main()
