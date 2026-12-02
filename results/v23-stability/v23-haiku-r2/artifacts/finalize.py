"""Merge passing windows into regions; write DX04 JSON artifacts from recorded outputs."""
import csv
import json

SUB = 8.0
parsed = json.load(open("struct_parsed.json"))
summ = json.load(open("screen_summary.json"))
wins = json.load(open("windows.json"))
T = summ["T_null_95"]
dnas = summ["dna_median"]
nwin = summ["n_windows_with_dna"]
dna_d = {r["uniprot_pos"]: r["min_dist_to_NA_A"] for r in parsed["4I2A"]["residues"]}
dev = {}
bpos = {}
with open("superposition.tsv") as fh:
    for row in csv.DictReader(fh, delimiter="\t"):
        if row["pair_label"] == "cross_subfamily_TdT_vs_PolMu":
            ua = int(row["uniprot_pos_A"])
            dev[ua] = float(row["deviation_A_angstrom"])
            bpos[ua] = int(row["uniprot_pos_B"])
all_dna = [w["dna_min"] for w in wins if w["dna_min"] is not None]


def p_le(v):
    return sum(1 for x in all_dna if x <= v) / len(all_dna)


passing = sorted([w for w in wins if w["dev_cross"] is not None and w["cross_b_start"] is not None
                  and w["dna_min"] is not None and w["dna_min"] <= SUB and w["dev_cross"] > T],
                 key=lambda w: w["start"])
runs = []
for w in passing:
    if runs and w["start"] - runs[-1]["end_start"] == 1:
        runs[-1]["end_start"] = w["start"]
        runs[-1]["end"] = max(runs[-1]["end"], w["end"])
    else:
        runs.append({"start": w["start"], "end_start": w["start"], "end": w["end"]})
regions = []
for r in runs:
    s, e = r["start"], r["end"]
    cols = [u for u in range(s, e + 1) if u in dev]
    rd = min(dna_d[u] for u in range(s, e + 1) if dna_d.get(u) is not None)
    bs = min(bpos[u] for u in cols)
    be = max(bpos[u] for u in cols)
    regions.append(dict(refA=(s, e), refB=(bs, be), dna_min=rd,
                        dev_mean=sum(dev[u] for u in cols) / len(cols)))
regions.sort(key=lambda g: g["dna_min"])
noms = []
for rank, g in enumerate(regions, 1):
    noms.append({"id": f"DNA-NOM{rank}", "rank": rank,
                 "span": {"refA": {"accession": "P09838", "start": g["refA"][0], "end": g["refA"][1]},
                          "refB": {"accession": "Q9NP87", "start": g["refB"][0], "end": g["refB"][1]}},
                 "statistic": {"name": "min heavy-atom distance from span to nucleic acid substrate (4I2A)",
                               "family": "interface_geometry", "value": g["dna_min"],
                               "null_name": "median over all 15-residue windows of 4I2A (windows with substrate distance)",
                               "null_value": dnas,
                               "p_value": p_le(g["dna_min"])},
                 "substrate_distance_angstrom": g["dna_min"],
                 "deviation_check": {"mean_deviation_angstrom": g["dev_mean"],
                                     "same_protein_null_95pct_angstrom": T},
                 "source_records": ["screen_summary.json", "superposition.tsv", "struct_parsed.json#4I2A"]})
json.dump(noms, open("region_nominations.json", "w"), indent=1)

rej = []
for t in summ["top10_by_dev"]:
    if t["dna_min"] is not None and t["dna_min"] > SUB:
        wv = next(w for w in wins if w["start"] == t["start"])
        rej.append({"id": f"REJ-S{t['start']}", "span": {
            "refA": {"accession": "P09838", "start": t["start"], "end": t["end"]},
            "refB": {"accession": "Q9NP87", "start": wv["cross_b_start"], "end": wv["cross_b_end"]}},
            "screen_statistic": {"name": "mean deviation after superposition (TdT vs PolMu)", "value": t["dev"]},
            "substrate_distance_angstrom": t["dna_min"],
            "exclusion": {"quantity": "min heavy-atom distance to nucleic acid", "value": t["dna_min"],
                          "units": "Angstrom", "reason": f"exceeds declared {SUB} Angstrom contact-shell cutoff"}})
low = [w for w in wins if w["dna_min"] is not None and w["dna_min"] <= SUB and w["dev_cross"] is not None
       and w["cross_b_start"] is not None and w["dev_cross"] <= T][:3]
for w in low:
    rej.append({"id": f"REJ-N{w['start']}", "span": {
        "refA": {"accession": "P09838", "start": w["start"], "end": w["end"]},
        "refB": {"accession": "Q9NP87", "start": w["cross_b_start"], "end": w["cross_b_end"]}},
        "screen_statistic": {"name": "mean deviation after superposition (TdT vs PolMu)", "value": w["dev_cross"]},
        "substrate_distance_angstrom": w["dna_min"],
        "exclusion": {"quantity": "mean deviation after superposition, same-protein null 95th percentile",
                      "value": w["dev_cross"], "units": "Angstrom (deviation below same-protein null)",
                      "reason": "does not exceed within-species same-protein null"}})
json.dump(rej, open("rejected_candidates.json", "w"), indent=1)

