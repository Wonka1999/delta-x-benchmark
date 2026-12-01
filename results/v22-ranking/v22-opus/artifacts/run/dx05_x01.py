import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
runner.run("G01","polarity.json (outgroup-rooted parsimony on the nominated segment)",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx05_polarity.py"],
  "Python 3.11.7 / numpy 1.26.4",
  [W+"/run/dx05_polarity.py", W+"/run/aln_auto.fasta", W+"/run/anchored.json"],
  [W+"/run/polarity_measure.json"])
