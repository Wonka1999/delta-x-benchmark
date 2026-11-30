#!/usr/bin/env python3
"""Fetch RCSB REST metadata (entry + polymer entities) for a list of PDB IDs.

Usage: python3 -I fetch_meta.py IDS_FILE OUT_DIR
Writes OUT_DIR/<ID>.entry.json and OUT_DIR/<ID>.entities.json; prints a TSV summary to stdout.
"""
import json
import os
import sys
import urllib.request

BASE = "https://data.rcsb.org/rest/v1/core"


def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.loads(r.read().decode())


def main():
    ids_file, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    ids = [x.strip() for x in open(ids_file) if x.strip()]
    print("id\tresolution\tn_nucleic_entities\tn_polymer_entities\tentity_summary")
    for pid in ids:
        try:
            e = get("%s/entry/%s" % (BASE, pid))
        except Exception as exc:  # noqa: BLE001
            print("%s\tERROR\t%s" % (pid, exc))
            continue
        json.dump(e, open(os.path.join(out, pid + ".entry.json"), "w"), indent=1)
        res = (e.get("rcsb_entry_info", {}).get("resolution_combined") or [None])[0]
        n_na = e.get("rcsb_entry_info", {}).get("polymer_entity_count_nucleic_acid")
        n_poly = e.get("rcsb_entry_info", {}).get("polymer_entity_count")
        ents = []
        for k in range(1, (n_poly or 0) + 1):
            try:
                pe = get("%s/polymer_entity/%s/%d" % (BASE, pid, k))
            except Exception as exc:  # noqa: BLE001
                ents.append("%d:ERR" % k)
                continue
            json.dump(pe, open(os.path.join(out, "%s.entity%d.json" % (pid, k)), "w"), indent=1)
            typ = pe.get("entity_poly", {}).get("rcsb_entity_polymer_type")
            org = ",".join(o.get("ncbi_scientific_name", "?") for o in pe.get("rcsb_entity_source_organism", []) or [])
            up = ",".join(r.get("database_accession", "") for r in pe.get("rcsb_polymer_entity_align", []) or []
                          if r.get("database_name") == "UniProt")
            strands = pe.get("rcsb_polymer_entity_container_identifiers", {}).get("auth_asym_ids", [])
            ents.append("%d:%s:%s:%s:%s" % (k, typ, org, up, "/".join(strands)))
        print("%s\t%s\t%s\t%s\t%s" % (pid, res, n_na, n_poly, " | ".join(ents)))


if __name__ == "__main__":
    main()
