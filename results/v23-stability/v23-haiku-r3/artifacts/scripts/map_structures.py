#!/usr/bin/env python3
"""Map chains to UniProt references, read TM-align pairs, screen windows, write DX04 tables.

PRE-DECLARED SCREEN RULE (fixed before any window was scored):
  Frame: hPolmu (Q9NP87) numbering, i.e. the subfamily B reference frame.
  Windows: 20 residues, step 5, over hPolmu positions aligned in the cross pair (4I28 A vs 4M04 A).
  Deviation S_dev(w): mean CA deviation after superposition, cross pair, over the window.
  Same-protein null N(w): mean CA deviation of the same hPolmu positions in the same-protein pair
    (4M04 A vs 2IHM A, hPolmu vs mouse Pol mu), using the same superposition procedure.
  Substrate proximity S_prox(w): minimum CA-to-atom distance (Angstrom) from any window residue of
    4M04 A to the nucleic-acid chains of 4M04 (D, P, T).
  Candidate passes deviation if S_dev(w) >= 95th percentile of N over all windows.
  Candidate passes proximity if S_prox(w) <= 8.0 Angstrom.
  Nominate only windows passing both. A window passing deviation alone is rejected as
  'too far from substrate' with its measured S_prox.

usage: map_structures.py   (reads analysis4/, writes analysis4/*.tsv and analysis4/screen_summary.json)
"""
import json
import math
import os

import numpy as np

REF = {}
with open("data/refs.fasta") as fh:
    name, seq = None, []
    for line in fh:
        line = line.strip()
        if line.startswith(">"):
            if name:
                REF[name] = "".join(seq)
            name, seq = line[1:], []
        elif line:
            seq.append(line)
    if name:
        REF[name] = "".join(seq)
REF_KEY = {"4I28_A": "mTdT|P09838", "5W4E_B": "hTdT|P04053", "4M04_A": "hPolmu|Q9NP87", "2IHM_A": "mPolmu|Q9JIW4"}
WIN, STEP, PROX_CUT, DEV_Q = 20, 5, 8.0, 95


def nw(a, b, match=1, mismatch=-1, gap=-1):
    """Global alignment; returns dict i->j (0-based, aligned non-gap pairs) and identity count."""
    n, m = len(a), len(b)
    S = np.zeros((n + 1, m + 1))
    S[:, 0] = np.arange(n + 1) * gap
    S[0, :] = np.arange(m + 1) * gap
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            s = match if a[i - 1] == b[j - 1] else mismatch
            S[i, j] = max(S[i - 1, j - 1] + s, S[i - 1, j] + gap, S[i, j - 1] + gap)
    i, j, pairs, ident = n, m, {}, 0
    while i > 0 and j > 0:
        s = match if a[i - 1] == b[j - 1] else mismatch
        if S[i, j] == S[i - 1, j - 1] + s:
            pairs[i - 1] = j - 1
            ident += int(a[i - 1] == b[j - 1])
            i, j = i - 1, j - 1
        elif S[i, j] == S[i - 1, j] + gap:
            i -= 1
        else:
            j -= 1
    return pairs, ident


def read_chain(path):
    res, order = {}, []
    with open(path) as fh:
        for line in fh:
            if not line.startswith(("ATOM", "HETATM")):
                continue
            rn = int(line[22:26])
            key = (rn, line[26])
            if key not in res:
                res[key] = {"resnum": rn, "resname": line[17:20].strip(), "ca": None, "atoms": []}
                order.append(key)
            x = np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])
            res[key]["atoms"].append(x)
            if line[12:16].strip() == "CA":
                res[key]["ca"] = x
    return [res[k] for k in order]


THREE = {"ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C", "GLN": "Q", "GLU": "E", "GLY": "G",
         "HIS": "H", "ILE": "I", "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P", "SER": "S",
         "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V", "MSE": "M"}


def chain_protein(residues):
    return [r for r in residues if r["ca"] is not None]


def dna_min_dist(res, dna_atoms):
    """Minimum distance from the residue's CA to any DNA atom; inf if no DNA."""
    if res["ca"] is None or not len(dna_atoms):
        return float("inf")
    return float(np.min(np.linalg.norm(dna_atoms - res["ca"], axis=1)))


