import sys
sys.path.insert(0,'scripts'); from common import rd
out=open(sys.argv[1],'w')
for p in ['data/TDT.curated.fasta','data/POLM.curated.fasta']:
    for l in open(p): out.write(l if l.endswith('\n') else l+'\n')
n,s=rd('data/refs.fasta'); d=dict(zip(n,s))
for k in ['hPolmu|Q9NP87','mPolmu|Q9JIW4']: out.write('>'+k+'\n'+d[k]+'\n')
