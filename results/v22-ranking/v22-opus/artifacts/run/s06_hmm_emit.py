"""profile_model statistic 2: per-match-state relative entropy between the
subfamily-B observed composition (B aligned to the A model) and the A model's own
match emission probabilities. Composition-sensitive, not indel-sensitive."""
import json, os, sys
import numpy as np
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(W, "run"))
from s01_prepare import read_fasta
HMM_AA = list("ACDEFGHIKLMNPQRSTVWY")

# ---- parse match emissions from the HMM ----
lines = open(os.path.join(W, "run/A.hmm")).read().splitlines()
i = next(k for k, l in enumerate(lines) if l.startswith("HMM "))
alpha = lines[i].split()[1:]
k = i + 2
if lines[k].strip().startswith("COMPO"):
    k += 1
k += 2
emis = []
while k < len(lines) and not lines[k].startswith("//"):
    f = lines[k].split()
    if len(f) >= 21 and f[0].isdigit():
        emis.append([np.exp(-float(x)) if x != "*" else 0.0 for x in f[1:21]])
    k += 3
E = np.array(emis)
E = E / E.sum(axis=1, keepdims=True)
print("parsed %d match emission rows; alphabet %s" % (E.shape[0], "".join(alpha)))

hm = read_fasta(os.path.join(W, "run/B_on_A.afa"))
L = len(hm[0][1])
m = [True] * L
for _, s in hm:
    for j in range(L):
        if s[j].islower() or s[j] == ".":
            m[j] = False
mcols = [j for j in range(L) if m[j]]
M = np.array([list(s) for _, s in hm])
obs = np.zeros((len(mcols), 20))
for c, j in enumerate(mcols):
    col = M[:, j]
    for a, aa in enumerate(alpha):
        obs[c, a] = (col == aa).sum()
tot = obs.sum(axis=1, keepdims=True)
valid = (tot[:, 0] >= 20)
tot[tot == 0] = 1
obsf = obs / tot
pseudo = 0.01
P = (obsf + pseudo) / (1 + 20 * pseudo)
Q = (E + pseudo) / (1 + 20 * pseudo)
kl = (P * np.log2(P / Q)).sum(axis=1)
kl[~valid] = np.nan
print("relative entropy B_obs||A_model: mean=%.3f sd=%.3f median=%.3f max=%.3f  (valid %d/%d)"
      % (np.nanmean(kl), np.nanstd(kl), np.nanmedian(kl), np.nanmax(kl), valid.sum(), len(kl)))

st = json.load(open(os.path.join(W, "run/hmm_stat.json")))
refA_pos, refB_pos = st["refA_pos"], st["refB_pos"]
track = np.nan_to_num(kl, nan=float(np.nanmean(kl)))
w = 9
sm = np.convolve(track, np.ones(w) / w, mode="same")


def perm_p(a, b, nperm=20000, seed=20261130):
    rng = np.random.default_rng(seed)
    n = b - a + 1
    o = float(track[a:b + 1].mean())
    cs = np.concatenate([[0.0], np.cumsum(track)])
    s0 = rng.integers(0, len(track) - n, size=nperm)
    return o, float((((cs[s0 + n] - cs[s0]) / n) >= o).mean())


print("\ntop composition windows (w=%d match states):" % w)
seen = []
for idx in np.argsort(-sm):
    if any(abs(idx - s) < 10 for s in seen):
        continue
    seen.append(int(idx))
    a, b = max(0, idx - w // 2), min(len(track) - 1, idx + w // 2)
    ra = [refA_pos[i] for i in range(a, b + 1) if refA_pos[i]]
    rb = [refB_pos[i] for i in range(a, b + 1) if refB_pos[i]]
    o, p = perm_p(a, b)
    print("  match %3d-%3d refA %4d-%4d refB %4d-%4d mean_relent=%.3f perm_p=%.5f" % (
        a, b, min(ra) if ra else 0, max(ra) if ra else 0,
        min(rb) if rb else 0, max(rb) if rb else 0, o, p))
    if len(seen) >= 10:
        break

res = {}
for name, lo, hi in [("loop1_refA_378_398", 378, 398), ("loop1_refA_381_395", 381, 395)]:
    idx = [i for i, p in enumerate(refA_pos) if lo <= p <= hi]
    a, b = min(idx), max(idx)
    o, p = perm_p(a, b)
    ra = [refA_pos[i] for i in range(a, b + 1) if refA_pos[i]]
    rb = [refB_pos[i] for i in range(a, b + 1) if refB_pos[i]]
    res[name] = {"match_start": int(a), "match_end": int(b),
                 "refA": [int(min(ra)), int(max(ra))], "refB": [int(min(rb)), int(max(rb))],
                 "mean_relative_entropy_bits": o, "perm_p": p,
                 "background_mean": float(np.nanmean(kl))}
    print("\n%s: match %d-%d refA %d-%d refB %d-%d relent=%.3f perm_p=%.5f (bg %.3f)"
          % (name, a, b, min(ra), max(ra), min(rb), max(rb), o, p, float(np.nanmean(kl))))
json.dump({"kl": kl.tolist(), "windows": res}, open(os.path.join(W, "run/hmm_emit.json"), "w"))
