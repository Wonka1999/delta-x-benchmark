#!/bin/bash
# Sequential pipeline (the runner appends to a shared log, so calls must not overlap).
set -u
cd "$(dirname "$0")/.."
PY=/home/hew/anaconda3/bin/python
HB=/home/hew/anaconda3/envs/bioflow_hmmer/bin/hmmbuild
K=30
ALN=runs/aln_auto.fasta
$PY -I scripts/runner.py --id E06_analyze_auto_colonly --purpose "runs/analysis_auto.json; runs/columns_auto.tsv (column null, primary alignment)" --vcmd "$PY -I --version" --seed 11 --in scripts/analyze.py --in runs/labels.tsv --in $ALN --out runs/analysis_auto.json --out runs/columns_auto.tsv -- $PY -I scripts/analyze.py $ALN auto
$PY -I scripts/runner.py --id E07_prof_inputs --purpose "runs/prof_auto/builds.tsv (profile inputs)" --vcmd "$PY -I --version" --seed 23 --in scripts/profile_inputs.py --in scripts/analyze.py --in runs/labels.tsv --in $ALN --out runs/prof_auto/builds.tsv -- $PY -I scripts/profile_inputs.py $ALN auto $K
n=0
while IFS=$'\t' read -r afa hmm; do
  n=$((n+1))
  $PY -I scripts/runner.py --id "E_hb_$(printf %03d $n)" --purpose "$hmm (profile_model method, analysis_auto.json#windows_profile)" --vcmd "$HB -h" --in "$afa" --out "$hmm" --stdout-to "runs/prof_auto/hb_$n.stdout.txt" -- $HB --amino --informat afa --cpu 4 "$hmm" "$afa" > /dev/null
done < runs/prof_auto/builds.tsv
$PY -I scripts/runner.py --id E08_profile_stat --purpose "runs/profile_auto.npz (profile_model statistic and null)" --vcmd "$PY -I --version" --in scripts/profile_stat.py --in scripts/analyze.py --in $ALN --out runs/profile_auto.npz --seed 23 -- $PY -I scripts/profile_stat.py $ALN auto $K
$PY -I scripts/runner.py --id E09_analyze_auto_prof --purpose "runs/analysis_auto.json (windows_column, windows_profile, granularity_report.json)" --vcmd "$PY -I --version" --seed 11 --in scripts/analyze.py --in runs/labels.tsv --in $ALN --in runs/profile_auto.npz --out runs/analysis_auto.json --out runs/columns_auto.tsv -- $PY -I scripts/analyze.py $ALN auto runs/profile_auto.npz
$PY -I scripts/runner.py --id E10_analyze_ft1 --purpose "runs/analysis_ft1.json; runs/columns_ft1.tsv (method_sensitivity.json)" --vcmd "$PY -I --version" --seed 11 --in scripts/analyze.py --in runs/labels.tsv --in runs/aln_ft1.fasta --out runs/analysis_ft1.json --out runs/columns_ft1.tsv -- $PY -I scripts/analyze.py runs/aln_ft1.fasta ft1
echo DONE
