import json, numpy as np
F=json.load(open('aln/struct_feat.json')); occ=F['occ']
def mind(key,lo,hi):
    d=occ[key]; return {int(k):v[0] for k,v in d.items() if lo<=int(k)<=hi}
print('TdT frame, transplanted human Pol mu T+D strands: residues with min dist<3.0 A')
for t in ['4QZ8','4I27','4I2A','5D46']:
    d=occ['PolmuDNA_into_'+t]; r=sorted(int(k) for k,v in d.items() if v[0]<3.0); print(t,r)
print('null (same-protein) Pol mu frame, DNA from other Pol mu structure: residues <3.0')
for k in occ:
    if k.startswith('null'):
        d=occ[k]; print(k,sorted(int(a) for a,v in d.items() if v[0]<3.0))
# missing residues in SEQRES for TdT within 375-445
for pid in ['4I27','4I2A','4QZ8','5D46','1JMS']:
    res=set(F['resolved'][pid]); print(pid,'missing in 376-445:',[p for p in range(376,446) if p not in res])
for pid in ['4M04','5TWP','7KSS','4LZD','2IHM']:
    res=set(F['resolved'][pid]); print(pid,'missing in 355-420:',[p for p in range(355,421) if p not in res])
