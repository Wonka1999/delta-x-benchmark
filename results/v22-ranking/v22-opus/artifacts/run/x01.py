import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
runner.run("E01", "run/combined.fasta (feeds alignment_manifest.json)",
           ["/home/hew/anaconda3/bin/python", W+"/run/s01_prepare.py"],
           "Python 3.11.7",
           [W+"/run/s01_prepare.py", W+"/data/TDT.curated.fasta", W+"/data/POLM.curated.fasta", W+"/data/refs.fasta"],
           [W+"/run/combined.fasta", W+"/run/groups.tsv"])
