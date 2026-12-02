import numpy as np, sys
d=np.load(sys.argv[1]); ex=d['obs']-d['nullmed']; pA=d['pA']; m=pA>0; e=ex[m]; x=pA[m]; n=len(e)
rng=np.random.default_rng(5)
def maxwin(v,w):
    c=np.convolve(v,np.ones(w)/w,'valid'); return c.max(), c.argmax()
for w in (1,3,5,10,15,20,30,40):
    o,a=maxwin(e,w)
    nulls=[]
    for r in range(1000):
        b=5; blocks=[e[i:i+b] for i in range(0,n,b)]; rng.shuffle(blocks); v=np.concatenate(blocks); nulls.append(maxwin(v,w)[0])
    p=(1+sum(1 for t in nulls if t>=o))/1001
    print(w, 'max window mean',round(o,3),'at refA',x[a],'-',x[a+w-1],'null95',round(np.quantile(nulls,.95),3),'p',p)
# top non-overlapping windows w=20
c=np.convolve(e,np.ones(20)/20,'valid'); order=np.argsort(-c); used=[]
for i in order:
    if all(abs(i-j)>=20 for j in used): used.append(i)
    if len(used)==6: break
print([(x[i],x[i+19],round(c[i],3)) for i in used])
