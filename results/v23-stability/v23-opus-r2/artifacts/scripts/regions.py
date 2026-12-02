import json,sys,numpy as np
d=np.load('out/stats_fftnsi.npz',allow_pickle=True)
obs=d['obs'];z=d['z'];q=d['q'];occA=d['occA'];occB=d['occB'];L=int(d['L'])
def rd(p):
    dd={};n=None
    for l in open(p):
        l=l.rstrip()
        if l.startswith('>'): n=l[1:]; dd[n]=[]
        elif n: dd[n].append(l)
    return {k:''.join(v).upper() for k,v in dd.items()}
aln=rd('out/aln_fftnsi.fasta')
def mapref(name):
    s=aln[name]; pos=np.zeros(L,dtype=int); p=0; res=[]
    for i,c in enumerate(s):
        if c!='-': p+=1; pos[i]=p; res.append(c)
        else: pos[i]=0; res.append('-')
    return pos,res
pA,rA=mapref('TDT|P09838|Mus_musculus'); pB,rB=mapref('hPolmu|Q9NP87')
# scorable: columns where both refs have a residue OR either; report all cols where at least one ref present
scor=(pA>0)|(pB>0)
print('cols',L,'scorable',scor.sum(),'both',((pA>0)&(pB>0)).sum())
# windowed mean z over columns where both refs aligned? use all columns
W=[5,9,15,21,31,51]
for w in W:
    k=np.convolve(z,np.ones(w)/w,mode='same')
    top=np.argsort(k)[::-1][:400]
    # report best few non overlapping
    sel=[];
    for t in sorted(top,key=lambda i:-k[i]):
        if all(abs(t-s)>w for s in sel): sel.append(t)
        if len(sel)>=5: break
    print('W',w,[(int(t),round(float(k[t]),2),int(pA[t]),int(pB[t])) for t in sel])
# occupancy diff profile
od=np.abs(occA-occB)
k=np.convolve(od,np.ones(15)/15,mode='same')
top=np.argsort(k)[::-1][:300]; sel=[]
for t in sorted(top,key=lambda i:-k[i]):
    if all(abs(t-s)>15 for s in sel): sel.append(t)
    if len(sel)>=6: break
print('OCCDIFF',[(int(t),round(float(k[t]),2),int(pA[t]),int(pB[t]),round(float(occA[t]),2),round(float(occB[t]),2)) for t in sel])
np.savez('out/map.npz',pA=pA,pB=pB,rA=np.array(rA),rB=np.array(rB),scor=scor)
