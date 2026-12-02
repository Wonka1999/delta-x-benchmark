import numpy as np,json,sys
T3={'ALA':'A','ARG':'R','ASN':'N','ASP':'D','CYS':'C','GLN':'Q','GLU':'E','GLY':'G','HIS':'H','ILE':'I','LEU':'L','LYS':'K','MET':'M','PHE':'F','PRO':'P','SER':'S','THR':'T','TRP':'W','TYR':'Y','VAL':'V','MSE':'M','SEP':'S','TPO':'T','PTR':'Y','CSO':'C'}
def refs():
    d={};h=None
    for l in open('data/refs.fasta'):
        l=l.strip()
        if l.startswith('>'): h=l[1:].split('|')[0];d[h]=''
        else: d[h]+=l
    return d
def nw(a,b):
    # semi-global: end gaps free in both; returns map index in a -> index in b (or -1)
    n,m=len(a),len(b);S=np.zeros((n+1,m+1));P=np.zeros((n+1,m+1),dtype=np.int8)
    gap=-2.0
    for i in range(1,n+1):
        for j in range(1,m+1):
            pass
    M=np.array([[2.0 if x==y else -1.0 for y in b] for x in a])
    for i in range(1,n+1):
        for j in range(1,m+1):
            d=S[i-1,j-1]+M[i-1,j-1];u=S[i-1,j]+(0 if j==m else gap);l=S[i,j-1]+(0 if i==n else gap)
            S[i,j]=max(d,u,l);P[i,j]=0 if S[i,j]==d else (1 if S[i,j]==u else 2)
    i,j=n,m;mp=[-1]*n
    while i>0 and j>0:
        if P[i,j]==0: mp[i-1]=j-1;i-=1;j-=1
        elif P[i,j]==1: i-=1
        else: j-=1
    return mp
def parse(path,chain):
    seq=[];obs=[];hdr=[]
    for l in open(path):
        r=l[:6]
        if r=='SEQRES' and l[11]==chain: seq+= [T3.get(x,'X') for x in l[19:].split()]
        elif r=='ATOM  ' and l[21]==chain and l[12:16]==' CA ':
            obs.append((l[17:20],int(l[22:26]),l[26].strip(),float(l[30:38]),float(l[38:46]),float(l[46:54]),float(l[60:66])))
        elif l.startswith('HETATM') and l[21]==chain and l[12:16]==' CA ' and l[17:20] in ('MSE',):
            obs.append((l[17:20],int(l[22:26]),l[26].strip(),float(l[30:38]),float(l[38:46]),float(l[46:54]),float(l[60:66])))
    return ''.join(seq),obs
