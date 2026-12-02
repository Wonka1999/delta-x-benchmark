#!/bin/bash
a=$1; b=$2; fa=$3; fb=$4
python3 scripts/runlog.py tm_${a}_${b} "prediction_validity.json" "TM-align (Version 20240303)" none "$fa,$fb" "tm/${a}_${b}.mat" -- /home/hew/anaconda3/envs/bioflow_usalign/bin/TMalign $fa $fb -m tm/${a}_${b}.mat > /dev/null
