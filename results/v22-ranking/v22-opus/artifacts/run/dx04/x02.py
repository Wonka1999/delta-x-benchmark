import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
ids = ["1JMS","1KEJ","4I27","4I2I","2COE","5W4E","2IHM","4M04","4YD1","5TWR","6GO3","6GO5"]
runner.run("F02","structures_manifest.json (entry metadata)",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx04/q02_meta.py"]+ids,
  "Python 3.11.7 / RCSB data API v1",
  [W+"/run/dx04/q02_meta.py"], [W+"/run/dx04/meta.json"])
