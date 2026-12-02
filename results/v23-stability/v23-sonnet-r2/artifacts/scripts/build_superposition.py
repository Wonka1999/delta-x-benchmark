import sys, json, re, numpy as np
sys.path.insert(0,'scripts'); from pdbio import *
S=json.load(open('aln/sens.json')); a2b={int(a):b for a,b in S['maps']['mafft_linsi'].items() if b}; b2a={b:a for a,b in a2b.items()}
names,seqs=None,None
def rd(p):
    n,s,k=[],[],None
    for l in open(p):
        l=l.rstrip()
        if l.startswith('>'): n.append(l[1:]); s.append([])
        elif n: s[-1].append(l)
    return n,[''.join(x) for x in s]
n,s=rd('logs/mafft_linsi.stdout'); idx={x.split('|')[0]+'|'+x.split('|')[1] if '|' in x else x:i for i,x in enumerate(n)}
iH=[i for i,x in enumerate(n) if x.startswith('hPolmu')][0]; iM=[i for i,x in enumerate(n) if x.startswith('mPolmu')][0]
m2h={};a=b=0
for x,y in zip(s[iM],s[iH]):
    if x!='-': a+=1
    if y!='-': b+=1
    if x!='-' and y!='-': m2h[a]=b
def ca(pid):
    sr,db,at,het,r=parse(f'data/pdbA/{pid}_A.pdb'); out=[]
    for k,v in at.items():
        if 'CA' in v['atoms']: out.append((k[1],T3.get(v['resn'],'X'),np.array(v['atoms']['CA'][:3])))
    return out
rows=[]; summ=[]
for line in open('tm/pairs.txt'):
    cat,p1,p2=line.split(); 
    out=open(f'logs/tm_{p1}_{p2}.stdout').read().split('\n')
    i=[j for j,l in enumerate(out) if l.startswith('(":" denotes')][0]
    s1,mk,s2=out[i+1],out[i+2],out[i+3]
    tm=[float(re.search(r'TM-score= ([0-9.]+)',l).group(1)) for l in out if l.startswith('TM-score=')]
    rm=float(re.search(r'RMSD=\s*([0-9.]+)',[l for l in out if l.startswith('Aligned length')][0]).group(1))
    M=np.array([[float(x) for x in l.split()[1:]] for l in open(f'tm/{p1}_{p2}.mat') if re.match(r'\s*[012]\s',l)])
    t,U=M[:,0],M[:,1:]
    c1,c2=ca(p1),ca(p2); i1=i2=0; n_al=0
    for x,y in zip(s1,s2):
        r1=r2=None
        if x!='-': r1=c1[i1]; i1+=1
        if y!='-': r2=c2[i2]; i2+=1
        if r1 and r2:
            d=float(np.linalg.norm(t+U@r1[2]-r2[2])); n_al+=1
            cs1,cs2=p1,p2
            if cat=='CrossSubfamily': ra,rb=r1[0],r2[0]
            elif cat=='TdTwithin': ra=r1[0]; rb=a2b.get(ra,'-')
            elif cat=='PolmuHumanWithin': rb=r1[0]; ra=b2a.get(rb,'-')
            else: rb=m2h.get(r1[0],'-'); ra=b2a.get(rb,'-') if rb!='-' else '-'; 
            rows.append((cat,f'{p1}_{p2}',p1,p2,ra,rb,r1[1],r2[1],r1[0],r2[0],round(d,3)))
    summ.append({'category':cat,'pair':f'{p1}_{p2}','tm_norm_struct1':tm[0],'tm_norm_struct2':tm[1],'rmsd_aligned':rm,'n_aligned':n_al})
with open('superposition.tsv','w') as f:
    f.write('category\tpair\tstructure1\tstructure2\trefA_pos_P09838\trefB_pos_Q9NP87\tres1\tres2\tstruct1_resnum\tstruct2_resnum\tdeviation_CA_A\n')
    for r in rows: f.write('\t'.join(map(str,r))+'\n')
json.dump(summ,open('aln/tm_summary.json','w'),indent=1)
for s_ in summ: print(s_)
print(len(rows))
