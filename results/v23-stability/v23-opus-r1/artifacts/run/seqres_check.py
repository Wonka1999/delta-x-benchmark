import sys,json
sys.path.insert(0,'run'); from cifutil import *
out={}
for pid in sys.argv[2].split(','):
    rows=polyseqscheme('dx04/struct/%s.cif'%pid)
    byc={}
    for r in rows:
        ch=r.get('pdb_strand_id') or r.get('asym_id')
        byc.setdefault(ch,[]).append(r)
    ent={}
    for ch,rs in byc.items():
        if not any(r['mon_id'] in AA3 for r in rs): continue
        obs=[];seqres=[]
        for r in rs:
            num=r.get('pdb_seq_num') or r.get('auth_seq_num')
            aun=r.get('auth_seq_num','?')
            try: num=int(num)
            except: num=None
            seqres.append((num,AA3.get(r['mon_id'],'X')))
            if aun not in ('.','?'): obs.append(num)
        ent[ch]={'n_seqres':len(seqres),'n_obs':len(obs),
                 'obs_min':min(obs) if obs else None,'obs_max':max(obs) if obs else None,
                 'seqres_nums':[s[0] for s in seqres],
                 'seqres_seq':''.join(s[1] for s in seqres),
                 'observed':sorted(obs)}
    out[pid]=ent
    for ch,v in ent.items():
        gaps=[]; o=set(v['observed'])
        nums=[x for x in v['seqres_nums'] if x is not None]
        prev=None
        for x in sorted(nums):
            if x not in o:
                if prev is not None and gaps and gaps[-1][1]==x-1: gaps[-1][1]=x
                else: gaps.append([x,x])
            prev=x
        print(pid,ch,'seqres',v['n_seqres'],'obs',v['n_obs'],'range',v['obs_min'],v['obs_max'],'missing_in_coords(numbered):',gaps[:12])
json.dump(out,open(sys.argv[1],'w'))
