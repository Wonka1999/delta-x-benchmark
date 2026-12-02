#!/bin/bash
# Sequential alignment runs (the runner appends to a shared log, so runs must not overlap).
set -u
cd "$(dirname "$0")/.."
PY=/home/hew/anaconda3/bin/python
M=/home/hew/anaconda3/envs/bioflow_mafft/bin/mafft
$PY -I scripts/runner.py --id E02_mafft_auto --purpose "runs/aln_auto.fasta (alignment_manifest.json)" --vcmd "$M --version" --in runs/joint.fasta --out runs/aln_auto.fasta --out runs/aln_auto.mafftlog --stdout-to runs/aln_auto.fasta -- $M --auto --thread 8 --log runs/aln_auto.mafftlog runs/joint.fasta
$PY -I scripts/runner.py --id E03_mafft_ft1 --purpose "runs/aln_ft1.fasta (method_sensitivity.json)" --vcmd "$M --version" --in runs/joint.fasta --out runs/aln_ft1.fasta --stdout-to runs/aln_ft1.fasta -- $M --retree 1 --maxiterate 0 --thread 8 runs/joint.fasta
echo DONE
