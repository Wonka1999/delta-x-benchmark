import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
runner.run("E18","segment_properties.json / granularity_report.json (anchored length + separability)",
  ["/home/hew/anaconda3/bin/python", W+"/run/s08_anchored.py"],"Python 3.11.7 / numpy 1.26.4 / scipy 1.15.0",
  [W+"/run/s08_anchored.py", W+"/run/aln_auto.fasta", W+"/run/final.json"],
  [W+"/run/anchored.json"], seed=20261130)
