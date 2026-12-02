#!/usr/bin/env python3
"""Query the RCSB search API for PDB entries whose polymer entity maps to a given
UniProt accession. Prints entry ids and basic metadata."""
import json, sys, urllib.request

API = "https://search.rcsb.org/rcsbsearch/v2/query"

def search(acc):
    q = {
      "query": {"type": "group", "logical_operator": "and", "nodes": [
        {"type": "terminal", "service": "text",
         "parameters": {"attribute": "rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession",
                        "operator": "exact_match", "value": acc}},
        {"type": "terminal", "service": "text",
         "parameters": {"attribute": "rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_name",
                        "operator": "exact_match", "value": "UniProt"}}]},
      "return_type": "entry",
      "request_options": {"paginate": {"start": 0, "rows": 200}, "results_verbosity": "compact"}}
    req = urllib.request.Request(API, data=json.dumps(q).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as fh:
        return json.load(fh)

def main():
    out = {}
    for acc in sys.argv[1:]:
        try:
            r = search(acc)
            ids = r.get("result_set", [])
            out[acc] = ids
            print(f"{acc}\tn={len(ids)}\t{','.join(ids)}")
        except Exception as e:
            out[acc] = {"error": str(e)}
            print(f"{acc}\tERROR\t{e}")
    json.dump(out, open("dx04/rcsb_search.json", "w"), indent=1)

if __name__ == "__main__":
    main()
