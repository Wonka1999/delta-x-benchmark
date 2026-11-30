import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
runner.run("E13","nominated_regions.json (profile_model statistic)",
  ["/home/hew/anaconda3/bin/python", W+"/run/s05_hmm_stat.py"],"Python 3.11.7 / numpy 1.26.4",
  [W+"/run/s05_hmm_stat.py", W+"/run/B_on_A.afa", W+"/run/A_sub.afa"],
  [W+"/run/hmm_stat.json"])
