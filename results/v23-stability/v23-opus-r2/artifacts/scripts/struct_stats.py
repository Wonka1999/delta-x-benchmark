import sys,json,numpy as np
sys.path.insert(0,'scripts'); import cif
rng=np.random.default_rng(int(sys.argv[1]))
def atoms(p,chains=None):
    out=[]
    for l in open(p):
        if l.startswith('ATOM'):
            ch=l[21]; rn=int(l[22:26])
            if chains and ch not in chains: continue
            out.append((ch,rn,l[12:16].strip(),np.array([float(l[30:38]),float(l[38:46]),float(l[46:54])])))
    return out
def readmat(p):
    rows=[]
    for l in open(p):
        t=l.split()
        if len(t)==5 and t[0] in ('0','1','2'): rows.append([float(x) for x in t[1:]])
    m=np.array(rows); return m[:,0],m[:,1:]
tdt=atoms('struct/4I27_A_prot.pdb')
tdt_dna=atoms('struct/4I27_nuc.pdb')
pm_dna=atoms('struct/4M04_nuc.pdb')
pm2_dna=atoms('struct/2IHM_nuc.pdb')
t8,R8=readmat('struct/F08.mat'); t9,R9=readmat('struct/F09.mat')
pm_dna_t=[(c,r,n,t8+R8.dot(x)) for c,r,n,x in pm_dna]
pm2_dna_t=[(c,r,n,t9+R9.dot(x)) for c,r,n,x in pm2_dna]
# per-TdT-residue minimum distances
def mindist(resatoms,target):
    T=np.array([x[3] for x in target])
    out={}
    for ch,rn,nm,x in resatoms:
        d=np.sqrt(((T-x)**2).sum(1)).min()
        out[rn]=min(out.get(rn,1e9),float(d))
    return out
d_own=mindist(tdt,tdt_dna)                    # TdT residue -> its own ssDNA primer
d_tpl=mindist(tdt,[a for a in pm_dna_t if a[0]=='T'])   # -> Pol mu TEMPLATE strand, superposed
d_pmall=mindist(tdt,pm_dna_t)
d_pm2tpl=mindist(tdt,[a for a in pm2_dna_t if a[0] in ('T','U')])
json.dump({'own':d_own,'polmu_template_4M04':d_tpl,'polmu_all_4M04':d_pmall,'polmu_template_2IHM':d_pm2tpl},
          open('struct/distances.json','w'),indent=0)
SPAN=(378,397)
obs=[r for r in sorted(d_own) if SPAN[0]<=r<=SPAN[1]]
print('TdT 4I27 observed residues in span',obs)
for nm,dd in [('own_ssDNA_primer',d_own),('polmu_template_4M04',d_tpl),('polmu_template_2IHM',d_pm2tpl)]:
    v=[dd[r] for r in obs]
    allv=np.array(list(dd.values()))
    print(' ',nm,'span min %.2f'%min(v),'span median %.2f'%np.median(v),
          '| protein-wide median %.2f'%np.median(allv),'min %.2f'%allv.min())
# occlusion statistic: how many TdT residues come within 4.0 A of the superposed template strand
thr=4.0
occl=[r for r in d_tpl if d_tpl[r]<thr]
print('TdT residues within %.1f A of superposed Pol mu template strand:'%thr,sorted(occl))
inspan=[r for r in occl if SPAN[0]<=r<=SPAN[1]]
print('  of which inside nominated span:',sorted(inspan))
# permutation null for occlusion enrichment: random same-size contiguous windows of observed residues
res_sorted=sorted(d_tpl); W=len([r for r in res_sorted if SPAN[0]<=r<=SPAN[1]])
obs_frac=len(inspan)/W
cnt=0; NS=100000
idx=np.arange(len(res_sorted)-W)
starts=rng.integers(0,len(res_sorted)-W,NS)
occset=set(occl)
arr=np.array([1 if r in occset else 0 for r in res_sorted])
cs=np.concatenate([[0],np.cumsum(arr)])
nullf=(cs[starts+W]-cs[starts])/W
p=float(max((nullf>=obs_frac).sum()/NS,1/NS))
print('occlusion fraction in span %.3f vs null mean %.3f q95 %.3f p=%.5f'%(obs_frac,nullf.mean(),np.quantile(nullf,0.95),p))
json.dump({'span':SPAN,'W':W,'occluding_residues_in_span':sorted(inspan),'occluding_all':sorted(occl),
 'obs_fraction':obs_frac,'null_mean':float(nullf.mean()),'null_q95':float(np.quantile(nullf,0.95)),
 'p_value':p,'n_perm':NS,'threshold_angstrom':thr,
 'span_min_dist_own_ssDNA':float(min(d_own[r] for r in obs)),
 'span_min_dist_polmu_template_4M04':float(min(d_tpl[r] for r in obs)),
 'span_min_dist_polmu_template_2IHM':float(min(d_pm2tpl[r] for r in obs)),
 'protein_wide_median_dist_template':float(np.median(list(d_tpl.values())))},
 open('struct/occlusion.json','w'),indent=1)
