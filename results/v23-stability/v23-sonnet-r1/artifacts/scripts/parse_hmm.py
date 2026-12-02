import sys, numpy as np
hA,hB,out=sys.argv[1:4]
def emis(p):
    E=[];on=False
    lines=open(p).read().splitlines()
    i=[k for k,l in enumerate(lines) if l.startswith('HMM ')][0]+5
    while not lines[i].startswith('//'):
        t=lines[i].split()
        E.append([0.0 if x=='*' else np.exp(-float(x)) for x in t[1:21]]); i+=3
    return np.array(E)
a=emis(hA); b=emis(hB)
def jsd(f,g):
    f=f/f.sum(1,keepdims=True); g=g/g.sum(1,keepdims=True); m=(f+g)/2
    kl=lambda x,y:(np.where(x>0,x*np.log2(np.where(x>0,x,1)/np.where(y>0,y,1)),0)).sum(1)
    return 0.5*kl(f,m)+0.5*kl(g,m)
np.save(out,jsd(a,b)); print(a.shape,b.shape)
