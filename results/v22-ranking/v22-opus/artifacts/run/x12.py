import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
runner.run("E15","nominated_regions.json (profile_model statistic, coordinate-mapped)",
  ["/home/hew/anaconda3/bin/python", W+"/run/s05_hmm_stat.py"],"Python 3.11.7 / numpy 1.26.4",
  [W+"/run/s05_hmm_stat.py", W+"/run/B_on_A.afa", W+"/run/refAB_on_A.afa"],
  [W+"/run/hmm_stat.json", W+"/run/hmm_targets.json"], seed=20261130)
