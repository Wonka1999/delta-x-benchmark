import sys, json, numpy as np, collections
sys.path.insert(0,'scripts')
rng=np.random.default_rng(int(sys.argv[1]))
rows=[l.rstrip('\n').split('\t') for l in open('superposition.tsv')][1:]
F=json.load(open('aln/struct_feat.json'))
cross=collections.defaultdict(list); same=collections.defaultdict(list); pair_dev=collections.defaultdict(dict)
for r in rows:
    cat,pair,s1,s2,ra,rb=r[:6]; d=float(r[10])
    if ra=='-': continue
    ra=int(ra)
    if cat=='CrossSubfamily': cross[ra].append(d)
    else: same[ra].append(d)
    pair_dev[pair][ra]=d
pos=sorted(set(cross)&set(same)); P=np.array(pos)
cm=np.array([np.mean(cross[p]) for p in pos]); sm=np.array([np.mean(same[p]) for p in pos]); s95=np.array([np.quantile(same[p],0.95) for p in pos])
print('positions',len(pos),'median cross',np.median(cm),'median same',np.median(sm))
W=10
def wmean(v,w=W): c=np.concatenate([[0],np.cumsum(v)]); return (c[w:]-c[:-w])/w
cw=wmean(cm); sw=wmean(sm)
# same-protein pair window-means (each pair a null draw)
pairs_same=[p for p in pair_dev if not (p.split('_')[0] in ('4I27','4I2A','4QZ8','5D46') and p.split('_')[1] in ('4M04','5TWP','7KSS'))]
nullw=[]
for p in pairs_same:
    v=np.array([pair_dev[p].get(q,np.nan) for q in pos]); 
    ok=~np.isnan(v); 
    # window mean over positions with data (nan-safe)
    vv=np.where(ok,v,0); cnt=np.convolve(ok.astype(float),np.ones(W),'valid'); nullw.append(np.convolve(vv,np.ones(W),'valid')/np.maximum(cnt,1))
nullw=np.array(nullw); null95=np.quantile(nullw,0.95,axis=0); nullmax=nullw.max(0)
# distances per refA position: min over DNA-bound structures of residue-DNA distance (TdT: refA numbers; Pol mu: map to refA)
S=json.load(open('aln/sens.json')); a2b={int(a):b for a,b in S['maps']['mafft_linsi'].items() if b}
dist=F['dist']
def dmin(p,which):
    v=[]
    for pid in which:
        if pid in ('4I27','4I2A','4QZ8','5D46'):
            if str(p) in dist[pid] or p in dist[pid]: v.append(dist[pid].get(str(p),np.nan))
        else:
            b=a2b.get(p)
            if b and str(b) in dist[pid]: v.append(dist[pid][str(b)])
    return np.nanmin(v) if v else np.nan
dtd=np.array([dmin(p,['4I27','4I2A','4QZ8','5D46']) for p in pos]); dpm=np.array([dmin(p,['4M04','5TWP','7KSS','4YCX']) for p in pos])
# candidates: greedy non-overlapping top windows by cross window mean
order=np.argsort(-cw); taken=[]; cands=[]
for i in order:
    if any(abs(i-j)<W for j in taken): continue
    taken.append(i); cands.append(int(i))
    if len(cands)==10: break
print('cand  refA_span  ref B span  crossdev  same95  ratio  minDNAdist(TdT) minDNAdist(Polmu)')
for i in cands:
    a,b=P[i],P[i+W-1]; seg=slice(i,i+W)
    print(a,b,'B',a2b.get(a),a2b.get(b),'cross %.2f null95 %.2f nullmax %.2f'%(cw[i],null95[i],nullmax[i]),'dTdT %.1f dPm %.1f'%(np.nanmin(dtd[seg]),np.nanmin(dpm[seg])))
json.dump({'pos':[int(x) for x in pos],'cross':cm.tolist(),'same':sm.tolist(),'s95':s95.tolist(),'cw':cw.tolist(),'null95':null95.tolist(),'nullmax':nullmax.tolist(),'cands':cands,'dtd':np.nan_to_num(dtd,nan=-1).tolist(),'dpm':np.nan_to_num(dpm,nan=-1).tolist()},open('aln/struct_summary.json','w'))
# also print profile for 340-440
for p in range(340,445):
    if p in pos:
        i=pos.index(p); print(p,'b',a2b.get(p),'cross %.1f same %.1f dT %.1f dP %.1f'%(cm[i],sm[i],dtd[i],dpm[i]),end=' | ')
print()
