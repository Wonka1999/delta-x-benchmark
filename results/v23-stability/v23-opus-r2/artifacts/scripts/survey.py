import sys,json
sys.path.insert(0,'scripts'); import cif
for pid in sys.argv[1:]:
    d=cif.load('struct/%s.cif'%pid)
    ca=cif.ca_by_chain(d); nu=cif.nucleic_atoms(d)
    print('==',pid)
    for ch,r in ca.items():
        ks=sorted(r); print('  prot chain',ch,'n',len(ks),'range',ks[0],ks[-1])
    chs=sorted(set(p[3] for p in nu))
    print('  nucleic chains',chs,'atoms',len(nu))
    for r in d['struct_ref_seq'][:8]:
        print('  ref',r.get('pdbx_strand_id'),r.get('pdbx_db_accession'),r.get('seq_align_beg'),r.get('seq_align_end'),r.get('db_align_beg'),r.get('db_align_end'),r.get('pdbx_auth_seq_align_beg'),r.get('pdbx_auth_seq_align_end'))
