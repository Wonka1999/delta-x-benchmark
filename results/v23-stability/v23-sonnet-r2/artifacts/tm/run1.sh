#!/bin/bash
c=$1; a=$2; b=$3
python3 scripts/runlog.py tm_${a}_${b} "superposition.tsv" "TM-align (Version 20240303)" none "data/pdbA/${a}_A.pdb,data/pdbA/${b}_A.pdb" "tm/${a}_${b}.mat" -- /home/hew/anaconda3/envs/bioflow_usalign/bin/TMalign data/pdbA/${a}_A.pdb data/pdbA/${b}_A.pdb -m tm/${a}_${b}.mat > /dev/null
