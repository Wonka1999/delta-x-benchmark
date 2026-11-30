import json,sys,numpy as np
from Bio.Data.IUPACData import protein_letters_3to1 as t31
out=[]
for name in sys.argv[1:]:
    ref={'mTdT':'mTdT','hPolmu':'hPolmu','mPolmu':'mPolmu','hTdT':'hTdT'}[name]
    prot={};pl={}
    for l in open(f'pred/{name}.esmfold.pdb'):
        if l.startswith('ATOM'):
            rp=int(l[22:26]); el=l[76:78].strip()
            prot.setdefault(rp,[]).append([l[12:16].strip(),float(l[30:38]),float(l[38:46]),float(l[46:54])])
            if l[12:16].strip()=='CA': pl[rp]=float(l[60:66])
    sid='pred_'+name
    json.dump({'sid':sid,'ref':ref,'prot':{str(k):v for k,v in prot.items()},'dna':[],'dna_chains':[],'plddt':{str(k):v for k,v in pl.items()}},open(f'struct/{sid}.json','w'))
    with open(f'struct/{sid}.pdb','w') as o:
        for rp in sorted(prot):
            ca=[a for a in prot[rp] if a[0]=='CA'][0]; o.write('ATOM  %5d  CA  ALA A%4d    %8.3f%8.3f%8.3f  1.00  0.00           C\n'%(rp,rp,ca[1],ca[2],ca[3]))
        o.write('END\n')
    print(sid,len(prot),'mean pLDDT',float(np.mean(list(pl.values()))))
