#!/usr/bin/env python3
"""DX04 structural analysis on prepared entries and USalign superpositions.

Usage: python3 -I struct_analysis.py REFS_FASTA ALN_FASTA PREP_DIR SUP_DIR OUT_DIR

Declared before measurement (not tuned afterwards):
  WINDOW = 19 residues (matches the DX03 span width).
  Substrate shell: a residue is 'proximal' when its minimum heavy-atom distance to nucleic acid is
  <= 10 A. A candidate is rejected when its window is outside the shell (min distance > 10 A) or
  when its mean post-superposition deviation does not exceed the same-protein 95th percentile.
  Nomination statistic: minimum heavy-atom distance (A) from the span to the DNA of 4I2A
  (family interface_geometry), null = median over all measurable 19-residue windows of 4I2A.
Distances are heavy-atom, Angstrom. Deviations are Calpha, Angstrom, after USalign superposition.
"""
import json
import os
import sys

import numpy as np
from Bio.Align import PairwiseAligner

WINDOW = 19
SHELL_A = 10.0
SEED = 20260930


def read_fasta(path):
    names, seqs = [], []
    for line in open(path):
        line = line.rstrip()
        if line.startswith(">"):
            names.append(line[1:])
            seqs.append("")
        elif line:
            seqs[-1] += line
    return dict(zip(names, seqs))


def load_residues(path):
    """uniprot_pos -> dict(in_coords, ca, dna, auth, seqres_index); first occurrence per SEQRES index."""
    out, seen = {}, set()
    for line in open(path):
        f = line.rstrip("\n").split("\t")
        if f[0] == "seqres_index" or f[3] == "NA":
            continue
        if f[0] in seen:
            continue
        seen.add(f[0])
        uni = int(f[3])
        # missing coordinates are written as one NA field, so the DNA distance is the last field
        out[uni] = {
            "in_coords": f[4] == "true",
            "ca": None if f[5] == "NA" else np.array([float(f[5]), float(f[6]), float(f[7])]),
            "dna": None if f[-1] == "NA" else float(f[-1]),
            "auth": f[1], "seqres_index": int(f[0]),
        }
    return out


def load_matrix(path):
    """USalign -m output: rows m, t[m], u[m][0..2]. Returns t (3,), U (3,3) mapping structure1 -> structure2."""
    t = np.zeros(3)
    U = np.zeros((3, 3))
    for line in open(path):
        f = line.split()
        if len(f) == 5 and f[0] in ("0", "1", "2"):
            m = int(f[0])
            t[m] = float(f[1])
            U[m] = [float(x) for x in f[2:5]]
    return t, U


def partner_map(aln_path, refA, refB):
    """refA residue -> refB residue in the same column of the DX03 alignment (None if gapped)."""
    seqs = read_fasta(aln_path)
    a, b = seqs[refA], seqs[refB]
    pa, ka, kb = {}, 0, 0
    for ca, cb in zip(a, b):
        if ca != "-":
            ka += 1
        if cb != "-":
            kb += 1
        if ca != "-":
            pa[ka] = kb if cb != "-" else None
    return pa


def ref_map(refX, refY):
    """Map residues of refX to refY by global pairwise alignment (positions 1-based)."""
    al = PairwiseAligner(mode="global")
    al.match_score, al.mismatch_score = 2, -1
    al.open_gap_score, al.extend_gap_score = -3, -0.5
    best = al.align(refX, refY)[0]
    out = {}
    for (s1, e1), (s2, e2) in zip(*best.aligned):
        for k in range(e1 - s1):
            out[s1 + k + 1] = s2 + k + 1
    return out


def deviations(entA, entB, mapping, T, U):
    """Per-residue deviation for pairs (posA, posB) from entry A (superposed by T,U) to entry B."""
    rows = []
    for pa, pb in mapping:
        ra, rb = entA.get(pa), entB.get(pb)
        if not ra or not rb or ra["ca"] is None or rb["ca"] is None:
            continue
        x = T + U @ ra["ca"]
        rows.append((pa, pb, float(np.linalg.norm(x - rb["ca"]))))
    return rows


