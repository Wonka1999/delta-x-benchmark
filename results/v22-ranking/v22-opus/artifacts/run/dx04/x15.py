import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
runner.run("F15","null_report.json (direct SEQRES length per entity)",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx04/q13_seqres_direct.py"],
  "Python 3.11.7",
  [W+"/run/dx04/q13_seqres_direct.py", W+"/run/dx04/missing.json"],
  [W+"/run/dx04/seqres_direct.json"])
