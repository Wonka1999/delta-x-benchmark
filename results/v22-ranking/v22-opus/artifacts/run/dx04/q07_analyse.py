"""Per-residue deviation, cross-frame mapping, occlusion statistic and substrate distances.

Writes superposition.tsv and run/dx04/analysis.json.
"""
import json
import os
import re
import sys

import numpy as np

W = os.getcwd()
D4 = os.path.join(W, "run/dx04")
SEED = 20261130

AA3 = {"ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C", "GLN": "Q", "GLU": "E",
       "GLY": "G", "HIS": "H", "ILE": "I", "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F",
       "PRO": "P", "SER": "S", "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V", "MSE": "M"}


def read_pdb(path):
    """-> list of (chain, resnum, resname), dict (chain,resnum)->Nx3 atom coords, CA dict."""
    res, coords, ca = [], {}, {}
    seen = set()
    for line in open(path):
        if not line.startswith(("ATOM", "HETATM")):
            continue
        name = line[12:16].strip()
        comp = line[17:20].strip()
        ch = line[21]
        num = int(line[22:26])
        xyz = [float(line[30:38]), float(line[38:46]), float(line[46:54])]
        key = (ch, num)
        coords.setdefault(key, []).append(xyz)
        if key not in seen:
            seen.add(key)
            res.append((ch, num, comp))
        if name == "CA":
            ca[key] = xyz
    return res, {k: np.array(v) for k, v in coords.items()}, ca


def read_matrix(path):
    t, u = [], []
    for line in open(path):
        m = re.match(r"^\s*([012])\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)", line)
        if m:
            t.append(float(m.group(2)))
            u.append([float(m.group(3)), float(m.group(4)), float(m.group(5))])
    return np.array(t), np.array(u)


def read_tm(path):
    txt = open(path).read().splitlines()
    tm1 = tm2 = rmsd = None
    seqs = []
    for i, l in enumerate(txt):
        if l.startswith("Aligned length="):
            m = re.search(r"RMSD=\s*([\d.]+)", l)
            rmsd = float(m.group(1)) if m else None
        if l.startswith("TM-score=") and "Structure_1" in l:
            tm1 = float(l.split("=")[1].split("(")[0])
        if l.startswith("TM-score=") and "Structure_2" in l:
            tm2 = float(l.split("=")[1].split("(")[0])
        if l.startswith('(":" denotes'):
            seqs = [txt[i + 1], txt[i + 2], txt[i + 3]]
    return tm1, tm2, rmsd, seqs


def aligned_pairs(pdb1, pdb2, tmfile):
    """Residue-number pairs from the TMalign alignment block."""
    r1, _, _ = read_pdb(pdb1)
    r2, _, _ = read_pdb(pdb2)
    _, _, _, seqs = read_tm(tmfile)
    s1, mark, s2 = seqs
    i1 = i2 = 0
    pairs = []
    for k in range(len(s1)):
        a, b = s1[k], s2[k]
        c1 = r1[i1] if a != "-" else None
        c2 = r2[i2] if b != "-" else None
        if a != "-" and b != "-":
            pairs.append((c1, c2, mark[k] if k < len(mark) else " "))
        if a != "-":
            i1 += 1
        if b != "-":
            i2 += 1
    return pairs


def deviations(pdb1, pdb2, matfile, tmfile):
    _, _, ca1 = read_pdb(pdb1)
    _, _, ca2 = read_pdb(pdb2)
    t, u = read_matrix(matfile)
    out = []
    for c1, c2, mk in aligned_pairs(pdb1, pdb2, tmfile):
        k1, k2 = (c1[0], c1[1]), (c2[0], c2[1])
        if k1 not in ca1 or k2 not in ca2:
            continue
        x = np.array(ca1[k1])
        xp = t + u.dot(x)
        d = float(np.linalg.norm(xp - np.array(ca2[k2])))
        out.append({"res1": c1, "res2": c2, "dev": d, "mark": mk})
    return out


PAIRS = [("4I27_A", "4M04_A"), ("4I27_A", "1KEJ_A"), ("4I27_A", "1JMS_A"),
         ("4I27_A", "4I2I_A"), ("4M04_A", "2IHM_A"), ("4M04_A", "4YD1_A"),
         ("4M04_A", "5TWR_A"), ("4I27_A", "2IHM_A")]
FRAME = {"4I27_A": "refA", "1KEJ_A": "refA", "1JMS_A": "refA", "4I2I_A": "refA",
         "4M04_A": "refB", "4YD1_A": "refB", "5TWR_A": "refB", "2IHM_A": "refB_mouse"}

# refA <-> refB mapping from the cross-subfamily alignment
dev_cross = deviations(os.path.join(W, "pdb/4I27_A.pdb"), os.path.join(W, "pdb/4M04_A.pdb"),
                       os.path.join(D4, "mat_4I27_A_4M04_A.txt"),
                       os.path.join(D4, "tm_4I27_A_4M04_A.txt"))
