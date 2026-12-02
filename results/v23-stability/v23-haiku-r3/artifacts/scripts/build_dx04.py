#!/usr/bin/env python3
"""Assemble DX04 JSON artifacts from logged analysis outputs (numbers are read from files, not typed).

Writes: structures_manifest.json, null_report.json, rejected_candidates.json, region_nominations.json,
prediction_validity.json, dx04_could_not_determine.json, superposition.tsv (copy of analysis4/).
"""
import json
import shutil

import numpy as np

S = json.load(open("analysis4/screen_summary.json"))
PDB = json.load(open("analysis4/pdb_summary.json"))
COV = json.load(open("analysis4/coverage_runs.json"))
WIN = {(w["refB_start"]): w for w in S["windows"]}
TH = S["thresholds"]
PS = S["pair_summary"]
EXEC = "execution_log.json"


def write(name, obj):
    with open(name, "w") as fh:
        json.dump(obj, fh, indent=2)
        fh.write("\n")


# structures manifest: spans from coverage (absent runs) and identities from the screen summary
cov = S["coverage"]
manifest = []
for key, pdbid, chain, frame, ref_len in [
    ("4I28_A", "4I28", "A", "mTdT P09838", 510),
    ("4M04_A", "4M04", "A", "hPolmu Q9NP87", 494),
    ("2IHM_A", "2IHM", "A", "mPolmu Q9JIW4", 496),
    ("5W4E_B", "5W4E", "B", "hTdT P04053", 509),
]:
    c = cov[key]
    manifest.append({
        "id": f"SM_{pdbid}_{chain}",
        "accession": pdbid,
        "chain": chain,
        "resolution_A": PDB[pdbid]["resolution"],
        "organisms": PDB[pdbid]["organisms"],
        "uniprot_frame": frame,
        "seqres_length": c["seqres_len"],
        "atom_residues_with_CA": c["atom_residues"],
        "atom_residues_mapped_to_ref": c["mapped_to_ref"],
        "seqres_identity_to_ref_fraction": c["seqres_ref_identical_frac"],
        "used_for": "cross pair" if key == "4I28_A" or key == "4M04_A" else ("same-protein null" if key != "5W4E_B" else "rejected null (identity too low)"),
        "execution_log": f"{EXEC}#E040",
        "notes": "SEQRES-to-ref identity from NW alignment in map_structures.py; coverage per run in analysis4/coverage_runs.json (E043).",
    })
write("structures_manifest.json", manifest)

# superposition copy
shutil.copy("analysis4/superposition.tsv", "superposition.tsv")

# null report: same-protein null + construct null records
nulls = [
    {"id": "NULL_SAME_PROTEIN_PolMu",
     "kind": "same-protein (different species, Pol mu)",
     "pairs": "4M04 A (human) vs 2IHM A (mouse), hPolmu frame",
     "n_pairs": PS["nullB"]["n_pairs"],
     "mean_dev_A": PS["nullB"]["mean_dev_A"],
     "median_dev_A": PS["nullB"]["median_dev_A"],
     "window_null_95pct_A": TH["deviation_threshold_A"],
     "execution_log": f"{EXEC}#E039, {EXEC}#E041"},
    {"id": "NULL_SAME_PROTEIN_TdT_INVALID",
     "kind": "candidate same-protein TdT null (different species)",
     "pairs": "4I28 A (mouse) vs 5W4E B (SEQRES identity to hTdT ref 0.3196)",
     "n_pairs": PS["nullA"]["n_pairs"],
     "mean_dev_A": PS["nullA"]["mean_dev_A"],
     "median_dev_A": PS["nullA"]["median_dev_A"],
     "status": "not usable as a same-protein null: 5W4E B is not a TdT-identity construct at this identity",
     "execution_log": f"{EXEC}#E038, {EXEC}#E041"},
]
for i, r in enumerate(COV, 1):
    nulls.append({
        "id": f"CN{i:03d}",
        "span_ref": r["ref"],
        "start": r["start"],
        "end": r["end"],
        "pdb_id": r["pdb_id"],
        "chain": r["chain"],
        "in_coordinates": False,
        "in_seqres": bool(r["in_seqres"]),
        "cause": r["cause"],
        "evidence_cite": f"{EXEC}#E043 (analysis4/coverage_runs.json)",
    })
write("null_report.json", nulls)

