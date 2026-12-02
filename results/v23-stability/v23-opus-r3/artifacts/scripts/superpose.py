#!/usr/bin/env python3
"""Run TMalign on two UniProt-renumbered protein PDBs, apply the reported rotation
matrix, and emit per-residue CA deviation for every aligned position in both
reference frames.

Usage: superpose.py <pdb1> <pdb2> <label1> <label2> <pair_id> <outdir>
"""
import os, subprocess, sys, json
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TM = "/home/hew/anaconda3/envs/bioflow_usalign/bin/TMalign"


def ca(path):
    """Ordered list of (resnum, coord) for CA atoms, first altloc only, in file
    order - the same residues and the same order TMalign reads."""
    out, seen = [], set()
    for ln in open(path):
        if ln.startswith("ATOM") and ln[12:16].strip() == "CA":
            if ln[16] not in (" ", "A"):
                continue
            n = int(ln[22:26])
            if n in seen:
                continue
            seen.add(n)
            out.append((n, np.array([float(ln[30:38]), float(ln[38:46]), float(ln[46:54])])))
    return out


def main():
    p1, p2, l1, l2, pair, outdir = sys.argv[1:7]
    mat = os.path.join(ROOT, outdir, f"{pair}.mat")
    r = subprocess.run([TM, os.path.join(ROOT, p1), os.path.join(ROOT, p2), "-m", mat],
                       capture_output=True, text=True)
    txt = r.stdout
    print(txt)
    if r.returncode != 0:
        print("TMALIGN_FAILED", r.returncode, r.stderr, file=sys.stderr)
        return

    tm1 = tm2 = rmsd = None
    nali = None
    for ln in txt.splitlines():
        if ln.startswith("TM-score=") and "Structure_1" in ln:
            tm1 = float(ln.split("=")[1].split()[0])
        elif ln.startswith("TM-score=") and "Structure_2" in ln:
            tm2 = float(ln.split("=")[1].split()[0])
        elif "RMSD=" in ln and "Aligned length=" in ln:
            parts = [x.strip() for x in ln.split(",")]
            nali = int(parts[0].split("=")[1])
            rmsd = float(parts[1].split("=")[1])

    rows = [l.rstrip("\n") for l in txt.splitlines()]
    i = next(k for k, l in enumerate(rows) if l.startswith('(":" denotes'))
    s1, mid, s2 = rows[i + 1], rows[i + 2], rows[i + 3]

    # rotation matrix: transforms chain 1 onto chain 2
    M = [l.split() for l in open(mat) if l.strip() and l.split()[0] in ("0", "1", "2")]
    t = np.array([float(x[1]) for x in M])
    R = np.array([[float(x[2]), float(x[3]), float(x[4])] for x in M])

    L1, L2 = ca(os.path.join(ROOT, p1)), ca(os.path.join(ROOT, p2))
    c1, c2 = dict(L1), dict(L2)
    k1, k2 = [n for n, _ in L1], [n for n, _ in L2]
    if len(s1.replace("-", "")) != len(k1) or len(s2.replace("-", "")) != len(k2):
        print(f"LENGTH_MISMATCH tmalign_s1={len(s1.replace('-',''))} file_s1={len(k1)} "
              f"tmalign_s2={len(s2.replace('-',''))} file_s2={len(k2)}", file=sys.stderr)
    a = b = 0
    recs = []
    for q in range(len(s1)):
        ch1, ch2 = s1[q], s2[q]
        r1 = k1[a] if (ch1 != "-" and a < len(k1)) else None
        r2 = k2[b] if (ch2 != "-" and b < len(k2)) else None
        if ch1 != "-": a += 1
        if ch2 != "-": b += 1
        if r1 is None or r2 is None or a > len(k1) or b > len(k2):
            continue
        v1 = R @ c1[r1] + t
        dist = float(np.linalg.norm(v1 - c2[r2]))
        recs.append({"pair_id": pair, "frame1": l1, "pos1": r1, "res1": ch1,
                     "frame2": l2, "pos2": r2, "res2": ch2,
                     "deviation_angstrom": round(dist, 3),
                     "tmalign_aligned_pair": 1 if mid[q] in (":", ".") else 0})
    summ = {"pair_id": pair, "pdb1": p1, "pdb2": p2, "frame1": l1, "frame2": l2,
            "tm_score_norm_chain1": tm1, "tm_score_norm_chain2": tm2,
            "rmsd_angstrom": rmsd, "aligned_length": nali,
            "n_pairs_emitted": len(recs),
            "median_deviation": round(float(np.median([x["deviation_angstrom"] for x in recs])), 3),
            "p95_deviation": round(float(np.percentile([x["deviation_angstrom"] for x in recs], 95)), 3)}
    json.dump({"summary": summ, "rows": recs},
              open(os.path.join(ROOT, outdir, f"{pair}.json"), "w"), indent=1)
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
