import sys,json,itertools,pickle,numpy as np
sys.path.insert(0,'scripts')
from slib import *
R=refs();cm=crossmap();inv={b:a for a,b in cm.items()}
A=[('1JMS','A'),('4I27','A'),('4I2A','A'),('4QZ9','A'),('5D49','A')]
B=[('4M04','A'),('4LZD','A'),('5TWQ','A'),('7KTN','A'),('2IHM','A')]
S={}
for pid,ch in A: S[pid]=load_struct('pdb/%s.pdb'%pid,ch,R['mTdT'])
for pid,ch in B: S[pid]=load_struct('pdb/%s.pdb'%pid,ch,R['hPolmu'])
pickle.dump(S,open('pdb/structs.pkl','wb'))
rows=[];res={}
def do(p1,f1,p2,f2,typ):
    # f = 'A' or 'B' frame of structure; map to common key
    c1,c2=S[p1]['ca'],S[p2]['ca']
    if typ=='cross': keys=[(a,cm[a]) for a in c1 if a in cm and cm[a] in c2];P=np.array([c1[a] for a,b in keys]);Q=np.array([c2[b] for a,b in keys])
    else: keys=[(a,a) for a in c1 if a in c2];P=np.array([c1[a] for a,b in keys]);Q=np.array([c2[b] for a,b in keys])
    d,core,rms=superpose(P,Q)
    pid='%s_%s'%(p1,p2);res[pid]={'type':typ,'n':len(keys),'core_n':int(core.sum()),'core_rmsd':rms}
    for (a,b),dd,cr in zip(keys,d,core):
        if typ=='cross': ra,rb=a,b
        elif typ=='sameA': ra,rb=a,cm.get(a,'NA')
        else: ra,rb=inv.get(a,'NA'),a
        rows.append((pid,typ,p1,p2,ra,rb,round(float(dd),3),int(cr)))
for (p1,_),(p2,_) in itertools.product(A,B): do(p1,'A',p2,'B','cross')
for (p1,_),(p2,_) in itertools.combinations(A,2): do(p1,'A',p2,'A','sameA')
for (p1,_),(p2,_) in itertools.combinations(B,2): do(p1,'B',p2,'B','sameB')
with open('superposition.tsv','w') as f:
    f.write('pair_id\tpair_type\tstructure_1\tstructure_2\trefA_pos_P09838\trefB_pos_Q9NP87\tdeviation_angstrom\tin_core_fit\n')
    for r in rows: f.write('\t'.join(map(str,r))+'\n')
json.dump(res,open('pdb/pairs_summary.json','w'),indent=1)
for k,v in list(res.items())[:3]+list(res.items())[25:28]+list(res.items())[-4:]: print(k,v)
print('rows',len(rows),'cross core rmsd median',np.median([v['core_rmsd'] for v in res.values() if v['type']=='cross']),'sameA',np.median([v['core_rmsd'] for v in res.values() if v['type']=='sameA']),'sameB',np.median([v['core_rmsd'] for v in res.values() if v['type']=='sameB']))
for pid,ch in A+B: print(pid,'seqres',S[pid]['seqlen'],'observed CA',len(S[pid]['ca']),'nuc atoms',len(S[pid]['nuc']),'inseq',len(S[pid]['inseq']))
