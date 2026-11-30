import json,re,numpy as np,sys
sys.path.insert(0,'scripts'); from common import rd,load_aln,refrows,posmap
pairs=[l.split() for l in open('pairs.txt') if l.strip()]
names,X,y,d=load_aln('aln/M2.fasta')
rr=refrows(names,d); d_rows={'mTdT':d[rr['mTdT|P09838']],'hPolmu':d[rr['hPolmu|Q9NP87']]}
mp={k:posmap(v) for k,v in d_rows.items()}
rows_m=[n for n in names if n.startswith('mPolmu')]
d_rows['mPolmu']=d[rows_m[0]]; mp['mPolmu']=posmap(d_rows['mPolmu'])
col={k:{int(p):j for j,p in enumerate(v) if p} for k,v in mp.items()}
def conv(src,pos,dst):
    j=col[src].get(pos); 
    if j is None: return 0
    return int(mp[dst][j])
AA3={'A':'A'}
smap=json.load(open('out5_map.json'))
rows=[]; summ={}
def seq1(sid,pos):
    from Bio.Data.IUPACData import protein_letters_3to1 as t
    return t.get(smap[sid]['ca'][str(pos)]['resname'].capitalize(),'X')
for pid,a,b in pairs:
    t=open(f'logs/TM_{pid}.stdout').read().split('\n')
    tm1=float(re.search(r'TM-score=\s*([\d.]+) \(normalized by length of Structure_1',t[[i for i,l in enumerate(t) if 'normalized by length of Structure_1' in l][0]]).group(1))
    tm2=float(re.search(r'TM-score=\s*([\d.]+) \(normalized by length of Structure_2',t[[i for i,l in enumerate(t) if 'normalized by length of Structure_2' in l][0]]).group(1))
    rm=float(re.search(r'RMSD=\s*([\d.]+)',[l for l in t if 'RMSD=' in l][0]).group(1))
    k=[i for i,l in enumerate(t) if 'denotes residue pairs' in l][0]; s1,s2=t[k+1],t[k+3]
    mat=np.array([[float(x) for x in l.split()[1:]] for l in open(f'pairs/{pid}.mat').read().split('\n')[2:5]]); tv=mat[:,0]; U=mat[:,1:]
    A=json.load(open(f'struct/{a}.json')); B=json.load(open(f'struct/{b}.json'))
    ra=sorted(int(k) for k,v in A['prot'].items() if any(x[0]=='CA' for x in v)); rb=sorted(int(k) for k,v in B['prot'].items() if any(x[0]=='CA' for x in v))
    ia=ib=0; devs=[]
    for c1,c2 in zip(s1,s2):
        if c1!='-' and c2!='-':
            pa,pb=ra[ia],rb[ib]
            xa=np.array([x[1:] for x in A['prot'][str(pa)] if x[0]=='CA'][0]); xb=np.array([x[1:] for x in B['prot'][str(pb)] if x[0]=='CA'][0])
            dev=float(np.linalg.norm(tv+U@xa-xb))
            ra_ref,rb_ref=A['ref'],B['ref']
            # frames: refA=mTdT numbering, refB=hPolmu numbering
            fa={'mTdT':pa,'hPolmu':conv('hPolmu',pa,'mTdT') if ra_ref=='hPolmu' else None}
            def frames(ref,pos,partner_ref,partner_pos):
                if ref=='mTdT': return pos,(partner_pos if partner_ref=='hPolmu' else conv('mTdT',pos,'hPolmu'))
                if ref=='hPolmu': return (partner_pos if partner_ref=='mTdT' else conv('hPolmu',pos,'mTdT')),pos
                return conv('mPolmu',pos,'mTdT'),(partner_pos if partner_ref=='hPolmu' else conv('mPolmu',pos,'hPolmu'))
            fA,fB=frames(ra_ref,pa,rb_ref,pb)
            if ra_ref==rb_ref or {ra_ref,rb_ref}=={'hPolmu','mPolmu'}:
                # same-protein (or orthologue) pair: map each into both frames via the DX03 alignment of structure 1
                fA=(pa if ra_ref=='mTdT' else conv(ra_ref,pa,'mTdT')); fB=(pa if ra_ref=='hPolmu' else conv(ra_ref,pa,'hPolmu'))
                if ra_ref=='mPolmu' and rb_ref=='hPolmu': fB=pb
            rows.append((pid,a,b,pa,pb,fA,fB,seq1(a,pa),seq1(b,pb),dev))
            devs.append(dev)
        if c1!='-': ia+=1
        if c2!='-': ib+=1
    summ[pid]={'a':a,'b':b,'tm_norm_struct1':tm1,'tm_norm_struct2':tm2,'rmsd_aligned':rm,'n_aligned':len(devs),'median_dev':float(np.median(devs))}
with open('superposition.tsv','w') as o:
    o.write('pair_id\tstructure_1\tstructure_2\tpos_1_native\tpos_2_native\trefA_pos_mTdT_P09838\trefB_pos_hPolmu_Q9NP87\tresidue_1\tresidue_2\tdeviation_angstrom\n')
    for r in rows: o.write('\t'.join(map(str,r[:9]))+'\t%.3f\n'%r[9])
json.dump(summ,open('out5_pairs.json','w'),indent=1)
for k,v in summ.items(): print(k,v)
