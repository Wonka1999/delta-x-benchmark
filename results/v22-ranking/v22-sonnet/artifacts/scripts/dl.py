import re,sys,os,urllib.request,glob
ids=[]
for f in sorted(glob.glob('logs/P5S_*.stdout')):
    t=open(f).read()
    if '[' in t: ids+=eval(t[t.index('['):].strip())
ids=sorted(set(ids)); os.makedirs('pdb',exist_ok=True); miss=[]
for i in ids:
    p=f'pdb/{i}.pdb'
    if os.path.exists(p): continue
    try:
        d=urllib.request.urlopen(f'https://files.rcsb.org/download/{i}.pdb',timeout=60).read(); open(p,'wb').write(d)
    except Exception as e:
        miss.append((i,str(e)))
print(len(ids),'ids; missing pdb-format:',miss)
