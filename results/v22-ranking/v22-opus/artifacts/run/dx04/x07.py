import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
runner.run("F07","superposition.tsv / region_nominations.json / rejected_candidates.json / null_report.json",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx04/q07_analyse.py"],
  "Python 3.11.7 / numpy 1.26.4",
  [W+"/run/dx04/q07_analyse.py"]+[W+"/pdb/%s.pdb"%x for x in ["4I27_A","4M04_A","1KEJ_A","1JMS_A","4I2I_A","2IHM_A","4YD1_A","5TWR_A","4M04_na","4I27_na"]],
  [W+"/superposition.tsv", W+"/run/dx04/analysis.json"])
