import sys,json,numpy as np
sys.path.insert(0,'scripts')
from common import *
SEED=20261201
rng=np.random.default_rng(SEED)
names,grp,mat,d=load('aln/linsi.fasta')
z=np.load('aln/colstats_linsi.npz',allow_pickle=True)
obs,nulls,gA,gB,pA,pB=z['obs'],z['nulls'],z['gapA'],z['gapB'],z['posA'],z['posB']
occ=np.maximum(1-gA,1-gB);sc=((occ>=0.25)|(pA>0)|(pB>0))
first=np.where(pA>=140)[0][0]
cols=np.array([j for j in np.where(sc)[0] if j>=first])
exfull=obs-np.median(nulls,axis=0);ex=exfull[cols]
W=21
def rm(x,w): c=np.cumsum(np.insert(x,0,0));return (c[w:]-c[:-w])/w
def scan(vec,w,nperm,rg):
    r=rm(vec,w);mx=r.max();k=int(r.argmax())
    nm=np.array([rm(rg.permutation(vec),w).max() for _ in range(nperm)])
    return r,mx,k,(1+(nm>=mx).sum())/(nperm+1),float(np.quantile(nm,.95))
# primary window
r,mx,k,p,thr=scan(ex,W,2000,rng)
hit=np.where(r>thr)[0]
a0,b0=hit.min(),hit.max()+W-1   # merged significant windows
ca,cb=cols[a0],cols[b0]
def span(c0,c1):
    ra=pA[c0:c1+1][pA[c0:c1+1]>0];rb=pB[c0:c1+1][pB[c0:c1+1]>0]
    return (int(ra.min()),int(ra.max()),int(rb.min()),int(rb.max()))
SA=span(ca,cb)
regcols=cols[(cols>=ca)&(cols<=cb)]
print('region cols',ca,cb,'span refA/refB',SA,'ncols',len(regcols),'max win',mx,'perm p',p,'thr',thr)
out={'col_start':int(ca),'col_end':int(cb),'span':SA,'ncols':int(len(regcols))}
# M1 column divergence numbers
regex=exfull[regcols]
hs=[];
for i in range(nulls.shape[0]): hs.append(np.mean(nulls[i][regcols]))
out['m1']={'name':'mean_excess_JSD_21state','value':float(regex.mean()),'obs_mean_jsd':float(obs[regcols].mean()),
 'null_mean':float(np.mean(hs)),'null_p95':float(np.quantile(hs,.95)),'perm_p':float(p),'scan_max':float(mx),'window':int(W),
 'span_refA':[SA[0],SA[1]]}
# granularity window tests
wt=[]
for w in (1,3,5,7,9,11,15,21,31,51):
    _,mxw,_,pw,_=scan(ex,w,2000,rng);wt.append({'window_residues':w,'p_value':float(pw),'max_window_mean_excess_jsd':float(mxw)})
out['window_tests']=wt
# M2 profile HMM
def parse(path):
    em={};started=False;lines=open(path).read().split('\n');i=0
    while i<len(lines):
        if lines[i].startswith('HMM '): i+=3;break
        i+=1
    while i<len(lines):
        t=lines[i].split()
        if lines[i].startswith('//') : break
        if len(t)>=23 and t[0].isdigit():
            em[int(t[21])-1]=np.exp(-np.array([float(x) for x in t[1:21]]))
            i+=2
        else: i+=1
    return em
def hjs(ea,eb):
    m=0.5*(ea+eb);return 0.5*(ea*np.log2(ea/m)).sum()+0.5*(eb*np.log2(eb/m)).sum()
EA,EB=parse('hmm/A_full.hmm'),parse('hmm/B_full.hmm')
common=[int(c) for c in cols if c in EA and c in EB]
hv=np.array([hjs(EA[c],EB[c]) for c in common]);hc=np.array(common)
nullh=[]
for pp in range(10):
    for g in 'AB':
        e1,e2=parse('hmm/%s_p%d_h1.hmm'%(g,pp)),parse('hmm/%s_p%d_h2.hmm'%(g,pp))
        nullh.append({c:hjs(e1[c],e2[c]) for c in common if c in e1 and c in e2})
nullmed=np.array([np.median([n[c] for n in nullh if c in n]) for c in common])
hex_=hv-nullmed
rh,mxh,kh,ph,thh=scan(hex_,W,2000,rng)
hh=np.where(rh>thh)[0]
hspan=None
if len(hh):
    # windows overlapping nomination best
    ws=[(hc[a],hc[a+W-1]) for a in hh]
