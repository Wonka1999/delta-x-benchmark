#!/usr/bin/env python3
"""Find experimental entries for each UniProt accession via the RCSB search API.

Usage: python3 -I scripts/discover.py OUT_JSON
Two queries per accession: (a) all entries carrying the accession; (b) the subset that also
has at least one DNA polymer entity (rcsb_entry_info.polymer_entity_count_DNA > 0). Only
structural metadata is used; entry titles are not read.
"""
import json
import sys
import urllib.request

SEARCH = "https://search.rcsb.org/rcsbsearch/v2/query"
ACCESSIONS = {"mTdT": "P09838", "hTdT": "P04053", "hPolmu": "Q9NP87"}
ACC_ATTR = "rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession"


def search(nodes):
    query = {
        "query": {"type": "group", "logical_operator": "and", "nodes": nodes},
        "return_type": "entry",
        "request_options": {"paginate": {"start": 0, "rows": 500}},
    }
    req = urllib.request.Request(SEARCH, data=json.dumps(query).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode()
            status = resp.status
    except urllib.error.HTTPError as err:
        print("HTTP %d: %s" % (err.code, err.read().decode()[:300]))
        raise
    if status == 204 or not raw.strip():
        return [], 0
    body = json.loads(raw)
    return [hit["identifier"] for hit in body.get("result_set", [])], body.get("total_count")


def main():
    out = {}
    for label, acc in ACCESSIONS.items():
        acc_node = {"type": "terminal", "service": "text",
                    "parameters": {"attribute": ACC_ATTR, "operator": "exact_match", "value": acc}}
        dna_node = {"type": "terminal", "service": "text",
                    "parameters": {"attribute": "rcsb_entry_info.polymer_entity_count_DNA",
                                   "operator": "greater", "value": 0}}
        all_ids, n_all = search([acc_node])
        dna_ids, n_dna = search([acc_node, dna_node])
        out[label] = {"uniprot": acc, "all_entries": sorted(all_ids), "n_all": n_all,
                      "dna_entries": sorted(dna_ids), "n_dna": n_dna}
    json.dump(out, open(sys.argv[1], "w"), indent=1)
    print(json.dumps({k: [v["n_all"], v["n_dna"]] for k, v in out.items()}))


if __name__ == "__main__":
    main()
