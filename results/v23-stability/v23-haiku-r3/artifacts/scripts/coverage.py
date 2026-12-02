#!/usr/bin/env python3
"""Construct coverage: for each reference position, is it in the entry's SEQRES and in its coordinates?

A reference position absent from coordinates is classified from that entry's own SEQRES only:
  in SEQRES      -> cause 'disorder'           (present in construct, not in coordinates)
  not in SEQRES  -> cause 'construct_deletion' (absent from construct)
Writes analysis4/coverage_runs.json: one record per maximal run of positions absent from coordinates.
usage: coverage.py
"""
import json
import sys

sys.path.insert(0, "scripts")
import map_structures as ms  # noqa: E402


def runs_of(flags):
    out, start = [], None
    for p, f in flags:
        if f and start is None:
            start = p
        if not f and start is not None:
            out.append((start, p - 1))
            start = None
    if start is not None:
        out.append((start, flags[-1][0]))
    return out


def main():
    summary = json.load(open("analysis4/pdb_summary.json"))
    records = []
    for key, pid, ch in [("4I28_A", "4I28", "A"), ("4M04_A", "4M04", "A"), ("2IHM_A", "2IHM", "A")]:
        res = ms.chain_protein(ms.read_chain(f"analysis4/chains/{key}.pdb"))
        seqres = summary[pid]["chains"][ch]["seqres_one_letter"]
        atom_one = "".join(ms.THREE.get(r["resname"], "X") for r in res)
        atom_to_seqres, _ = ms.nw(atom_one, seqres)
        seq_to_ref, _ = ms.nw(seqres, ms.REF[ms.REF_KEY[key]])
        ref_len = len(ms.REF[ms.REF_KEY[key]])
        in_seqres = {rp for _, rp in seq_to_ref.items()}  # 0-based ref positions covered by SEQRES
        in_coord_seqres = set()
        for i, si in atom_to_seqres.items():
            if si in seq_to_ref:
                in_coord_seqres.add(seq_to_ref[si])
        ref_name = ms.REF_KEY[key].split("|")[0]
        flags = [(p + 1, (p not in in_coord_seqres)) for p in range(ref_len)]
        for start, end in runs_of(flags):
            # Split each absent run wherever SEQRES membership changes, so each record has one in_seqres value.
            sub_start = start
            for p in range(start, end + 2):
                boundary = p > end or (p > start and ((p - 1) in in_seqres) != ((p - 2) in in_seqres))
                if boundary:
                    sub_end = p - 1
                    in_s = (sub_start - 1) in in_seqres
                    records.append({"ref": ref_name, "pdb_id": pid, "chain": ch, "start": sub_start,
                                    "end": sub_end, "length": sub_end - sub_start + 1,
                                    "in_coordinates": False, "in_seqres": in_s,
                                    "cause": "disorder" if in_s else "construct_deletion"})
                    sub_start = p
    json.dump(records, open("analysis4/coverage_runs.json", "w"), indent=2)
    for r in records:
        print(r["ref"], r["pdb_id"], r["chain"], r["start"], r["end"], r["length"], r["in_seqres"], r["cause"])


if __name__ == "__main__":
    main()
