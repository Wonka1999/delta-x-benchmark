import json,sys,re,numpy as np
m=json.load(open('out5_map.json'))
ids=sys.argv[1:]
DNA={'DA','DT','DG','DC','DU','DOC','DDG','DDA','DDC','DDT','DI','A','T','G','C','U'}
out={}
for sid in ids:
    pid,ch=sid.split('_'); v=m[sid]
    res2ref={c['resseq']:int(rp) for rp,c in v['ca'].items()}
    prot={}; dna=[]; chains_dna=set()
    seqres={}
    lines=open(f'pdb/{pid}.pdb').read().split('\n')
    for l in lines:
        if l.startswith('SEQRES'): seqres.setdefault(l[11],[]).extend(l[19:].split())
    for c,s in seqres.items():
        if sum(x in DNA for x in s)>0.8*len(s): chains_dna.add(c)
    cavals=[]
    for l in lines:
        if l.startswith(('ATOM  ','HETATM')):
            c=l[21]; el=(l[76:78].strip() or l[12:16].strip()[0])
            if el=='H': continue
            xyz=[float(l[30:38]),float(l[38:46]),float(l[46:54])]
            if c==ch and l.startswith('ATOM  ') and l[16] in ' A':
                rs=l[22:27].strip()
                if rs in res2ref: prot.setdefault(res2ref[rs],[]).append([l[12:16].strip(),*xyz])
            elif c in chains_dna and l.startswith('ATOM  ') and l[16] in ' A':
                dna.append([c,l[17:20].strip(),l[22:27].strip(),l[12:16].strip(),*xyz])
    json.dump({'sid':sid,'ref':v['ref'],'prot':{str(k):a for k,a in prot.items()},'dna':dna,'dna_chains':sorted(chains_dna)},open(f'struct/{sid}.json','w'))
    # CA-only PDB, residue number = reference position
    with open(f'struct/{sid}.pdb','w') as o:
        for rp in sorted(prot):
            ca=[a for a in prot[rp] if a[0]=='CA']
            if ca: a=ca[0]; o.write('ATOM  %5d  CA  ALA A%4d    %8.3f%8.3f%8.3f  1.00  0.00           C\n'%(rp,rp,a[1],a[2],a[3]))
        o.write('END\n')
    print(sid,'prot res',len(prot),'dna atoms',len(dna),'dna chains',sorted(chains_dna))
