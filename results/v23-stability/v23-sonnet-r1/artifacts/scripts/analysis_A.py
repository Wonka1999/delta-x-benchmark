import numpy as np, json, sys
rng=np.random.default_rng(7)
AA='ACDEFGHIKLMNPQRSTVWY-'
L=np.load('work_aln/localpair.cs.npz'); F=np.load('work_aln/cs_fftns2.npz'); G=np.load('work_aln/globalpair.cs.npz')
hj=np.load('work_aln/localpair.hmmjsd.npy'); hn=np.load('work_aln/localpair.hmmnull.npy')   # (ncol,), (40,ncol)
pA,pB=L['pA'],L['pB']; ncol=int(L['ncol']); obs=L['obs']; nullmed=L['nullmed']; nullq=L['nullq']; null95=L['null95']
ex=obs-nullmed; hex_=hj-np.median(hn,0)
mA=pA>0; xA=pA[mA]; colsA=np.where(mA)[0]; e=ex[mA]; n=len(e)
# residues of refs per column
def rd(p):
    nn=[];s=[]
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): nn.append(l[1:]);s.append([])
        elif l: s[-1].append(l)
    return nn,[''.join(x) for x in s]
names,seqs=rd('work_aln/merged.localpair.aln')
iA=[i for i,a in enumerate(names) if 'P09838' in a][0]; iB=[i for i,a in enumerate(names) if 'Q9NP87' in a][0]
# ---- column_scores.tsv
with open('column_scores.tsv','w') as f:
    f.write('refA_position\trefB_position\trefA_residue\trefB_residue\tstatistic_excess_jsd_bits\tnull_quantile\tobs_jsd_bits\tnull_median_jsd_bits\thmm_excess_jsd_bits\tgap_frac_A\tgap_frac_B\talignment_column\n')
    for c in range(ncol):
        if pA[c]>0 or pB[c]>0:
            f.write(f"{pA[c] if pA[c]>0 else 'NA'}\t{pB[c] if pB[c]>0 else 'NA'}\t{seqs[iA][c] if pA[c]>0 else '-'}\t{seqs[iB][c] if pB[c]>0 else '-'}\t{ex[c]:.5f}\t{nullq[c]:.4f}\t{obs[c]:.5f}\t{nullmed[c]:.5f}\t{hex_[c]:.5f}\t{L['gapA'][c]:.4f}\t{L['gapB'][c]:.4f}\t{c+1}\n")
# ---- window tests (block permutation, block=5, 2000 perms)
def maxwin(v,w):
    c=np.convolve(v,np.ones(w)/w,'valid'); return c.max(), int(c.argmax())
def perm_vec(v,b=5):
    bl=[v[i:i+b] for i in range(0,len(v),b)]; rng.shuffle(bl); return np.concatenate(bl)
W=[1,3,5,10,15,20,30,40]; NP=2000
perms=[perm_vec(e) for _ in range(NP)]
wt=[];wres={}
for w in W:
    o,a=maxwin(e,w); nl=np.array([maxwin(v,w)[0] for v in perms]); p=(1+(nl>=o).sum())/(NP+1)
    wt.append(dict(window_residues=w,p_value=float(p),max_window_mean_excess=float(o),max_window_refA_start=int(xA[a]),max_window_refA_end=int(xA[a+w-1]),null95=float(np.quantile(nl,.95))))
sig=[t['window_residues'] for t in wt if t['p_value']<0.05]
finest=min(sig) if sig else None
# ---- region delineation around the top 20-window
o20,a20=maxwin(e,20)
sm=np.convolve(e,np.ones(5)/5,'same'); T=np.quantile(sm,0.75)
s=a20; t=a20+19
while s>0 and sm[s-1]>=T: s-=1
while t<n-1 and sm[t+1]>=T: t+=1
span=(int(xA[s]),int(xA[t])); 
cs_,ce_=colsA[s],colsA[t]
Bpos=pB[cs_:ce_+1]; Bpos=Bpos[Bpos>0]
spanB=(int(Bpos.min()),int(Bpos.max()))
reg=slice(cs_,ce_+1); ell=t-s+1
# enrichment: observed mean of the delineated run vs block-permuted max window of same length
rmean=float(e[s:t+1].mean()); nl=np.array([maxwin(v,ell)[0] for v in perms]); enr_p=float((1+(nl>=rmean).sum())/(NP+1))
stat=dict(value=float(obs[reg].mean()),null_value=float(null95[reg].mean()))
# ---- method windows
def runs_of(v,T):
    sm_=np.convolve(v,np.ones(5)/5,'same'); out=[];st=None
    for i,x in enumerate(sm_):
        if x>=T and st is None: st=i
        if x<T and st is not None: out.append((st,i-1));st=None
    if st is not None: out.append((st,len(v)-1))
    return out
def best_overlap(runs):
    best=None;bo=0
    for a,b in runs:
        ov=max(0,min(b,t)-max(a,s)+1)
        if ov>bo: bo=ov;best=(a,b)
    return best,bo
meth={}
# column_divergence
r1=runs_of(e,np.quantile(np.convolve(e,np.ones(5)/5,'same'),0.75)); b1,o1=best_overlap(r1)
meth['column_divergence']=dict(span=(int(xA[b1[0]]),int(xA[b1[1]])) if b1 else None,overlap=o1,value=float(e[b1[0]:b1[1]+1].mean()) if b1 else None,p=enr_p)
# profile model
he=hex_[mA]; r2=runs_of(he,np.quantile(np.convolve(he,np.ones(5)/5,'same'),0.75)); b2,o2=best_overlap(r2)
hnull_reg=(hn[:,reg].mean(1)); hobs=float(hj[reg].mean()); p_h=float((1+(hnull_reg>=hobs).sum())/(len(hnull_reg)+1))
meth['profile_model']=dict(span=(int(xA[b2[0]]),int(xA[b2[1]])) if b2 else None,overlap=o2,value=float(he[b2[0]:b2[1]+1].mean()) if b2 else None,p=p_h,
    region_mean_hmm_jsd=hobs,null_mean_hmm_jsd_median=float(np.median(hnull_reg)),null_n=int(len(hnull_reg)))
