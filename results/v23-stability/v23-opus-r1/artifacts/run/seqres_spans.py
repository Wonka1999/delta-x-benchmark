import sys,json
sr=json.load(open('dx04/results/seqres.json'))
Q=[('4I27','A',393,396),('4QZ9','A',390,396),('4QZ9','A',418,423),('5D4B','A',394,396),('5D4B','A',417,423),
   ('7CO6','A',369,381),('7CO6','A',1,137),('4LZD','A',370,380),('4YD1','A',370,380),
   ('2IHM','A',370,384),('2IHM','A',399,411),('6GO3','A',378,408),('6GO5','A',385,395),('6GO3','A',420,423)]
out=[]
for pid,ch,lo,hi in Q:
    v=sr[pid][ch]; nums=set(n for n in v['seqres_nums'] if n is not None); obs=set(v['observed'])
    ins=[n for n in range(lo,hi+1) if n in nums]; ob=[n for n in range(lo,hi+1) if n in obs]
    frac=len(ins)/(hi-lo+1)
    print('%s_%s %d-%d : in_SEQRES %d/%d (frac %.2f)  observed_in_coords %d'%(pid,ch,lo,hi,len(ins),hi-lo+1,frac,len(ob)))
    out.append({'pdb':pid,'chain':ch,'start':lo,'end':hi,'n_in_seqres':len(ins),'n_span':hi-lo+1,
                'frac_in_seqres':frac,'n_observed':len(ob),'in_seqres':bool(frac>0.5)})
json.dump(out,open(sys.argv[1],'w'),indent=1)
