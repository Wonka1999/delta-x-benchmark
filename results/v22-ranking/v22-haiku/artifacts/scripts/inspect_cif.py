#!/usr/bin/env python3
"""Summarise mmCIF entries: polymer entities, SEQRES, coordinate chains, and identity to reference
sequences from refs.fasta (global alignment, Bio.Align.PairwiseAligner).

Usage: python3 -I inspect_cif.py REFS_FASTA OUT_JSON CIF [CIF ...]
"""
import json
import sys

from Bio.Align import PairwiseAligner
from Bio.PDB.MMCIF2Dict import MMCIF2Dict


def read_fasta(path):
    names, seqs = [], []
    for line in open(path):
        line = line.rstrip()
        if line.startswith(">"):
            names.append(line[1:])
            seqs.append("")
        elif line:
            seqs[-1] += line
    return names, seqs


def as_list(x):
    if x is None:
        return []
    return x if isinstance(x, list) else [x]


def identity(a, b):
    al = PairwiseAligner(mode="global")
    al.match_score, al.mismatch_score = 1, 0
    al.open_gap_score, al.extend_gap_score = -2, -0.5
    best = al.align(a, b)[0]
    same = 0
    cols = 0
    for (s1, e1), (s2, e2) in zip(*best.aligned):
        for i in range(e1 - s1):
            cols += 1
            same += a[s1 + i] == b[s2 + i]
    return same / max(1, min(len(a), len(b))), best.score


def main():
    refs_path, out_json = sys.argv[1], sys.argv[2]
    names, seqs = read_fasta(refs_path)
    refs = {n.split("|")[0]: s for n, s in zip(names, seqs)}
    out = []
    for cif in sys.argv[3:]:
        d = MMCIF2Dict(cif)
        entry = {"file": cif, "entry": d["_entry.id"][0] if "_entry.id" in d else None}
        ent_ids = as_list(d.get("_entity.id"))
        ent_type = as_list(d.get("_entity.type"))
        poly = {}
        for i, eid in enumerate(as_list(d.get("_entity_poly.entity_id"))):
            poly[eid] = {"type": as_list(d.get("_entity_poly.type"))[i],
                         "seqres": as_list(d.get("_entity_poly.pdbx_seq_one_letter_code_can"))[i].replace("\n", "")}
        entry["entities"] = []
        for i, eid in enumerate(ent_ids):
            rec = {"entity_id": eid, "type": ent_type[i]}
            if eid in poly:
                seq = poly[eid]["seqres"]
                rec["poly_type"] = poly[eid]["type"]
                rec["seqres_length"] = len(seq)
                if "polypeptide" in poly[eid]["type"]:
                    rec["identity_to_refs"] = {}
                    for k in ("mTdT", "hPolmu", "mPolmu", "hPollam", "hPolbeta", "hTdT", "bTdT"):
                        if k in refs:
                            ident, score = identity(seq.replace("X", ""), refs[k])
                            rec["identity_to_refs"][k] = round(ident, 4)
                    rec["seqres_head"] = seq[:40]
            entry["entities"].append(rec)
        ch = as_list(d.get("_pdbx_poly_seq_scheme.asym_id"))
        out.append(entry)
    with open(out_json, "w") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    for e in out:
        print(e["entry"])
        for r in e["entities"]:
            print("   ", json.dumps(r))


if __name__ == "__main__":
    main()
