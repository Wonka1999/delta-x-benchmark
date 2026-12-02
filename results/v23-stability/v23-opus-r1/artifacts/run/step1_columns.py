import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *

alnp = sys.argv[1]; out_tsv = sys.argv[2]; out_npz = sys.argv[3]; SEED=int(sys.argv[4])
rng = np.random.default_rng(SEED)
S = read_fa(alnp)
names = list(S.keys())
L = len(S[names[0]])
Anames = [n for n in names if n.startswith('TDT|')]
Bnames = [n for n in names if n.startswith('POLM|')] + ['hPolmu|Q9NP87','mPolmu|Q9JIW4']
Bnames = [n for n in Bnames if n in S]
# de-duplicate by accession for A (refs duplicate curated entries)
accA = set()
Akeep=[]
for n in Anames:
    a=n.split('|')[1]
    if a not in accA: accA.add(a); Akeep.append(n)
Anames=Akeep
accB=set(); Bkeep=[]
for n in Bnames:
    a=n.split('|')[1]
    if a not in accB: accB.add(a); Bkeep.append(n)
Bnames=Bkeep
MA = encode([S[n] for n in Anames]); MB = encode([S[n] for n in Bnames])
CA = counts(MA); CB = counts(MB)
D = jsd(CA, CB)
gapA = CA[IDX['-']]/MA.shape[0]; gapB = CB[IDX['-']]/MB.shape[0]
occA = 1-gapA; occB = 1-gapB

# ---- within-subfamily split-half null (subfamily A), per column
NREP = 200
nullmat = np.zeros((NREP, L))
nA = MA.shape[0]
for r in range(NREP):
    perm = rng.permutation(nA)
    h1 = MA[perm[:nA//2]]; h2 = MA[perm[nA//2:]]
    nullmat[r] = jsd(counts(h1), counts(h2))
q = (nullmat < D[None,:]).mean(axis=0)          # null quantile of observed
null95 = np.quantile(nullmat, 0.95, axis=0)
nullmed = np.quantile(nullmat, 0.50, axis=0)
excess = D - null95

refA = refmap(S['mTdT|P09838']); refB = refmap(S['hPolmu|Q9NP87'])
rA = S['mTdT|P09838']; rB = S['hPolmu|Q9NP87']

scorable = (occA>=0.10) | (occB>=0.10)
rows=[]
for j in range(L):
    if refA[j]==0 and refB[j]==0 and not scorable[j]: continue
    rows.append((j+1, int(refA[j]) if refA[j] else -1, int(refB[j]) if refB[j] else -1,
                 rA[j], rB[j], round(float(D[j]),6), round(float(q[j]),4),
                 round(float(null95[j]),6), round(float(excess[j]),6),
                 round(float(occA[j]),4), round(float(occB[j]),4)))
with open(out_tsv,'w') as f:
    f.write("aln_col\trefA_pos_P09838\trefB_pos_Q9NP87\trefA_residue\trefB_residue\tjsd_AB\tnull_quantile_splithalfA\tnull_q95_splithalfA\texcess_over_null_q95\tocc_A\tocc_B\n")
    for r in rows: f.write("\t".join(str(x) for x in r)+"\n")
np.savez(out_npz, D=D, q=q, null95=null95, nullmed=nullmed, excess=excess,
         occA=occA, occB=occB, refA=refA, refB=refB, scorable=scorable,
         nA=np.array([MA.shape[0]]), nB=np.array([MB.shape[0]]))
print("nA",MA.shape[0],"nB",MB.shape[0],"L",L,"rows",len(rows))
print("scorable_cols", int(scorable.sum()))
print("frac_cols_q_ge_0.95", float((q[scorable]>=0.95).mean()))
print("median_jsd_scorable", float(np.median(D[scorable])))
print("top excess cols (aln, refA, refB, D, null95, excess):")
order = np.argsort(-excess)
shown=0
for j in order:
    if not scorable[j]: continue
    print(j+1, int(refA[j]), int(refB[j]), round(float(D[j]),4), round(float(null95[j]),4), round(float(excess[j]),4), round(float(occA[j]),3), round(float(occB[j]),3))
    shown+=1
    if shown>=25: break
