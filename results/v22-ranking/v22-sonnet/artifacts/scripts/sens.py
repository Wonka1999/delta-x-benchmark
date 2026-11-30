import sys,json,numpy as np
sys.path.insert(0,'scripts'); from common import *
tags=['M1','M2','M3','M4']; maps={}
for t in tags:
    names,X,y,d=load_aln(f'aln/{t}.fasta'); rr=refrows(names,d)
    ra=d[rr['mTdT|P09838']]; rb=d[rr['hPolmu|Q9NP87']]; pa=posmap(ra); pb=posmap(rb)
    colA={pa[j]:j for j in range(len(pa)) if pa[j]}; 
    mA2B={a:int(pb[colA[a]]) for a in colA}              # refA pos -> refB pos in same column (0 = gap)
    colB={pb[j]:j for j in range(len(pb)) if pb[j]}
    mB2A={b:int(pa[colB[b]]) for b in colB}
    maps[t]=(mA2B,mB2A)
nA=len(maps['M2'][0]); nB=len(maps['M2'][1])
uA=[a for a in range(1,nA+1) if len({maps[t][0][a] for t in tags})>1]
uB=[b for b in range(1,nB+1) if len({maps[t][1][b] for t in tags})>1]
pair={}
for i,t in enumerate(tags):
    for u in tags[i+1:]:
        pair[f'{t}_vs_{u}']=sum(maps[t][0][a]!=maps[u][0][a] for a in range(1,nA+1))
def zones(L,gap=3):
    z=[];
    for p in L:
        if z and p-z[-1][1]<=gap: z[-1][1]=p
        else: z.append([p,p])
    return z
res={'tags':tags,'nA':nA,'nB':nB,'unstable_refA':uA,'unstable_refB':uB,'zonesA':zones(uA),'zonesB':zones(uB),'pairwise_changed_refA_positions':pair,
     'n_unstable_refA':len(uA),'n_unstable_refB':len(uB)}
# nominated span stability: partner of endpoints per run
for lab,(a,b) in {'start':(377,362),'end':(403,387)}.items():
    res['endpoint_'+lab]={t:{'refA_partner_in_B':maps[t][0][a],'refB_partner_in_A':maps[t][1][b]} for t in tags}
json.dump(res,open('out/sens_M1-M4.json','w'),indent=1)
print('unstable refA',len(uA),'refB',len(uB)); print('zones A',res['zonesA']); print('pairwise',pair)
print(res['endpoint_start']);print(res['endpoint_end'])
