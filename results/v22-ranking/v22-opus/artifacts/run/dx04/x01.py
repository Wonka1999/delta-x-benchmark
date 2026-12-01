import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import runner
W = runner.WORK
runner.run("F01","structures_manifest.json (RCSB search by UniProt accession)",
  ["/home/hew/anaconda3/bin/python", W+"/run/dx04/q01_search.py","P09838","Q9NP87","P04053","Q9JIW4"],
  "Python 3.11.7 / RCSB search API v2",
  [W+"/run/dx04/q01_search.py"], [W+"/run/dx04/search_hits.json"])
