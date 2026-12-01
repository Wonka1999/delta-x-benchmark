"""RCSB search: all PDB entries whose polymer entities map to the two UniProt references."""
import json, sys, urllib.request
URL = "https://search.rcsb.org/rcsbsearch/v2/query"
def q(acc):
    body = {"query": {"type": "group", "logical_operator": "and", "nodes": [
        {"type": "terminal", "service": "text",
         "parameters": {"attribute": "rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession",
                        "operator": "exact_match", "value": acc}},
        {"type": "terminal", "service": "text",
         "parameters": {"attribute": "rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_name",
                        "operator": "exact_match", "value": "UniProt"}}]},
        "return_type": "polymer_entity",
        "request_options": {"paginate": {"start": 0, "rows": 200}, "results_verbosity": "compact"}}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)
out = {}
for acc in sys.argv[1:]:
    try:
        d = q(acc)
        ids = d.get("result_set", [])
        out[acc] = ids
        print("%s: %d polymer entities" % (acc, len(ids)))
        print("   ", " ".join(ids))
    except Exception as e:
        out[acc] = {"error": str(e)}
        print("%s: ERROR %s" % (acc, e))
json.dump(out, open("run/dx04/search_hits.json", "w"), indent=1)
