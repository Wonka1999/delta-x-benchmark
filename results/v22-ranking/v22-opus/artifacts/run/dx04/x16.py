import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
runner.run("F16","null_report.json",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx04/q14_write_null.py"],
  "Python 3.11.7",
  [W+"/run/dx04/q14_write_null.py", W+"/run/dx04/seqres_direct.json", W+"/run/dx04/nulls.json", W+"/run/dx04/analysis.json"],
  [W+"/null_report.json"])
