#!/usr/bin/env python3
"""Structure analysis for DX04 on experimental mmCIF entries.

Usage: python3 -I scripts/struct_analyze.py OUT_DIR
For each entry: protein chain chosen by CA count; observed residues mapped to UniProt
numbering (refs.fasta reference for the protein) by local alignment; SEQRES residues mapped the
same way; heavy-atom distance from each residue to the nearest nucleic-acid atom; 10-residue
window screen by that distance; span distances for the DX03 nomination (refA 378-387).
Pairwise: C-alpha deviation after Kabsch superposition on shared positions (same-protein and
cross-species), written to OUT_DIR/superposition.tsv and OUT_DIR/null.json.
"""
import json
import os
import sys

import numpy as np
from Bio import SeqIO
from Bio.Align import PairwiseAligner
from Bio.PDB import MMCIFParser, Superimposer
from Bio.PDB.MMCIF2Dict import MMCIF2Dict
from Bio.SeqUtils import seq1

REFS = "data/refs.fasta"
ENTRIES = [
    # (file id, protein label, reference name in refs.fasta)
    ("4I2A", "mTdT", "mTdT"),
    ("5D49", "mTdT", "mTdT"),
    ("2COE", "hTdT", "hTdT"),
    ("5W4E", "hTdT", "hTdT"),
    ("7KTN", "hPolmu", "hPolmu"),
    ("7KT0", "hPolmu", "hPolmu"),
]
SPAN_REFA = (378, 387)
SPAN_REFB = (363, 372)
W = 10
TOP_K = 5
ALIGN_CUT_SCORE = 20


def read_refs():
    refs = {}
    for rec in SeqIO.parse(REFS, "fasta"):
        refs[rec.id.split("|")[0]] = str(rec.seq)
    return refs


def chain_entities(cif):
    d = MMCIF2Dict(cif)
    ids = d["_entity_poly.entity_id"] if isinstance(d["_entity_poly.entity_id"], list) else [d["_entity_poly.entity_id"]]
    types = d["_entity_poly.type"] if isinstance(d["_entity_poly.type"], list) else [d["_entity_poly.type"]]
    seqs = d["_entity_poly.pdbx_seq_one_letter_code"] if isinstance(d["_entity_poly.pdbx_seq_one_letter_code"], list) else [d["_entity_poly.pdbx_seq_one_letter_code"]]
    strands = d["_entity_poly.pdbx_strand_id"] if isinstance(d["_entity_poly.pdbx_strand_id"], list) else [d["_entity_poly.pdbx_strand_id"]]
    out = []
    for eid, t, s, st in zip(ids, types, seqs, strands):
        out.append({"entity": eid, "type": t, "seqres": "".join(s.split()), "chains": st.split(",")})
    return out


def map_pairs(ref, query):
    """Local alignment; returns dict ref_index -> query_index (0-based) and the score."""
    al = PairwiseAligner()
    al.mode = "local"
    al.substitution_matrix = __import__("Bio.Align.substitution_matrices", fromlist=["load"]).load("BLOSUM62")
    al.open_gap_score = -10
    al.extend_gap_score = -0.5
    best = al.align(ref, query)[0]
    mapping = {}
    for (rs, re_), (qs, qe) in zip(*best.aligned):
        for k in range(re_ - rs):
            mapping[rs + k] = qs + k
    return mapping, float(best.score)


def residue_heavy_coords(res):
    return np.array([a.coord for a in res.get_unpacked_list() if a.element != "H"])