# other: hydropathy effect size per column (Cohen d), null = size-matched within-subfamily splits
KD=dict(zip('ARNDCQEGHILKMFPSTWYV',[1.8,-4.5,-3.5,-3.5,2.5,-3.5,-3.5,-0.4,-3.2,4.5,3.8,-3.9,1.9,2.8,-1.6,-0.8,-0.7,-0.9,-1.3,4.2]))
lab=np.array([a.split('__')[0] for a in names]); Aidx=np.where(lab=='A')[0]; Bidx=np.where(lab=='B')[0]
Mkd=np.full((len(names),ncol),np.nan)
for i,sq in enumerate(seqs):
    for c,ch in enumerate(sq):
        if ch in KD: Mkd[i,c]=KD[ch]
def cohen(ga,gb):
    ma=np.nanmean(ga,0); mb=np.nanmean(gb,0); va=np.nanvar(ga,0); vb=np.nanvar(gb,0); sd=np.sqrt((va+vb)/2)+1e-6
    return np.abs(ma-mb)/sd
with np.errstate(all='ignore'):
    d_obs=cohen(Mkd[Aidx],Mkd[Bidx]); d_obs=np.nan_to_num(d_obs)
    hh=len(Bidx)//2; nd=[]
    for r in range(200):
        for Gp in (Aidx,Bidx):
            sub=rng.permutation(Gp)[:2*hh]; nd.append(np.nan_to_num(cohen(Mkd[sub[:hh]],Mkd[sub[hh:2*hh]]))[reg].mean())
nd=np.array(nd); dreg=float(d_obs[reg].mean()); p_o=float((1+(nd>=dreg).sum())/(len(nd)+1))
dd=d_obs[mA]; r3=runs_of(dd,np.quantile(np.convolve(dd,np.ones(5)/5,'same'),0.75)); b3,o3=best_overlap(r3)
meth['other']=dict(span=(int(xA[b3[0]]),int(xA[b3[1]])) if b3 else None,overlap=o3,value=float(dd[b3[0]:b3[1]+1].mean()) if b3 else None,p=p_o,region_mean_abs_d=dreg,null_median=float(np.median(nd)))
# ---- single position bootstrap
Mi=np.zeros((len(names),ncol),dtype=np.int8)
for i,sq in enumerate(seqs):
    Mi[i]=[AA.index(ch.upper()) if ch.upper() in AA else 20 for ch in sq]
def freq(rows):
    f=np.zeros((ncol,21))
    for a in range(21): f[:,a]=(Mi[rows]==a).sum(0)
    return f
def jsd(f,g,pc=0.5):
    f=f+pc/21; g=g+pc/21; f=f/f.sum(-1,keepdims=True); g=g/g.sum(-1,keepdims=True); m=(f+g)/2
    kl=lambda x,y:(x*np.log2(x/y)).sum(-1); return 0.5*kl(f,m)+0.5*kl(g,m)
d_nb=e-np.maximum(np.r_[e[0],e[:-1]],np.r_[e[1:],e[-1]]); star=int(d_nb.argmax())
NB=500; cnt_not=0; sep_cnt=np.zeros(n)
for r in range(NB):
    ba=rng.choice(Aidx,len(Aidx)); bb=rng.choice(Bidx,len(Bidx)); eb=(jsd(freq(ba),freq(bb))-nullmed)[mA]
    nb=np.maximum(np.r_[eb[0],eb[:-1]],np.r_[eb[1:],eb[-1]]); sep=eb>nb; sep_cnt+=sep; cnt_not+= (not sep[star])
sp_p=float((1+cnt_not)/(NB+1)); frac_sep_95=float(((sep_cnt/NB)>=0.95).mean())
# ---- sensitivity: partner map across alignments
def partner(cs):
    pa=cs['pA']; pb=cs['pB']; m={}
    for c in range(len(pa)):
        if pa[c]>0: m[int(pa[c])]=int(pb[c])
    return m
maps=[partner(x) for x in (L,F,G)]
unst=[i for i in range(1,511) if len({mm.get(i) for mm in maps})>1]
mapsB=[]
for cs in (L,F,G):
    pa=cs['pA']; pb=cs['pB']; mapsB.append({int(pb[c]):int(pa[c]) for c in range(len(pa)) if pb[c]>0})
unstB=[i for i in range(1,max(mapsB[0])+1) if len({mm.get(i) for mm in mapsB})>1]
res=dict(span_refA=span,span_refB=spanB,cols=[int(cs_),int(ce_)],ell=int(ell),T_sm5=float(T),region_mean_excess=rmean,enrichment_p=enr_p,stat=stat,
 window_tests=wt,finest=finest,methods=meth,single_pos=dict(star_refA=int(xA[star]),d=float(d_nb[star]),p=sp_p,frac_positions_sep95=frac_sep_95,NB=NB),
 unstable_refA=unst,unstable_refB=unstB,n_unstable=len(unst),peak20=dict(start=int(xA[a20]),end=int(xA[a20+19]),mean=float(o20)))
json.dump(res,open('work_aln/resultsA.json','w'),indent=1)
print(json.dumps({k:v for k,v in res.items() if k not in('unstable_refA','unstable_refB')},indent=1)); print('unstable refA',unst); print('unstable refB',unstB)
