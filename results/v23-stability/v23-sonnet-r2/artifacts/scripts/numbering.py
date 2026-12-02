import sys,json; sys.path.insert(0,'scripts'); from pdbio import *
refs=readfa('data/refs.fasta'); REF={'mTdT':refs['mTdT|P09838'],'hPolmu':refs['hPolmu|Q9NP87']}
mouse_polmu=None
ENT={'4I27':('A','mTdT'),'4I2A':('A','mTdT'),'5D46':('A','mTdT'),'4QZ8':('A','mTdT'),'1JMS':('A','mTdT'),'1KDH':('A','mTdT'),
 '4M04':('A','hPolmu'),'5TWP':('A','hPolmu'),'7KSS':('A','hPolmu'),'4YCX':('A','hPolmu'),'4LZD':('A','hPolmu'),'6P1M':('A','hPolmu'),'5TXX':('A','hPolmu'),'2IHM':('A','mPolmu')}
out={}
for pid,(ch,ref) in ENT.items():
    sr,db,at,het,r465=parse(f'data/pdb/{pid}.pdb'); miss=missing465(f'data/pdb/{pid}.pdb')[ch]
    coords={k[1]:T3.get(v['resn'],'X') for k,v in at.items() if k[0]==ch and k[2]==' '}
    allnum=dict(coords); allnum.update({n:a for n,a in miss})
    seqres=''.join(T3.get(x,'X') for x in sr[ch])
    nums=sorted(allnum)
    ok_n=len(nums)==len(seqres)
    # letters vs reference at same number
    R=REF.get(ref)
    if R: 
        idc=[(n,a) for n,a in coords.items() if 1<=n<=len(R)]; ident=sum(R[n-1]==a for n,a in idc)/max(len(idc),1)
        mm=[(n,R[n-1],a) for n,a in idc if R[n-1]!=a][:6]
        seqres_ident=sum(R[n-1]==allnum[n] for n in nums if 1<=n<=len(R))/max(sum(1 for n in nums if 1<=n<=len(R)),1)
    else: ident=mm=seqres_ident=None
    out[pid]={'ref':ref,'n_seqres':len(seqres),'n_numbers':len(nums),'consistent':ok_n,'seqres_range':(nums[0],nums[-1]),'n_coord':len(coords),'ident_coords_vs_ref':ident,'ident_seqres_vs_ref':seqres_ident,'mism':mm}
    # numbering gaps within seqres range
    gaps=[];prev=nums[0]
    for n in nums[1:]:
        if n!=prev+1: gaps.append((prev+1,n-1))
        prev=n
    out[pid]['numbering_gaps_in_seqres']=gaps
    print(pid,out[pid])
