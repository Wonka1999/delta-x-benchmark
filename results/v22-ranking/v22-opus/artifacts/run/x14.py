import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
runner.run("E17","nominated_regions.json / granularity_report.json / segment_properties.json / method_sensitivity.json",
  ["/home/hew/anaconda3/bin/python", W+"/run/s07_final.py"],"Python 3.11.7 / numpy 1.26.4 / scipy 1.15.0",
  [W+"/run/s07_final.py", W+"/run/aln_auto.fasta", W+"/run/aln_fftns1.fasta", W+"/run/aln_op3.fasta"],
  [W+"/run/final.json"], seed=20261130)
