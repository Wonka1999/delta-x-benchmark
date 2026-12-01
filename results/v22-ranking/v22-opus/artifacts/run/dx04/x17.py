import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
runner.run("F17","structures_manifest.json",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx04/q15_manifest.py"], "Python 3.11.7",
  [W+"/run/dx04/q15_manifest.py", W+"/run/dx04/meta.json", W+"/run/dx04/missing.json", W+"/run/dx04/seqres_direct.json"],
  [W+"/structures_manifest.json"])