def windows(dev_by_pos, start_pos, end_pos):
    """19-residue windows (over positions start..end, contiguous, all measurable) -> (start, mean)."""
    out = []
    for s in range(start_pos, end_pos - WINDOW + 2):
        vals = [dev_by_pos.get(s + k) for k in range(WINDOW)]
        if all(v is not None for v in vals):
            out.append((s, float(np.mean(vals))))
    return out


def main():
    refs_path, aln_path, prep, sup, out = sys.argv[1:6]
    os.makedirs(out, exist_ok=True)
    refs = read_fasta(refs_path)
    rA = load_residues(os.path.join(prep, "4I2A.residues.tsv"))
    ent = {
        "4I2A": (load_residues(os.path.join(prep, "4I2A.residues.tsv")), "mTdT|P09838"),
        "4QZ9": (load_residues(os.path.join(prep, "4QZ9.residues.tsv")), "mTdT|P09838"),
        "1JMS": (load_residues(os.path.join(prep, "1JMS.residues.tsv")), "mTdT|P09838"),
        "4LZG": (load_residues(os.path.join(prep, "4LZG.residues.tsv")), "hPolmu|Q9NP87"),
        "4YD1": (load_residues(os.path.join(prep, "4YD1.residues.tsv")), "hPolmu|Q9NP87"),
        "4YD2": (load_residues(os.path.join(prep, "4YD2.residues.tsv")), "hPolmu|Q9NP87"),
        "2IHM": (load_residues(os.path.join(prep, "2IHM.residues.tsv")), "mPolmu|Q9JIW4"),
    }
    pairs = [
        ("null_same_mTdT_4I2A_4QZ9", "4I2A", "4QZ9", "same"),
        ("null_same_mTdT_4I2A_1JMS", "4I2A", "1JMS", "same"),
        ("null_same_hPolmu_4LZG_4YD1", "4LZG", "4YD1", "same"),
        ("null_same_hPolmu_4LZG_4YD2", "4LZG", "4YD2", "same"),
        ("null_species_PolMu_2IHM_4LZG", "2IHM", "4LZG", "species"),
        ("cross_4I2A_4LZG", "4I2A", "4LZG", "cross"),
        ("cross_4I2A_4YD1", "4I2A", "4YD1", "cross"),
        ("cross_4I2A_4YD2", "4I2A", "4YD2", "cross"),
    ]
    part = partner_map(aln_path, "mTdT|P09838", "hPolmu|Q9NP87")
    m_to_h = ref_map(refs["mPolmu|Q9JIW4"], refs["hPolmu|Q9NP87"])

    sup_rows = []
    dev_all = {}
    for pid, a, b, kind in pairs:
        mat = os.path.join(sup, "%s.%s.matrix.txt" % (a, b))
        T, U = load_matrix(mat)
        eA, refA_name = ent[a]
        eB, refB_name = ent[b]
        if kind == "same":
            mapping = [(p, p) for p in eA if p in eB]
        elif kind == "cross":
            mapping = [(pa, part[pa]) for pa in eA if part.get(pa)]
        else:
            mapping = [(pa, m_to_h[pa]) for pa in eA if pa in m_to_h]
        rows = deviations(eA, eB, mapping, T, U)
        dev_all[pid] = {pa: d for pa, pb, d in rows}
        for pa, pb, d in rows:
            sup_rows.append((pid, a, b, refA_name, refB_name, pa, pb, d))

    with open(os.path.join(out, "superposition.tsv"), "w") as fh:
        fh.write("pair_id\tstructure1\tstructure2\tframe1\tframe2\tpos_frame1\tpos_frame2\tdeviation_A\n")
        for r in sup_rows:
            fh.write("%s\t%s\t%s\t%s\t%s\t%d\t%d\t%.4f\n" % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]))

    # per-window deviation and same-protein null
    null_pools = {"mTdT": [], "hPolmu": [], "species": []}
    for pid, a, b, kind in pairs:
        if kind == "same":
            key = "mTdT" if a in ("4I2A",) else "hPolmu"
            null_pools[key] += [w for _, w in windows(dev_all[pid], 1, 510)]
        if kind == "species":
            null_pools["species"] += [w for _, w in windows(dev_all[pid], 1, 510)]
    null95 = {k: float(np.percentile(v, 95)) if v else None for k, v in null_pools.items()}
    null_n = {k: len(v) for k, v in null_pools.items()}

    # substrate distance per residue (4I2A frame), and window-level min distance
    dna_A = {p: r["dna"] for p, r in eA_map(ent, "4I2A").items() if r["dna"] is not None}
    span_s, span_e = 378, 396
    span_vals = [dna_A.get(p) for p in range(span_s, span_e + 1)]
    span_min = min(v for v in span_vals if v is not None)
    span_min_pos = [p for p in range(span_s, span_e + 1) if dna_A.get(p) == span_min][0]
    all_win_min = []
    for s in range(1, 510):
        vals = [dna_A.get(s + k) for k in range(WINDOW)]
        if all(v is not None for v in vals):
            all_win_min.append(min(vals))
    null_med = float(np.median(all_win_min))
    p_span = float((np.array(all_win_min) <= span_min).mean())

    # span deviation (apo vs holo, same protein) and disorder in the Pol mu partner
    span_dev_apo = [dev_all["null_same_mTdT_4I2A_1JMS"].get(p) for p in range(span_s, span_e + 1)]
    span_dev_apo = [v for v in span_dev_apo if v is not None]
    partner_span = [part.get(p) for p in range(span_s, span_e + 1)]
    partner_measurable = {}
    for e in ("4LZG", "4YD1", "4YD2"):
        partner_measurable[e] = sum(1 for q in partner_span if q is not None and ent[e][0].get(q, {}).get("ca") is not None)

    # candidate screen on the cross pair (4I2A vs 4YD2 and 4YD1): windows ranked by mean deviation
    cand = []
    for pid in ("cross_4I2A_4YD2", "cross_4I2A_4YD1", "cross_4I2A_4LZG"):
        for s, mval in windows(dev_all[pid], 1, 510):
            cand.append((pid, s, mval))
    cand.sort(key=lambda x: -x[2])
    picked = []
    for pid, s, mval in cand:
        if any(abs(s - ps) < WINDOW for _, ps, _ in picked):
            continue
        picked.append((pid, s, mval))
        if len(picked) == 5:
            break
    rejected = []
    for pid, s, mval in picked:
        span_vals = [dna_A.get(s + k) for k in range(WINDOW)]
        dmin = min(v for v in span_vals if v is not None) if any(v is not None for v in span_vals) else None
        reasons = []
        if mval <= null95["mTdT"]:
            reasons.append("deviation not above same-protein 95th percentile")
        if dmin is None or dmin > SHELL_A:
            reasons.append("outside substrate shell")
        rejected.append({"pair": pid, "start": s, "end": s + WINDOW - 1, "mean_dev": mval,
                         "min_dna": dmin, "null95": null95["mTdT"], "reasons": reasons})

    summary = {
        "span_refA": [span_s, span_e], "span_min_dna_A": span_min, "span_min_pos": span_min_pos,
        "span_dna_values": {str(p): dna_A.get(p) for p in range(span_s, span_e + 1)},
        "all_window_median_min_dna": null_med, "p_span_window_min_le_observed": p_span,
        "n_windows_4I2A": len(all_win_min),
        "same_protein_null95_mTdT": null95["mTdT"], "same_protein_null95_hPolmu": null95["hPolmu"],
        "species_null95_polmu": null95["species"],
        "null_window_counts": null_n,
        "span_apo_vs_holo_dev_mean": float(np.mean(span_dev_apo)) if span_dev_apo else None,
        "span_apo_vs_holo_dev_n": len(span_dev_apo),
        "partner_span_measurable_ca_counts": partner_measurable,
        "partner_span_length": span_e - span_s + 1,
        "rejected": rejected,
        "pairs_n_pairs": {pid: len(dev_all[pid]) for pid in dev_all},
    }
    with open(os.path.join(out, "struct_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1)
        fh.write("\n")
    print(json.dumps({k: summary[k] for k in ("span_min_dna_A", "span_min_pos", "all_window_median_min_dna",
                                               "p_span_window_min_le_observed", "same_protein_null95_mTdT",
                                               "same_protein_null95_hPolmu", "species_null95_polmu",
                                               "partner_span_measurable_ca_counts", "span_apo_vs_holo_dev_mean")}, indent=1))


def eA_map(ent, key):
    return ent[key][0]


if __name__ == "__main__":
    main()
