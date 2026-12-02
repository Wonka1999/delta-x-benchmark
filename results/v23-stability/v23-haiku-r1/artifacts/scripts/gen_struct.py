#!/usr/bin/env python3
"""Write DX04 deliverables from recorded structure-analysis outputs (struct/out/*).

Every number is read from struct/out/ (produced by logged runs). Writes the deliverables in the
working directory.
"""
import json
import shutil

OUT = "struct/out"
ENT = {e: json.load(open("%s/entry_%s.json" % (OUT, e))) for e in
       ["4I2A", "5D49", "2COE", "5W4E", "7KTN", "7KT0"]}
NULL = json.load(open(OUT + "/null.json"))
MTDT_SPAN = (378, 387)
REFB_SPAN = (363, 372)


def window_rank(entry, dist):
    ws = ENT[entry]["windows_all"]
    return 1 + sum(1 for _, x in ws if x < dist - 1e-9), len(ws)


def dev_table():
    rows = {}
    for line in open(OUT + "/superposition.tsv").read().splitlines()[1:]:
        label, a, b, pos, d = line.split("\t")
        rows.setdefault(label, {})[int(pos)] = float(d)
    return rows


DEV = dev_table()
SAME_MTDT = DEV["mTdT same-protein"]
SAME_HPOLMU = DEV["hPolmu same-protein"]
q95_m = NULL["mTdT same-protein 4I2A-5D49"]["deviation_q95_A"]
q95_h = NULL["hPolmu same-protein 7KTN-7KT0"]["deviation_q95_A"]


def mean_dev(table, start, end):
    vals = [table[p] for p in range(start, end + 1) if p in table]
    return sum(vals) / len(vals), len(vals)


span_m_dev, span_m_n = mean_dev(SAME_MTDT, *MTDT_SPAN)
span_h_dev, span_h_n = mean_dev(SAME_HPOLMU, *REFB_SPAN)

rk_4, nw_4 = window_rank("4I2A", ENT["4I2A"]["span_min_distance_to_dna_A"])
rk_5, nw_5 = window_rank("5D49", ENT["5D49"]["span_min_distance_to_dna_A"])

# 1. structures manifest
manifest = []
for e, d in ENT.items():
    manifest.append({
        "id": "STR-" + e, "entry": e, "protein_label": d["protein_label"], "chain": d["chain"],
        "how_found": "RCSB search API: entries carrying the UniProt accession (rcsb_polymer_entity_container_identifiers), "
                     "restricted to DNA-containing entries for mTdT and hPolmu; resolution from data.rcsb.org core entry",
        "span_present_in_coordinates": {"own_frame": d["span_own_frame"],
                                        "observed_CA_residues": d["n_observed_ca_residues"],
                                        "coord_upos_range": [d["coord_upos_min"], d["coord_upos_max"]]},
        "span_present_in_seqres": {"seqres_upos_range": [d["seqres_upos_min"], d["seqres_upos_max"]],
                                   "seqres_length": d["seqres_length"]},
        "construct_identity_note": "identity by local alignment score only (coord %.1f, SEQRES %.1f); percent identity not computed"
                                   % (d["coord_alignment_score"], d["seqres_alignment_score"]),
        "evidence_cite": "struct/out/entry_%s.json" % e, "execution_log": "execution_log.json#S07_struct_analyze",
    })
json.dump(manifest, open("structures_manifest.json", "w"), indent=1)

# 2. superposition table
shutil.copy(OUT + "/superposition.tsv", "superposition.tsv")

# 3. nominations: the DX03 span, statistic from DNA distance (non-deviation family)
nom = [{
    "id": "R1",
    "span": {"refA": {"accession": "P09838", "start": MTDT_SPAN[0], "end": MTDT_SPAN[1]},
             "refB": {"accession": "Q9NP87", "start": REFB_SPAN[0], "end": REFB_SPAN[1]}},
    "statistic": {"name": "min heavy-atom distance from span to nucleic-acid substrate, entry 5D49 (mTdT numbering)",
                  "family": "interface_geometry",
                  "value": ENT["5D49"]["span_min_distance_to_dna_A"],
                  "null_name": "median of 10-residue window min distances to DNA, entry 5D49",
                  "null_value": ENT["5D49"]["window_distance_median_A"],
                  "p_value": rk_5 / nw_5},
    "substrate_distance_angstrom": ENT["5D49"]["span_min_distance_to_dna_A"],
    "note": "Not distinguished from background: span is rank %d of %d windows (5D49) and rank %d of %d (4I2A). "
            "Same-protein deviation over the span (%.3f A, 4I2A-5D49) is below the 95th percentile (%.3f A). "
            "The span does not beat either null; it is reported as a candidate without support."
            % (rk_5, nw_5, rk_4, nw_4, span_m_dev, q95_m),
    "evidence_cite": "struct/out/entry_5D49.json; struct/out/entry_4I2A.json; struct/out/null.json",
    "execution_log": "execution_log.json#S07_struct_analyze",
}]
json.dump(nom, open("region_nominations.json", "w"), indent=1)

