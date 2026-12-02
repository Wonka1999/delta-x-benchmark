import collections
T3={'ALA':'A','ARG':'R','ASN':'N','ASP':'D','CYS':'C','GLN':'Q','GLU':'E','GLY':'G','HIS':'H','ILE':'I','LEU':'L','LYS':'K','MET':'M','PHE':'F','PRO':'P','SER':'S','THR':'T','TRP':'W','TYR':'Y','VAL':'V','MSE':'M'}
def parse(path):
    seqres=collections.defaultdict(list); dbref=[]; atoms=collections.OrderedDict(); het=[]; r465=[]
    for l in open(path):
        r=l[:6]
        if r=='SEQRES': seqres[l[11]]+=l[19:].split()
        elif r=='DBREF ' or r=='DBREF1' or r=='DBREF2': dbref.append(l.rstrip())
        elif r=='ATOM  ' or r=='HETATM':
            ch=l[21]; rn=l[17:20].strip(); name=l[12:16].strip(); alt=l[16]
            if alt not in ' A': continue
            key=(ch,int(l[22:26]),l[26])
            if r=='HETATM' and rn not in T3: het.append((rn,ch,int(l[22:26]),name,float(l[30:38]),float(l[38:46]),float(l[46:54]))); continue
            d=atoms.setdefault(key,{'resn':rn,'atoms':{}}); d['atoms'][name]=(float(l[30:38]),float(l[38:46]),float(l[46:54]),float(l[60:66]))
        elif l.startswith('REMARK 465'): r465.append(l.rstrip())
    return seqres,dbref,atoms,het,r465

import re
def missing465(path):
    out=collections.defaultdict(list); on=False
    for l in open(path):
        if l.startswith('REMARK 465'):
            t=l[10:].split()
            if len(t)==3 and t[0] in T3 and t[2].lstrip('-').isdigit(): out[t[1]].append((int(t[2]),T3[t[0]]))
            elif len(t)==4 and t[0].isdigit() and t[1] in T3 and t[3].lstrip('-').isdigit(): out[t[2]].append((int(t[3]),T3[t[1]]))
    return out
def readfa(p):
    d={};k=None
    for l in open(p):
        l=l.strip()
        if l.startswith('>'): k=l[1:]; d[k]=[]
        elif k: d[k].append(l)
    return {k:''.join(v) for k,v in d.items()}
