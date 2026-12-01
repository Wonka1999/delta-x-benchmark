import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
runner.run("F11","rejected_candidates.json / prediction_validity.json (full-length ESMFold)",
  ["/home/hew/anaconda3/envs/bioflow_esm/bin/python", W+"/run/dx04/q10_esmfold_full.py"],
  "torch 2.1.2+cu121, transformers 4.44.2, facebook/esmfold_v1",
  [W+"/run/dx04/q10_esmfold_full.py", W+"/data/refs.fasta"],
  [W+"/pdb/pred_mTdT_P09838_full.pdb", W+"/pdb/pred_hPolmu_Q9NP87_full.pdb"], seed=20261130)
