import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
runner.run("G04","all DX05 artifacts (citation resolution check)",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx05_checkcites.py"],"Python 3.11.7",
  [W+"/run/dx05_checkcites.py"], [])
