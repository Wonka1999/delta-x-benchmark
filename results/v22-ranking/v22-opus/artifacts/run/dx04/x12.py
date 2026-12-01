import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
TM = "/home/hew/anaconda3/envs/bioflow_usalign/bin/TMalign"
pairs = [("pred_mTdT_P09838_132_510","4I27_A"),("pred_hPolmu_Q9NP87_132_494","4M04_A"),
         ("pred_mTdT_P09838_full","4I27_A"),("pred_hPolmu_Q9NP87_full","4M04_A"),
         ("pred_mTdT_P09838_132_510","4M04_A"),("pred_mTdT_P09838_full","4M04_A")]
for a,b in pairs:
    runner.run("F12_%s_%s"%(a,b), "prediction_validity.json / rejected_candidates.json (predicted vs experimental)",
      [TM, W+"/pdb/%s.pdb"%a, W+"/pdb/%s.pdb"%b, "-m", W+"/run/dx04/mat_%s_%s.txt"%(a,b)],
      "TMalign (USalign suite)", [W+"/pdb/%s.pdb"%a, W+"/pdb/%s.pdb"%b],
      [W+"/run/dx04/mat_%s_%s.txt"%(a,b)], stdout_to=W+"/run/dx04/tm_%s_%s.txt"%(a,b))
