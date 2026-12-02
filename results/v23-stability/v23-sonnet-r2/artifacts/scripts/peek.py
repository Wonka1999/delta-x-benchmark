import sys; sys.path.insert(0,'scripts'); from pdbio import *
for p in sys.argv[1:]:
    sr,db,at,het,r465=parse(p); print('==',p)
    for d in db: print('  ',d[:80])
    for ch,s in sr.items():
        res=[k[1] for k in at if k[0]==ch]
        print('  chain',ch,'SEQRES n',len(s),'coords n',len(res),'range',(min(res),max(res)) if res else None,''.join(T3.get(x,'x') for x in s)[:0])
    print('  hetatm names',sorted({h[0] for h in het})[:12])
