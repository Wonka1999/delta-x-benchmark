#!/usr/bin/env python3
"""Fetch RCSB entry metadata: title, method, resolution, polymer entity types."""
import json, sys, urllib.request, time

def get(url):
    with urllib.request.urlopen(url, timeout=60) as fh:
        return json.load(fh)

def main():
    out = {}
    for pid in sys.argv[1:]:
        try:
            e = get(f"https://data.rcsb.org/rest/v1/core/entry/{pid}")
            n = e["rcsb_entry_info"]["polymer_entity_count"]
            ents = []
            for i in range(1, n + 1):
                try:
                    pe = get(f"https://data.rcsb.org/rest/v1/core/polymer_entity/{pid}/{i}")
                    ents.append({
                        "entity_id": str(i),
                        "type": pe["entity_poly"]["rcsb_entity_polymer_type"],
                        "len": pe["entity_poly"].get("rcsb_sample_sequence_length"),
                        "chains": pe["rcsb_polymer_entity_container_identifiers"].get("auth_asym_ids"),
                        "uniprot": [r.get("database_accession") for r in
                                    pe["rcsb_polymer_entity_container_identifiers"].get(
                                        "reference_sequence_identifiers", []) or []],
                        "desc": pe.get("rcsb_polymer_entity", {}).get("pdbx_description")})
                except Exception as ex:
                    ents.append({"entity_id": str(i), "error": str(ex)})
            rec = {"id": pid, "title": e["struct"]["title"],
                   "method": e["exptl"][0]["method"],
                   "resolution": (e.get("rcsb_entry_info", {}).get("resolution_combined") or [None])[0],
                   "na_count": e["rcsb_entry_info"].get("polymer_entity_count_nucleic_acid", 0),
                   "entities": ents}
            out[pid] = rec
            na = rec["na_count"]
            print(f"{pid}\tres={rec['resolution']}\tNA_entities={na}\t{rec['title'][:95]}")
            time.sleep(0.05)
        except Exception as ex:
            out[pid] = {"error": str(ex)}
            print(f"{pid}\tERROR\t{ex}")
    json.dump(out, open(sys.argv[0].replace('scripts/rcsb_meta.py','dx04/rcsb_meta.json') if False else "dx04/rcsb_meta.json", "w"), indent=1)

if __name__ == "__main__":
    main()