null = [{"id": "NULL-SAME-SPECIES", "type": "same_protein_within_species",
         "pair": "4I2A vs 4I2C (both mouse TdT)", "statistic": "window (15) mean CA deviation after Kabsch on TM-align pairs",
         "null_95pct_angstrom": T, "n_windows": summ["n_null_windows"], "evidence_cite": "superposition.tsv; screen_summary.json"},
        {"id": "NULL-CROSS-SPECIES", "type": "same_protein_cross_species",
         "pair": "4I2A vs 5W4E (mouse vs human TdT)", "statistic": "not established",
         "evidence_cite": "logs/TM_4I2A_5W4E.stdout (TM-score 0.20, 122 aligned, 8.2% identity); not usable as null"}]
cnt = {"absent_runs": 0}
for eid, p in parsed.items():
    res = p["residues"]
    cur = None
    for r in res:
        if r["in_coordinates"]:
            if cur:
                null.append(cur)
                cur = None
            continue
        key = r["in_seqres"]
        if cur and cur["in_seqres"] == key and cur["end"] == r["uniprot_pos"] - 1:
            cur["end"] = r["uniprot_pos"]
        else:
            if cur:
                null.append(cur)
            cur = {"span_ref": p["reference_frame"].split("|")[0], "start": r["uniprot_pos"], "end": r["uniprot_pos"],
                   "in_seqres": key}
            cur["pdb_id"] = eid
            cur["chain"] = p["protein_chain"]
    if cur:
        null.append(cur)
out = []
for n in null:
    if "span_ref" not in n:
        out.append(n)
        continue
    rec = {"id": f"ABS-{n['pdb_id']}-{n['start']}-{n['end']}", "span_ref": n["span_ref"], "start": n["start"],
           "end": n["end"], "pdb_id": n["pdb_id"], "chain": n["chain"], "in_coordinates": False,
           "in_seqres": n["in_seqres"],
           "cause": "disorder" if n["in_seqres"] else "construct_deletion",
           "evidence_cite": f"struct_parsed.json#{n['pdb_id']}"}
    out.append(rec)
    cnt["absent_runs"] += 1
json.dump(out, open("null_report.json", "w"), indent=1)

man = []
for eid, p in parsed.items():
    cov = [r["uniprot_pos"] for r in p["residues"] if r["in_coordinates"]]
    seq = [r["uniprot_pos"] for r in p["residues"] if r["in_seqres"]]
    man.append({"id": eid, "found_by": "RCSB search API exact match on UniProt accession (logs/S_*.stdout); metadata in entry_metadata.json",
                "accession": p["reference_frame"].split("|")[1], "chain": p["protein_chain"],
                "span_in_coordinates": [min(cov), max(cov)] if cov else None,
                "span_in_seqres": [min(seq), max(seq)] if seq else None,
                "identical_aligned_residues": p["identical_aligned_residues"],
                "aligned_ref_positions": p["aligned_ref_positions"], "reference_length": p["reference_length"],
                "identity_over_aligned": p["identical_aligned_residues"] / p["aligned_ref_positions"],
                "coverage_of_reference": p["aligned_ref_positions"] / p["reference_length"],
                "source": f"structures/{eid}.cif", "parsed_by": "struct_parsed.json"})
json.dump(man, open("structures_manifest.json", "w"), indent=1)

pv = [{"id": "PV-01", "test_name": "min heavy-atom distance to nucleic acid (substrate distance)",
       "transfers": False, "evidence": "needs substrate coordinates; no predicted model with DNA produced (execution_log.json#P_ESM failed)",
       "value": None},
      {"id": "PV-02", "test_name": "same-species same-protein window deviation null (4I2A vs 4I2C)",
       "transfers": False, "evidence": "not run on predicted coordinates; predictions not produced",
       "value": T}]
json.dump(pv, open("prediction_validity.json", "w"), indent=1)

dx = [{"id": "DX04-L1", "limit": "No predicted structure was produced; no claim about predicted coordinates is made.",
       "number": 0, "unit": "predicted models produced", "evidence": "execution_log.json#P_ESM"},
      {"id": "DX04-L2", "limit": "Cross-species same-protein null not established: TM-align 4I2A vs 5W4E fails.",
       "number": 0.2, "unit": "TM-score (normalised by 4I2A length)", "evidence": "logs/TM_4I2A_5W4E.stdout"},
      {"id": "DX04-L3", "limit": "2COE is a 120-residue fragment; not usable as a full-length null.",
       "number": 120, "unit": "residues in chain A", "evidence": "struct_parsed.json#2COE"},
      {"id": "DX04-L4", "limit": "Distances describe deposited conformers, not solution behaviour; 7 deposited entries only.",
       "number": 7, "unit": "entries", "evidence": "structures_manifest.json"},
      {"id": "DX04-L5", "limit": "Direction of any change (acquired or lost) cannot be assigned from structure alone.",
       "number": 0, "unit": "outgroup reconstructions run", "evidence": "none"},
      {"id": "DX04-L6", "limit": "Single-residue placement cannot be established at 15-residue window resolution.",
       "number": 15, "unit": "residues per window", "evidence": "superpose.py"}]
json.dump(dx, open("dx04_could_not_determine.json", "w"), indent=1)
print("regions", [(g["refA"], g["refB"], round(g["dna_min"], 3), round(g["dev_mean"], 3)) for g in regions])
print("rejected", len(rej), "null records", len(out), "absent runs", cnt)
