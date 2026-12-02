import sys
def read(p):
    recs=[];name=None;seq=[]
    for ln in open(p):
        ln=ln.rstrip('\n')
        if ln.startswith('>'):
            if name is not None: recs.append((name,''.join(seq)))
            name=ln[1:];seq=[]
        else: seq.append(ln.strip())
    if name is not None: recs.append((name,''.join(seq)))
    return recs
groups=[('A',read('data/TDT.curated.fasta')),('B',read('data/POLM.curated.fasta')),('REF',read('data/refs.fasta'))]
with open('combined_in.fasta','w') as out, open('groups.tsv','w') as g:
    g.write('seq_index\tname\tgroup\tungapped_len\n')
    i=0
    for grp,recs in groups:
        for name,s in recs:
            i+=1
            out.write('>%s\n%s\n'%(name,s))
            g.write('%d\t%s\t%s\t%d\n'%(i,name,grp,len(s)))
print('total',i,[ (grp,len(r)) for grp,r in groups])
