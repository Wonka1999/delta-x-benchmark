import json
m=json.load(open('out5_map.json'))
def runs(s):
    s=sorted(s); r=[]
    for p in s:
        if r and p==r[-1][1]+1: r[-1][1]=p
        else: r.append([p,p])
    return r
for k,v in m.items():
    sq=sorted(v['seqres_ref_pos']); g=runs([p for p in range(sq[0],sq[-1]+1) if p not in set(sq)])
    if g: print(k,v['ref'],'seqres range',sq[0],sq[-1],'INTERNAL SEQRES GAPS (construct deletions):',g)
print('entries',len(m))
import collections
print(collections.Counter((v['ref'],v['seqres_ref_pos'][0],v['seqres_ref_pos'][-1]) for v in m.values()).most_common(12))
