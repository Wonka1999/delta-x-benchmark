import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner
W = runner.WORK
M = "/home/hew/anaconda3/envs/bioflow_mafft/bin/mafft"
V = "v7.526 (2024/Apr/26)"
runner.run("E03", "method_sensitivity.json (alternative algorithm FFT-NS-1)",
           [M, "--retree", "1", "--maxiterate", "0", "--anysymbol", "--thread", "8", W+"/run/combined.fasta"],
           V, [W+"/run/combined.fasta"], [], stdout_to=W+"/run/aln_fftns1.fasta")
runner.run("E04", "method_sensitivity.json (alternative gap penalty, FFT-NS-2 op=3.0)",
           [M, "--retree", "2", "--maxiterate", "2", "--op", "3.0", "--ep", "0.5", "--anysymbol", "--thread", "8", W+"/run/combined.fasta"],
           V, [W+"/run/combined.fasta"], [], stdout_to=W+"/run/aln_op3.fasta")
