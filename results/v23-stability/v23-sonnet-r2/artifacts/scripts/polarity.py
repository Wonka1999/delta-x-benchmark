import sys, json, numpy as np, collections
sys.path.insert(0,'scripts'); from common import *
from scipy import stats as ss
names,seqs=rd('logs/pol_mafft_add.stdout'); seqs=[s.upper() for s in seqs]
isA=np.array([n.startswith('TDT|') for n in names]); isO=np.array([n.startswith(('hPollam','hPolbeta')) for n in names]); isB=~isA&~isO
refA=REFA
iA=[i for i,s in enumerate(seqs) if s.replace('-','')==refA][0]
mA={};a=0
for c,ch in enumerate(seqs[iA]):
    if ch!='-': a+=1; mA[a]=c
DX3=json.load(open('nominated_regions.json'))[0]; DX4=json.load(open('region_nominations.json'))[0]
regions={'nominated_regions.json#R1':(DX3['span']['refA']['start'],DX3['span']['refA']['end']),'region_nominations.json#R1':(DX4['span']['refA']['start'],DX4['span']['refA']['end'])}
oi=[i for i,n in enumerate(names) if n.startswith(('hPollam','hPolbeta'))]; on=[names[i].split('|')[0] for i in oi]
out={}
for rid,(a0,a1) in regions.items():
    c1,c2=mA[a0],mA[a1]; cols=range(c1,c2+1)
    L=lambda idx:[sum(1 for c in cols if seqs[i][c]!='-') for i in idx]
    lenA=np.mean(L(np.where(isA)[0])); lenB=np.mean(L(np.where(isB)[0])); lenO={n:L([i])[0] for n,i in zip(on,oi)}
    tally=collections.Counter(); per={}
    for n,i in zip(on,oi):
        t=collections.Counter()
        for c in cols:
            ca=collections.Counter(seqs[j][c] for j in np.where(isA)[0]); cb=collections.Counter(seqs[j][c] for j in np.where(isB)[0])
            ga=ca.most_common(1)[0]; gb=cb.most_common(1)[0]
            if ga[0]=='-' or gb[0]=='-' or ga[0]==gb[0]: continue
            if ga[1]/isA.sum()<0.6 or gb[1]/isB.sum()<0.6: continue      # columns conserved within each subfamily, different between them
            o=seqs[i][c]
            if o=='-': t['outgroup_gap']+=1
            elif o==ga[0]: t['matches_A']+=1
            elif o==gb[0]: t['matches_B']+=1
            else: t['matches_neither']+=1
        per[n]=dict(t); tally.update(t)
    nA,nB=tally['matches_A'],tally['matches_B']
    p=float(ss.binomtest(nA,nA+nB,0.5).pvalue) if nA+nB>0 else 1.0
    out[rid]={'span_refA':[a0,a1],'aln_cols_0based':[c1,c2],'mean_len_A':float(lenA),'mean_len_B':float(lenB),'outgroup_len':lenO,'per_outgroup':per,'matches_A':nA,'matches_B':nB,'sign_test_p':p,'n_informative':nA+nB}
    print(rid,out[rid])
json.dump(out,open('aln/polarity.json','w'),indent=1)
