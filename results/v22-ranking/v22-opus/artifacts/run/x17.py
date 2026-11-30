import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
runner.run("E20","dx03_could_not_determine.json (pre-registered N_eff/L adequacy floor, method_plan.json#S4)",
  ["/home/hew/anaconda3/bin/python", W+"/run/s10_neff.py"],"Python 3.11.7 / numpy 1.26.4",
  [W+"/run/s10_neff.py", W+"/run/aln_auto.fasta"], [W+"/run/neff.json"])
