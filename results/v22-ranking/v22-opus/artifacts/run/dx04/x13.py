import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
runner.run("F13","prediction_validity.json / rejected_candidates.json (occlusion screen on predicted coordinates)",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx04/q11_pred_occ.py"],
  "Python 3.11.7 / numpy 1.26.4",
  [W+"/run/dx04/q11_pred_occ.py", W+"/pdb/pred_mTdT_P09838_full.pdb", W+"/pdb/pred_mTdT_P09838_132_510.pdb", W+"/pdb/4M04_na.pdb"],
  [W+"/run/dx04/pred_occ.json"])
