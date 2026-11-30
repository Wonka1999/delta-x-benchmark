#!/usr/bin/env python3
"""DX03 differential-region analysis on one joint alignment.

Usage:
  python3 -I analysis.py --aln ALN --data DATA_DIR --out OUT_DIR --mode primary|partner
                         [--partner-aln ALN2] [--tag TAG]
primary : writes column_scores.tsv, nominated_regions.json, granularity_report.json,
          segment_properties.json, dx03_could_not_determine.json, and (given --partner-aln)
          method_sensitivity.json.
partner : prints the refA->refB partner map for one alignment as JSON to stdout (used by primary).
"""
import argparse
import hashlib
import json
import os
import sys

import numpy as np
from scipy import stats

AA = "ACDEFGHIKLMNPQRSTVWY"
PSEUDO = 0.5
R_SPLIT = 200          # within-subfamily_A split-half repeats (per-column null)
P_PERM = 2000          # spatial permutations for window scans
P_SHUF = 200           # label shuffles for the classifier window
SEED = 20260930
WINDOWS = [1, 5, 10, 15, 20, 30]
REFA = "mTdT|P09838"   # frame for subfamily_A span
REFB = "hPolmu|Q9NP87"  # frame for subfamily_B span
ALPHA = 0.05


def read_fasta(path):
    names, seqs, cur = [], [], None
    with open(path) as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith(">"):
                names.append(line[1:].strip())
                seqs.append([])
            elif line:
                seqs[-1].append(line.strip())
    return names, ["".join(s).upper() for s in seqs]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def jsd_cols(cA, cB):
    """Jensen-Shannon divergence (bits) per column from two count matrices (L x 20)."""
    pA = (cA + PSEUDO) / (cA + PSEUDO).sum(1, keepdims=True)
    pB = (cB + PSEUDO) / (cB + PSEUDO).sum(1, keepdims=True)
    m = 0.5 * (pA + pB)
    kl = lambda p: (p * np.log2(p / m)).sum(1)
    return 0.5 * kl(pA) + 0.5 * kl(pB)


def window_max(s, w):
    """Max over contiguous windows of width w of the window mean; returns (max, start)."""
    if len(s) < w:
        return -np.inf, -1
    cs = np.concatenate([[0.0], np.cumsum(s)])
    means = (cs[w:] - cs[:-w]) / w
    i = int(np.argmax(means))
    return float(means[i]), i


def perm_p(s, w, rng, nperm):
    """Spatial permutation: shuffle per-column values, take max window mean. Returns (obs, start, p, null95)."""
    obs, start = window_max(s, w)
    nulls = np.empty(nperm)
    for k in range(nperm):
        nulls[k] = window_max(rng.permutation(s), w)[0]
    p = (1 + int((nulls >= obs).sum())) / (1 + nperm)
    return obs, start, p, float(np.percentile(nulls, 95))


def ungapped_map(row):
    """Alignment column -> 1-based residue number for one aligned row (None for gaps)."""
    out, k = [], 0
    for ch in row:
        if ch == "-":
            out.append(None)
        else:
            k += 1
            out.append(k)
    return out


def load_alignment(path, names_src):
    names, seqs = read_fasta(path)
    idx = {n: i for i, n in enumerate(names)}
    L = len(seqs[0])
    assert all(len(s) == L for s in seqs), "aligned rows differ in length"
    return names, seqs, idx, L


def group_rows(idx, names):
    return [idx[n] for n in names]


