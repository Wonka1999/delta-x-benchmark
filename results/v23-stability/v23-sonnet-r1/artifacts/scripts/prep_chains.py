import json, warnings
warnings.filterwarnings('ignore')
from Bio.PDB import PDBParser, PDBIO, Select
P=json.load(open('pdb/parsed.json')); res={}
cm={'MSE','SEP','TPO','PTR','CSO'}
for pid,e in P.items():
    st=PDBParser(QUIET=True).get_structure(pid,f'pdb/{pid}.pdb')[0]
    for c,d in e['chains'].items():
        if c!='A': continue
        prot=[r for r in st[c] if (r.id[0]==' ' or r.get_resname() in cm) and 'CA' in r]
        rp={ (v[0],v[1]):int(k) for k,v in d['coord_resnums'].items()}
        class S(Select):
            def accept_residue(self,r): return r in prot
            def accept_atom(self,a): return not a.is_disordered() or a.get_altloc() in ('A',' ')
        io=PDBIO(); io.set_structure(st[c]); io.save(f'chains/{pid}_{c}.pdb',S())
        res[f'{pid}_{c}']=[[r.id[1],r.id[2].strip(),r.get_resname(),rp.get((r.id[1],r.id[2].strip()))] for r in prot]
json.dump(res,open('chains/resmap.json','w')); print({k:len(v) for k,v in res.items()})
