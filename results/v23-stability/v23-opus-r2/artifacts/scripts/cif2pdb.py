import sys
sys.path.insert(0,'scripts'); import cif
pid,ch,kind,outp=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
d=cif.load('struct/%s.cif'%pid)
n=0
with open(outp,'w') as f:
    for a in d['atom_site']:
        if a.get('pdbx_PDB_model_num','1')!='1': continue
        c=a.get('auth_asym_id',a.get('label_asym_id'))
        comp=a.get('label_comp_id')
        isprot=comp in cif.AA3; isnuc=comp in cif.NUC
        if kind=='prot' and not isprot: continue
        if kind=='nuc' and not isnuc: continue
        if ch!='*' and c!=ch: continue
        alt=a.get('label_alt_id','.')
        if alt not in ('.','A'): continue
        try: rn=int(a['auth_seq_id'])
        except: continue
        name=a.get('auth_atom_id',a.get('label_atom_id')).strip('"')
        el=a.get('type_symbol','C')
        if el=='H': continue
        nm=(' %-3s'%name)[:4] if len(name)<4 else name
        f.write("ATOM  %5d %4s %3s %1s%4d    %8.3f%8.3f%8.3f  1.00  0.00          %2s\n"%(
            n+1,nm,('GLY' if comp=='MSE' and False else comp)[:3],c[:1],rn,
            float(a['Cartn_x']),float(a['Cartn_y']),float(a['Cartn_z']),el[:2]))
        n+=1
    f.write('TER\nEND\n')
print(outp,n,'atoms')