else: ws=[]
# returned window = best (max) window
bw=(int(hc[kh]),int(hc[kh+W-1]))
sp=span(bw[0],bw[1])
reg=(hc>=ca)&(hc<=cb)
nm=[np.mean([n[c]-0 for c in hc[reg] if c in n]) for n in nullh]
out['m2']={'name':'mean_excess_hmm_emission_JS_bits','value':float(hex_[reg].mean()),'obs_mean_js':float(hv[reg].mean()),
 'null_mean':float(np.mean(nm)),'null_p95':float(np.quantile(nm,.95)),'perm_p':float(ph),'scan_max':float(mxh),'window':W,
 'span_refA':[sp[0],sp[1]],'span_refB':[sp[2],sp[3]],'n_match_cols_in_region':int(reg.sum()),'n_sig_windows':int(len(hh))}
# M3 between/within distance ratio (Fst-like)
Ai=np.where(grp=='A')[0];Bi=np.where(grp=='B')[0];M=mat[:,cols]
def pairs(i1,i2,n,same):
    out=[]
    while len(out)<n:
        a=rng.choice(i1);b=rng.choice(i2)
        if same and a==b: continue
        out.append((a,b))
    return np.array(out)
def mm(prs): return (M[prs[:,0]]!=M[prs[:,1]]).mean(0)
dB=mm(pairs(Ai,Bi,4000,False));dW=0.5*(mm(pairs(Ai,Ai,4000,True))+mm(pairs(Bi,Bi,4000,True)))
def fst(dBv,dWv,w): 
    return 1-rm(dWv,w)/rm(dBv,w)
fv=fst(dB,dW,W);kf=int(fv.argmax())
# permutation of columns jointly
nmaxf=[]
for _ in range(1000):
    pr=rng.permutation(len(dB));nmaxf.append(fst(dB[pr],dW[pr],W).max())
pf=(1+(np.array(nmaxf)>=fv.max()).sum())/1001
# null: split-half within A
def fnull():
    outn=[]
    for _ in range(20):
        pm=rng.permutation(Ai);h=len(pm)//2;a1,a2=pm[:h],pm[h:2*h]
        db=mm(pairs(a1,a2,2000,False));dw=0.5*(mm(pairs(a1,a1,2000,True))+mm(pairs(a2,a2,2000,True)))
        outn.append((db,dw))
    return outn
fn=fnull()
regf=(cols>=ca)&(cols<=cb)
fst_reg=float(1-dW[regf].mean()/dB[regf].mean())
fnull_reg=[1-dw[regf].mean()/db[regf].mean() for db,dw in fn]
bwf=(int(cols[kf]),int(cols[kf+W-1]));sf=span(*bwf)
out['m3']={'name':'between_vs_within_p_distance_ratio_Fst','value':fst_reg,'null_mean':float(np.mean(fnull_reg)),
 'null_p95':float(np.quantile(fnull_reg,.95)),'perm_p':float(pf),'scan_max':float(fv.max()),'window':W,'span_refA':[sf[0],sf[1]],'span_refB':[sf[2],sf[3]]}
# bootstrap single-position test
bres=[];peak=int(regcols[np.argmax(exfull[regcols])])
Msub=mat[:,cols];Asub=Msub[grp=='A'];Bsub=Msub[grp=='B']
med=np.median(nulls,axis=0)[cols]
above=np.zeros(len(cols))
NB=300
for _ in range(NB):
    a=Asub[rng.integers(0,len(Asub),len(Asub))];b=Bsub[rng.integers(0,len(Bsub),len(Bsub))]
    e=jsd(counts(a),counts(b))-med
    nb=np.maximum(np.r_[-9,e[:-1]],np.r_[e[1:],-9])
    above+=(e>nb)
pi=1-above/NB   # fraction of resamples where column is NOT above both neighbours
inreg=(cols>=ca)&(cols<=cb)
pk=int(np.where(cols==peak)[0][0])
out['single']={'peak_col':peak,'peak_refA':int(pA[peak]),'peak_refB':int(pB[peak]),'boot_p_not_above_neighbours_peak':float(pi[pk]),
 'n_region_cols_p_lt_0.05':int((pi[inreg]<0.05).sum()),'n_region_cols':int(inreg.sum()),'n_all_cols_p_lt_0.05':int((pi<0.05).sum()),'n_all_cols':len(cols),
 'perm_p_w1':[x['p_value'] for x in wt if x['window_residues']==1][0],'n_boot':NB}
json.dump(out,open('aln/methods.json','w'),indent=1)
print(json.dumps(out,indent=1))
