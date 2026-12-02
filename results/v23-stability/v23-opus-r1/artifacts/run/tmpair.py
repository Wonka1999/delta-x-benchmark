import sys,re,numpy as np,json
AA3={'ALA':'A','ARG':'R','ASN':'N','ASP':'D','CYS':'C','GLN':'Q','GLU':'E','GLY':'G','HIS':'H','ILE':'I',
'LEU':'L','LYS':'K','MET':'M','PHE':'F','PRO':'P','SER':'S','THR':'T','TRP':'W','TYR':'Y','VAL':'V','MSE':'M'}
def ca(p):
    r=[]
    for l in open(p):
        if l.startswith('ATOM') and l[12:16].strip()=='CA':
            c=l[17:20].strip()
            if c in AA3: r.append((int(l[22:26]),AA3[c],np.array([float(l[30:38]),float(l[38:46]),float(l[46:54])])))
    return r
def heavy(p):
    r=[]
    for l in open(p):
        if l.startswith('ATOM'):
            r.append((int(l[22:26]),l[12:16].strip(),np.array([float(l[30:38]),float(l[38:46]),float(l[46:54])])))
    return r
def mat(p):
    t=[];u=[]
    for l in open(p):
        s=l.split()
        if len(s)==5 and s[0] in '012':
            t.append(float(s[1])); u.append([float(x) for x in s[2:5]])
    return np.array(t),np.array(u)
def aln(p):
    L=open(p).read().split('\n')
    for i,l in enumerate(L):
        if l.startswith('(":" denotes'): return L[i+1],L[i+2],L[i+3]
    raise RuntimeError('no alignment block')
def pairs(pdb1,pdb2,out,matf):
    s1,mk,s2=aln(out); c1=ca(pdb1); c2=ca(pdb2)
    t,u=mat(matf); i=j=0; res=[]
    for k in range(len(s1)):
        a,b=s1[k],s2[k]
        r1=c1[i] if a!='-' else None
        r2=c2[j] if b!='-' else None
        if r1 is not None and r2 is not None:
            x=t+u.dot(r1[2])
            res.append((r1[0],r1[1],r2[0],r2[1],float(np.linalg.norm(x-r2[2])),mk[k]))
        if a!='-': i+=1
        if b!='-': j+=1
    return res
if __name__=='__main__':
    pr=pairs(*sys.argv[1:5])
    print(len(pr),'pairs; mean dev %.3f'%np.mean([p[4] for p in pr]))
    json.dump(pr,open(sys.argv[5],'w'))
