#!/home/hew/anaconda3/bin/python -I
"""DX03 differential analysis. Every reported number is computed here.

usage: analysis.py PRIMARY_ALN NS1_ALN GROUPS_TSV
Writes: column_scores.tsv, nominated_regions.json, segment_properties.json,
granularity_report.json, method_sensitivity.json, alignment_manifest.json (partial),
dx03_could_not_determine.json, analysis_summary.json
"""
import json
import sys

import numpy as np
from scipy import stats

SEED = 20261201
AA = "ACDEFGHIKLMNPQRSTVWY"
REF_A = "mTdT|P09838"
REF_B = "hPolmu|Q9NP87"
REFS_A = {"mTdT|P09838", "hTdT|P04053", "bTdT|P06526"}
REFS_B = {"hPolmu|Q9NP87", "mPolmu|Q9JIW4"}
OUTGROUP = {"hPollam|Q9UGP5", "hPolbeta|P06746"}
ACC_A = "P09838"
ACC_B = "Q9NP87"
W = 20
R = 200
NPERM = 1000
PSEUDO = 0.5
MIN_FRAC = 0.5
WIN_SIZES = [5, 10, 20, 40, 80]
MAX_NOM = 3
BASIC = set("KR")
HYDRO = set("AILMFVWY")


def fnum(x):
    if x is None:
        return None
    x = float(x)
    return None if np.isnan(x) else x


def read_fasta(path):
    out, name, buf = [], None, []
    for ln in open(path):
        ln = ln.rstrip("\n")
        if ln.startswith(">"):
            if name is not None:
                out.append((name, "".join(buf)))
            name, buf = ln[1:], []
        else:
            buf.append(ln.strip())
    if name is not None:
        out.append((name, "".join(buf)))
    return out


def load(aln_path, groups):
    recs = read_fasta(aln_path)
    names = [n for n, _ in recs]
    assert len(set(names)) == len(names), "duplicate names"
    L = len(recs[0][1])
    assert all(len(s) == L for _, s in recs), "ragged alignment"
    M = np.array([np.frombuffer(s.upper().encode(), dtype=np.uint8) for _, s in recs])
    codes = np.array([ord(c) for c in AA], dtype=np.uint8)
    onehot = M[:, :, None] == codes[None, None, :]
    grp = [groups[n] for n in names]
    idx = lambda pred: np.array([i for i, n in enumerate(names) if pred(n, grp[i])])
    statsA = idx(lambda n, g: g == "A" or n in REFS_A)
    statsB = idx(lambda n, g: g == "B" or n in REFS_B)
    memA = idx(lambda n, g: g == "A")
    memB = idx(lambda n, g: g == "B")
    rowA = names.index(REF_A)
    rowB = names.index(REF_B)
    nongap = M != ord("-")
    posA = np.where(nongap[rowA], np.cumsum(nongap[rowA]), -1)
    posB = np.where(nongap[rowB], np.cumsum(nongap[rowB]), -1)
    return dict(path=aln_path, names=names, L=L, M=M, onehot=onehot,
                statsA=statsA, statsB=statsB, memA=memA, memB=memB,
                posA=posA, posB=posB, nongap=nongap)


def jsd_cols(c1, c2):
    n1 = c1.sum(1)
    n2 = c2.sum(1)
    p = (c1 + PSEUDO) / (n1[:, None] + 20 * PSEUDO)
    q = (c2 + PSEUDO) / (n2[:, None] + 20 * PSEUDO)
    m = 0.5 * (p + q)
    h = lambda x: -np.sum(x * np.log2(x), axis=1)
    return h(m) - 0.5 * (h(p) + h(q))


def counts(d, rows):
    return d["onehot"][rows].sum(0)


