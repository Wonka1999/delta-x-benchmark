import sys,json,numpy as np
cand=json.load(open('dx04/results/screen.json'))['candidates']
def prof(pid,side):
    pr=json.load(open('dx04/results/%s.pairs.json'%pid)); d={}
    for r1,a1,r2,a2,dd,mk in pr: d[r1 if side==1 else r2]=dd
    return d
T04=prof('T04',2)   # refB (7CO6) numbering, mouse-vs-human Pol mu
T03=prof('T03',1)   # refB numbering, human Pol mu vs human Pol mu
T01=prof('T01',2)   # refB numbering, cross-subfamily
out=[]
for c in cand:
    rb=c['refB']
    if not rb: out.append(None); continue
    lo,hi=rb
    def m(d): 
        v=[d[k] for k in range(lo,hi+1) if k in d]
        return (float(np.mean(v)),len(v)) if v else (None,0)
    a=m(T01);b=m(T04);cc=m(T03)
    out.append({'refA':c['refA'],'refB':rb,'cross_subfamily_refB':a[0],'cross_species_polmu_null':b[0],'same_species_polmu_null':cc[0],'n':a[1]})
    print('refA %s refB %s  cross=%s  crossSpeciesNull=%s  sameSpeciesNull=%s (n=%d)'%(c['refA'],rb,
      ('%.2f'%a[0]) if a[0] else 'NA',('%.2f'%b[0]) if b[0] else 'NA',('%.2f'%cc[0]) if cc[0] else 'NA',a[1]))
json.dump(out,open(sys.argv[1],'w'),indent=1)
