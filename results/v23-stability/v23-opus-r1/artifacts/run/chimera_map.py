import sys,json
sys.path.insert(0,'run'); from cifutil import *
md=json.load(open('dx04/results/pdblist.json'))
tdt=md['P09838']['seq']; pmu=md['Q9JIW4']['seq']
sr=json.load(open('dx04/results/seqres.json'))
out={}
for pid in ['6GO3','6GO5']:
    v=sr[pid]['A']; nums=v['seqres_nums']; seq=v['seqres_seq']
    obs=set(v['observed'])
    rec=[]
    for n,a in zip(nums,seq):
        src=[]
        # is this position consistent with mTdT numbering?
        if n and 1<=n<=len(tdt) and tdt[n-1]==a: src.append('TdT@%d'%n)
        rec.append((n,a,src))
    # find maximal run matching TdT numbering and the non-matching block
    nonT=[r for r in rec if not r[2]]
    print(pid,'seqres len',len(rec),'positions not matching mTdT numbering:',len(nonT))
    if nonT:
        blocks=[];cur=[nonT[0]]
        for r in nonT[1:]:
            if r[0]==cur[-1][0]+1: cur.append(r)
            else: blocks.append(cur); cur=[r]
        blocks.append(cur)
        for b in blocks:
            s=''.join(x[1] for x in b)
            print('   block auth %d-%d len %d : %s'%(b[0][0],b[-1][0],len(b),s))
            # locate in mouse Pol mu
            i=pmu.find(s)
            print('      found in mPolmu(Q9JIW4) at %s'%(('%d-%d'%(i+1,i+len(s))) if i>=0 else 'NO exact match'))
            if i<0:
                best=(0,-1)
                for k in range(4,len(s)+1):
                    j=pmu.find(s[:k])
                    if j<0: break
                    best=(k,j)
                if best[0]: print('      longest prefix match in mPolmu: len %d at %d-%d'%(best[0],best[1]+1,best[1]+best[0]))
                else: print('      no mPolmu match (likely expression tag)')
            print('      observed in coords:', sorted([x[0] for x in b if x[0] in obs]))
    # which mTdT residues are absent from this construct's SEQRES entirely
    present_tdt=set()
    for n,a,src in rec:
        if src: present_tdt.add(n)
    missing=[n for n in range(132,511) if n not in present_tdt]
    blocks=[]
    for n in missing:
        if blocks and blocks[-1][1]==n-1: blocks[-1][1]=n
        else: blocks.append([n,n])
    print(pid,'mTdT residues ABSENT from SEQRES (construct):',blocks)
    out[pid]={'absent_from_seqres_tdt_blocks':blocks,
              'insert_blocks':[[b[0][0],b[-1][0],''.join(x[1] for x in b)] for b in (blocks if False else [])]}
json.dump(out,open(sys.argv[1],'w'),indent=1)
