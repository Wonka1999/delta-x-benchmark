#!/usr/bin/env python3
"""Compare the cross-subfamily refA->refB mapping between two alignments.

Usage: python3 -I scripts/compare_maps.py COLUMNS_A COLUMNS_B OUT_JSON
A reference-A position is unstable when its paired refB position differs between the two
alignments, or when it is scored in only one of them. Columns are the scorable-column tables
written by analyze.py (column_scores format).
"""
import json
import sys


def load(path):
    pairs = {}
    for line in open(path).read().splitlines()[1:]:
        f = line.split("\t")
        pairs[int(f[1])] = int(f[2])
    return pairs


def main():
    a, b, out = load(sys.argv[1]), load(sys.argv[2]), sys.argv[3]
    all_pos = sorted(set(a) | set(b))
    unstable = [p for p in all_pos if a.get(p) != b.get(p)]
    shared = [p for p in all_pos if p in a and p in b]
    json.dump({"n_positions_union": len(all_pos), "n_positions_shared": len(shared),
               "n_unstable": len(unstable), "unstable_positions_refA": unstable,
               "inputs": [sys.argv[1], sys.argv[2]]}, open(out, "w"), indent=1)
    print(json.dumps({"n_union": len(all_pos), "n_unstable": len(unstable)}))


if __name__ == "__main__":
    main()