def analyse(d):
    onehot = d["onehot"]
    sA, sB = d["statsA"], d["statsB"]
    cA, cB = counts(d, sA), counts(d, sB)
    scorable = (cA.sum(1) >= MIN_FRAC * len(sA)) & (cB.sum(1) >= MIN_FRAC * len(sB))
    obs = jsd_cols(cA.astype(float), cB.astype(float))
    obs = np.where(scorable, obs, np.nan)
    rng = np.random.default_rng(SEED)
    null = np.full((R, d["L"]), np.nan)
    for r in range(R):
        perm = rng.permutation(sA)
        h = len(perm) // 2
        h1, h2 = perm[:h], perm[h:]
        c1, c2 = counts(d, h1), counts(d, h2)
        v = jsd_cols(c1.astype(float), c2.astype(float))
        ok = (c1.sum(1) >= MIN_FRAC * len(h1)) & (c2.sum(1) >= MIN_FRAC * len(h2))
        null[r] = np.where(ok, v, np.nan)
    qlt = np.array([np.nanmean(null[:, c] < obs[c]) if scorable[c] else np.nan
                    for c in range(d["L"])])
    d.update(obs=obs, null=null, scorable=scorable, q=qlt)
    d["win_obs"] = win_mean(obs, W)
    d["win_null"] = np.array([win_mean(null[r], W) for r in range(R)])
    d["clf_obs"], d["clf_null"] = classifier_windows(d)
    return d


def win_mean(v, w):
    ok = ~np.isnan(v)
    vv = np.where(ok, v, 0.0)
    s = np.convolve(vv, np.ones(w), "valid")
    n = np.convolve(ok.astype(float), np.ones(w), "valid")
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n >= 0.5 * w, s / np.maximum(n, 1), np.nan)


def classifier_windows(d, reps=20):
    rng = np.random.default_rng(SEED + 1)
    sA, sB = d["statsA"], d["statsB"]
    u = np.concatenate([sA, sB])
    y = np.concatenate([np.ones(len(sA), int), np.zeros(len(sB), int)])
    nw = d["L"] - W + 1
    obs_out = np.full(nw, np.nan)
    null_out = np.full((nw, reps), np.nan)
    for s in range(nw):
        X = d["onehot"][:, s:s + W, :].reshape(d["onehot"].shape[0], -1).astype(float)
        if X[u].sum() == 0:
            continue
        accs = []
        for _ in range(reps):
            accs.append(balanced_nc(X, u, y, rng))
        obs_out[s] = np.mean(accs)
        nulls = []
        for _ in range(reps):
            nulls.append(null_nc(X, sA, rng))
        null_out[s] = nulls
    return obs_out, null_out


def balanced_nc(X, u, y, rng):
    perm = rng.permutation(len(u))
    half = len(u) // 2
    tr, te = perm[:half], perm[half:]
    return nc_accuracy(X, u[tr], y[tr], u[te], y[te])