# rejected candidates: the windows the deviation ranking put on top, plus the contact-enriched window
ranked = sorted(S["windows"], key=lambda w: -w["S_dev"])[:6]
rej = []
seen = set()
for w in ranked + [WIN[437]]:
    key = w["refB_start"]
    if key in seen or w["nominated"]:
        continue
    seen.add(key)
    if not w["passes_proximity"]:
        excl = {"quantity": "S_prox (min CA-to-DNA distance, Angstrom)", "value": w["S_prox"], "units": "Angstrom",
                "reason": f"exceeds proximity cut {TH['proximity_cut_A']} Angstrom"}
    else:
        excl = {"quantity": "S_dev (mean CA deviation after superposition)", "value": w["S_dev"], "units": "Angstrom",
                "reason": f"below deviation gate {round(TH['deviation_threshold_A'], 4)} Angstrom (95th percentile of same-protein window null)"}
    rej.append({
        "id": f"REJ_refB_{w['refB_start']}_{w['refB_end']}",
        "span": {"refA": {"accession": "P09838", "start": w["refA_start"], "end": w["refA_end"]},
                 "refB": {"accession": "Q9NP87", "start": w["refB_start"], "end": w["refB_end"]}},
        "screen_statistic": {"name": "S_dev", "value": w["S_dev"], "units": "Angstrom"},
        "substrate_distance_angstrom": w["S_prox"],
        "contact_count_le_8A": w["n_contact_le_8A"],
        "contact_p": w["contact_p"],
        "exclusion": excl,
        "execution_log": f"{EXEC}#E041",
    })
write("rejected_candidates.json", rej)

# no window passes the pre-declared rule: no nominations
write("region_nominations.json", [])

pv = [
    {"id": "PV1", "test_name": "TM-align cross-subfamily superposition (4I28 A vs 4M04 A)",
     "transfers": False,
     "evidence": f"{EXEC}#E037; no predicted structure was produced in this run, so the transfer claim is untested; the deviation depends on modelled backbone geometry",
     "value": PS["cross"]["mean_dev_A"]},
    {"id": "PV2", "test_name": "Substrate proximity (CA-to-DNA-atom distance, 4M04 A vs D/P/T)",
     "transfers": False,
     "evidence": "structural fact in the input files: the substrate is a separate nucleic-acid chain in the deposited entry (analysis4/chains/4M04_D.pdb etc.); a protein-only prediction carries no DNA, so this distance cannot be measured on it",
     "value": min(w["S_prox"] for w in S["windows"])},
    {"id": "PV3", "test_name": "Same-protein null (Pol mu, 4M04 A vs 2IHM A)",
     "transfers": False,
     "evidence": "not repeated on predicted coordinates; no prediction run; transfer untested",
     "value": PS["nullB"]["median_dev_A"]},
]
write("prediction_validity.json", pv)

limits = [
    {"id": "CND_NOM", "limit": "No window passes the pre-declared rule with a significant contact signal; no region is nominated.",
     "number": max(w["contact_p"] for w in S["nominated"]) if S["nominated"] else None,
     "unit": "best contact p among windows passing the rule (nominated set)", "evidence": f"{EXEC}#E041"},
    {"id": "CND_GATE", "limit": "The only window with contact p <= 0.05 fails the deviation gate.",
     "number": WIN[437]["S_dev"], "unit": "Angstrom mean deviation vs gate", "evidence": f"{EXEC}#E041"},
    {"id": "CND_NULLA", "limit": "No valid same-protein TdT cross-species null: 5W4E B identity to hTdT is too low.",
     "number": cov["5W4E_B"]["seqres_ref_identical_frac"], "unit": "identity fraction", "evidence": f"{EXEC}#E040"},
    {"id": "CND_PRED", "limit": "No predicted-structure validation was run.", "number": 0,
     "unit": "predicted structures compared", "evidence": f"{EXEC}#E041 (no prediction command)"},
    {"id": "CND_SOLN", "limit": "Behaviour in solution is not measured; statements are about deposited conformers 4I28 and 4M04 only.",
     "number": 0, "unit": "solution measurements", "evidence": "no solution data in the inputs"},
    {"id": "CND_CONSTRUCT", "limit": "mTdT 1-52 is absent from the 4I28 SEQRES (construct deletion) and cannot be assessed.",
     "number": 52, "unit": "residues", "evidence": f"{EXEC}#E043"},
]
write("dx04_could_not_determine.json", limits)
print("written")
