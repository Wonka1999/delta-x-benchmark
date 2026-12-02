import json,re,os,sys
def ids(fn):
    if fn.endswith('.tsv'):
        n=sum(1 for _ in open(fn))-1
        return set('L%d'%i for i in range(1,n+1))
    try: a=json.load(open(fn))
    except Exception: return set()
    if isinstance(a,list): return set(str(r.get('id')) for r in a if isinstance(r,dict))
    return set()
cache={}
def ok(c):
    if '#' not in c: return False
    fn,i=c.split('#',1)
    if not os.path.exists(fn): return False
    if fn not in cache: cache[fn]=ids(fn)
    return i in cache[fn]
bad=[];tot=0
pat=re.compile(r'[A-Za-z0-9_\.]+\.(?:json|tsv)#[A-Za-z0-9_\-\.]+')
for f in ['synthesis.json','polarity.json','delta_over_prior.json','dx05_could_not_determine.json','negative_results.json']:
    txt=open(f).read()
    for c in set(pat.findall(txt)):
        tot+=1
        if not ok(c): bad.append((f,c))
print('citations checked',tot,'unresolved',len(bad))
for b in bad: print('  UNRESOLVED',b)
# granularity guard
g=json.load(open('granularity_report.json'))[0]
lic=g['finest_significant_window_residues']
s=json.load(open('synthesis.json'))[0]
viol=[c['clause_id'] for c in s['clauses'] if c['resolution_residues']<lic]
print('granularity licensed',lic,'clauses finer than licensed:',viol)
print('clauses',len(s['clauses']),'with evidence_chain',sum(1 for c in s['clauses'] if c['evidence_chain']))
