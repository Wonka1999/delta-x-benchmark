import json
m=json.load(open('out5_map.json'))
def runs(s):
    s=sorted(s); r=[]
    for p in s:
        if r and p==r[-1][1]+1: r[-1][1]=p
        else: r.append([p,p])
    return r
spans={'mTdT':(377,403),'mPolmu':(362,387),'hPolmu':(362,387)}
for k,v in m.items():
    if v['pdb'] in ('6GO3','6GO4','6GO5','6GO6','6GO7'): pass
    lo,hi=spans[v['ref']]; co=set(v['coord_ref_pos']); sq=set(v['seqres_ref_pos'])
    absent=[p for p in range(lo,hi+1) if p not in co]; notseq=[p for p in range(lo,hi+1) if p not in sq]
    if k.split('_')[0] in ('4I27','4I2E','4QZ9','1JMS','1KEJ','4M04','4LZD','4YD1','2IHM','5TWP','7CO6','6GO5','4I28','4I2B','4I2F'):
        # internal gaps over whole chain
        allgaps=runs([p for p in range(min(sq),max(sq)+1) if p in sq and p not in co])
        print(k,v['ref'],'span absent coords:',runs(absent),'absent seqres:',runs(notseq),'| all SEQRES-present-but-no-coords runs:',allgaps)
