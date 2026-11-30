"""Measured N_eff/L, the adequacy floor pre-registered in method_plan.json#S4."""
import json, os, sys
import numpy as np
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(W, "run"))
from s07_final import load, ALNS
out = {}
names, mat, isA, isB = load(ALNS["auto_FFT-NS-i"])
for tag, sel in (("A", isA), ("B", isB)):
    M = mat[sel]
    nz = M != 0
    L = int(np.median(nz.sum(axis=1)))
    n = M.shape[0]
    w = np.zeros(n)
    for i in range(n):
        both = nz[i] & nz
        same = (M[i] == M) & both
        ident = same.sum(axis=1) / np.maximum(both.sum(axis=1), 1)
        w[i] = 1.0 / max((ident >= 0.8).sum(), 1)
    neff = float(w.sum())
    cols = int((nz.mean(axis=0) >= 0.5).sum())
    out[tag] = {"n_sequences": n, "median_ungapped_length": L,
                "n_eff_80pct": neff, "neff_over_L": neff / L,
                "columns_occupancy_ge_0.5": cols, "neff_over_core_cols": neff / cols}
    print("%s: n=%d  median ungapped L=%d  N_eff(80%%)=%.1f  N_eff/L=%.3f  core cols=%d  N_eff/core=%.3f"
          % (tag, n, L, neff, neff / L, cols, neff / cols))
json.dump(out, open(os.path.join(W, "run/neff.json"), "w"), indent=1)
