#!/usr/bin/env python3
"""Download PDB entries from RCSB and summarise each chain from its own SEQRES and ATOM records.

For each entry: resolution (REMARK 2), organism (SOURCE), molecule names (COMPND MOLECULE),
per chain: SEQRES one-letter sequence, polymer kind (protein / nucleic), number of SEQRES
residues, residue numbers present in ATOM/HETATM coordinates.
Writes analysis4/pdb/<ID>.pdb and analysis4/pdb_summary.json.
usage: fetch_pdb.py OUT_DIR ID [ID ...]
"""
import json
import os
import sys
import urllib.request

THREE_TO_ONE = {
    "ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C", "GLN": "Q", "GLU": "E", "GLY": "G",
    "HIS": "H", "ILE": "I", "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P", "SER": "S",
    "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V", "MSE": "M",
}
NUC = {"A", "C", "G", "T", "U", "DA", "DC", "DG", "DT", "DU", "DI", "I"}
NUC_NAMES = {"DA", "DC", "DG", "DT", "DU", "A", "C", "G", "T", "U", "DI", "I", "BRU", "8OG", "5CM", "5BU", "DB"}
WATERS = {"HOH", "WAT", "DOD"}


def fetch(pid, out_dir):
    path = os.path.join(out_dir, f"{pid}.pdb")
    if not os.path.exists(path):
        url = f"https://files.rcsb.org/download/{pid}.pdb"
        with urllib.request.urlopen(url, timeout=120) as r:
            data = r.read()
        with open(path, "wb") as fh:
            fh.write(data)
    return path


def summarise(path):
    res_txt, organisms, mols = None, [], []
    seqres = {}
    atom_res = {}
    with open(path) as fh:
        for line in fh:
            rec = line[:6]
            if line.startswith("REMARK   2") and "RESOLUTION" in line and res_txt is None:
                res_txt = line[22:40].strip()
            elif line.startswith("SOURCE") and "ORGANISM_SCIENTIFIC" in line:
                organisms.append(line[10:].split(":", 1)[-1].strip().rstrip(";"))
            elif rec.startswith("COMPND") and "MOLECULE:" in line:
                mols.append(line[10:].split(":", 1)[-1].strip().rstrip(";"))
            elif rec.startswith("SEQRES"):
                chain = line[11]
                seqres.setdefault(chain, []).extend(line[19:].split())
            elif rec.startswith("ATOM") or rec.startswith("HETATM"):
                resname = line[17:20].strip()
                if resname in WATERS:
                    continue
                chain = line[21]
                resnum = int(line[22:26])
                atom_res.setdefault(chain, {}).setdefault(resnum, resname)
    chains = {}
    for ch in sorted(set(seqres) | set(atom_res)):
        names = seqres.get(ch, [])
        is_nuc = bool(names) and all(n in NUC_NAMES for n in names)
        one = "".join("N" if n in NUC_NAMES else THREE_TO_ONE.get(n, "X") for n in names)
        chains[ch] = {
            "kind": "nucleic" if is_nuc else "protein",
            "seqres_len": len(names),
            "seqres_one_letter": one,
            "atom_residue_numbers": sorted(atom_res.get(ch, {}).keys()),
        }
    return {"resolution": res_txt, "organisms": sorted(set(organisms)), "molecules": mols, "chains": chains}


def main():
    out_dir, ids = sys.argv[1], sys.argv[2:]
    os.makedirs(out_dir, exist_ok=True)
    summary = {}
    for pid in ids:
        path = fetch(pid, out_dir)
        summary[pid] = summarise(path)
        print(pid, summary[pid]["resolution"], summary[pid]["organisms"], {c: (v["kind"], v["seqres_len"]) for c, v in summary[pid]["chains"].items()})
    with open(os.path.join(os.path.dirname(out_dir.rstrip("/")), "pdb_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)


if __name__ == "__main__":
    main()
