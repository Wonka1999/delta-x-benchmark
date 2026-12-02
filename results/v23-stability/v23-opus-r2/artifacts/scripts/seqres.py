import sys,json
sys.path.insert(0,'scripts'); import cif
AA3=cif.AA3
targets={'4I27':'A','4QZ8':'A','5D46':'A','4M04':'A','5TWP':'A','2IHM':'A'}
out={}
for pid,ch in targets.items():
    lp=cif._loops('struct/%s.cif'%pid)
    sch=[r for r in lp.get('_pdbx_poly_seq_scheme',[]) if r.get('pdb_strand_id')==ch]
    d=cif.load('struct/%s.cif'%pid); ca=cif.ca_by_chain(d)[ch]; obs=set(ca)
    rows=[]
    for r in sch:
        a=r.get('auth_seq_num'); p=r.get('pdb_seq_num')
        rows.append({'seq_id':int(r['seq_id']),'mon':r.get('mon_id'),
                     'pdb_seq_num':(int(p) if p not in ('?','.',None) else None),
                     'auth_seq_num':(int(a) if a not in ('?','.',None) else None)})
    inseqres=set(x['pdb_seq_num'] for x in rows if x['pdb_seq_num'] is not None)
    lo=min(inseqres); hi=max(inseqres)
    missing_from_seqres=[n for n in range(lo,hi+1) if n not in inseqres]
    unmodelled=[n for n in sorted(inseqres) if n not in obs]
    out[pid]={'chain':ch,'n_seqres':len(rows),'seqres_pdbnum_range':[lo,hi],
      'missing_from_seqres_within_range':missing_from_seqres,
      'in_seqres_not_in_coords':unmodelled,'n_obs':len(obs)}
    print(pid,'seqres',len(rows),'range',lo,hi,'| internal construct gaps:',missing_from_seqres,
          '| disordered(in SEQRES, no coords):',unmodelled)
json.dump(out,open('struct/seqres.json','w'),indent=1)
