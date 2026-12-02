#!/usr/bin/env python3
import json, os, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pairs = ["TDT4QZ9_vs_POLM4M04","TDT4I27_vs_POLM4YD1","TDT4QZ9_vs_TDT4I27",
         "TDT4QZ9_vs_TDT5D49","TDT4QZ9_vs_TDT1JMS","POLM4M04_vs_POLM4YD1",
         "POLM4M04_vs_POLM4LZD","POLMhuman4M04_vs_POLMmouse2IHM","TDT4QZ9_vs_CHIM6GO3"]
n = 0
with open(os.path.join(ROOT, "superposition.tsv"), "w") as fh:
    fh.write("pair_id\tstructure_1\tstructure_2\tframe_1_accession\tpos_frame_1\t"
             "residue_1\tframe_2_accession\tpos_frame_2\tresidue_2\t"
             "ca_deviation_angstrom\ttmalign_pair_under_5A\n")
    for p in pairs:
        j = json.load(open(os.path.join(ROOT, f"dx04/{p}.json")))
        s = j["summary"]
        for r in j["rows"]:
            fh.write(f"{p}\t{s['pdb1']}\t{s['pdb2']}\t{r['frame1']}\t{r['pos1']}\t{r['res1']}\t"
                     f"{r['frame2']}\t{r['pos2']}\t{r['res2']}\t{r['deviation_angstrom']}\t"
                     f"{r['tmalign_aligned_pair']}\n")
            n += 1
print("rows", n, "pairs", len(pairs))