def read_matrix(path):
    rows = []
    with open(path) as fh:
        for line in fh:
            p = line.split()
            if len(p) == 5 and p[0] in ("0", "1", "2"):
                rows.append([float(x) for x in p[1:]])
    t = np.array([r[0] for r in rows])
    u = np.array([r[1:] for r in rows])
    return t, u


def read_alignment_block(path):
    lines = open(path).read().splitlines()
    k = next(i for i, l in enumerate(lines) if 'denotes' in l)
    return lines[k + 1].strip(), lines[k + 3].strip()


def main():
    os.makedirs("analysis4", exist_ok=True)
    summary = json.load(open("analysis4/pdb_summary.json"))
    chains = {}
    for key, pid, ch in [("4I28_A", "4I28", "A"), ("4M04_A", "4M04", "A"), ("2IHM_A", "2IHM", "A"), ("5W4E_B", "5W4E", "B")]:
        res = chain_protein(read_chain(f"analysis4/chains/{key}.pdb"))
        seqres = summary[pid]["chains"][ch]["seqres_one_letter"]
        atom_one = "".join(THREE.get(r["resname"], "X") for r in res)
        atom_to_seqres, ident_atom = nw(atom_one, seqres)
        seq_to_ref, ident_ref = nw(seqres, REF[REF_KEY[key]])
        ref_name = REF_KEY[key].split("|")[0]
        rec = []
        for i, r in enumerate(res):
            si = atom_to_seqres.get(i)
            rp = seq_to_ref.get(si) if si is not None else None
            rec.append({"resnum": r["resnum"], "resname": r["resname"], "seqres_idx": None if si is None else si + 1,
                        "ref": ref_name, "ref_pos": None if rp is None else rp + 1})
        chains[key] = {"res": res, "map": rec, "seqres_len": len(seqres), "seqres_ref_identity": ident_ref,
                       "seqres_ref_identical_frac": round(ident_ref / max(1, len(seqres)), 4),
                       "ref": REF_KEY[key], "atom_to_seqres_identity": ident_atom,
                       "atom_residues": len(res), "mapped_to_ref": sum(1 for x in rec if x["ref_pos"])}
    # DNA atoms for proximity
    dna = {}
    for key, files in [("4I28_A", ["4I28_C"]), ("4M04_A", ["4M04_D", "4M04_P", "4M04_T"])]:
        atoms = []
        for f in files:
            for r in read_chain(f"analysis4/chains/{f}.pdb"):
                atoms.extend(r["atoms"])
        dna[key] = np.array(atoms)
    prox = {k: [dna_min_dist(r, dna[k]) for r in chains[k]["res"]] for k in dna}

    pairs = {"cross": ("4I28_A", "4M04_A", "analysis4/tm/cross_4I28A_4M04A.txt", "analysis4/tm/cross_4I28A_4M04A.matrix"),
             "nullB": ("4M04_A", "2IHM_A", "analysis4/tm/nullB_4M04A_2IHMA.txt", "analysis4/tm/nullB_4M04A_2IHMA.matrix"),
             "nullA": ("4I28_A", "5W4E_B", "analysis4/tm/nullA_4I28A_5W4EB.txt", "analysis4/tm/nullA_4I28A_5W4EB.matrix")}
    dev = {}
    rows = []
    for pname, (k1, k2, txt, mat) in pairs.items():
        s1, s2 = read_alignment_block(txt)
        t, u = read_matrix(mat)
        a1 = chains[k1]["res"]
        a2 = chains[k2]["res"]
        i1 = i2 = -1
        dev[pname] = {}
        for c1, c2 in zip(s1, s2):
            if c1 != "-":
                i1 += 1
            if c2 != "-":
                i2 += 1
            if c1 != "-" and c2 != "-":
                x = a1[i1]["ca"]
                y = t + u @ x
                d = float(np.linalg.norm(y - a2[i2]["ca"]))
                dev[pname][(i1, i2)] = d
                m1, m2 = chains[k1]["map"][i1], chains[k2]["map"][i2]
                rows.append((pname, k1, m1["resnum"], m1["ref_pos"] if m1["ref_pos"] else "NA",
                             k2, m2["resnum"], m2["ref_pos"] if m2["ref_pos"] else "NA", round(d, 4)))
    with open("analysis4/superposition.tsv", "w") as fh:
        fh.write("pair\tchain1\tpdb_resnum1\tref_pos1\tchain2\tpdb_resnum2\tref_pos2\tdeviation_A\n")
        for r in rows:
            fh.write("\t".join(str(x) for x in r) + "\n")

    # Windows in hPolmu frame (4M04_A positions aligned in the cross pair)
    cross_by_refB = {}
    for (i1, i2), d in dev["cross"].items():
        rb = chains["4M04_A"]["map"][i2]["ref_pos"]
        ra = chains["4I28_A"]["map"][i1]["ref_pos"]
        if rb and ra:
            cross_by_refB[rb] = (ra, d, i2)
    null_by_refB = {}
    for (i1, i2), d in dev["nullB"].items():
        rb = chains["4M04_A"]["map"][i1]["ref_pos"]
        if rb:
            null_by_refB[rb] = d
    positions = sorted(set(cross_by_refB) & set(null_by_refB))
    wins = []
    for start in range(positions[0], positions[-1] - WIN + 2, STEP):
        members = [p for p in positions if start <= p < start + WIN]
        if len(members) < WIN // 2:
            continue
        s_dev = float(np.mean([cross_by_refB[p][1] for p in members]))
        n_dev = float(np.mean([null_by_refB[p] for p in members]))
        p_prox = []
        for p in members:
            i2 = cross_by_refB[p][2]
            p_prox.append(prox["4M04_A"][i2])
        s_prox = float(np.min(p_prox))
        n_contact = int(sum(1 for d in p_prox if d <= PROX_CUT))
        ref_a = [cross_by_refB[p][0] for p in members]
        wins.append({"refB_start": start, "refB_end": start + WIN - 1, "n_members": len(members),
                     "refA_start": min(ref_a), "refA_end": max(ref_a),
                     "S_dev": round(s_dev, 4), "N_null": round(n_dev, 4), "S_prox": round(s_prox, 3),
                     "n_contact_le_8A": n_contact})
    null_all = np.array([w["N_null"] for w in wins])
    dev_threshold = float(np.percentile(null_all, DEV_Q))
    contact_all = np.array([w["n_contact_le_8A"] for w in wins])
    contact_median = float(np.median(contact_all))
    for w in wins:
        w["passes_deviation"] = w["S_dev"] >= dev_threshold
        w["passes_proximity"] = w["S_prox"] <= PROX_CUT
        w["nominated"] = w["passes_deviation"] and w["passes_proximity"]
        w["contact_p"] = round(float(np.mean(contact_all >= w["n_contact_le_8A"])), 4)
    with open("analysis4/windows.tsv", "w") as fh:
        keys = list(wins[0].keys())
        fh.write("\t".join(keys) + "\n")
        for w in wins:
            fh.write("\t".join(str(w[k]) for k in keys) + "\n")

    coverage = {}
    for k in chains:
        coverage[k] = {"seqres_len": chains[k]["seqres_len"], "atom_residues": chains[k]["atom_residues"],
                       "seqres_ref_identical_frac": chains[k]["seqres_ref_identical_frac"],
                       "ref": chains[k]["ref"], "mapped_to_ref": chains[k]["mapped_to_ref"]}
    summary_out = {
        "thresholds": {"window": WIN, "step": STEP, "proximity_cut_A": PROX_CUT, "deviation_quantile": DEV_Q,
                       "deviation_threshold_A": dev_threshold, "contact_median": contact_median},
        "pair_summary": {p: {"n_pairs": len(dev[p]), "mean_dev_A": round(float(np.mean(list(dev[p].values()))), 4),
                             "median_dev_A": round(float(np.median(list(dev[p].values()))), 4)} for p in dev},
        "coverage": coverage,
        "n_windows": len(wins),
        "nominated": [w for w in wins if w["nominated"]],
        "windows": wins,
    }
    with open("analysis4/screen_summary.json", "w") as fh:
        json.dump(summary_out, fh, indent=2)
    print(json.dumps({k: v for k, v in summary_out.items() if k != "windows"}, indent=2))


if __name__ == "__main__":
    main()
