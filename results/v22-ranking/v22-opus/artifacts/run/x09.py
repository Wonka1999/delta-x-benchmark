import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
HB="/home/hew/anaconda3/envs/bioflow_hmmer/bin/hmmbuild"; HA="/home/hew/anaconda3/envs/bioflow_hmmer/bin/hmmalign"
runner.run("E10","nominated_regions.json (profile_model method: inputs)",
  ["/home/hew/anaconda3/bin/python", W+"/run/s04_prep_hmm.py"],"Python 3.11.7",
  [W+"/run/s04_prep_hmm.py", W+"/run/aln_auto.fasta"],
  [W+"/run/A_sub.afa", W+"/run/B_unaligned.fasta", W+"/run/A_sub_keepcols.txt"])
runner.run("E11","nominated_regions.json (profile_model method: subfamily-A profile HMM)",
  [HB,"--amino","--cpu","8","--informat","afa",W+"/run/A.hmm",W+"/run/A_sub.afa"],
  "HMMER 3.4 (Aug 2023)",[W+"/run/A_sub.afa"],[W+"/run/A.hmm"])
runner.run("E12","nominated_regions.json (profile_model method: subfamily B aligned to the A profile)",
  [HA,"--amino","--outformat","afa","--trim",W+"/run/A.hmm",W+"/run/B_unaligned.fasta"],
  "HMMER 3.4 (Aug 2023)",[W+"/run/A.hmm",W+"/run/B_unaligned.fasta"],[],
  stdout_to=W+"/run/B_on_A.afa")
