import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
M = "/home/hew/anaconda3/envs/bioflow_mafft/bin/mafft"
V = "v7.526 (2024/Apr/26)"
runner.run("E02", "alignment_manifest.json / column_scores.tsv (primary alignment)",
           [M, "--auto", "--anysymbol", "--thread", "8", W+"/run/combined.fasta"],
           V, [W+"/run/combined.fasta"], [], stdout_to=W+"/run/aln_auto.fasta")
