import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
runner.run("F10","prediction_validity.json (ESMFold predictions via transformers EsmForProteinFolding)",
  ["/home/hew/anaconda3/envs/bioflow_esm/bin/python", W+"/run/dx04/q09_esmfold.py"],
  "torch 2.1.2+cu121, transformers 4.44.2, facebook/esmfold_v1 (CUDA available)",
  [W+"/run/dx04/q09_esmfold.py", W+"/data/refs.fasta"],
  [W+"/pdb/pred_mTdT_P09838_132_510.pdb", W+"/pdb/pred_hPolmu_Q9NP87_132_494.pdb"],
  seed=20261130)
