"""profile_model statistic (HMMER). For every match state of the subfamily-A profile
HMM: the fraction of subfamily-B sequences deleting it, and the subfamily-B insertion
mass immediately after it. Coordinates come from hmmalign of mTdT|P09838 and
hPolmu|Q9NP87 to the same model, so the mapping is independent of the MAFFT alignment."""
import json, os, sys
import numpy as np
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(W, "run"))
from s01_prepare import read_fasta


def match_mask(seqs):
    L = len(seqs[0][1])
    m = [True] * L
    for _, s in seqs:
        for i in range(L):
            if s[i].islower() or s[i] == ".":
                m[i] = False
    return m


hm = read_fasta(os.path.join(W, "run/B_on_A.afa"))
L = len(hm[0][1])
cim = match_mask(hm)
mcols = [i for i in range(L) if cim[i]]
M = np.array([list(s) for _, s in hm])
delete_frac = np.array([(M[:, i] == "-").mean() for i in mcols])
ins_after = np.zeros(len(mcols))
for k, i in enumerate(mcols):
    j, tot = i + 1, 0.0
    while j < L and not cim[j]:
        col = M[:, j]
        tot += float(np.mean([(c != "." and c != "-") for c in col]))
        j += 1
    ins_after[k] = tot

# coordinate mapping from references aligned to the same model
rr = read_fasta(os.path.join(W, "run/refAB_on_A.afa"))
cim2 = match_mask(rr)
mcols2 = [i for i in range(len(rr[0][1])) if cim2[i]]
assert len(mcols2) == len(mcols), (len(mcols2), len(mcols))


def positions(seq, cols):
    """1-based position in the ungapped sequence for each match column (0 if gap)."""
    p, out, c = 0, [], 0
    posof = {}
    for i, ch in enumerate(seq):
        if ch not in "-.":
            p += 1
        posof[i] = p if ch not in "-." else 0
    return [posof[i] for i in cols]


refA_pos = positions(rr[0][1], mcols2)
refB_pos = positions(rr[1][1], mcols2)
print("match states=%d  refA mapped=%d  refB mapped=%d"
      % (len(mcols), sum(1 for x in refA_pos if x), sum(1 for x in refB_pos if x)))

score = delete_frac + np.minimum(ins_after, 1.0)
json.dump({"n_match": len(mcols), "delete_frac": delete_frac.tolist(),
           "ins_after": ins_after.tolist(), "score": score.tolist(),
           "refA_pos": refA_pos, "refB_pos": refB_pos,
           "background_mean": float(score.mean()), "background_sd": float(score.std())},
          open(os.path.join(W, "run/hmm_stat.json"), "w"))

w = 9
sm = np.convolve(score, np.ones(w) / w, mode="same")
print("background mean score=%.4f sd=%.4f" % (score.mean(), score.std()))
print("\ntop profile-model windows (w=%d match states):" % w)
seen = []
for idx in np.argsort(-sm):
    if any(abs(idx - s) < 10 for s in seen):
        continue
    seen.append(int(idx))
    a, b = max(0, idx - w // 2), min(len(mcols) - 1, idx + w // 2)
    ra = [refA_pos[i] for i in range(a, b + 1) if refA_pos[i]]
    rb = [refB_pos[i] for i in range(a, b + 1) if refB_pos[i]]
    print("  match %3d-%3d refA %4d-%4d refB %4d-%4d score=%.3f del=%.3f ins=%.3f" % (
        a, b, min(ra) if ra else 0, max(ra) if ra else 0,
        min(rb) if rb else 0, max(rb) if rb else 0,
        sm[idx], delete_frac[a:b + 1].mean(), ins_after[a:b + 1].mean()))
    if len(seen) >= 10:
        break

# permutation p-value for a named match-state window
def perm_p(a, b, nperm=20000, seed=20261130):
    rng = np.random.default_rng(seed)
    n = b - a + 1
    obs = float(score[a:b + 1].mean())
    cs = np.concatenate([[0.0], np.cumsum(score)])
    st = rng.integers(0, len(score) - n, size=nperm)
    means = (cs[st + n] - cs[st]) / n
    return obs, float((means >= obs).mean())

targets = {}
for name, (lo, hi) in {"loop1_refA_378_398": (378, 398)}.items():
    idx = [i for i, p in enumerate(refA_pos) if lo <= p <= hi]
    if idx:
        a, b = min(idx), max(idx)
        obs, p = perm_p(a, b)
        ra = [refA_pos[i] for i in range(a, b + 1) if refA_pos[i]]
        rb = [refB_pos[i] for i in range(a, b + 1) if refB_pos[i]]
        print("\nwindow %s -> match %d-%d refA %d-%d refB %d-%d mean_score=%.4f perm_p=%.5f"
              % (name, a, b, min(ra), max(ra), min(rb), max(rb), obs, p))
        targets[name] = {"match_start": a, "match_end": b, "refA": [min(ra), max(ra)],
                         "refB": [min(rb), max(rb)], "mean_score": obs, "perm_p": p}
json.dump(targets, open(os.path.join(W, "run/hmm_targets.json"), "w"), indent=1)
