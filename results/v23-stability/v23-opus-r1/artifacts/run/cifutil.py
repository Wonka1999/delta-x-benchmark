import gzip,re
AA3={'ALA':'A','ARG':'R','ASN':'N','ASP':'D','CYS':'C','GLN':'Q','GLU':'E','GLY':'G','HIS':'H','ILE':'I',
'LEU':'L','LYS':'K','MET':'M','PHE':'F','PRO':'P','SER':'S','THR':'T','TRP':'W','TYR':'Y','VAL':'V','MSE':'M','SEC':'U','PYL':'O'}
def read_loops(path):
    """return dict: category -> (colnames, list of row-dicts). Handles loop_ and simple key-value."""
    lines=open(path).read().split('\n')
    out={}; i=0; n=len(lines)
    while i<n:
        l=lines[i]
        if l.startswith('loop_'):
            i+=1; cols=[]
            while i<n and lines[i].strip().startswith('_'):
                cols.append(lines[i].strip()); i+=1
            cat=cols[0].split('.')[0]; names=[c.split('.')[1] for c in cols]
            rows=[]
            buf=[]
            while i<n:
                s=lines[i]
                if s.startswith('#') or s.startswith('loop_') or (s.startswith('_') and not buf): break
                if s.startswith(';'):
                    val=s[1:]; i+=1
                    while i<n and not lines[i].startswith(';'): val+=lines[i]; i+=1
                    i+=1; buf.append(val); 
                    if len(buf)==len(names): rows.append(dict(zip(names,buf))); buf=[]
                    continue
                if not s.strip(): i+=1; continue
                toks=re.findall(r"'[^']*'|\"[^\"]*\"|\S+", s)
                toks=[t[1:-1] if (len(t)>1 and t[0] in "'\"") else t for t in toks]
                buf+=toks
                while len(buf)>=len(names):
                    rows.append(dict(zip(names,buf[:len(names)]))); buf=buf[len(names):]
                i+=1
            out.setdefault(cat,(names,[]))
            out[cat][1].extend(rows)
        else:
            i+=1
    return out
def atoms(path):
    L=read_loops(path)
    if '_atom_site' not in L: return []
    return L['_atom_site'][1]
def polyseqscheme(path):
    L=read_loops(path)
    return L.get('_pdbx_poly_seq_scheme',(None,[]))[1]
