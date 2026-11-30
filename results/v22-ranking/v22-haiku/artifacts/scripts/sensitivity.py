#!/usr/bin/env python3
"""Compare refA->refB partner maps between two alignments and write method_sensitivity.json.

Usage: python3 -I sensitivity.py ALN1 ALN2 NOMINATED_JSON OUT_JSON
A refA position is unstable when its refB partner (the refB residue in the same alignment
column; None if either is gapped) differs between the two alignments.
"""
import json
import sys

REFA = "mTdT|P09838"
REFB = "hPolmu|Q9NP87"


def read_fasta(path):
    names, seqs = [], []
    with open(path) as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith(">"):
                names.append(line[1:].strip())
                seqs.append([])
            elif line:
                seqs[-1].append(line.strip())
    return names, ["".join(s).upper() for s in seqs]


def partner(path):
    names, seqs = read_fasta(path)
    idx = {n: i for i, n in enumerate(names)}
    a, b = seqs[idx[REFA]], seqs[idx[REFB]]
    pa, pb, ka, kb = {}, {}, 0, 0
    for ca, cb in zip(a, b):
        if ca != "-":
            ka += 1
        if cb != "-":
            kb += 1
        if ca != "-":
            pa[ka] = kb if cb != "-" else None
        if cb != "-":
            pb[kb] = ka if ca != "-" else None
    return pa, pb


def main():
    aln1, aln2, nom_path, out_path = sys.argv[1:5]
    pa1, pb1 = partner(aln1)
    pa2, pb2 = partner(aln2)
    unstable_A = sorted(p for p in pa1 if pa1.get(p) != pa2.get(p))
    unstable_B = sorted(p for p in pb1 if pb1.get(p) != pb2.get(p))
    zoneA, zoneB = set(unstable_A), set(unstable_B)
    with open(nom_path) as fh:
        noms = json.load(fh)
    endpoints = []
    for n in noms:
        sA, eA = n["span"]["refA"]["start"], n["span"]["refA"]["end"]
        sB, eB = n["span"]["refB"]["start"], n["span"]["refB"]["end"]
        for frame, zone, s, e in (("refA", zoneA, sA, eA), ("refB", zoneB, sB, eB)):
            for endpoint, pos in (("start", s), ("end", e)):
                if pos in zone:
                    endpoints.append({"nomination_id": n["id"], "frame": frame, "endpoint": endpoint,
                                      "position": pos})
    n_endpoints = 2 * len(noms) * 2
    rec = {
        "id": "MS-1",
        "unstable_positions_refA": unstable_A,
        "unstable_positions_refB": unstable_B,
        "compared_refA_positions": len(pa1),
        "compared_refB_positions": len(pb1),
        "affected_endpoints": [{"nomination_id": e["nomination_id"], "frame": e["frame"],
                                "endpoint": e["endpoint"]} for e in endpoints],
        "affected_endpoint_details": endpoints,
        "total_nominated_endpoints_checked": n_endpoints,
        "algorithms": [
            {"id": "alg1", "tool": "MAFFT --auto", "argv": "mafft --auto --thread 4 run/joint_raw.fa",
             "alignment": aln1},
            {"id": "alg2", "tool": "MAFFT --retree 1 --maxiterate 0 (progressive FFT-NS-1 style, no refinement)",
             "argv": "mafft --retree 1 --maxiterate 0 --thread 4 run/joint_raw.fa", "alignment": aln2},
        ],
    }
    with open(out_path, "w") as fh:
        json.dump([rec], fh, indent=1)
        fh.write("\n")
    print(json.dumps({"unstable_refA": len(unstable_A), "unstable_refB": len(unstable_B),
                      "compared_refA": len(pa1), "affected": len(endpoints)}))


if __name__ == "__main__":
    main()