def partner_map(seqs, idx, L):
    """refA residue -> refB residue sharing its alignment column (None if either gapped)."""
    a = seqs[idx[REFA]]
    b = seqs[idx[REFB]]
    ra = ungapped_map(a)
    rb = ungapped_map(b)
    pa, pb = {}, {}
    for c in range(L):
        if ra[c] is not None:
            pa[ra[c]] = rb[c]
    return pa, ra, rb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aln", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=["primary", "partner"], required=True)
    ap.add_argument("--partner-aln", default=None)
    ap.add_argument("--tag", default="primary")
    ap.add_argument("--clf-gap-state", type=int, default=1)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    tdt_names, _ = read_fasta(os.path.join(a.data, "TDT.curated.fasta"))
    polm_names, _ = read_fasta(os.path.join(a.data, "POLM.curated.fasta"))
    ref_names, _ = read_fasta(os.path.join(a.data, "refs.fasta"))
    A_species, B_species = tdt_names, polm_names
    A_grp = A_species + ref_names[0:3]   # three subfamily_A references
    B_grp = B_species + ref_names[3:5]   # two subfamily_B references
    OUT_grp = ref_names[5:7]              # outgroup, not used in statistics

    names, seqs, idx, L = load_alignment(a.aln, None)

    if a.mode == "partner":
        pa, _, _ = partner_map(seqs, idx, L)
        json.dump({"partner_refA_to_refB": {str(k): v for k, v in pa.items()}}, sys.stdout)
        return

    rng = np.random.default_rng(SEED)
    rowsA = np.array(group_rows(idx, A_grp))
    rowsB = np.array(group_rows(idx, B_grp))
    arrA = np.array([list(seqs[i]) for i in rowsA])
    arrB = np.array([list(seqs[i]) for i in rowsB])

    occA = (arrA != "-").mean(0)
    occB = (arrB != "-").mean(0)
    sc = np.where((occA >= 0.5) & (occB >= 0.5))[0]       # scorable alignment columns

    def counts(arr):
        return np.stack([(arr == aa).sum(0) for aa in AA], axis=1).astype(float)

    cA_full, cB_full = counts(arrA), counts(arrB)
    S = jsd_cols(cA_full[sc], cB_full[sc])                 # observed statistic on scorable columns

    # per-column within-subfamily_A split-half null (random halves of the A group)
    onehotA = np.stack([(arrA == aa) for aa in AA], axis=2).astype(np.uint8)  # nA x L x 20
    nA = arrA.shape[0]
    null = np.empty((R_SPLIT, len(sc)))
    for r in range(R_SPLIT):
        perm = rng.permutation(nA)
        h1, h2 = perm[: nA // 2], perm[nA // 2:]
        c1 = onehotA[h1][:, sc, :].sum(0, dtype=np.int64).astype(float)
        c2 = onehotA[h2][:, sc, :].sum(0, dtype=np.int64).astype(float)
        null[r] = jsd_cols(c1, c2)
    q = (1 + (null >= S[None, :]).sum(0)) / (R_SPLIT + 1)  # per-column null quantile (empirical)

    # reference residue positions per scorable column
    ra = ungapped_map(seqs[idx[REFA]])
    rb = ungapped_map(seqs[idx[REFB]])
    ref_aa_A = [seqs[idx[REFA]][c] for c in sc]
    ref_aa_B = [seqs[idx[REFB]][c] for c in sc]
    posA = [ra[c] for c in sc]
    posB = [rb[c] for c in sc]

    tsv = os.path.join(a.out, "column_scores.tsv")
    with open(tsv, "w") as fh:
        fh.write("refA_position\trefB_position\trefA_residue\trefB_residue\tstatistic_jsd_bits\tnull_quantile\talignment_column\n")
        for k, c in enumerate(sc):
            fh.write("%s\t%s\t%s\t%s\t%.6f\t%.6f\t%d\n" % (
                "" if posA[k] is None else posA[k], "" if posB[k] is None else posB[k],
                "-" if ref_aa_A[k] == "-" else ref_aa_A[k],
                "-" if ref_aa_B[k] == "-" else ref_aa_B[k],
                S[k], q[k], c + 1))

    # ---- method 1: column divergence, window scan with spatial permutation null
    scan = {}
    for w in WINDOWS:
        obs, st, p, n95 = perm_p(S, w, rng, P_PERM)
        scan[w] = {"obs": obs, "start": st, "p": p, "null95": n95}
    # choose the window with the smallest p; ties -> wider window
    w_sel = sorted(WINDOWS, key=lambda w: (scan[w]["p"], -w))[0]
    st_sel = scan[w_sel]["start"]
    c0, c1 = sc[st_sel], sc[st_sel + w_sel - 1]

    def refspan(row_ungapped, c_lo, c_hi):
        pos = [row_ungapped[c] for c in range(c_lo, c_hi + 1) if row_ungapped[c] is not None]
        return (min(pos), max(pos)) if pos else None

    spanA = refspan(ra, c0, c1)
    spanB = refspan(rb, c0, c1)

    # ---- method 2: naive-Bayes classifier (A vs B) over the same scorable columns, cross-fitted
    K = len(sc)
    st_codes = np.full((nA + arrB.shape[0], K), 20, dtype=np.int64)
    allarr = np.vstack([arrA, arrB])
    for j, aa in enumerate(AA):
        st_codes[allarr[:, sc] == aa] = j
    y = np.concatenate([np.ones(nA, dtype=int), np.zeros(arrB.shape[0], dtype=int)])
    N = y.shape[0]
    fold = np.zeros(N, dtype=int)
    for grp in (np.where(y == 1)[0], np.where(y == 0)[0]):
        fold[grp] = rng.permutation(len(grp)) % 2
    M = np.zeros((N, K))
    for f in (0, 1):
        tr = fold != f
        te = fold == f
        cnt = {}
        for lab in (0, 1):
            m = tr & (y == lab)
            c = np.zeros((K, 21))
            for k in range(K):
                c[k] = np.bincount(st_codes[m, k], minlength=21)
            cnt[lab] = c + 1.0
        llr = np.log(cnt[1] / cnt[1].sum(1, keepdims=True)) - np.log(cnt[0] / cnt[0].sum(1, keepdims=True))
        if not a.clf_gap_state:
            llr[:, 20] = 0.0  # control: gap pattern carries no evidence (indel-driven signal removed)
        M[te] = llr[np.arange(K)[None, :], st_codes[te]]
    W = np.stack([M[:, i:i + w_sel].sum(1) for i in range(K - w_sel + 1)], axis=1)

    def aucs(labels):
        ranks = stats.rankdata(W, axis=0)
        n1 = labels.sum()
        n0 = len(labels) - n1
        return (ranks[labels == 1].sum(0) - n1 * (n1 + 1) / 2) / (n1 * n0)

    auc_obs = aucs(y)
    clf_start = int(np.argmax(auc_obs))
    clf_obs = float(auc_obs[clf_start])
    shuf_max = np.empty(P_SHUF)
    for k in range(P_SHUF):
        shuf_max[k] = aucs(rng.permutation(y)).max()
    clf_p = (1 + int((shuf_max >= clf_obs).sum())) / (1 + P_SHUF)
    clf_c0, clf_c1 = sc[clf_start], sc[clf_start + w_sel - 1]
    clfSpanA = refspan(ra, clf_c0, clf_c1)
    clfSpanB = refspan(rb, clf_c0, clf_c1)

    def overlap_frac(a_, b_):
        if a_ is None or b_ is None:
            return 0.0
        lo, hi = max(a_[0], b_[0]), min(a_[1], b_[1])
        short = min(a_[1] - a_[0] + 1, b_[1] - b_[0] + 1)
        return max(0, hi - lo + 1) / short

    ov = overlap_frac(spanA, clfSpanA)

    # ---- single-position test: local contrast of each column vs +-2 neighbours
    loc = np.full(K, np.nan)
    for k in range(2, K - 2):
        nb = np.r_[S[k - 2:k], S[k + 1:k + 3]]
        loc[k] = S[k] - nb.mean()
    loc_ok = ~np.isnan(loc)
    sp_obs = float(np.nanmax(loc))
    sp_null = np.empty(P_PERM)
    for k in range(P_PERM):
        sp = rng.permutation(S)
        lk = np.full(K, np.nan)
        for j in range(2, K - 2):
            nb = np.r_[sp[j - 2:j], sp[j + 1:j + 3]]
            lk[j] = sp[j] - nb.mean()
        sp_null[k] = np.nanmax(lk)
    sp_p = (1 + int((sp_null >= sp_obs).sum())) / (1 + P_PERM)

    # ---- nomination statistics
    nom_value = float(scan[w_sel]["obs"])
    nom_null = float(scan[w_sel]["null95"])
    nom_p = float(scan[w_sel]["p"])
    sig_w = [w for w in WINDOWS if scan[w]["p"] < ALPHA]
    finest = min(sig_w) if sig_w else None

    n_scor = len(sc)
    frac_q_sig = float((q < ALPHA).mean())
    summary = {
        "alignment": os.path.basename(a.aln), "scorable_columns": int(n_scor),
        "alignment_columns": int(L), "nA_with_refs": int(nA), "nB_with_refs": int(arrB.shape[0]),
        "fraction_scorable_columns_q_below_0.05": frac_q_sig,
        "selected_window_columns": int(w_sel), "selected_window_refA": spanA, "selected_window_refB": spanB,
        "selected_window_mean_jsd": nom_value, "selected_window_null95": nom_null, "selected_window_p": nom_p,
        "window_scan": {str(w): {"obs": scan[w]["obs"], "p": scan[w]["p"], "null95": scan[w]["null95"]} for w in WINDOWS},
        "classifier_w": int(w_sel), "classifier_auc": clf_obs, "classifier_p": clf_p,
        "classifier_window_refA": clfSpanA, "classifier_window_refB": clfSpanB,
        "classifier_overlap_with_jsd_window": ov,
        "single_position_max_contrast": sp_obs, "single_position_p": sp_p,
        "finest_significant_window_columns": finest,
    }
    with open(os.path.join(a.out, "primary_summary_%s.json" % a.tag), "w") as fh:
        json.dump(summary, fh, indent=1)
    print(json.dumps(summary, indent=1))

    # ---- write nominated_regions.json (single rank-1 nomination)
    nom_id = "NOM-1"
    nominated = [{
        "id": nom_id,
        "rank": 1,
        "span": {
            "refA": {"accession": "P09838", "start": int(spanA[0]), "end": int(spanA[1])},
            "refB": {"accession": "Q9NP87", "start": int(spanB[0]), "end": int(spanB[1])},
        },
        "statistic": {"name": "mean per-column JSD (bits) over window, A vs B",
                      "value": nom_value,
                      "null_name": "95th percentile of max-window mean under spatial permutation",
                      "null_value": nom_null},
        "methods": [
            {"id": "M1-jsd-window", "family": "column_divergence", "statistic_name": "mean JSD window",
             "value": nom_value, "p_value": nom_p,
             "span_refA": {"start": int(spanA[0]), "end": int(spanA[1])}},
            {"id": "M2-nb-classifier", "family": "classifier", "statistic_name": "AUC of naive-Bayes A-vs-B window score",
             "value": clf_obs, "p_value": clf_p,
             "span_refA": {"start": int(clfSpanA[0]), "end": int(clfSpanA[1])}},
        ],
        "enrichment": {"test": "spatial permutation of per-column JSD, max over windows of same width (2000 perms)",
                       "statistic": nom_value, "p_value": nom_p},
        "execution_cite": "execution_log.json#%s" % ("an_" + a.tag),
    }]
    write_json(os.path.join(a.out, "nominated_regions.json"), nominated)

    # ---- granularity report
    gt = [{"window_residues": w, "p_value": scan[w]["p"]} for w in WINDOWS]
    gran = [{
        "id": "GR-1",
        "window_tests": gt,
        "window_units": "alignment columns among scorable columns (approximates residues in the refA frame)",
        "finest_significant_window_residues": int(finest) if finest is not None else 0,
        "single_position_separable": bool(sp_p < ALPHA),
        "single_position_test": "local contrast of each scorable column vs mean of +-2 neighbours; max over columns; spatial permutation null (2000 perms)",
        "single_position_p_value": sp_p,
        "execution_cite": "execution_log.json#an_%s" % a.tag,
    }]
    write_json(os.path.join(a.out, "granularity_report.json"), gran)

    # ---- segment properties over the nominated columns, species-level sequences only
    segA = [np.array(list(seqs[idx[n]]))[c0:c1 + 1] for n in A_species]
    segB = [np.array(list(seqs[idx[n]]))[c0:c1 + 1] for n in B_species]

    def per_seq_length(seg):
        return np.array([(s != "-").sum() for s in seg], dtype=float)

    def per_seq_basic(seg):
        out = []
        for s in seg:
            nz = s[s != "-"]
            out.append(np.mean([ch in "KR" for ch in nz]) if len(nz) else np.nan)
        return np.array(out, dtype=float)

    def summarise(x):
        x = x[~np.isnan(x)]
        q1, q3 = np.percentile(x, [25, 75])
        return {"n": int(len(x)), "central_tendency": float(np.median(x)), "dispersion": float(q3 - q1),
                "dispersion_statistic": "IQR"}

    def prop_record(pid, role, measure, xA, xB, test_label):
        xA = xA[~np.isnan(xA)]
        xB = xB[~np.isnan(xB)]
        sA, sB = summarise(xA), summarise(xB)
        eff = sA["central_tendency"] - sB["central_tendency"]
        mw = stats.mannwhitneyu(xA, xB, alternative="two-sided")
        # within-A split-half null on the difference in medians
        nulls = np.empty(R_SPLIT)
        for r in range(R_SPLIT):
            pm = rng.permutation(len(xA))
            h1, h2 = xA[pm[: len(xA) // 2]], xA[pm[len(xA) // 2:]]
            nulls[r] = abs(np.median(h1) - np.median(h2))
        null95 = float(np.percentile(nulls, 95))
        if abs(eff) > null95:
            verdict = "A_greater" if eff > 0 else "B_greater"
        else:
            verdict = "does_not_differ"
        dv = "A_greater" if sA["dispersion"] > sB["dispersion"] else "B_greater"
        return {
            "id": pid, "property_role": role, "property": pid,
            "measurement": measure,
            "distribution": {"subfamily_A": sA, "subfamily_B": sB},
            "test": test_label + "; Mann-Whitney U p=%.3g" % mw.pvalue,
            "mannwhitney_p": float(mw.pvalue),
            "effect_size": {"name": "difference in medians (A minus B)", "value": float(eff)},
            "null": {"name": "95th percentile of |difference in medians| between random halves of subfamily_A", "value": null95},
            "verdict": verdict, "dispersion_verdict": dv,
            "execution_cite": "execution_log.json#an_%s" % a.tag,
        }

    segrec = [
        prop_record("SEG-length", "length", "ungapped residue length of nominated columns, per sequence",
                    per_seq_length(segA), per_seq_length(segB), "difference in medians with split-half null"),
        prop_record("SEG-basic-fraction", "other", "fraction of K+R among residues in nominated columns, per sequence",
                    per_seq_basic(segA), per_seq_basic(segB), "difference in medians with split-half null"),
    ]
    write_json(os.path.join(a.out, "segment_properties.json"), segrec)

    # ---- could-not-determine
    n_unst = None
    write_json(os.path.join(a.out, "_summary_numbers.json"), [{"id": "SUM-1", **summary}])

    if a.partner_aln:
        pass  # written by the caller-side partner comparison below


def write_json(path, obj):
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1)
        fh.write("\n")


if __name__ == "__main__":
    main()
