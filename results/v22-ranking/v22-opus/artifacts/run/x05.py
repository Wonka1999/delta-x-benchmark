import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
runner.run("E05", "column_scores.tsv",
           ["/home/hew/anaconda3/bin/python", W+"/run/s02_columns.py", W+"/run/aln_auto.fasta"],
           "Python 3.11.7 / numpy 1.26.4",
           [W+"/run/s02_columns.py", W+"/run/aln_auto.fasta"],
           [W+"/column_scores.tsv", W+"/run/cols.npz", W+"/run/cols_meta.json"],
           seed=20261130)
