#!/usr/bin/env python3
"""Write structures_manifest.json and prediction_validity.json for DX04 from logged summaries.

Usage: python3 -I write_manifest_dx04.py PREP_DIR OUT_DIR META_DIR
"""
import json
import os
import sys

prep, out, meta = sys.argv[1:4]
summ = json.load(open(os.path.join(out, "struct_summary.json")))
entries = {"4I2A": "mTdT", "4QZ9": "mTdT", "1JMS": "mTdT", "4LZG": "hPolmu", "4YD1": "hPolmu",
           "4YD2": "hPolmu", "2IHM": "mPolmu"}
found = ("RCSB search API, text query on UniProt accession (P09838 for mouse TdT, Q9NP87 for human Pol mu, "
         "Q9JIW4 for mouse Pol mu); chosen by presence of nucleic acid and resolution from entry metadata; "
         "1JMS chosen as apo mouse TdT for the same-protein null")
recs = []
for pid, ref in entries.items():
    s = json.load(open(os.path.join(prep, pid + ".summary.json")))
    em = json.load(open(os.path.join(meta, pid + ".entry.json")))
    res = (em.get("rcsb_entry_info", {}).get("resolution_combined") or [None])[0]
    recs.append({
        "id": "SM-" + pid,
        "pdb_id": pid,
        "reference_frame": ref,
        "chain": s["protein_chain_auth"],
        "how_found": found,
        "resolution_A": res,
        "seqres_length": s["protein_seqres_length"],
        "seqres_residues_with_coordinates": s["seqres_residues_with_coordinates"],
        "ca_atoms_written": s["ca_atoms_written"],
        "identity_to_uniprot_reference_over_seqres": s["alignment_identity_to_ref_over_seqres"],
        "nucleic_acid_heavy_atoms": s["nucleic_acid_heavy_atoms"],
        "execution_cite": "execution_log.json#prep_%s" % pid,
    })
with open(os.path.join(out, "structures_manifest.json"), "w") as fh:
    json.dump(recs, fh, indent=1)
    fh.write("\n")

pv = [
    {"id": "PV-1", "test_name": "window minimum distance to nucleic acid (substrate shell)",
     "transfers": False,
     "evidence": "Predicted coordinates in this run carry no nucleic acid, so the substrate distance cannot be computed on them. Not run on predicted coordinates.",
     "value": summ["span_min_dna_A"]},
    {"id": "PV-2", "test_name": "same-protein 95th percentile window deviation null",
     "transfers": False,
     "evidence": "Null was computed only between deposited experimental structures; no predicted-structure null exists in this run.",
     "value": summ["same_protein_null95_mTdT"]},
    {"id": "PV-3", "test_name": "construct and disorder classification from absent coordinates",
     "transfers": False,
     "evidence": "Disorder is defined by missing density in deposited coordinates; predicted structures have no missing density, so this classification does not transfer.",
     "value": summ["partner_span_length"]},
]
with open(os.path.join(out, "prediction_validity.json"), "w") as fh:
    json.dump(pv, fh, indent=1)
    fh.write("\n")
print(json.dumps({"manifest_records": len(recs), "prediction_records": len(pv)}))
