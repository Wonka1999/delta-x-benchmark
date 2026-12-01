import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
runner.run("F14","null_report.json (missing spans with SEQRES status)",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx04/q12_missing.py"],
  "Python 3.11.7",
  [W+"/run/dx04/q12_missing.py", W+"/run/dx04/cif.py"],
  [W+"/run/dx04/missing.json"])
