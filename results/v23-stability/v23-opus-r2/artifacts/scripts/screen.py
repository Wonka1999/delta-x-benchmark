import json,numpy as np,sys
rows=[l.rstrip('\n').split('\t') for l in open('superposition.tsv')][1:]
D={}
for r in rows:
    D.setdefault(r[0],{})[int(r[4])]=float(r[8])
dist=json.load(open('struct/distances.json'))
down={int(k):v for k,v in dist['own'].items()}
dtpl={int(k):v for k,v in dist['polmu_template_4M04'].items()}
f1=D['F01']           # TdT(4I27) vs Polmu(4M04), keyed by TdT resnum
null_same_tdt=D['F02']; null_same_tdt2=D['F05']; null_same_pm=D['F03']; null_cross_pm=D['F04']
ks=sorted(f1)
W=9
sm={}
for i,k in enumerate(ks):
    w=[f1[x] for x in ks[max(0,i-W//2):i+W//2+1]]
    sm[k]=float(np.mean(w))
top=sorted(sm,key=lambda k:-sm[k])
sel=[]
for t in top:
    if all(abs(t-s)>12 for s in sel): sel.append(t)
    if len(sel)>=8: break
print('deviation screen (TdT frame), window=9:')
out=[]
for t in sorted(sel):
    i=ks.index(t); lo=ks[max(0,i-4)]; hi=ks[min(len(ks)-1,i+4)]
    # same-protein nulls at the same TdT positions
    nt=[null_same_tdt[k] for k in range(lo,hi+1) if k in null_same_tdt]
    nt2=[null_same_tdt2[k] for k in range(lo,hi+1) if k in null_same_tdt2]
    o=[f1[k] for k in range(lo,hi+1) if k in f1]
    dd=[down[k] for k in range(lo,hi+1) if k in down]
    dt=[dtpl[k] for k in range(lo,hi+1) if k in dtpl]
    rec=dict(center=int(t),span_refA=[int(lo),int(hi)],mean_dev=float(np.mean(o)),
      same_protein_null_4QZ8=float(np.mean(nt)) if nt else None,
      same_protein_null_5D46=float(np.mean(nt2)) if nt2 else None,
      ratio_to_null=float(np.mean(o)/np.mean(nt)) if nt else None,
      min_dist_own_ssDNA=float(min(dd)) if dd else None,
      min_dist_superposed_template=float(min(dt)) if dt else None)
    out.append(rec); print(' ',json.dumps(rec))
# same-protein null distributions overall
for nm,d in [('TdT_4I27_vs_4QZ8',null_same_tdt),('TdT_4I27_vs_5D46',null_same_tdt2),
             ('Polmu_4M04_vs_5TWP',null_same_pm),('Polmu_human_vs_mouse_4M04_2IHM',null_cross_pm)]:
    v=np.array(list(d.values()))
    print(nm,'n',len(v),'median %.3f mean %.3f q95 %.3f max %.3f'%(np.median(v),v.mean(),np.quantile(v,0.95),v.max()))
v1=np.array(list(f1.values()))
print('CROSS-SUBFAMILY TdT_vs_Polmu n',len(v1),'median %.3f q95 %.3f max %.3f'%(np.median(v1),np.quantile(v1,0.95),v1.max()))
json.dump({'screen':out,
  'nulls':{nm:{'n':len(d),'median':float(np.median(list(d.values()))),'q95':float(np.quantile(list(d.values()),0.95)),'max':float(max(d.values()))}
     for nm,d in [('TdT_4I27_vs_4QZ8',null_same_tdt),('TdT_4I27_vs_5D46',null_same_tdt2),
      ('Polmu_4M04_vs_5TWP',null_same_pm),('Polmu_human_vs_mouse_4M04_2IHM',null_cross_pm),
      ('cross_subfamily_F01',f1)]}},open('struct/screen.json','w'),indent=1)
# coverage of nominated span in the cross-subfamily superposition
span=[k for k in range(378,398) if k in f1]
print('aligned positions inside nominated span 378-397 present in F01:',span)
