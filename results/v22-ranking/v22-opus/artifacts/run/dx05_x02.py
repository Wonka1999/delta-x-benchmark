import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
runner.run("G02","polarity.json (second polarity metric: absolute distance beside standardised distance)",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx05_polarity2.py"],"Python 3.11.7 / numpy 1.26.4",
  [W+"/run/dx05_polarity2.py", W+"/run/polarity_measure.json"],
  [W+"/run/polarity_metrics.json"])
