import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
HA="/home/hew/anaconda3/envs/bioflow_hmmer/bin/hmmalign"
runner.run("E14","nominated_regions.json (profile_model: references aligned to the A profile for coordinate mapping)",
  [HA,"--amino","--outformat","afa","--trim",W+"/run/A.hmm",W+"/run/refAB.fasta"],
  "HMMER 3.4 (Aug 2023)",[W+"/run/A.hmm",W+"/run/refAB.fasta"],[],stdout_to=W+"/run/refAB_on_A.afa")
