#!/usr/bin/env python3
"""Find PDB entries by UniProt accession via the RCSB Search API (POST).

Writes analysis4/rcsb_hits.json: {accession: [entry_id, ...]} and the raw response per accession.
usage: search_rcsb.py OUT_JSON ACCESSION [ACCESSION ...]
"""
import json
import sys
import urllib.request

API = "https://search.rcsb.org/rcsbsearch/v2/query"


def query(acc):
    body = {
        "query": {
            "type": "terminal",
            "service": "text",
            "parameters": {
                "attribute": "rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession",
                "operator": "exact_match",
                "value": acc,
            },
        },
        "request_options": {"paginate": {"start": 0, "rows": 200}},
        "return_type": "entry",
    }
    req = urllib.request.Request(API, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read().decode()
    if not raw.strip():
        return {"total_count": 0, "result_set": []}
    return json.loads(raw)


def main():
    out_path, accs = sys.argv[1], sys.argv[2:]
    result = {}
    for acc in accs:
        resp = query(acc)
        ids = [h["identifier"] for h in resp.get("result_set", [])]
        result[acc] = {"total_count": resp.get("total_count"), "entry_ids": ids}
        print(f"{acc}\ttotal={resp.get('total_count')}\t{' '.join(ids)}")
    with open(out_path, "w") as fh:
        json.dump(result, fh, indent=2)


if __name__ == "__main__":
    main()
