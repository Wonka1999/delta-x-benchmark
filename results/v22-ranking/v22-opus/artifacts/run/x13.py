import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
runner.run("E16","nominated_regions.json (profile_model composition statistic)",
  ["/home/hew/anaconda3/bin/python", W+"/run/s06_hmm_emit.py"],"Python 3.11.7 / numpy 1.26.4",
  [W+"/run/s06_hmm_emit.py", W+"/run/A.hmm", W+"/run/B_on_A.afa", W+"/run/hmm_stat.json"],
  [W+"/run/hmm_emit.json"], seed=20261130)
