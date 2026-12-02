"""Kabsch deviation on TM-align aligned pairs, window screen, substrate distance, JSON outputs."""
import json
import numpy as np

W = 15
SUB_CUTOFF = 8.0          # Angstrom contact-shell cutoff, declared before analysis
MIN_COVER = 8             # aligned positions needed in a window
PAIRS = [("4I2A", "4I2C", "within_species_same_protein"),
         ("4I2A", "4M04", "cross_subfamily_TdT_vs_PolMu"),
         ("4M04", "4YD1", "PolMu_within_species"),
         ("4M04", "2IHM", "PolMu_cross_species_same_protein"),
         ("4I2A", "5W4E", "cross_species_TdT_5W4E"),
         ("4I2A", "2COE", "cross_species_TdT_2COE_fragment")]
parsed = json.load(open("struct_parsed.json"))


def load_ca(eid):
    xyz = []
    for ln in open(f"ca_{eid}.pdb"):
        if ln.startswith("ATOM"):
            xyz.append([float(ln[30:38]), float(ln[38:46]), float(ln[46:54])])
    mp = {}
    for ln in open(f"ca_{eid}.map.tsv").readlines()[1:]:
        i, u = ln.split()
        mp[int(i)] = int(u)
    return np.array(xyz), mp


def tm_pairs(e1, e2):
    lines = open(f"logs/TM_{e1}_{e2}.stdout").read().splitlines()
    idx = next(i for i, ln in enumerate(lines) if 'denotes residue pairs' in ln)
    body = [ln for ln in lines[idx + 1:] if ln.strip()]
    s1, s2 = body[0], body[2]
    pairs, i1, i2 = [], -1, -1
    for c1, c2 in zip(s1, s2):
        if c1 != "-":
            i1 += 1
        if c2 != "-":
            i2 += 1
        if c1 != "-" and c2 != "-":
            pairs.append((i1, i2))
    return pairs


def kabsch_dev(P, Q):
    pc, qc = P.mean(0), Q.mean(0)
    H = (P - pc).T @ (Q - qc)
    U, S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1, 1, d])
    R = Vt.T @ D @ U.T
    fit = (P - pc) @ R.T + qc
    return np.linalg.norm(fit - Q, axis=1)


def win_list(L):
    return list(range(1, L - W + 2))


def main():
    xyz = {}
    maps = {}
    for e in parsed:
        xyz[e], maps[e] = load_ca(e)
    rows = []
    devmap = {}           # (pair_label) -> {uniprot_pos_A: dev}
    cross_map = {}        # uniprot A -> uniprot B for cross_subfamily pair
    for e1, e2, label in PAIRS:
        pr = tm_pairs(e1, e2)
        if len(pr) < 3:
            continue
        P = xyz[e1][[a for a, _ in pr]]
        Q = xyz[e2][[b for _, b in pr]]
        dev = kabsch_dev(P, Q)
        dm = {}
        for (a, b), d in zip(pr, dev):
            ua, ub = maps[e1][a + 1], maps[e2][b + 1]
            dm[ua] = float(d)
            rows.append((label, e1, e2, ua, ub, float(d)))
            if label == "cross_subfamily_TdT_vs_PolMu":
                cross_map[ua] = ub
        devmap[label] = dm
    with open("superposition.tsv", "w") as fh:
        fh.write("pair_label\tentry_A\tentry_B\tuniprot_pos_A\tuniprot_pos_B\tdeviation_A_angstrom\n")
        for label, e1, e2, ua, ub, d in rows:
            fh.write("%s\t%s\t%s\t%d\t%d\t%.4f\n" % (label, e1, e2, ua, ub, d))
    L = parsed["4I2A"]["reference_length"]
    res = {r["uniprot_pos"]: r for r in parsed["4I2A"]["residues"]}
    dna_d = {u: r["min_dist_to_NA_A"] for u, r in res.items()}
    null_dev = devmap["within_species_same_protein"]
    cross = devmap["cross_subfamily_TdT_vs_PolMu"]
    wins = []
    for s in win_list(L):
        pos = list(range(s, s + W))
        cov = [u for u in pos if u in cross]
        dvals = [dna_d[u] for u in pos if dna_d.get(u) is not None]
        wins.append(dict(start=s, end=s + W - 1, n_cross=len(cov),
                         dev_cross=float(np.mean([cross[u] for u in cov])) if len(cov) >= MIN_COVER else None,
                         dna_min=float(min(dvals)) if dvals else None,
                         cross_b_start=min((cross[u] for u in cov), default=None),
                         cross_b_end=max((cross[u] for u in cov), default=None)))
    nullw = []
    for s in win_list(L):
        cov = [u for u in range(s, s + W) if u in null_dev]
        if len(cov) >= MIN_COVER:
            nullw.append(float(np.mean([null_dev[u] for u in cov])))
    T_null = float(np.quantile(nullw, 0.95))
    dnas = [w["dna_min"] for w in wins if w["dna_min"] is not None]
    dna_median = float(np.median(dnas))
    dev_wins = [w for w in wins if w["dev_cross"] is not None and w["cross_b_start"] is not None]
    ranked = sorted(dev_wins, key=lambda w: -w["dev_cross"])
    summary = dict(W=W, SUB_CUTOFF=SUB_CUTOFF, MIN_COVER=MIN_COVER, T_null_95=T_null,
                   n_null_windows=len(nullw), dna_median=dna_median,
                   n_windows_with_dna=len(dnas),
                   top10_by_dev=[dict(start=w["start"], end=w["end"], dev=w["dev_cross"], dna_min=w["dna_min"]) for w in ranked[:10]],
                   pass_both=[dict(start=w["start"], end=w["end"], dev=w["dev_cross"], dna_min=w["dna_min"]) for w in dev_wins
                              if w["dna_min"] is not None and w["dna_min"] <= SUB_CUTOFF and w["dev_cross"] > T_null])
    json.dump(summary, open("screen_summary.json", "w"), indent=1)
    json.dump(wins, open("windows.json", "w"))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
