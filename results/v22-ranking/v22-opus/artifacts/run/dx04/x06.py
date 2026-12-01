import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runner
W = runner.WORK
TM = "/home/hew/anaconda3/envs/bioflow_usalign/bin/TMalign"
pairs = [("4I27_A","4M04_A","cross-subfamily TdT vs human pol mu"),
         ("4I27_A","1KEJ_A","same-protein null, mouse TdT vs mouse TdT"),
         ("4I27_A","1JMS_A","same-protein null, mouse TdT vs mouse TdT"),
         ("4I27_A","4I2I_A","same-protein null, mouse TdT vs mouse TdT"),
         ("4M04_A","2IHM_A","same-protein cross-SPECIES null, human pol mu vs mouse pol mu"),
         ("4M04_A","4YD1_A","same-protein null, human pol mu vs human pol mu"),
         ("4M04_A","5TWR_A","same-protein null, human pol mu vs human pol mu"),
         ("4I27_A","2IHM_A","cross-subfamily TdT vs mouse pol mu")]
for a,b,why in pairs:
    rid = "F06_%s_%s" % (a,b)
    runner.run(rid, "superposition.tsv / null_report.json (%s)" % why,
      [TM, W+"/pdb/%s.pdb"%a, W+"/pdb/%s.pdb"%b, "-m", W+"/run/dx04/mat_%s_%s.txt"%(a,b)],
      "TMalign (USalign suite, /home/hew/anaconda3/envs/bioflow_usalign/bin)",
      [W+"/pdb/%s.pdb"%a, W+"/pdb/%s.pdb"%b],
      [W+"/run/dx04/mat_%s_%s.txt"%(a,b)],
      stdout_to=W+"/run/dx04/tm_%s_%s.txt"%(a,b))
