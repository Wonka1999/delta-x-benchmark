import sys,os
sys.path.insert(0,'run'); from cifutil import *
# write per-chain PDB files (protein) and a DNA-atoms file, keeping auth numbering
def write(pid, chain, outp, kind='protein'):
    rows=atoms('dx04/struct/%s.cif'%pid)
    n=0
    with open(outp,'w') as f:
        for r in rows:
            if r['group_PDB'] not in ('ATOM','HETATM'): continue
            if r['auth_asym_id']!=chain: continue
            if r.get('label_alt_id') not in ('.','A','?'): continue
            comp=r['label_comp_id']
            isprot = comp in AA3
            isdna = comp in ('DA','DT','DG','DC','DU')
            if kind=='protein' and not isprot: continue
            if kind=='dna' and not isdna: continue
            if r['type_symbol']=='H': continue
            try: resi=int(r['auth_seq_id'])
            except: continue
            name=r['label_atom_id'].strip('"')
            f.write("ATOM  %5d %-4s %3s %1s%4d    %8.3f%8.3f%8.3f  1.00  0.00          %2s\n"%(
                (n+1)%99999, (' '+name)[:4] if len(name)<4 else name, comp[:3], 'A', resi,
                float(r['Cartn_x']),float(r['Cartn_y']),float(r['Cartn_z']), r['type_symbol'][:2]))
            n+=1
        f.write("END\n")
    return n
jobs=eval(sys.argv[1])
for pid,ch,outp,kind in jobs:
    print(pid,ch,kind,write(pid,ch,outp,kind),outp)
