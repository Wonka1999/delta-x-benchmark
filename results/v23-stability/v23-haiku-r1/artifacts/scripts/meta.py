#!/usr/bin/env python3
"""Fetch resolution and method for candidate entries and choose a set to download.

Usage: python3 -I scripts/meta.py DISCOVERY_JSON OUT_JSON
Selection: per accession, the two DNA-containing entries with the best (lowest) combined
resolution; for the human TdT pair, both entries (the only ones deposited). Only structural
metadata is read.
"""
import json
import sys
import urllib.request

ENTRY = "https://data.rcsb.org/rest/v1/core/entry/%s"


def fetch(entry_id):
    with urllib.request.urlopen(ENTRY % entry_id, timeout=60) as resp:
        body = json.loads(resp.read().decode())
    info = body.get("rcsb_entry_info", {})
    res = info.get("resolution_combined") or [None]
    methods = [m.get("method") for m in body.get("exptl", [])]
    return {"id": entry_id, "resolution_A": res[0], "methods": methods,
            "polymer_entity_count": info.get("polymer_entity_count"),
            "dna_entity_count": info.get("polymer_entity_count_DNA")}


def main():
    disc = json.load(open(sys.argv[1]))
    meta = {}
    cand = {}
    for label, rec in disc.items():
        ids = sorted(set(rec["all_entries"]) | set(rec["dna_entries"]))
        for i in ids:
            if i not in meta:
                meta[i] = fetch(i)
        cand[label] = rec
    chosen = {}
    for label, rec in cand.items():
        if label == "hTdT":
            chosen[label] = sorted(rec["all_entries"])
            continue
        dna = sorted(rec["dna_entries"], key=lambda i: (meta[i]["resolution_A"] is None,
                                                        meta[i]["resolution_A"] or 0))
        chosen[label] = dna[:2]
    json.dump({"metadata": meta, "chosen": chosen}, open(sys.argv[2], "w"), indent=1)
    print(json.dumps(chosen))


if __name__ == "__main__":
    main()
