import glob,json,re,os
DNA3={'DA','DT','DG','DC','DU','DOC','DDG','DDA','DDC','DDT','DI','A','T','G','C','U','N','DN'}
out={}
for f in sorted(glob.glob('pdb/*.pdb')):
    pid=os.path.basename(f)[:4]; e={'title':'','resolution':None,'method':'','chains':{}}
    seqres={};dbref=[];missing={};coords={}
    for l in open(f):
        r=l[:6].strip()
        if r=='TITLE': e['title']+=l[10:].strip()+' '
        elif r=='EXPDTA': e['method']=l[10:].strip()
        elif l.startswith('REMARK   2 RESOLUTION'): 
            m=re.search(r'([\d.]+) ANGSTROM',l); e['resolution']=float(m.group(1)) if m else None
        elif r=='SEQRES': seqres.setdefault(l[11],[]).extend(l[19:].split())
        elif r=='DBREF' or r=='DBREF1':
            dbref.append({'chain':l[12],'db':l[26:32].strip(),'acc':l[33:41].strip(),'seq_begin':l[14:18].strip(),'seq_end':l[20:24].strip(),'db_begin':l[55:60].strip(),'db_end':l[62:67].strip()})
        elif l.startswith('REMARK 465') and re.match(r'REMARK 465\s+\S+\s+\S+\s+\d+',l):
            t=l[10:].split()
            if len(t)>=3 and t[2].lstrip('-').isdigit()|(t[2][:-1].lstrip('-').isdigit()): missing.setdefault(t[1],[]).append((t[0],t[2]))
        elif r in('ATOM','HETATM') and l[17:20].strip() and r=='ATOM':
            if l[13:15]=='CA' or l[12:16].strip() in ("C1'","P"):
                coords.setdefault(l[21],[]).append((l[17:20].strip(),l[22:27].strip()))
    e['dbref']=dbref
    for ch,s in seqres.items():
        typ='dna' if sum(x in DNA3 for x in s)>0.8*len(s) else 'protein'
        e['chains'][ch]={'type':typ,'n_seqres':len(s),'seqres':s if typ=='dna' else s[:0],'n_coord':len(coords.get(ch,[])),'missing_465':missing.get(ch,[]),'coord_resids':[c[1] for c in coords.get(ch,[])] if typ=='protein' else []}
        if typ=='protein': e['chains'][ch]['seqres']=s
    out[pid]=e
json.dump(out,open('out5_entries.json','w'))
for pid,e in out.items():
    prot=[(c,v['n_seqres'],v['n_coord']) for c,v in e['chains'].items() if v['type']=='protein']; dna=[(c,v['n_seqres']) for c,v in e['chains'].items() if v['type']=='dna']
    acc=sorted({d['acc'] for d in e['dbref']})
    print(pid,e['method'][:6],e['resolution'],acc,'P',prot,'D',dna,e['title'][:90])
