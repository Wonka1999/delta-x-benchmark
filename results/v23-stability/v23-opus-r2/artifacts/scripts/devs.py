import sys,json,numpy as np
def cas(p):
    out=[]
    for l in open(p):
        if l.startswith('ATOM') and l[12:16].strip()=='CA':
            out.append((int(l[22:26]),l[17:20].strip(),np.array([float(l[30:38]),float(l[38:46]),float(l[46:54])])))
    return out
def readmat(p):
    rows=[]
    for l in open(p):
        t=l.split()
        if len(t)==5 and t[0] in ('0','1','2'):
            rows.append([float(x) for x in t[1:]])
    m=np.array(rows); return m[:,0],m[:,1:]
def readaln(p):
    L=open(p).read().split('\n')
    i=[k for k,l in enumerate(L) if l.startswith('(":" denotes')][0]
    return L[i+1],L[i+2],L[i+3]
def pair_dev(pdb1,pdb2,sup,mat):
    a=cas(pdb1); b=cas(pdb2)
    s1,mk,s2=readaln(sup); t,R=readmat(mat)
    i=j=0; rows=[]
    for k in range(len(s1)):
        c1=s1[k]; c2=s2[k] if k<len(s2) else '-'
        if c1!='-' and c2!='-':
            x=t+R.dot(a[i][2]); d=float(np.linalg.norm(x-b[j][2]))
            rows.append((a[i][0],b[j][0],a[i][1],b[j][1],d,mk[k] if k<len(mk) else ' '))
        if c1!='-': i+=1
        if c2!='-': j+=1
    return rows
pairs=json.load(open(sys.argv[1]))
allrows=[]
for p in pairs:
    r=pair_dev(p['pdb1'],p['pdb2'],p['sup'],p['mat'])
    d=np.array([x[4] for x in r])
    print(p['id'],p['label'],'naln',len(r),'medianDev',round(float(np.median(d)),3),'meanDev',round(float(d.mean()),3))
    for x in r: allrows.append((p['id'],p['label'],p['frame1'],p['frame2'])+x)
with open('superposition.tsv','w') as f:
    f.write('pair_id\tpair_label\tframe1\tframe2\tframe1_position\tframe2_position\tframe1_resname\tframe2_resname\tdeviation_angstrom\ttmalign_marker\n')
    for r in allrows:
        f.write('%s\t%s\t%s\t%s\t%d\t%d\t%s\t%s\t%.3f\t%s\n'%(r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[7],r[8],r[9].strip() or '.'))
print('rows',len(allrows))
json.dump([{ 'pair':r[0],'f1':r[4],'f2':r[5],'dev':r[8]} for r in allrows],open('struct/devs.json','w'))
