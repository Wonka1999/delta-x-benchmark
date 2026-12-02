import json, sys, urllib.request
entries = {}
for acc in ["P04053", "P09838", "Q9NP87", "Q9JIW4"]:
    d = json.load(open(f"logs/S_{acc}.stdout"))
    for pe in d["polymer_entities"]:
        entries.setdefault(pe.split("_")[0], set()).add(acc)
out = []
for eid in sorted(entries):
    try:
        with urllib.request.urlopen(f"https://data.rcsb.org/rest/v1/core/entry/{eid}", timeout=60) as r:
            e = json.load(r)
        info = e.get("rcsb_entry_info", {})
        out.append({"entry": eid, "uniprot_hits": sorted(entries[eid]),
                    "method": (e.get("exptl") or [{}])[0].get("method"),
                    "resolution_A": info.get("resolution_combined", [None])[0],
                    "polymer_entity_count": info.get("polymer_entity_count"),
                    "dna_entity_count": info.get("polymer_entity_count_DNA"),
                    "rna_entity_count": info.get("polymer_entity_count_RNA"),
                    "deposited_chains": info.get("deposited_polymer_monomer_count")})
    except Exception as ex:
        out.append({"entry": eid, "error": str(ex)})
json.dump(out, open("entry_metadata.json", "w"), indent=1)
print(len(out), "entries;", sum(1 for x in out if x.get("dna_entity_count")), "with DNA")
