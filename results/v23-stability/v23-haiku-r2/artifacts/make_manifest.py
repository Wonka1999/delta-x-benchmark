import hashlib, json, sys
def sha(p):
    return hashlib.sha256(open(p,'rb').read()).hexdigest()
def cols_and_seqs(p):
    seqs=[];cur=None;n=0
    rows={}
    name=None
    for ln in open(p):
        ln=ln.rstrip('\n')
        if ln.startswith('>'):
            name=ln[1:];rows[name]=[]
        else:
            rows[name].append(ln.strip())
    L={len(''.join(v)) for v in rows.values()}
    return (L.pop() if len(L)==1 else -1), len(rows)
entries=[
 ("ALN-PRIMARY","E006","logs/E006.aln","mafft --auto --thread 1 combined_in.fasta","primary; --auto selected FFT-NS-i (Standard) per stderr Strategy line"),
 ("ALN-NS1","E008","logs/E008.aln","mafft --retree 1 --maxiterate 0 --thread 1 combined_in.fasta","sensitivity; FFT-NS-1 (one tree iteration, no refinement)"),
 ("ALN-AUTO-THREADED-A","E003","aln_auto.fasta","mafft --auto --thread 8 combined_in.fasta","not reproducible: rerun E005 differs; excluded from analysis"),
 ("ALN-AUTO-THREADED-B","E005","logs/E005.aln","mafft --auto --thread 8 combined_in.fasta","not reproducible vs E003; excluded from analysis"),
]
out=[]
for rid,ex,p,cmd,note in entries:
    L,n=cols_and_seqs(p)
    out.append(dict(id=rid,input_file="combined_in.fasta",exact_command=cmd,execution_log=ex,
                    alignment_file=p,columns=L,sequences=n,sha256=sha(p),note=note))
json.dump(out,open('alignment_manifest.json','w'),indent=2); open('alignment_manifest.json','a').write('\n')
print(json.dumps(out,indent=1)[:600])
