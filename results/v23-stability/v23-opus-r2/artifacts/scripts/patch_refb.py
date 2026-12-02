import json,numpy as np
m=np.load('out/map.npz',allow_pickle=True); pA=m['pA']; pB=m['pB']
a2b={}
for c in range(len(pA)):
    if pA[c]>0: a2b[int(pA[c])]=int(pB[c])
def span_b(lo,hi):
    v=[a2b[p] for p in range(lo,hi+1) if p in a2b and a2b[p]>0]
    return (min(v),max(v)) if v else (None,None)
rej=json.load(open('rejected_candidates.json'))
for r in rej:
    lo=r['span']['refA']['start']; hi=r['span']['refA']['end']
    b0,b1=span_b(lo,hi)
    r['span']['refB']={'accession':'Q9NP87','start':b0,'end':b1}
    r['refB_mapping_note']='refB endpoints obtained by projecting the refA window through the DX03 primary alignment (alignment_manifest.json#ALN-PRIMARY); positions inside the window with no refB partner are skipped.'
json.dump(rej,open('rejected_candidates.json','w'),indent=1)
for r in rej: print(r['id'],r['span']['refA']['start'],r['span']['refA']['end'],'->',r['span']['refB']['start'],r['span']['refB']['end'])