def analyze_entry(file_id, label, ref_name, refs, struct, ents, span_own):
    model = struct[0]
    prot_entities = [e for e in ents if "polypeptide" in e["type"]]
    na_entities = [e for e in ents if "polydeoxy" in e["type"] or "polyribo" in e["type"]]
    chains_present = {c.id: c for c in model}
    # protein chain with most C-alpha atoms among protein-entity chains
    cand = []
    for e in prot_entities:
        for cid in e["chains"]:
            if cid in chains_present:
                ca = sum(1 for r in chains_present[cid] if r.id[0] == " " and "CA" in r)
                cand.append((ca, cid, e))
    cand.sort(key=lambda t: -t[0])
    ca_n, pchain_id, pent = cand[0]
    pchain = chains_present[pchain_id]
    obs_res = [r for r in pchain if r.id[0] == " " and "CA" in r]
    obs_seq = "".join(seq1(r.get_resname(), custom_map={}) for r in obs_res)
    ref_seq = refs[ref_name]
    coord_map, coord_score = map_pairs(ref_seq, obs_seq)
    seqres_map, seqres_score = map_pairs(ref_seq, pent["seqres"])
    obs_to_u = {}
    for u, o in coord_map.items():
        obs_to_u[o] = u + 1
    coord_upos = {}
    for j, r in enumerate(obs_res):
        if j in obs_to_u:
            coord_upos[obs_to_u[j]] = r
    seqres_upos = {u + 1 for u in seqres_map}
    # DNA atoms
    na_chain_ids = set(c for e in na_entities for c in e["chains"] if c in chains_present)
    dna_atoms = np.vstack([residue_heavy_coords(r) for cid in na_chain_ids for r in chains_present[cid]
                           if residue_heavy_coords(r).size]) if na_chain_ids else np.zeros((0, 3))
    dist = {}
    for upos, r in coord_upos.items():
        ra = residue_heavy_coords(r)
        if dna_atoms.shape[0] and ra.size:
            d = np.sqrt(((ra[:, None, :] - dna_atoms[None, :, :]) ** 2).sum(-1)).min()
            dist[upos] = float(d)
    # 10-residue window screen by minimum distance to DNA
    n_ref = len(ref_seq)
    windows = []
    for s in range(1, n_ref - W + 2):
        span = range(s, s + W)
        if all(p in dist for p in span):
            windows.append((min(dist[p] for p in span), s))
    windows.sort()
    top = []
    for dval, s in windows:
        if all(abs(s - t[1]) >= W for t in top):
            top.append((dval, s))
        if len(top) == TOP_K:
            break
    span_pos = span_own
    span_present = [p for p in span_pos if p in dist]
    span_dist = min(dist[p] for p in span_present) if span_present else None
    absent_from_coords = [p for p in span_pos if p not in coord_upos]
    windows_all = [[s, d] for d, s in windows]
    absent_in_seqres = [p for p in absent_from_coords if p in seqres_upos]
    absent_not_seqres = [p for p in absent_from_coords if p not in seqres_upos]
    return {
        "entry": file_id, "protein_label": label, "chain": pchain_id, "protein_entity": pent["entity"],
        "n_observed_ca_residues": len(obs_res), "observed_seq_length": len(obs_seq),
        "seqres_length": len(pent["seqres"]), "coord_alignment_score": coord_score,
        "seqres_alignment_score": seqres_score,
        "coord_upos_min": min(coord_upos) if coord_upos else None,
        "coord_upos_max": max(coord_upos) if coord_upos else None,
        "seqres_upos_min": min(seqres_upos) if seqres_upos else None,
        "seqres_upos_max": max(seqres_upos) if seqres_upos else None,
        "dna_chains": sorted(na_chain_ids), "dna_atoms": int(dna_atoms.shape[0]),
        "span_own_frame": {"reference": ref_name, "start": span_pos[0], "end": span_pos[-1]},
        "span_own_positions": span_pos,
        "windows_all": windows_all,
        "span_min_distance_to_dna_A": span_dist,
        "span_absent_from_coords": absent_from_coords,
        "span_absent_in_seqres": absent_in_seqres,
        "span_absent_not_in_seqres": absent_not_seqres,
        "window_top": [{"start": s, "end": s + W - 1, "min_distance_A": d} for d, s in top],
        "n_window_positions": len(windows),
        "window_distance_median_A": float(np.median([d for d, _ in windows])) if windows else None,
        "_upos_to_ca": {u: r["CA"].coord.copy() for u, r in coord_upos.items()},
        "_upos_to_res": {u: r for u, r in coord_upos.items()},
    }


def superpose(a_ca, b_ca, keys):
    """Kabsch superposition on shared keys; returns deviations keyed by position."""
    fixed = [a_ca[k] for k in keys]
    moving = [b_ca[k] for k in keys]
    sup_fixed = [_Atom(i, f) for i, f in enumerate(fixed)]
    sup_moving = [_Atom(i, m) for i, m in enumerate(moving)]
    sup = Superimposer()
    sup.set_atoms(sup_fixed, sup_moving)
    rms = float(sup.rms)
    rot, tran = sup.rotran
    dev = {}
    for k in keys:
        moved = np.dot(b_ca[k], rot) + tran
        dev[k] = float(np.linalg.norm(a_ca[k] - moved))
    return dev, rms


