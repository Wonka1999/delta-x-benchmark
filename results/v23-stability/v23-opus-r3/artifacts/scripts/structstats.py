#!/usr/bin/env python3
"""Structural statistics for DX04.

(1) deviation screen: top non-overlapping windows of per-residue CA deviation in
    the cross-subfamily superposition (the obvious screen);
(2) substrate distance: minimum heavy-atom distance from a span to any
    nucleic-acid chain, in the span's own structure;
(3) order/disorder: fraction of a span's SEQRES residues present in coordinates,
    with a window-position permutation null over the same structure;
(4) occlusion: TdT atoms transformed onto the Pol mu ternary complex by the
    TMalign matrix, then counted against the Pol mu nucleic-acid chains.

Usage: structstats.py <seed>
"""
import json, os, sys
import numpy as np
from Bio.PDB import MMCIFParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NPERM = 20000
WIN = 19


def load_cif_atoms(pid):
    st = MMCIFParser(QUIET=True).get_structure(pid, os.path.join(ROOT, f"pdb/{pid}.cif"))[0]
    return st


def na_atoms(pid, na_chains):
    st = load_cif_atoms(pid)
    pts, lbl = [], []
    for c in st:
        if c.id not in na_chains:
            continue
        for r in c:
            for a in r:
                if a.element == "H":
                    continue
                pts.append(a.coord)
                lbl.append((c.id, r.id[1], a.get_id()))
    return np.array(pts, float), lbl


def prot_atoms_uniprot(pid, chain):
    """Heavy atoms of the protein chain keyed by UniProt position."""
    m = json.load(open(os.path.join(ROOT, f"dx04/struct_{pid}_{chain}.json")))
    a2u = {int(k): v for k, v in m["auth_to_uniprot"].items()}
    st = load_cif_atoms(pid)
    out = {}
    for r in st[chain]:
        u = a2u.get(r.id[1])
        if u is None:
            continue
        out.setdefault(u, []).extend([a.coord for a in r if a.element != "H"])
    return {k: np.array(v, float) for k, v in out.items()}, m


def min_dist(span_atoms, target):
    if len(span_atoms) == 0 or len(target) == 0:
        return None
    d = np.sqrt(((span_atoms[:, None, :] - target[None, :, :]) ** 2).sum(-1))
    return float(d.min())


def span_atoms_of(atoms, lo, hi):
    v = [atoms[u] for u in range(lo, hi + 1) if u in atoms and len(atoms[u])]
    return np.vstack(v) if v else np.zeros((0, 3))