map_AB = {d["res1"][1]: d["res2"][1] for d in dev_cross}
print("cross-subfamily aligned residue pairs: %d" % len(dev_cross))
for p in (378, 381, 384, 390, 395, 398, 399, 377):
    print("   refA %d -> refB %s" % (p, map_AB.get(p)))

rows = []
summary = {}
for a, b in PAIRS:
    tm1, tm2, rmsd, _ = read_tm(os.path.join(D4, "tm_%s_%s.txt" % (a, b)))
    dv = deviations(os.path.join(W, "pdb/%s.pdb" % a), os.path.join(W, "pdb/%s.pdb" % b),
                    os.path.join(D4, "mat_%s_%s.txt" % (a, b)),
                    os.path.join(D4, "tm_%s_%s.txt" % (a, b)))
    summary["%s_vs_%s" % (a, b)] = {
        "tm_norm1": tm1, "tm_norm2": tm2, "rmsd": rmsd, "n_aligned": len(dv),
        "mean_dev": float(np.mean([d["dev"] for d in dv])),
        "median_dev": float(np.median([d["dev"] for d in dv]))}
    print("%s vs %s: TM1=%.4f TM2=%.4f RMSD=%.2f aligned=%d meanDev=%.2f"
          % (a, b, tm1, tm2, rmsd, len(dv), summary["%s_vs_%s" % (a, b)]["mean_dev"]))
    for d in dv:
        pa = d["res1"][1] if FRAME[a] == "refA" else map_AB.get(d["res2"][1], 0) if FRAME[b] == "refA" else 0
        if FRAME[a] == "refA":
            ra, rb = d["res1"][1], map_AB.get(d["res1"][1], 0)
        elif FRAME[b] == "refA":
            ra, rb = d["res2"][1], map_AB.get(d["res2"][1], 0)
        else:
            rb = d["res1"][1] if FRAME[a].startswith("refB") else d["res2"][1]
            ra = next((k for k, v in map_AB.items() if v == rb), 0)
        rows.append({"pair": "%s|%s" % (a, b), "struct1": a, "struct2": b,
                     "res1_chain": d["res1"][0], "res1_num": d["res1"][1], "res1_name": d["res1"][2],
                     "res2_chain": d["res2"][0], "res2_num": d["res2"][1], "res2_name": d["res2"][2],
                     "refA_pos_P09838": ra, "refB_pos_Q9NP87": rb,
                     "ca_deviation_angstrom": round(d["dev"], 3)})

with open(os.path.join(W, "superposition.tsv"), "w") as fh:
    fh.write("pair\tstruct1\tstruct2\tres1_chain\tres1_num\tres1_name\tres2_chain\tres2_num\t"
             "res2_name\trefA_pos_P09838\trefB_pos_Q9NP87\tca_deviation_angstrom\n")
    for r in rows:
        fh.write("\t".join(str(r[k]) for k in ("pair", "struct1", "struct2", "res1_chain",
                 "res1_num", "res1_name", "res2_chain", "res2_num", "res2_name",
                 "refA_pos_P09838", "refB_pos_Q9NP87", "ca_deviation_angstrom")) + "\n")
print("superposition.tsv rows: %d" % len(rows))

# ---------------- occlusion: TdT residues in the pol-mu DNA frame ----------------
res_t, coord_t, _ = read_pdb(os.path.join(W, "pdb/4I27_A.pdb"))
t, u = read_matrix(os.path.join(D4, "mat_4I27_A_4M04_A.txt"))
na_rows = [l for l in open(os.path.join(W, "pdb/4M04_na.pdb")) if l.startswith("ATOM")]
na = {}
for l in na_rows:
    na.setdefault(l[21], []).append([float(l[30:38]), float(l[38:46]), float(l[46:54])])
na_all = np.vstack([np.array(v) for v in na.values()])
na_by_chain = {k: np.array(v) for k, v in na.items()}
print("4M04 DNA atoms: total %d, by chain %s" % (len(na_all), {k: len(v) for k, v in na.items()}))

occ = {}
for (ch, num) in sorted(coord_t.keys()):
    X = coord_t[(ch, num)]
    Xp = (t + (u.dot(X.T)).T)
    d = np.sqrt(((Xp[:, None, :] - na_all[None, :, :]) ** 2).sum(-1))
    mind = float(d.min())
    rec = {"min_dist_all": mind,
           "n_atoms_lt_4": int((d < 4.0).sum()),
           "n_atoms_lt_3": int((d < 3.0).sum())}
    for k, v in na_by_chain.items():
        dd = np.sqrt(((Xp[:, None, :] - v[None, :, :]) ** 2).sum(-1))
        rec["min_dist_chain_%s" % k] = float(dd.min())
    occ[num] = rec

