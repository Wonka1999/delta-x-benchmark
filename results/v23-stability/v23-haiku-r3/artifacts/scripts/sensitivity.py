#!/usr/bin/env python3
"""Cross-subfamily mapping of reference positions under two alignments.

For every mTdT (RA_mTdT) residue, record the hPolmu (RB_hPolmu) residue index sharing its
alignment column (NA if gap). A refA position is unstable if this partner differs between the
two alignments. Writes analysis/mapping_sensitivity.tsv and analysis/sensitivity_summary.json.
usage: sensitivity.py PRIMARY_FASTA SECONDARY_FASTA
"""
import json
import sys


def read_aln(path):
    recs, name, seq = {}, None, []
    with open(path) as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith(">"):
                if name is not None:
                    recs[name] = "".join(seq).upper()
                name, seq = line[1:], []
            elif line:
                seq.append(line.strip())
    if name is not None:
        recs[name] = "".join(seq).upper()
    return recs


def partner_map(recs):
    ra, rb = recs["RA_mTdT"], recs["RB_hPolmu"]
    pa = {}
    count_b = 0
    cols_b = {}
    for j, ch in enumerate(rb):
        if ch != "-":
            count_b += 1
            cols_b[j] = count_b
    count_a = 0
    for j, ch in enumerate(ra):
        if ch != "-":
            count_a += 1
            pa[count_a] = cols_b.get(j, "NA")
    return pa


def main():
    p_path, s_path = sys.argv[1], sys.argv[2]
    pm = partner_map(read_aln(p_path))
    sm = partner_map(read_aln(s_path))
    changed = []
    with open("analysis/mapping_sensitivity.tsv", "w") as fh:
        fh.write("refA_pos\tpartner_refB_primary\tpartner_refB_secondary\tchanged\n")
        for pos in sorted(pm):
            c = pm[pos] != sm[pos]
            if c:
                changed.append(pos)
            fh.write(f"{pos}\t{pm[pos]}\t{sm[pos]}\t{'yes' if c else 'no'}\n")
    summary = {
        "n_refA_positions": len(pm),
        "n_unstable": len(changed),
        "unstable_positions_refA": changed,
        "algorithms": [
            "primary: MAFFT FFT-NS-i (--retree 2 --maxiterate 2, selected strategy FFT-NS-i)",
            "secondary: MAFFT FFT-NS-1 (--retree 1 --maxiterate 0, selected strategy FFT-NS-1)",
        ],
    }
    with open("analysis/sensitivity_summary.json", "w") as fh:
        json.dump(summary, fh, indent=2)
    print(json.dumps({k: v for k, v in summary.items() if k != "unstable_positions_refA"}, indent=2))


if __name__ == "__main__":
    main()
