import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
runner.run("E08", "nominated_regions.json / granularity_report.json (region detection on raw JSD effect size)",
           ["/home/hew/anaconda3/bin/python", W+"/run/s03_regions.py"],
           "Python 3.11.7 / numpy 1.26.4 / scipy 1.15.0",
           [W+"/run/s03_regions.py", W+"/run/aln_auto.fasta"],
           [W+"/run/regions.npz", W+"/run/regions.json"], seed=20261130)
