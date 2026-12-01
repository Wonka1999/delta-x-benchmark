"""Entry-level metadata for a candidate list: title, method, resolution, entity types."""
import json, sys, urllib.request
def get(u):
    with urllib.request.urlopen(u, timeout=60) as r:
        return json.load(r)
out = {}
for pid in sys.argv[1:]:
    try:
        e = get("https://data.rcsb.org/rest/v1/core/entry/%s" % pid)
        ents = e["rcsb_entry_container_identifiers"].get("polymer_entity_ids", [])
        info = {"title": e["struct"]["title"],
                "method": e["rcsb_entry_info"].get("experimental_method"),
                "resolution": (e["rcsb_entry_info"].get("resolution_combined") or [None])[0],
                "polymer_types": e["rcsb_entry_info"].get("selected_polymer_entity_types"),
                "entities": []}
        for eid in ents:
            pe = get("https://data.rcsb.org/rest/v1/core/polymer_entity/%s/%s" % (pid, eid))
            ids = pe["rcsb_polymer_entity_container_identifiers"]
            acc = (ids.get("reference_sequence_identifiers") or [{}])[0].get("database_accession")
            info["entities"].append({
                "entity_id": eid,
                "type": pe["entity_poly"]["rcsb_entity_polymer_type"],
                "chains": ids.get("auth_asym_ids"),
                "uniprot": acc,
                "length": pe["entity_poly"].get("rcsb_sample_sequence_length"),
                "name": (pe.get("rcsb_polymer_entity") or {}).get("pdbx_description")})
        out[pid] = info
        print("%s  %-10s %-6s res=%s  %s" % (pid, info["method"][:10], info["polymer_types"][:6] if info["polymer_types"] else "-", info["resolution"], info["title"][:95]))
        for en in info["entities"]:
            print("      ent%s %-18s chains=%s len=%s uniprot=%s  %s" % (
                en["entity_id"], en["type"], en["chains"], en["length"], en["uniprot"], (en["name"] or "")[:50]))
    except Exception as ex:
        out[pid] = {"error": str(ex)}
        print("%s ERROR %s" % (pid, ex))
json.dump(out, open("run/dx04/meta.json", "w"), indent=1)
