import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
ids = ["4I27","1KEJ","1JMS","4I2I","4M04","4YD1","2IHM","5TWR"]
runner.run("F03","structures_manifest.json (coordinate download)",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx04/q03_fetch.py"]+ids,
  "Python 3.11.7 / RCSB files service",
  [W+"/run/dx04/q03_fetch.py"], [W+"/pdb/%s.cif"%i for i in ids])
