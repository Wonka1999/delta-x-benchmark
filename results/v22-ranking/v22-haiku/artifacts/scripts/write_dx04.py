#!/usr/bin/env python3
"""Write the DX04 JSON artifacts from the logged structural results (no hand-typed numbers).

Usage: python3 -I write_dx04.py PREP_DIR OUT_DIR REFS_FASTA ALN_FASTA
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import struct_analysis as sa  # noqa: E402  (same directory; interpreter run with -I, path added explicitly)

prep, out, refs_path, aln_path = sys.argv[1:5]
refs = sa.read_fasta(refs_path)
summ = json.load(open(os.path.join(out, "struct_summary.json")))
part = sa.partner_map(aln_path, "mTdT|P09838", "hPolmu|Q9NP87")
ents = {
    "4I2A": "mTdT|P09838", "4QZ9": "mTdT|P09838", "1JMS": "mTdT|P09838",
    "4LZG": "hPolmu|Q9NP87", "4YD1": "hPolmu|Q9NP87", "4YD2": "hPolmu|Q9NP87", "2IHM": "mPolmu|Q9JIW4",
}
res = {e: sa.load_residues(os.path.join(prep, e + ".residues.tsv")) for e in ents}
dna_A = {p: r["dna"] for p, r in res["4I2A"].items() if r["dna"] is not None}
all_win_min = []
for s in range(1, 511):
    vals = [dna_A.get(s + k) for k in range(sa.WINDOW)]
    if all(v is not None for v in vals):
        all_win_min.append((s, min(vals)))
mins = np.array([m for _, m in all_win_min])
null_med = float(np.median(mins))


def win_p(v):
    return float((mins <= v).sum() / len(mins))


# ---- candidate windows that pass both screens (deviation above same-protein null, inside shell)
rejected_c = [r for r in summ["rejected"] if r["reasons"]]
# candidates the screen picked (top-5 deviation windows) with no exclusion reason pass both screens
pass_list = [dict(r) for r in summ["rejected"] if not r["reasons"]]
for r in pass_list:
    r["end"] = r["end"]
    r["mean_dev"] = r["mean_dev"]
for c in pass_list:
    vals = [dna_A.get(c["start"] + k) for k in range(sa.WINDOW)]
    c["min_dna"] = min(v for v in vals if v is not None)
    c["p_interface"] = win_p(c["min_dna"])
    c["refB"] = [part.get(c["start"]), part.get(c["end"])]
best = sorted(pass_list, key=lambda c: (c["p_interface"], -c["mean_dev"]))[0]

nominations = [{
    "id": "NOM-DX04-1",
    "span": {
        "refA": {"accession": "P09838", "start": best["start"], "end": best["end"]},
        "refB": {"accession": "Q9NP87", "start": best["refB"][0], "end": best["refB"][1]},
    },
    "statistic": {
        "name": "minimum heavy-atom distance from window to 4I2A nucleic acid (A)",
        "family": "interface_geometry",
        "value": best["min_dna"],
        "null_name": "median over all measurable 19-residue windows of 4I2A of the window minimum distance (A)",
        "null_value": null_med,
        "p_value": best["p_interface"],
    },
    "substrate_distance_angstrom": best["min_dna"],
    "note": "Nominated on substrate proximity among windows already above the same-protein deviation null. "
            "Refb span is taken from the DX03 partner map; its Calpha coverage in Pol mu DNA structures is partial (see could_not_determine).",
    "execution_cite": "execution_log.json#struct_analysis_ok",
}]

rej = []
rej.append({
    "id": "REJ-DX03-SPAN",
    "span": {"refA": {"accession": "P09838", "start": 378, "end": 396},
             "refB": {"accession": "Q9NP87", "start": 363, "end": 381}},
    "screen_statistic": {"name": "window minimum distance to 4I2A nucleic acid (A)", "value": summ["span_min_dna_A"]},
    "substrate_distance_angstrom": summ["span_min_dna_A"],
    "exclusion": {"quantity": "empirical p: fraction of measurable 19-residue windows of 4I2A with minimum distance <= span minimum",
                  "value": summ["p_span_window_min_le_observed"], "units": "probability (not a distance)",
                  "reason": "Span is not closer to substrate than typical windows, so substrate proximity does not single it out."},
    "execution_cite": "execution_log.json#struct_analysis_ok",
})
for r in rejected_c:
    rej.append({
        "id": "REJ-%s-%d" % (r["pair"], r["start"]),
        "span": {"refA": {"accession": "P09838", "start": r["start"], "end": r["end"]},
                 "refB": {"accession": "Q9NP87", "start": part.get(r["start"]), "end": part.get(r["end"])}},
        "screen_statistic": {"name": "mean post-superposition Calpha deviation over window (A)", "value": r["mean_dev"]},
        "substrate_distance_angstrom": r["min_dna"],
        "exclusion": {"quantity": "window minimum distance to 4I2A nucleic acid", "value": r["min_dna"],
                      "units": "angstrom", "reason": "outside 10 A substrate shell declared in struct_analysis.py"},
        "execution_cite": "execution_log.json#struct_analysis_ok",
    })

# ---- null report: same-protein nulls + one record per absent span with SEQRES-based cause
null_recs = []
for key, val, name in (("mTdT", summ["same_protein_null95_mTdT"], "same-protein mTdT 95th percentile window deviation (A)"),
                       ("hPolmu", summ["same_protein_null95_hPolmu"], "same-protein hPolmu 95th percentile window deviation (A)"),
                       ("species", summ["species_null95_polmu"], "mouse vs human Pol mu 95th percentile window deviation (A)")):
    null_recs.append({"id": "NULL-SAME-%s" % key, "kind": "same_protein_or_species_null", "name": name,
                      "value": val, "n_windows": summ["null_window_counts"][key],
                      "execution_cite": "execution_log.json#struct_analysis_ok"})
null_recs.append({"id": "NULL-APO-HOLO-SPAN", "kind": "same_protein_apo_vs_holo_at_span",
                  "name": "mean Calpha deviation 378-396, apo 1JMS vs DNA-bound 4I2A (A)",
                  "value": summ["span_apo_vs_holo_dev_mean"], "n_residues": summ["span_apo_vs_holo_dev_n"],
                  "execution_cite": "execution_log.json#struct_analysis_ok"})


def absent_runs(entry, ref_name):
    L = len(refs[ref_name])
    tab = res[entry]
    runs = []
    cur = None
    for p in range(1, L + 1):
        r = tab.get(p)
        if r is None:
            state = ("absent", False)  # not in SEQRES at all -> construct
        elif not r["in_coords"]:
            state = ("absent", True)   # in SEQRES, no coordinates -> disorder
        else:
            state = None
        if state is None:
            if cur:
                runs.append(cur)
            cur = None
            continue
        if cur and cur["in_seqres"] == state[1] and cur["end"] == p - 1:
            cur["end"] = p
        else:
            if cur:
                runs.append(cur)
            cur = {"start": p, "end": p, "in_seqres": state[1]}
    if cur:
        runs.append(cur)
    return runs


absent_recs = []
for e in ("4I2A", "4QZ9", "1JMS", "4LZG", "4YD1", "4YD2", "2IHM"):
    ref = ents[e]
    for run in absent_runs(e, ref):
        absent_recs.append({
            "id": "ABS-%s-%s-%d-%d" % (e, ref.split("|")[0], run["start"], run["end"]),
            "span_ref": ref.split("|")[0], "start": run["start"], "end": run["end"],
            "pdb_id": e, "chain": "A", "in_coordinates": False, "in_seqres": run["in_seqres"],
            "cause": "disorder" if run["in_seqres"] else "construct_deletion",
            "evidence_cite": "execution_log.json#prep_%s" % e,
        })

# ---- could-not-determine (numbers from the logged run)
cnd = [
    {"id": "CND-1", "statement": "Substrate proximity does not single out the DX03 span: its closest approach to the 4I2A nucleic acid is not closer than typical 19-residue windows.",
     "number": {"span_min_dna_A": summ["span_min_dna_A"], "window_median_min_dna_A": null_med,
                "empirical_p": summ["p_span_window_min_le_observed"]},
     "cite": "execution_log.json#struct_analysis_ok"},
    {"id": "CND-2", "statement": "Cross-subfamily deviation cannot be measured across most of the DX03 hPolmu span in the DNA-bound Pol mu structures: those residues are disordered.",
     "number": {"partner_span_length": summ["partner_span_length"],
                "partner_span_measurable_ca_counts": summ["partner_span_measurable_ca_counts"]},
     "cite": "execution_log.json#prep_4LZG"},
    {"id": "CND-3", "statement": "Same-protein variation is large: window deviations between structures of the same protein reach the reported 95th percentiles, so only deviation well above them is a difference.",
     "number": {"mTdT_null95_A": summ["same_protein_null95_mTdT"], "hPolmu_null95_A": summ["same_protein_null95_hPolmu"]},
     "cite": "execution_log.json#struct_analysis_ok"},
    {"id": "CND-4", "statement": "Predicted structures were not analysed in this run, so no statement about transfer to predicted coordinates is made from data.",
     "number": {"predicted_structures_analysed": 0}, "cite": None},
    {"id": "CND-5", "statement": "Deposited conformers only: the analysis describes crystal/NMR conformers, not molecular behaviour in solution, and gives no direction of change (acquired or lost) and no outgroup-based reconstruction.",
     "number": {"reconstructions_run": 0}, "cite": None},
]

write = lambda name, obj: json.dump(obj, open(os.path.join(out, name), "w"), indent=1) or open(os.path.join(out, name), "a").write("\n")
write("region_nominations.json", nominations)
write("rejected_candidates.json", rej)
write("null_report.json", null_recs + absent_recs)
write("dx04_could_not_determine.json", cnd)
print(json.dumps({"nominated": best["start"], "nominated_end": best["end"], "min_dna": best["min_dna"],
                  "p": best["p_interface"], "rejected_n": len(rej), "absent_records": len(absent_recs)}))
