import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
runner.run("F08","null_report.json / region_nominations.json (nulls, disorder, SEQRES)",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx04/q08_nulls.py"],
  "Python 3.11.7 / numpy 1.26.4",
  [W+"/run/dx04/q08_nulls.py", W+"/run/dx04/analysis.json", W+"/superposition.tsv"],
  [W+"/run/dx04/nulls.json"])
