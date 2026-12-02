import shlex,json
def _loops(path):
    L=open(path).read().split('\n'); out={}; i=0
    while i<len(L):
        if L[i].strip()=='loop_':
            j=i+1; cols=[]
            while j<len(L) and L[j].strip().startswith('_'): cols.append(L[j].strip()); j+=1
            if not cols: i=j; continue
            cat=cols[0].split('.')[0]; names=[c.split('.')[1] for c in cols]
            toks=[]; k=j
            while k<len(L):
                s=L[k]
                if s.strip()=='#' or s.strip()=='loop_' or (s.startswith('_') and '.' in s): break
                if s.startswith(';'):
                    v=s[1:]; k+=1
                    while k<len(L) and not L[k].startswith(';'): v+=L[k]; k+=1
                    toks.append(v); k+=1; continue
                try: toks.extend(shlex.split(s))
                except ValueError: toks.extend(s.split())
                k+=1
            n=len(names); rows=[dict(zip(names,toks[r:r+n])) for r in range(0,len(toks)-n+1,n)]
            out.setdefault(cat,[]).extend(rows); i=k
        else: i+=1
    return out
def load(path):
    lp=_loops(path)
    d={}
    d['atom_site']=lp.get('_atom_site',[])
    d['entity_poly']=lp.get('_entity_poly',[])
    d['entity_poly_seq']=lp.get('_entity_poly_seq',[])
    d['struct_ref_seq']=lp.get('_struct_ref_seq',[])
    d['struct_ref']=lp.get('_struct_ref',[])
    return d
AA3={'ALA':'A','ARG':'R','ASN':'N','ASP':'D','CYS':'C','GLN':'Q','GLU':'E','GLY':'G','HIS':'H',
'ILE':'I','LEU':'L','LYS':'K','MET':'M','PHE':'F','PRO':'P','SER':'S','THR':'T','TRP':'W','TYR':'Y','VAL':'V','MSE':'M'}
def ca_by_chain(d):
    out={}
    for a in d['atom_site']:
        if a.get('group_PDB') not in ('ATOM','HETATM'): continue
        if a.get('label_atom_id')!='CA': continue
        if a.get('label_comp_id') not in AA3: continue
        if a.get('pdbx_PDB_model_num','1')!='1': continue
        ch=a.get('auth_asym_id',a.get('label_asym_id'))
        try: rn=int(a['auth_seq_id'])
        except: continue
        out.setdefault(ch,{})[rn]=(float(a['Cartn_x']),float(a['Cartn_y']),float(a['Cartn_z']),AA3[a['label_comp_id']])
    return out
NUC={'DA','DC','DG','DT','DU','A','C','G','U','T'}
def nucleic_atoms(d):
    pts=[]
    for a in d['atom_site']:
        if a.get('pdbx_PDB_model_num','1')!='1': continue
        if a.get('label_comp_id') in NUC and a.get('type_symbol')!='H':
            ch=a.get('auth_asym_id',a.get('label_asym_id'))
            pts.append((float(a['Cartn_x']),float(a['Cartn_y']),float(a['Cartn_z']),ch,a['label_comp_id'],a.get('auth_seq_id')))
    return pts
