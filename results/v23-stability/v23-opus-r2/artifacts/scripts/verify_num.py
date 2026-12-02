import sys,json
sys.path.insert(0,'scripts'); import cif
def rd(p):
    d={};n=None
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): n=l[1:];d[n]=''
        elif n: d[n]+=l
    return d
R=rd('data/refs.fasta')
targets={'4I27':('A','mTdT|P09838'),'4QZ8':('A','mTdT|P09838'),'5D46':('A','mTdT|P09838'),
         '4M04':('A','hPolmu|Q9NP87'),'5TWP':('A','hPolmu|Q9NP87'),'2IHM':('A','mPolmu|Q9JIW4')}
res={}
for pid,(ch,ref) in targets.items():
    d=cif.load('struct/%s.cif'%pid); ca=cif.ca_by_chain(d)[ch]
    seq=R[ref]
    ks=sorted(ca); match=0; tot=0; mism=[]
    for k in ks:
        if 1<=k<=len(seq):
            tot+=1
            if seq[k-1]==ca[k][3]: match+=1
            else: mism.append((k,seq[k-1],ca[k][3]))
    # coordinate gaps within observed range
    gaps=[]; prev=None
    for k in ks:
        if prev is not None and k!=prev+1: gaps.append((prev+1,k-1))
        prev=k
    # SEQRES from entity_poly_seq for the entity of this chain
    ent=None
    for e in d['entity_poly']:
        if ch in (e.get('pdbx_strand_id') or '').split(','): ent=e.get('entity_id')
    nseqres=sum(1 for r in d['entity_poly_seq'] if r.get('entity_id')==ent)
    res[pid]=dict(chain=ch,ref=ref,n_obs=len(ks),first=ks[0],last=ks[-1],identity=round(match/max(tot,1),4),
                  n_compared=tot,mismatches=mism[:12],gaps=gaps,entity=ent,n_seqres=nseqres)
    print(pid,ch,ref,'obs',len(ks),ks[0],'-',ks[-1],'id',round(match/max(tot,1),3),'of',tot,'gaps',gaps,'seqres',nseqres)
    if mism[:6]: print('   mismatch sample',mism[:6])
json.dump(res,open('struct/numbering.json','w'),indent=1)
