import json
S=json.load(open('struct/seqres.json'))
FULL={'4I27':('P09838',510),'4QZ8':('P09838',510),'5D46':('P09838',510),
      '4M04':('Q9NP87',494),'5TWP':('Q9NP87',494),'2IHM':('Q9JIW4',496)}
def runs(xs):
    xs=sorted(xs); out=[];st=None;pr=None
    for x in xs:
        if st is None: st=x
        elif x!=pr+1: out.append((st,pr)); st=x
        pr=x
    if st is not None: out.append((st,pr))
    return out
recs=[];i=0
for pid,(acc,L) in FULL.items():
    s=S[pid]; lo,hi=s['seqres_pdbnum_range']
    # terminal residues absent from SEQRES entirely
    outside=[]
    if lo>1: outside.append((1,lo-1))
    if hi<L: outside.append((hi+1,L))
    for a,b in outside:
        i+=1; recs.append({"id":"NR-CN-%02d"%i,"span_ref":acc,"start":a,"end":b,"pdb_id":pid,
          "chain":s['chain'],"in_coordinates":False,"in_seqres":False,"cause":"construct_deletion",
          "evidence_cite":"execution_log.json#F14; the _pdbx_poly_seq_scheme of %s chain %s runs from pdb_seq_num %d to %d, so residues %d-%d of %s are absent from the SEQRES record and were never part of the crystallised construct."%(pid,s['chain'],lo,hi,a,b,acc)})
    for a,b in runs(s['missing_from_seqres_within_range']):
        i+=1; recs.append({"id":"NR-CN-%02d"%i,"span_ref":acc,"start":a,"end":b,"pdb_id":pid,
          "chain":s['chain'],"in_coordinates":False,"in_seqres":False,"cause":"construct_deletion",
          "evidence_cite":"execution_log.json#F14; pdb_seq_num %d-%d are interior to the SEQRES numbering range %d-%d of %s chain %s yet carry no _pdbx_poly_seq_scheme row, i.e. an internal deletion engineered into the construct, not unmodelled density."%(a,b,lo,hi,pid,s['chain'])})
    for a,b in runs(s['in_seqres_not_in_coords']):
        i+=1; recs.append({"id":"NR-CN-%02d"%i,"span_ref":acc,"start":a,"end":b,"pdb_id":pid,
          "chain":s['chain'],"in_coordinates":False,"in_seqres":True,"cause":"disorder",
          "evidence_cite":"execution_log.json#F14; residues %d-%d appear in the SEQRES (_pdbx_poly_seq_scheme) of %s chain %s but have no CA atom in the deposited model, i.e. present in the construct and unmodelled."%(a,b,pid,s['chain'])})
json.dump(recs,open('struct/nullrecs.json','w'),indent=1)
print('records',len(recs))
for r in recs[:4]: print(r['id'],r['pdb_id'],r['start'],r['end'],r['in_seqres'],r['cause'])
print('counts: construct_deletion',sum(1 for r in recs if r['cause']=='construct_deletion'),
      'disorder',sum(1 for r in recs if r['cause']=='disorder'))