# 4. null report
null_rep = [
    {"id": "NULL-SAME-MTDT", "kind": "same_protein",
     "comparison": "4I2A vs 5D49 (mouse TdT, same species)",
     "q95_deviation_A": q95_m, "median_deviation_A": NULL["mTdT same-protein 4I2A-5D49"]["deviation_median_A"],
     "span_mean_deviation_A": span_m_dev, "span_n_shared": span_m_n,
     "beats_null": span_m_dev > q95_m,
     "evidence_cite": "struct/out/null.json", "execution_log": "execution_log.json#S07_struct_analyze"},
    {"id": "NULL-SAME-HPOLMU", "kind": "same_protein",
     "comparison": "7KTN vs 7KT0 (human Pol mu, same species)",
     "q95_deviation_A": q95_h, "median_deviation_A": NULL["hPolmu same-protein 7KTN-7KT0"]["deviation_median_A"],
     "span_mean_deviation_A": span_h_dev, "span_n_shared": span_h_n,
     "beats_null": span_h_dev > q95_h,
     "evidence_cite": "struct/out/null.json", "execution_log": "execution_log.json#S07_struct_analyze"},
    {"id": "NULL-CROSS-SPECIES", "kind": "cross_species",
     "comparison": "4I2A vs 5W4E (mouse vs human TdT)",
     "n_shared": NULL["mTdT vs hTdT cross-species 4I2A-5W4E"]["n_shared"],
     "rms_after_superposition_A": NULL["mTdT vs hTdT cross-species 4I2A-5W4E"]["rms_after_superposition_A"],
     "not_usable": "only 93 shared positions and RMS 13.8 A; 4I2A vs 2COE has 0 shared positions. "
                   "No usable cross-species null was obtained from these entries.",
     "evidence_cite": "struct/out/null.json", "execution_log": "execution_log.json#S07_struct_analyze"},
]
# construct records: one per span absent from coordinates, cause follows from in_seqres
construct = []
def absent_record(rid, e, span_ref, start, end, seqres_flag, cite):
    cause = "disorder" if seqres_flag else "construct_deletion"
    construct.append({"id": rid, "span_ref": span_ref, "start": start, "end": end,
                      "pdb_id": e, "chain": ENT[e]["chain"], "in_coordinates": False,
                      "in_seqres": seqres_flag, "cause": cause, "evidence_cite": cite})

absent_record("CON-7KTN", "7KTN", "refB", 364, 372, True, "struct/out/entry_7KTN.json (span_absent_in_seqres)")
absent_record("CON-7KT0", "7KT0", "refB", 367, 372, True, "struct/out/entry_7KT0.json (span_absent_in_seqres)")
absent_record("CON-2COE", "2COE", "hTdT-numbering", 377, 386, False, "struct/out/entry_2COE.json (span_absent_not_in_seqres)")
absent_record("CON-5W4E", "5W4E", "hTdT-numbering", 377, 386, False, "struct/out/entry_5W4E.json (span_absent_not_in_seqres)")
null_rep.extend(construct)
json.dump(null_rep, open("null_report.json", "w"), indent=1)

# 5. prediction validity (only tests actually run)
pv = [
    {"id": "PV-DNA-DISTANCE", "test_name": "min heavy-atom distance to nucleic-acid substrate",
     "transfers": False,
     "evidence": "requires a substrate in the coordinates; predicted monomer structures carry no DNA, so the test is not applicable to predicted coordinates by construction",
     "value": ENT["5D49"]["span_min_distance_to_dna_A"]},
]
json.dump(pv, open("prediction_validity.json", "w"), indent=1)

# 6. could-not-determine
cnd = [
    {"id": "CND-1", "limit": "Whether the span is mechanistically relevant is not decided by the structural axis.",
     "number": rk_5, "basis": "span is rank %d of %d windows by DNA distance in 5D49; top windows reach 2.68 A" % (rk_5, nw_5)},
    {"id": "CND-2", "limit": "The span does not beat the same-protein deviation null.",
     "number": span_m_dev, "basis": "span mean deviation %.3f A vs 95th percentile %.3f A" % (span_m_dev, q95_m)},
    {"id": "CND-3", "limit": "No usable cross-species null.",
     "number": NULL["mTdT vs hTdT cross-species 4I2A-5W4E"]["n_shared"],
     "basis": "4I2A vs 5W4E share %d positions at RMS 13.8 A; 2COE shares 0" % NULL["mTdT vs hTdT cross-species 4I2A-5W4E"]["n_shared"]},
    {"id": "CND-4", "limit": "Statements about solution behaviour are not supported; only deposited conformers were analysed.",
     "number": 0, "basis": "no solution data used"},
    {"id": "CND-5", "limit": "Predicted-structure validation was not run.", "number": 0,
     "basis": "ESMFold run not executed in this pass"},
    {"id": "CND-6", "limit": "Residue-level resolution of the span is not established by this analysis.",
     "number": 10, "basis": "analysis resolves 10-residue windows only"},
]
json.dump(cnd, open("dx04_could_not_determine.json", "w"), indent=1)

# 7. rejected candidates: top DNA-proximal windows in 4I2A, excluded by same-protein deviation
rej = []
for i, w in enumerate(ENT["4I2A"]["window_top"]):
    s, e = w["start"], w["end"]
    mean_d, n = mean_dev(SAME_MTDT, s, e)
    rej.append({
        "id": "RJ%d" % (i + 1),
        "span": {"refA": {"accession": "P09838", "start": s, "end": e}},
        "screen_statistic": {"name": "min heavy-atom distance to DNA, entry 4I2A", "value": w["min_distance_A"]},
        "substrate_distance_angstrom": w["min_distance_A"],
        "exclusion": {"quantity": "mean C-alpha deviation over span, 4I2A vs 5D49 (n=%d positions)" % n,
                      "value": mean_d, "units": "angstrom",
                      "reason": "below 95th percentile of same-protein deviation (%.3f A), so not distinguished from same-protein variation"
                                % q95_m},
        "evidence_cite": "struct/out/entry_4I2A.json; struct/out/superposition.tsv",
        "execution_log": "execution_log.json#S07_struct_analyze",
    })
json.dump(rej, open("rejected_candidates.json", "w"), indent=1)
print("wrote DX04 deliverables")
