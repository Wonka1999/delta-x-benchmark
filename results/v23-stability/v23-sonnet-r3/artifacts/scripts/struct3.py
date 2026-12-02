import sys,pickle,numpy as np,pandas as pd
sys.path.insert(0,'scripts')
from slib import *
S=pickle.load(open('pdb/structs.pkl','rb'));cm=crossmap()
t=pd.read_csv('pdb/windows.tsv',sep='\t')
t['dis_diff']=t.disB-t.disA
pd.set_option('display.width',250);pd.set_option('display.max_columns',30)
print('top by |disorder difference| (B-A), non-overlapping')
sel=[];tt=t.assign(a=t.dis_diff.abs()).sort_values('a',ascending=False)
for _,r in tt.iterrows():
    if all(abs(r.a0-s.a0)>=11 for s in sel): sel.append(r)
    if len(sel)==6: break
print(pd.DataFrame(sel)[['a0','a1','b0','b1','disA','disB','dis_diff','cross_mean','sameA_max','sameB_max','distA','distB']].round(2).to_string())
print('top by DNA-contact count difference')
t['cdiff']=(t.contactsA.fillna(0)-t.contactsB.fillna(0)).abs()
sel=[];tt=t.sort_values('cdiff',ascending=False)
for _,r in tt.iterrows():
    if all(abs(r.a0-s.a0)>=11 for s in sel): sel.append(r)
    if len(sel)==5: break
print(pd.DataFrame(sel)[['a0','a1','b0','b1','contactsA','contactsB','cross_mean','sameA_max','sameB_max','distA','distB','disA','disB']].round(2).to_string())
inv={b:a for a,b in cm.items()}
Aset=['1JMS','4I27','4I2A','4QZ9','5D49'];Bset=['4M04','4LZD','5TWQ','7KTN','2IHM']
print('per-position A frame 370-405: fraction of SEQRES-present residue unobserved in A set; B set(mapped); mean dist to DNA (obs) A/B')
for a in range(370,406):
    b=cm.get(a)
    fa=np.mean([ (a not in S[s]['ca']) for s in Aset if a in S[s]['inseq']])
    fb=np.mean([ (b not in S[s]['ca']) for s in Bset if b in S[s]['inseq']]) if b else np.nan
    print(a,b,'disA %.2f disB %.2f'%(fa,fb))