def main():
    rng = np.random.default_rng(int(sys.argv[1]))
    res = {}

    # ---------- (1) deviation screen on the cross-subfamily pair ----------
    pair = json.load(open(os.path.join(ROOT, "dx04/TDT4QZ9_vs_POLM4M04.json")))
    rows = pair["rows"]
    dev = np.array([r["deviation_angstrom"] for r in rows])
    posA = np.array([r["pos1"] for r in rows])
    posB = np.array([r["pos2"] for r in rows])
    n = len(dev)
    c = np.cumsum(np.insert(dev, 0, 0.0))
    wm = (c[WIN:] - c[:-WIN]) / WIN
    order = np.argsort(wm)[::-1]
    picked, used = [], np.zeros(len(wm), bool)
    for i in order:
        lo, hi = max(0, i - WIN + 1), min(len(wm), i + WIN)
        if used[lo:hi].any():
            continue
        used[i] = True
        picked.append(int(i))
        if len(picked) >= 8:
            break
    perms = [rng.permutation(dev) for _ in range(2000)]
    screen = []
    for r, i in enumerate(sorted(picked, key=lambda j: -wm[j]), 1):
        nullmax = np.array([((np.cumsum(np.insert(p, 0, 0.0))[WIN:] -
                              np.cumsum(np.insert(p, 0, 0.0))[:-WIN]) / WIN).max()
                            for p in perms[:500]])
        screen.append({"screen_rank": r,
                       "mean_deviation_angstrom": round(float(wm[i]), 3),
                       "refA": [int(posA[i]), int(posA[i + WIN - 1])],
                       "refB": [int(posB[i]), int(posB[i + WIN - 1])],
                       "perm_null_mean_of_max": round(float(nullmax.mean()), 3),
                       "perm_null_p": round(float(((nullmax >= wm[i]).sum() + 1) / (len(nullmax) + 1)), 6)})
    res["deviation_screen"] = screen
    print("DEVIATION SCREEN (window=19, cross-subfamily 4QZ9 vs 4M04)")
    for s in screen:
        print(" ", json.dumps(s))

    # ---------- (2)+(3) per-candidate distance and order/disorder ----------
    tdt_atoms, tdt_meta = prot_atoms_uniprot("4QZ9", "A")
    polm_atoms, polm_meta = prot_atoms_uniprot("4M04", "A")
    tdt_na, _ = na_atoms("4QZ9", tdt_meta["nucleic_acid_chains"])
    polm_na, _ = na_atoms("4M04", polm_meta["nucleic_acid_chains"])
    print(f"\nNA atoms: 4QZ9 chains {tdt_meta['nucleic_acid_chains']} n={len(tdt_na)}; "
          f"4M04 chains {polm_meta['nucleic_acid_chains']} n={len(polm_na)}")

    def seqres_set(meta):
        s = set()
        for a, b in meta["seqres_uniprot_runs"]:
            s.update(range(a, b + 1))
        return s

    tdt_seq, polm_seq = seqres_set(tdt_meta), seqres_set(polm_meta)
    tdt_obs, polm_obs = set(tdt_atoms), set(polm_atoms)

    def ordered_frac(seqres, obs, lo, hi):
        tot = [u for u in range(lo, hi + 1) if u in seqres]
        if not tot:
            return None, 0
        return sum(1 for u in tot if u in obs) / len(tot), len(tot)

    def order_null(seqres, obs, width):
        lo_, hi_ = min(seqres), max(seqres)
        vals = []
        for s in range(lo_, hi_ - width + 2):
            f, k = ordered_frac(seqres, obs, s, s + width - 1)
            if f is not None and k == width:
                vals.append(f)
        return np.array(vals)

    cands = {"R1_DX03": {"refA": [377, 395], "refB": [362, 380]}}
    for s in screen:
        cands[f"DEVSCREEN_{s['screen_rank']}"] = {"refA": s["refA"], "refB": s["refB"]}

    out = {}
    for cid, sp in cands.items():
        a_lo, a_hi = sp["refA"]; b_lo, b_hi = sp["refB"]
        dA = min_dist(span_atoms_of(tdt_atoms, a_lo, a_hi), tdt_na)
        dB = min_dist(span_atoms_of(polm_atoms, b_lo, b_hi), polm_na)
        fA, nA = ordered_frac(tdt_seq, tdt_obs, a_lo, a_hi)
        fB, nB = ordered_frac(polm_seq, polm_obs, b_lo, b_hi)
        nullA = order_null(tdt_seq, tdt_obs, a_hi - a_lo + 1)
        nullB = order_null(polm_seq, polm_obs, b_hi - b_lo + 1)
        rec = {"refA": sp["refA"], "refB": sp["refB"],
               "substrate_min_dist_tdt_4QZ9_angstrom": None if dA is None else round(dA, 3),
               "substrate_min_dist_polm_4M04_angstrom": None if dB is None else round(dB, 3),
               "ordered_fraction_tdt_4QZ9": None if fA is None else round(fA, 4),
               "n_seqres_positions_tdt": nA,
               "ordered_fraction_polm_4M04": None if fB is None else round(fB, 4),
               "n_seqres_positions_polm": nB,
               "order_gap_tdt_minus_polm": None if (fA is None or fB is None) else round(fA - fB, 4),
               "polm_order_null_mean": round(float(nullB.mean()), 4) if len(nullB) else None,
               "polm_order_null_p_low": (round(float(((nullB <= fB).sum() + 1) / (len(nullB) + 1)), 6)
                                         if (len(nullB) and fB is not None) else None),
               "tdt_order_null_mean": round(float(nullA.mean()), 4) if len(nullA) else None}
        out[cid] = rec
        print(f"\n{cid}: {json.dumps(rec)}")
    res["candidates"] = out

    # ---------- (4) occlusion ----------
    M = [l.split() for l in open(os.path.join(ROOT, "dx04/TDT4QZ9_vs_POLM4M04.mat"))
         if l.strip() and l.split()[0] in ("0", "1", "2")]
    t = np.array([float(x[1]) for x in M])
    R = np.array([[float(x[2]), float(x[3]), float(x[4])] for x in M])

    occ = {}
    for cid, sp in cands.items():
        a_lo, a_hi = sp["refA"]
        A = span_atoms_of(tdt_atoms, a_lo, a_hi)
        if len(A) == 0:
            occ[cid] = {"n_atoms": 0}
            continue
        At = (R @ A.T).T + t
        d = np.sqrt(((At[:, None, :] - polm_na[None, :, :]) ** 2).sum(-1))
        occ[cid] = {"n_atoms": int(len(A)),
                    "min_dist_to_polm_substrate_angstrom": round(float(d.min()), 3),
                    "n_atoms_within_4A": int((d.min(axis=1) <= 4.0).sum()),
                    "n_atoms_within_5A": int((d.min(axis=1) <= 5.0).sum()),
                    "frac_atoms_within_5A": round(float((d.min(axis=1) <= 5.0).mean()), 4)}
    # null: same count for every equal-width window of TdT, transformed identically
    width = 19
    keys = sorted(tdt_atoms)
    nulls = []
    for s in range(min(keys), max(keys) - width + 2):
        A = span_atoms_of(tdt_atoms, s, s + width - 1)
        if len(A) < 50:
            continue
        At = (R @ A.T).T + t
        dm = np.sqrt(((At[:, None, :] - polm_na[None, :, :]) ** 2).sum(-1)).min(axis=1)
        nulls.append(((dm <= 5.0).mean(), s))
    nv = np.array([x[0] for x in nulls])
    for cid in occ:
        if occ[cid].get("n_atoms", 0) == 0:
            continue
        f = occ[cid]["frac_atoms_within_5A"]
        occ[cid]["occlusion_null_name"] = "all_equal_width_windows_of_TdT_transformed_by_same_matrix"
        occ[cid]["occlusion_null_mean_frac"] = round(float(nv.mean()), 4)
        occ[cid]["occlusion_null_p95_frac"] = round(float(np.percentile(nv, 95)), 4)
        occ[cid]["occlusion_null_p"] = round(float(((nv >= f).sum() + 1) / (len(nv) + 1)), 6)
        occ[cid]["occlusion_null_n_windows"] = int(len(nv))
    res["occlusion"] = occ
    print("\nOCCLUSION (TdT 4QZ9 atoms transformed onto Pol mu 4M04 substrate)")
    for k, v in occ.items():
        print(" ", k, json.dumps(v))

    json.dump(res, open(os.path.join(ROOT, "dx04/structstats.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