# own-complex distance: TdT residues to the ssDNA in 4I27 itself
na27 = np.array([[float(l[30:38]), float(l[38:46]), float(l[46:54])]
                 for l in open(os.path.join(W, "pdb/4I27_na.pdb")) if l.startswith("ATOM")])
own = {}
for (ch, num), X in coord_t.items():
    d = np.sqrt(((X[:, None, :] - na27[None, :, :]) ** 2).sum(-1))
    own[num] = float(d.min())

# pol-mu's own residues to its own DNA (4M04)
res_m, coord_m, _ = read_pdb(os.path.join(W, "pdb/4M04_A.pdb"))
ownB = {}
for (ch, num), X in coord_m.items():
    d = np.sqrt(((X[:, None, :] - na_all[None, :, :]) ** 2).sum(-1))
    ownB[num] = float(d.min())

CAND = {"NOM1_loop": (378, 398), "C1_128_142": (128, 142), "C2_2_20": (2, 20),
        "C3_414_420": (414, 420), "C4_277_283": (277, 283), "C5_238_243": (238, 243),
        "C6_89_100": (89, 100)}
print("\ncandidate spans, TdT(4I27) residues superposed into the 4M04 pol-mu/DNA frame:")
cand_out = {}
for name, (lo, hi) in CAND.items():
    present = [p for p in range(lo, hi + 1) if p in occ]
    if not present:
        cand_out[name] = {"span": [lo, hi], "n_observed": 0}
        print("  %-12s refA %3d-%3d : NO observed residues in 4I27 coordinates" % (name, lo, hi))
        continue
    mind = min(occ[p]["min_dist_all"] for p in present)
    n4 = sum(occ[p]["n_atoms_lt_4"] for p in present)
    n3 = sum(occ[p]["n_atoms_lt_3"] for p in present)
    mind_own = min(own[p] for p in present)
    dT = min(occ[p]["min_dist_chain_T"] for p in present)
    dD = min(occ[p]["min_dist_chain_D"] for p in present)
    dP = min(occ[p]["min_dist_chain_P"] for p in present)
    cand_out[name] = {"span": [lo, hi], "n_observed": len(present), "n_expected": hi - lo + 1,
                      "min_dist_to_polmu_DNA": mind, "atoms_within_4A": n4, "atoms_within_3A": n3,
                      "min_dist_template_T": dT, "min_dist_downstream_D": dD,
                      "min_dist_primer_P": dP, "min_dist_own_ssDNA_4I27": mind_own}
    print("  %-12s refA %3d-%3d obs=%2d/%2d  minDist(polmu DNA)=%6.2f  atoms<4A=%3d <3A=%3d  "
          "T=%6.2f D=%6.2f P=%6.2f  own-ssDNA=%6.2f"
          % (name, lo, hi, len(present), hi - lo + 1, mind, n4, n3, dT, dD, dP, mind_own))

# occlusion null: every 21-residue window of observed TdT
nums = sorted(occ.keys())
wins = []
for i in range(len(nums) - 20):
    seg = nums[i:i + 21]
    if seg[-1] - seg[0] > 30:
        continue
    wins.append({"start": seg[0], "end": seg[-1],
                 "atoms_lt_4": sum(occ[p]["n_atoms_lt_4"] for p in seg),
                 "min_dist": min(occ[p]["min_dist_all"] for p in seg)})
a4 = np.array([w["atoms_lt_4"] for w in wins])
obs4 = cand_out["NOM1_loop"]["atoms_within_4A"]
p_occ = float((a4 >= obs4).mean())
rank = int((a4 > obs4).sum()) + 1
print("\nocclusion null over %d 21-residue windows of TdT: mean atoms<4A=%.2f median=%.1f max=%d"
      % (len(wins), a4.mean(), np.median(a4), a4.max()))
print("nominated span atoms<4A=%d  rank=%d of %d  permutation p=%.5f"
      % (obs4, rank, len(wins), p_occ))
top = sorted(wins, key=lambda w: -w["atoms_lt_4"])[:8]
for w in top:
    print("   window refA %d-%d atoms<4A=%d minDist=%.2f" % (w["start"], w["end"], w["atoms_lt_4"], w["min_dist"]))

json.dump({"summary": summary, "map_AB": {str(k): v for k, v in map_AB.items()},
           "occlusion_per_residue": {str(k): v for k, v in occ.items()},
           "own_ssDNA_dist_4I27": {str(k): v for k, v in own.items()},
           "polmu_own_DNA_dist_4M04": {str(k): v for k, v in ownB.items()},
           "candidates": cand_out, "occlusion_null": {
               "n_windows": len(wins), "mean_atoms_lt_4": float(a4.mean()),
               "median": float(np.median(a4)), "max": int(a4.max()),
               "observed": obs4, "rank": rank, "p": p_occ,
               "top_windows": top}},
          open(os.path.join(D4, "analysis.json"), "w"), indent=1)
