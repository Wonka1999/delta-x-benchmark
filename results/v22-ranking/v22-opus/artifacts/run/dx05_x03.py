import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
runner.run("G03","synthesis.json (resolve TSV row citations)",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx05_cites.py"],"Python 3.11.7",
  [W+"/run/dx05_cites.py", W+"/column_scores.tsv", W+"/superposition.tsv"], [])
