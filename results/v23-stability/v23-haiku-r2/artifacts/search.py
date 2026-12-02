import json, sys, urllib.request
acc = sys.argv[1]
q = {"query": {"type": "terminal", "service": "text",
     "parameters": {"attribute": "rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession",
                    "operator": "exact_match", "value": acc}},
     "return_type": "polymer_entity", "request_options": {"paginate": {"start": 0, "rows": 200}}}
req = urllib.request.Request("https://search.rcsb.org/rcsbsearch/v2/query", data=json.dumps(q).encode(),
                             headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=60) as r:
    res = json.load(r)
ids = [x["identifier"] for x in res.get("result_set", [])]
print(json.dumps({"accession": acc, "count": res.get("total_count"), "polymer_entities": ids}))
