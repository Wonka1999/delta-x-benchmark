import sys,json,gzip
def parse(path):
    # minimal mmCIF loop parser for needed categories
    lines=open(path).read().split('\n')
    out={'entity_poly':[],'atom_chains':{},'struct_ref':[],'title':None,'method':None}
    i=0
    # entity_poly (type, seq, chains)
    def getloop(tag):
        rows=[];i=0
        while i<len(lines):
            if lines[i].strip()=='loop_':
                j=i+1;cols=[]
                while j<len(lines) and lines[j].strip().startswith('_'):
                    cols.append(lines[j].strip()); j+=1
                if cols and cols[0].startswith(tag+'.'):
                    # read rows until next loop_/ '#'
                    buf=[];k=j
                    while k<len(lines) and not lines[k].strip().startswith('loop_') and lines[k].strip()!='#':
                        buf.append(lines[k]); k+=1
                    # tokenize respecting ; blocks and quotes
                    toks=[];m=0
                    txt=buf
                    mm=0
                    while mm<len(txt):
                        l=txt[mm]
                        if l.startswith(';'):
                            s=l[1:]; mm+=1
                            while mm<len(txt) and not txt[mm].startswith(';'): s+=txt[mm]; mm+=1
                            toks.append(s); mm+=1; continue
                        import shlex
                        try: toks.extend(shlex.split(l))
                        except: toks.extend(l.split())
                        mm+=1
                    n=len(cols)
                    for r in range(0,len(toks)//n*n,n):
                        rows.append(dict(zip([c.split('.')[1] for c in cols],toks[r:r+n])))
                    return rows
                i=j
            else: i+=1
        return rows
    ep=getloop('_entity_poly')
    sr=getloop('_struct_ref_seq')
    out['entity_poly']=[{k:v for k,v in r.items() if k in ('entity_id','type','pdbx_seq_one_letter_code_can','pdbx_strand_id')} for r in ep]
    out['struct_ref_seq']=sr
    return out
for pid in sys.argv[1:]:
    d=parse('struct/%s.cif'%pid)
    print('==',pid)
    for e in d['entity_poly']:
        s=e.get('pdbx_seq_one_letter_code_can','').replace('\n','')
        print('  ent',e.get('entity_id'),e.get('type'),'chains',e.get('pdbx_strand_id'),'len',len(s))
