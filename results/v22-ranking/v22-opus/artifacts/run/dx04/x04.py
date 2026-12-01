import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
ids = ["4I27","1KEJ","1JMS","4I2I","4M04","4YD1","2IHM","5TWR"]
runner.run("F04","null_report.json / structures_manifest.json (SEQRES vs observed coverage)",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx04/q04_seqres.py"]+ids,
  "Python 3.11.7",
  [W+"/run/dx04/q04_seqres.py", W+"/run/dx04/cif.py"]+[W+"/pdb/%s.cif"%i for i in ids],
  [W+"/run/dx04/seqres.json"])