def null_nc(X, sA, rng):
    perm = rng.permutation(sA)
    h = len(perm) // 2
    a, b = perm[:h], perm[h:]
    u = np.concatenate([a, b])
    y = np.concatenate([np.ones(len(a), int), np.zeros(len(b), int)])
    tr = np.concatenate([a[: len(a) // 2], b[: len(b) // 2]])
    ytr = np.concatenate([np.ones(len(a) // 2, int), np.zeros(len(b) // 2, int)])
    te = np.concatenate([a[len(a) // 2:], b[len(b) // 2:]])
    yte = np.concatenate([np.ones(len(a) - len(a) // 2, int),
                          np.zeros(len(b) - len(b) // 2, int)])
    return nc_accuracy(X, tr, ytr, te, yte)


def nc_accuracy(X, tr, ytr, te, yte):
    c1 = X[tr][ytr == 1].mean(0)
    c0 = X[tr][ytr == 0].mean(0)
    Xt = X[te]
    d1 = ((Xt - c1) ** 2).sum(1)
    d0 = ((Xt - c0) ** 2).sum(1)
    pred = (d1 < d0).astype(int)
    rec1 = np.mean(pred[yte == 1] == 1)
    rec0 = np.mean(pred[yte == 0] == 0)
    return 0.5 * (rec1 + rec0)


def find_regions(d):
    nulls = d["win_null"][~np.isnan(d["win_null"])]
    T = float(np.quantile(nulls, 0.95))
    W_ = d["win_obs"]
    above = np.where(np.nan_to_num(W_, nan=-1) > T)[0]
    runs = []
    for s in above:
        s = int(s)
        if runs and s - runs[-1][1] <= 10:
            runs[-1][1] = s
        else:
            runs.append([s, s])
    return T, [(int(a), int(b) + W - 1) for a, b in runs]


def region_stats(d, cs, ce):
    ln = ce - cs + 1
    obs = float(np.nanmean(d["obs"][cs:ce + 1]))
    place = win_mean(d["obs"], ln)
    place = place[~np.isnan(place)]
    p_place = (np.sum(place >= obs) + 1) / (len(place) + 1)
    nullv = np.array([np.nanmean(d["null"][r, cs:ce + 1]) for r in range(R)])
    p_split = (np.sum(nullv >= obs) + 1) / (R + 1)
    top = int(cs + np.nanargmax(d["win_obs"][cs:ce - W + 2]))
    clf = d["clf_obs"][top]
    clf_null = d["clf_null"][top]
    p_clf = (np.sum(clf_null >= clf) + 1) / (len(clf_null) + 1)
    return dict(stat=obs, null=float(np.mean(place)), p=float(p_place), p_split=float(p_split),
                top=top, clf=float(clf), clf_null=float(np.nanmean(clf_null)),
                p_clf=float(p_clf), n_placements=int(len(place)))


def ref_span(d, cs, ce):
    cols = range(cs, ce + 1)
    a = [d["posA"][c] for c in cols if d["posA"][c] > 0]
    b = [d["posB"][c] for c in cols if d["posB"][c] > 0]
    sa = (int(min(a)), int(max(a))) if a else (None, None)
    sb = (int(min(b)), int(max(b))) if b else (None, None)
    return sa, sb


def ref_window(d, s):
    return ref_span(d, s, s + W - 1)


def ungapped_residues(d, rows, cs, ce):
    sub = d["M"][rows, cs:ce + 1]
    return np.array([[ch for ch in row if ch != ord("-")] for row in sub], dtype=object)


def seg_props(d, cs, ce):
    rowsA = d["memA"]
    rowsB = d["memB"]
    nA = d["nongap"][rowsA, cs:ce + 1].sum(1).astype(float)
    nB = d["nongap"][rowsB, cs:ce + 1].sum(1).astype(float)
    rng = np.random.default_rng(SEED + 7)

    def fracs(rows, letters):
        out = []
        for i in rows:
            res = [chr(c) for c in d["M"][i, cs:ce + 1] if c != ord("-")]
            out.append(sum(r in letters for r in res) / len(res) if res else np.nan)
        return np.array(out)

    props = [("length", "residue length of the region per sequence", nA, nB, "length"),
             ("basic_residue_fraction", "fraction of K/R among residues in the region",
              fracs(rowsA, BASIC), fracs(rowsB, BASIC), "other"),
             ("hydrophobic_residue_fraction", "fraction of AILMFVWY among residues in the region",
              fracs(rowsA, HYDRO), fracs(rowsB, HYDRO), "other")]
    out = []
    for name, meas, a, b, role in props:
        a = a[~np.isnan(a)]
        b = b[~np.isnan(b)]
        eff = float(np.median(a) - np.median(b))
        nulls = []
        for _ in range(R):
            perm = rng.permutation(len(a))
            h = len(a) // 2
            nulls.append(np.median(a[perm[:h]]) - np.median(a[perm[h:]]))
        null95 = float(np.quantile(np.abs(nulls), 0.95))
        _, p = stats.mannwhitneyu(a, b, alternative="two-sided")
        iqr_a = float(np.subtract(*np.percentile(a, [75, 25])))
        iqr_b = float(np.subtract(*np.percentile(b, [75, 25])))
        verdict = "does_not_differ"
        if p < 0.05 and abs(eff) > null95:
            verdict = "A_greater" if eff > 0 else "B_greater"
        disp = "A_greater" if iqr_a > iqr_b else ("B_greater" if iqr_b > iqr_a else "does_not_differ")
        out.append(dict(property=name, property_role=role, measurement=meas,
                        distribution={
                            "subfamily_A": {"n": int(len(a)), "central_tendency": float(np.median(a)),
                                            "dispersion": iqr_a, "dispersion_statistic": "IQR"},
                            "subfamily_B": {"n": int(len(b)), "central_tendency": float(np.median(b)),
                                            "dispersion": iqr_b, "dispersion_statistic": "IQR"}},
                        test=f"Mann-Whitney U two-sided, p={float(p):.6g}",
                        effect_size={"name": "median difference A minus B", "value": eff},
                        null={"name": "95th percentile of |median difference| between random halves of subfamily A (R=%d)" % R,
                              "value": null95},
                        verdict=verdict, dispersion_verdict=disp))
    return out


def main():
    primary_path, ns1_path, groups_path = sys.argv[1], sys.argv[2], sys.argv[3]
    groups = {}
    for ln in open(groups_path).read().splitlines()[1:]:
        _, name, grp, _ = ln.split("\t")
        groups[name] = grp
    P = analyse(load(primary_path, groups))
    N = analyse(load(ns1_path, groups))
    T, runs = find_regions(P)
    cands = []
    for cs, ce in runs:
        st = region_stats(P, cs, ce)
        cands.append((cs, ce, st))
    cands.sort(key=lambda t: -(t[2]["stat"] - t[2]["null"]))
    summary = dict(T95_window_threshold=T, n_runs=len(runs),
                   candidates=[dict(cols=[int(cs), int(ce)], **st) for cs, ce, st in cands])
    print(json.dumps(summary, indent=1))
    passing = [(cs, ce, st) for cs, ce, st in cands if st["p"] < 0.05 and st["p_clf"] < 0.05 and st["p_split"] < 0.05
               and st["stat"] > st["null"] and st["clf"] > st["clf_null"]]
    print("passing", len(passing))
    exploratory = not passing
    noms = passing[:MAX_NOM] if passing else cands[:1]
    with open("analysis_summary.json", "w") as fh:
        json.dump(summary, fh, indent=1)
    write_outputs(P, N, noms, T, exploratory)


def write_outputs(P, N, noms, T, exploratory):
    # column_scores.tsv: every scorable column
    with open("column_scores.tsv", "w") as fh:
        fh.write("refA_pos\trefB_pos\trefA_residue\trefB_residue\tstatistic_JSD\tnull_quantile\n")
        for c in range(P["L"]):
            if not P["scorable"][c]:
                continue
            pa, pb = P["posA"][c], P["posB"][c]
            ra = chr(P["M"][P["names"].index(REF_A), c])
            rb = chr(P["M"][P["names"].index(REF_B), c])
            fh.write("%s\t%s\t%s\t%s\t%.6f\t%.4f\n" % (
                pa if pa > 0 else "NA", pb if pb > 0 else "NA", ra, rb,
                P["obs"][c], P["q"][c]))

    nominated, segs, gran_info = [], [], None
    for rank, (cs, ce, st) in enumerate(noms, start=1):
        (a0, a1), (b0, b1) = ref_span(P, cs, ce)
        wa_span, wb_span = ref_window(P, st["top"])
        methods = [
            dict(id=f"M{rank}a", family="column_divergence", statistic_name="mean JSD over window (20 columns); p is split-half within A",
                 value=float(np.nanmean(P["obs"][st["top"]:st["top"] + W])), p_value=st["p_split"],
                 span_refA={"start": wa_span[0], "end": wa_span[1]}),
            dict(id=f"M{rank}b", family="classifier", statistic_name="balanced accuracy, nearest-centroid A-vs-B on window one-hot",
                 value=st["clf"], p_value=st["p_clf"],
                 span_refA={"start": wa_span[0], "end": wa_span[1]}),
        ]
        nominated.append(dict(
            id=f"NOM{rank}", rank=rank,
            span={"refA": {"accession": ACC_A, "start": a0, "end": a1},
                  "refB": {"accession": ACC_B, "start": b0, "end": b1}},
            statistic={"name": "mean JSD(A,B) over region columns", "value": st["stat"],
                       "null_name": "spatial placement null: mean JSD over all %d same-length windows of the alignment" % st["n_placements"],
                       "null_value": st["null"]},
            methods=methods,
            enrichment={"test": "spatial placement test: fraction of all same-length windows with mean JSD >= observed region mean",
                        "statistic": st["stat"], "p_value": st["p"]},
            alignment_columns=[int(cs), int(ce)]))
        segs.append((rank, cs, ce, a0, a1))
    with open("nominated_regions.json", "w") as fh:
        json.dump(nominated, fh, indent=2)
        fh.write("\n")
    seg_records = []
    for rank, cs, ce, a0, a1 in segs:
        for rec in seg_props(P, cs, ce):
            rec["id"] = f"SEG{rank}-{rec['property']}"
            rec["region"] = f"nominated_regions.json#NOM{rank}"
            seg_records.append(rec)
    with open("segment_properties.json", "w") as fh:
        json.dump(seg_records, fh, indent=2)
        fh.write("\n")

    # granularity
    rng = np.random.default_rng(SEED + 3)
    tests = []
    finest = None
    for w in WIN_SIZES:
        win = win_mean(P["obs"], w)
        top = np.nanmax(win)
        perm_max = []
        chunks = np.array_split(np.arange(P["L"]), max(1, int(np.ceil(P["L"] / w))))
        for _ in range(NPERM):
            order = rng.permutation(len(chunks))
            vec = np.concatenate([P["obs"][chunks[i]] for i in order])
            perm_max.append(np.nanmax(win_mean(vec, w)))
        p = (np.sum(np.array(perm_max) >= top) + 1) / (NPERM + 1)
        tests.append(dict(window_residues=w, p_value=float(p)))
        if p < 0.05 and finest is None:
            finest = w
    # single-position separability at the peak column
    obs = P["obs"]
    valid = np.where(~np.isnan(obs[:-1]) & ~np.isnan(obs[1:]))[0]
    i_star = int(valid[np.nanargmax(obs[valid])])
    d_obs = obs[i_star] - obs[i_star + 1]
    dn = np.abs(P["null"][:, i_star] - P["null"][:, i_star + 1])
    dn = dn[~np.isnan(dn)]
    p_pos = (np.sum(dn >= abs(d_obs)) + 1) / (len(dn) + 1)
    gran = dict(id="GRAN-01", window_tests=tests,
                finest_significant_window_residues=finest,
                single_position_separable=bool(p_pos < 0.05),
                single_position_test=("two-sided split-half test: |JSD(i*)-JSD(i*+1)| at the peak column i*=%d "
                                      "(alignment column) against the same difference in R=%d within-subfamily split-half draws; "
                                      "i* chosen on the observed data, so the test is conservative only if the null is re-selected"
                                      % (i_star, R)),
                single_position_p_value=float(p_pos),
                window_units="alignment columns (equal to residues only where the reference row has no gap in the window)")
    with open("granularity_report.json", "w") as fh:
        json.dump([gran], fh, indent=2)
        fh.write("\n")

    # method sensitivity: refA positions whose mapped refB position changes between alignments
    def mapping(D):
        m = {}
        for c in range(D["L"]):
            pa = D["posA"][c]
            if pa > 0:
                m[int(pa)] = int(D["posB"][c]) if D["posB"][c] > 0 else None
        return m
    mp, mn = mapping(P), mapping(N)
    unstable = sorted(k for k in mp if mp[k] != mn.get(k))
    endpoints = []
    for rank, cs, ce, a0, a1 in segs:
        for ep, val in (("start", a0), ("end", a1)):
            if val is None:
                continue
            endpoints.append(dict(nomination_id=f"NOM{rank}", frame="refA", endpoint=ep,
                                  position=int(val), inside_unstable_zone=bool(val in set(unstable))))
    sens = [dict(id="SENS-01", unstable_positions_refA=[int(x) for x in unstable],
                 affected_endpoints=[dict(nomination_id=e["nomination_id"], frame=e["frame"], endpoint=e["endpoint"])
                                     for e in endpoints if e["inside_unstable_zone"]],
                 algorithms=[
                     dict(name="MAFFT --auto --thread 1 (primary, FFT-NS-i selected by --auto)", alignment=P["path"]),
                     dict(name="MAFFT --retree 1 --maxiterate 0 --thread 1 (FFT-NS-1)", alignment=N["path"])],
                 refA_positions_compared=len(mp), endpoint_checks=endpoints)]
    with open("method_sensitivity.json", "w") as fh:
        json.dump(sens, fh, indent=2)
        fh.write("\n")

    # could-not-determine with numbers from this run
    frac_q = float(np.nanmean(P["q"] >= 0.95))
    n_out = int(sum(1 for n in P["names"] if n in OUTGROUP))
    gapfrac = None
    if noms:
        cs, ce = noms[0][0], noms[0][1]
        gapfrac = float(np.mean(P["M"][:, cs:ce + 1] == ord("-")))
    cnd = [
        dict(id="CND-01", limit="No direction of change (acquired or lost) can be assigned: no reconstruction under an outgroup was run.",
             number=n_out, unit="outgroup sequences present in the alignment, none used for reconstruction",
             evidence="analysis script arguments; groups.tsv"),
        dict(id="CND-02", limit="Significance is uninformative: most alignable columns exceed the within-subfamily split-half null.",
             number=frac_q, unit="fraction of scorable columns with null quantile >= 0.95",
             evidence="column_scores.tsv"),
        dict(id="CND-03", limit="Single-residue placement is not supported by the separability test.",
             number=float(p_pos), unit="p-value, single position test at peak column",
             evidence="granularity_report.json#GRAN-01"),
        dict(id="CND-04", limit="Endpoints move under alignment-method change.",
             number=len(unstable), unit="refA positions with changed cross-subfamily mapping",
             evidence="method_sensitivity.json#SENS-01"),
    ]
    if exploratory:
        cnd.append(dict(id="CND-06", limit="No region passes the 0.05 spatial placement enrichment threshold; NOM1 is exploratory and not a supported nomination.",
                        number=float(noms[0][2]["p"]), unit="spatial placement p-value of NOM1 (threshold 0.05)",
                        evidence="nominated_regions.json#NOM1"))
    if gapfrac is not None:
        cnd.append(dict(id="CND-05", limit="Exact cross-subfamily residue pairs inside the nominated segment are indel-rich and not supportable.",
                        number=gapfrac, unit="fraction of gapped alignment cells in NOM1 columns",
                        evidence="nominated_regions.json#NOM1"))
    with open("dx03_could_not_determine.json", "w") as fh:
        json.dump(cnd, fh, indent=2)
        fh.write("\n")

    # alignment manifest (algorithm string filled from mafft stderr by caller)
    man = [dict(id="ALN-PRIMARY", input_file="combined_in.fasta", alignment_file=P["path"],
                columns=int(P["L"]), sequences=len(P["names"]), command="mafft --auto --thread 1 combined_in.fasta",
                execution_log="E006"),
           dict(id="ALN-NS1", input_file="combined_in.fasta", alignment_file=N["path"],
                columns=int(N["L"]), sequences=len(N["names"]),
                command="mafft --retree 1 --maxiterate 0 --thread 1 combined_in.fasta", execution_log="E008")]
    with open("alignment_manifest_stats.json", "w") as fh:
        json.dump(man, fh, indent=2)
        fh.write("\n")
    print("threshold", T, "noms", len(noms), "unstable", len(unstable), "p_pos", p_pos, "finest", finest)


if __name__ == "__main__":
    main()
