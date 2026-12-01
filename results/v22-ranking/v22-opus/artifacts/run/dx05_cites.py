"""Resolve the TSV data-line numbers (header excluded) cited by synthesis.json."""
import os
W=os.getcwd()
def find(path, pred, label, limit=6):
    print("--- %s (%s)"%(path,label)); n=0
    for i,l in enumerate(open(os.path.join(W,path))):
        if i==0: continue
        f=l.rstrip("\n").split("\t")
        if pred(f):
            n+=1; print("  L%d: %s"%(i, "\t".join(f[:12])))
            if n>=limit: break
find("column_scores.tsv", lambda f: f[1] in ("378","383","391","398"), "nominated span columns")
find("superposition.tsv", lambda f: f[0]=="4I27_A|4M04_A" and f[9] in ("378","377"), "cross-subfamily deviation at the span edge")
find("superposition.tsv", lambda f: f[0]=="4I27_A|1KEJ_A" and f[9] in ("383","391"), "same-protein deviation inside the span")
find("superposition.tsv", lambda f: f[0]=="4M04_A|2IHM_A" and f[10] in ("363","364"), "cross-species pol mu deviation at the span edge")
