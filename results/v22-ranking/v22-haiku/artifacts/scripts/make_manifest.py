#!/usr/bin/env python3
"""Write alignment_manifest.json from the two retained MAFFT alignments and their retained stderr.

Usage: python3 -I make_manifest.py OUT_JSON
Each record reports the strategy line MAFFT printed to stderr (algorithm actually selected),
the column count read from the alignment, and the SHA-256 of the alignment bytes.
"""
import hashlib
import json
import sys

ALIGNMENTS = [
    {"id": "aln01_mafft_auto", "file": "run/aln_auto.fa", "stderr": "run/logs/aln01_mafft_auto.stderr.txt",
     "command": "mafft --auto --thread 4 run/joint_raw.fa", "input": "run/joint_raw.fa",
     "log_id": "aln01_mafft_auto",
     "note": "Joint alignment of TDT (322), POLM (165) and all 7 refs.fasta sequences."},
    {"id": "aln02_mafft_fftns1", "file": "run/aln_fftns1.fa", "stderr": "run/logs/aln02_mafft_fftns1.stderr.txt",
     "command": "mafft --retree 1 --maxiterate 0 --thread 4 run/joint_raw.fa", "input": "run/joint_raw.fa",
     "log_id": "aln02_mafft_fftns1",
     "note": "Same input, progressive FFT-NS-1 with no iterative refinement; used for method sensitivity."},
]


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def strategy(stderr_path):
    lines = open(stderr_path).read().splitlines()
    for i, ln in enumerate(lines):
        if ln.strip().startswith("Strategy:") and i + 1 < len(lines):
            return lines[i + 1].strip()
    return None


def columns(path):
    width = None
    with open(path) as fh:
        for line in fh:
            if line.startswith(">"):
                continue
            s = line.strip()
            if s:
                width = (width or 0) + len(s)
                break
    # width of the first aligned row, read from the first sequence line block
    first = None
    with open(path) as fh:
        cur = ""
        for line in fh:
            if line.startswith(">"):
                if cur:
                    first = len(cur)
                    break
                continue
            cur += line.strip()
    return first


def main():
    out = sys.argv[1]
    recs = []
    for a in ALIGNMENTS:
        recs.append({
            "id": a["id"],
            "input_file": a["input"],
            "exact_command": a["command"],
            "algorithm_selected": strategy(a["stderr"]),
            "column_count": columns(a["file"]),
            "alignment_file": a["file"],
            "alignment_sha256": sha256(a["file"]),
            "execution_cite": "execution_log.json#%s" % a["log_id"],
            "note": a["note"],
        })
    with open(out, "w") as fh:
        json.dump(recs, fh, indent=1)
        fh.write("\n")
    print(json.dumps([{"id": r["id"], "algorithm_selected": r["algorithm_selected"],
                       "column_count": r["column_count"]} for r in recs]))


if __name__ == "__main__":
    main()
