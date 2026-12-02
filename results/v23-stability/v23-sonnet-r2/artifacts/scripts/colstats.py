"""Per-column JSD between subfamilies, weighted; split-half null. usage: colstats.py ALN OUTPREFIX SEED"""
import sys, numpy as np, json
aln, pref, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
rng = np.random.default_rng(seed)
AA = 'ACDEFGHIKLMNPQRSTVWY'
def rd(p):
    names, seqs, k = [], [], None
    for l in open(p):
        l = l.rstrip()
        if l.startswith('>'): names.append(l[1:]); seqs.append([])
        elif names: seqs[-1].append(l)
    return names, [''.join(s).upper() for s in seqs]
names, seqs = rd(aln)
Lc = len(seqs[0]); N = len(seqs)
code = {a: i for i, a in enumerate(AA)}; code['-'] = 20
X = np.array([[code.get(c, -1) for c in s] for s in seqs], dtype=np.int8)
isA = np.array([n.startswith('TDT|') for n in names]); isB = ~isA
print('N', N, 'A', isA.sum(), 'B', isB.sum(), 'cols', Lc)
def weights(idx):
    Y = X[idx]; n = len(idx); w = np.zeros(n)
    for i in range(n):
        both = (Y[i] < 20) & (Y < 20) & (Y[i] >= 0) & (Y >= 0)
        same = (Y == Y[i]) & both
        ident = same.sum(1) / np.maximum(both.sum(1), 1)
        w[i] = 1.0 / (ident >= 0.8).sum()
    return w
W = np.zeros(N); W[isA] = weights(np.where(isA)[0]); W[isB] = weights(np.where(isB)[0])
print('Meff A', W[isA].sum(), 'Meff B', W[isB].sum())
OH = np.zeros((N, Lc, 21), dtype=np.float32)
for s in range(21): OH[:, :, s] = (X == s)
def freq(idx, w=None):
    ww = W[idx] if w is None else w
    c = np.einsum('n,nls->ls', ww.astype(np.float32), OH[idx])
    return (c + 1.0 / 21) / (c.sum(1, keepdims=True) + 1.0)
def jsd(p, q):
    m = 0.5 * (p + q)
    return 0.5 * (p * np.log2(p / m)).sum(1) + 0.5 * (q * np.log2(q / m)).sum(1)
ia, ib = np.where(isA)[0], np.where(isB)[0]
obs = jsd(freq(ia), freq(ib))
R = 200; h = 82
nulls = []
for r in range(R):
    for grp in (ia, ib):
        p = rng.permutation(grp)
        nulls.append(jsd(freq(p[:h]), freq(p[h:2 * h])))
nulls = np.array(nulls)                     # (2R, Lc)
nullq = (nulls <= obs[None, :]).mean(0)
# matched-size observed (A subsample h vs B subsample h) for reference
matched = np.mean([jsd(freq(rng.choice(ia, h, replace=False)), freq(rng.choice(ib, h, replace=False))) for _ in range(50)], 0)
gapA = (X[ia] == 20).mean(0); gapB = (X[ib] == 20).mean(0)
resid = (X < 20) & (X >= 0)
np.savez(pref + '.npz', obs=obs, nullq=nullq, null95=np.percentile(nulls, 95, axis=0), nullmed=np.median(nulls, 0),
         matched=matched, gapA=gapA, gapB=gapB, W=W, isA=isA)
print('median obs', np.median(obs), 'median null95', np.median(np.percentile(nulls, 95, axis=0)),
      'frac cols nullq>=0.95', (nullq >= 0.95).mean(), 'frac cols obs>null95', (obs > np.percentile(nulls, 95, axis=0)).mean())
