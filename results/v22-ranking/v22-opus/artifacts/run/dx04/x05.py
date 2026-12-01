import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
specs = ["4I27:A","4I27:na","1KEJ:A","1JMS:A","4I2I:A","4M04:A","4M04:na","4YD1:A","4YD1:na","2IHM:A","2IHM:na","5TWR:A","5TWR:na"]
runner.run("F05","superposition.tsv / region_nominations.json (chain extraction)",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx04/q05_extract.py"]+specs,
  "Python 3.11.7",
  [W+"/run/dx04/q05_extract.py", W+"/run/dx04/cif.py"],
  [W+"/pdb/%s.pdb"%s.replace(":","_") for s in specs])
