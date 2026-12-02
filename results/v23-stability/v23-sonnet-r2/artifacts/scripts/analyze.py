"""Main DX03 analysis on primary alignment (L-INS-i). usage: analyze.py SEED THRQ OUTJSON"""
import sys, json, numpy as np, re
sys.path.insert(0,'scripts'); from common import *
rng=np.random.default_rng(int(sys.argv[1])); THRQ=float(sys.argv[2]); OUT=sys.argv[3]
ALN='logs/mafft_linsi.stdout'; TAG='linsi'
names,seqs,ia,ib=load_aln(ALN); mA,mB=refmaps(seqs,ia,ib)
Lc=len(seqs[0]); N=len(seqs)
d=np.load(f'aln/{TAG}.npz'); obs=d['obs']; nullq=d['nullq']; null95=d['null95']; gA=d['gapA']; gB=d['gapB']; isA=d['isA']
ng=1-(gA*isA.sum()+gB*(~isA).sum())/N
sc=np.where(ng>=0.1)[0]; n=len(sc)
def span_ref(c1,c2):
    ra=[mA[c] for c in range(c1,c2+1) if c in mA]; rb=[mB[c] for c in range(c1,c2+1) if c in mB]
    return (min(ra),max(ra)) if ra else None,(min(rb),max(rb)) if rb else None
# ---- column_scores.tsv
with open('column_scores.tsv','w') as f:
    f.write('refA_pos\trefB_pos\trefA_res\trefB_res\tJSD_bits\tnull_quantile\taln_col\n')
    for c in sc:
        if c in mA or c in mB:
            f.write('%s\t%s\t%s\t%s\t%.5f\t%.4f\t%d\n'%(mA.get(c,'-'),mB.get(c,'-'),seqs[ia][c] if c in mA else '-',seqs[ib][c] if c in mB else '-',obs[c],nullq[c],c+1))
# ---- per-column statistics of other families on scorable columns
X=np.array([[AA.find(ch) if ch in AA else (20 if ch=='-' else 20) for ch in s.upper()] for s in seqs],dtype=np.int8)
# classifier: 5-fold CV naive Bayes held-out log-odds margin per column (gap = state)
y=isA.astype(int); folds=np.zeros(N,int)
for cls in (0,1):
    idx=rng.permutation(np.where(y==cls)[0]); folds[idx]=np.arange(len(idx))%5
marg=np.zeros(Lc); 
for k in range(5):
    tr=folds!=k; te=~tr
    def lp(cls):
        sel=tr&(y==cls); cnt=np.stack([(X[sel]==s).sum(0) for s in range(21)],1)+0.5
        return np.log(cnt/cnt.sum(1,keepdims=True))
    lA,lB=lp(1),lp(0)
    idxs=np.arange(Lc)
    for cls in (0,1):
        t=np.where(te&(y==cls))[0]
        llr=(lA[idxs[None,:],X[t]]-lB[idxs[None,:],X[t]])
        marg+= (1 if cls==1 else -1)*llr.mean(0)/10.0     # avg over 5 folds and 2 classes (balanced)
# profile model: emission JSD between per-subfamily HMMs
def parse_hmm(p):
    E=[];
    for l in open(p):
        t=l.split()
        if len(t)>=22 and t[0].isdigit():
            E.append([0.0 if v=='*' else np.exp(-float(v)) for v in t[1:21]])
    return np.array(E)
def colmap(afa):
    nm,sq=rd(afa); return [c for c in range(Lc) if any(s[c] not in '-.' for s in sq)]
EA,EB=parse_hmm('aln/linsi_A.hmm'),parse_hmm('aln/linsi_B.hmm')
cA_,cB_=colmap('aln/linsi_A.afa'),colmap('aln/linsi_B.afa')
print('HMM states',len(EA),len(EB),'mapped cols',len(cA_),len(cB_))
assert len(EA)==len(cA_) and len(EB)==len(cB_)
pm=np.full(Lc,np.nan)
da=dict(zip(cA_,EA)); db=dict(zip(cB_,EB))
for c in range(Lc):
    if c in da and c in db:
        p,q=da[c]+1e-9,db[c]+1e-9; m=.5*(p+q); pm[c]=.5*(p*np.log2(p/m)).sum()+.5*(q*np.log2(q/m)).sum()
stats={'column_divergence':obs,'profile_model':np.nan_to_num(pm),'classifier':marg}
fam_name={'column_divergence':'weighted per-column JSD (A vs B, gap as state)','profile_model':'per-state JSD between subfamily profile HMM emissions (hmmbuild)','classifier':'held-out naive-Bayes log-odds margin (5-fold CV)'}
W=10; P=5000
def region_from(v,w=W,thr_q=THRQ):
    e=v[sc]; o=wmeans(e,w); pk=int(o.argmax())
    mxs=np.array([wmeans(rng.permutation(e),w) for _ in range(P)])
    thr=np.quantile(mxs,thr_q)              # window-mean threshold, any window
    null_max=mxs.max(1)
    p=(np.sum(null_max>=o.max())+1)/(P+1)
    # contiguous run of windows >= thr containing the peak
    lo=pk
    while lo-1>=0 and o[lo-1]>=thr: lo-=1
    hi=pk
    while hi+1<len(o) and o[hi+1]>=thr: hi+=1
    s_i,e_i=lo,hi+w-1                       # scorable-index span
    c1,c2=int(sc[s_i]),int(sc[e_i])
    ra,rb=span_ref(c1,c2)
    return dict(peak_win_mean=float(o.max()),thr=float(thr),null_max99=float(np.quantile(null_max,0.99)),p_max=float(p),
                cols=[c1,c2],refA=ra,refB=rb,mean_in_span=float(e[s_i:e_i+1].mean()),nsc=int(e_i-s_i+1))
out={'n_scorable':int(n),'Lc':Lc,'methods':{}}
for k,v in stats.items(): out['methods'][k]=region_from(v); print(k,out['methods'][k])
json.dump(out,open(OUT,'w'),indent=1,default=float)
np.savez('aln/stats_all.npz',pm=pm,marg=marg)
