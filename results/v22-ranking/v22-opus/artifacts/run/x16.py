import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
runner.run("E19","segment_properties.json",
  ["/home/hew/anaconda3/bin/python", W+"/run/s09_props.py"],"Python 3.11.7 / numpy 1.26.4 / scipy 1.15.0",
  [W+"/run/s09_props.py", W+"/run/aln_auto.fasta", W+"/run/anchored.json"],
  [W+"/run/props.json"], seed=20261130)