class _Atom:
    """Minimal atom object for Superimposer (needs get_coord and get_id semantics)."""

    def __init__(self, idx, coord):
        self._coord = np.asarray(coord, dtype=float)
        self._id = idx
        self.coord = self._coord

    def get_coord(self):
        return self._coord

    def get_id(self):
        return self._id

    def get_altloc(self):
        return " "

    def get_occupancy(self):
        return 1.0

    def get_bfactor(self):
        return 0.0


def main():
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    refs = read_refs()
    parser = MMCIFParser(QUIET=True)
    results = {}
    m_to_h, _ = map_pairs(refs["mTdT"], refs["hTdT"])
    m_to_h = {m + 1: h + 1 for m, h in m_to_h.items()}
    for file_id, label, ref_name in ENTRIES:
        cif = "struct/%s.cif" % file_id
        struct = parser.get_structure(file_id, cif)
        ents = chain_entities(cif)
        if label == "mTdT":
            span_own = list(range(SPAN_REFA[0], SPAN_REFA[1] + 1))
        elif label == "hTdT":
            span_own = [m_to_h[p] for p in range(SPAN_REFA[0], SPAN_REFA[1] + 1) if p in m_to_h]
        else:
            span_own = list(range(SPAN_REFB[0], SPAN_REFB[1] + 1))
        res = analyze_entry(file_id, label, ref_name, refs, struct, ents, span_own)
        results[file_id] = res
        with open(os.path.join(out_dir, "entry_%s.json" % file_id), "w") as fh:
            json.dump({k: v for k, v in res.items() if not k.startswith("_")}, fh, indent=1)
        print(file_id, label, res["chain"], res["n_observed_ca_residues"], res["span_min_distance_to_dna_A"],
              len(res["span_absent_from_coords"]))

    # pairwise deviations
    pairs = [("4I2A", "5D49", "mTdT same-protein"), ("7KTN", "7KT0", "hPolmu same-protein"),
             ("4I2A", "2COE", "mTdT vs hTdT cross-species"), ("4I2A", "5W4E", "mTdT vs hTdT cross-species")]
    null = {}
    rows = []
    tdt_map_cache = None
    for a_id, b_id, label in pairs:
        ra, rb = results[a_id], results[b_id]
        a_ca = {k: v for k, v in ra["_upos_to_ca"].items()}
        b_ca = {k: v for k, v in rb["_upos_to_ca"].items()}
        if label.startswith("mTdT vs hTdT"):
            if tdt_map_cache is None:
                tdt_map_cache, _ = map_pairs(refs["mTdT"], refs["hTdT"])
            h_to_m = {}
            for m, h in tdt_map_cache.items():
                h_to_m[h] = m + 1
            b_ca = {h_to_m[k]: v for k, v in b_ca.items() if k in h_to_m}
        keys = sorted(set(a_ca) & set(b_ca))
        if len(keys) < 3:
            null[label + " " + a_id + "-" + b_id] = {"n_shared": len(keys), "not_computed": "fewer than 3 shared positions"}
            continue
        dev, rms = superpose(a_ca, b_ca, keys)
        vals = np.array([dev[k] for k in keys])
        span_keys = [k for k in keys if SPAN_REFA[0] <= k <= SPAN_REFA[1]]
        span_dev = float(np.mean([dev[k] for k in span_keys])) if span_keys else None
        null[label + " " + a_id + "-" + b_id] = {
            "n_shared": len(keys), "rms_after_superposition_A": rms,
            "deviation_median_A": float(np.median(vals)),
            "deviation_q95_A": float(np.percentile(vals, 95)),
            "deviation_max_A": float(vals.max()),
            "span_n_shared": len(span_keys), "span_mean_deviation_A": span_dev,
            "span_fraction_of_positions_above_q95": (
                float(np.mean(np.array([dev[k] for k in span_keys]) > np.percentile(vals, 95)))
                if span_keys else None)}
        for k in keys:
            rows.append((label, a_id, b_id, k, dev[k]))
    with open(os.path.join(out_dir, "superposition.tsv"), "w") as fh:
        fh.write("comparison\tentry_a\tentry_b\trefA_pos\tCA_deviation_A\n")
        for label, a_id, b_id, k, d in rows:
            fh.write("%s\t%s\t%s\t%d\t%.4f\n" % (label, a_id, b_id, k, d))
    json.dump(null, open(os.path.join(out_dir, "null.json"), "w"), indent=1)
    print(json.dumps(null, indent=1))


if __name__ == "__main__":
    main()
