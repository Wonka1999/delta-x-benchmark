"""Occlusion null excluding overlapping windows; same-protein deviation null at the
nominated positions; order/disorder statistic per structure; SEQRES assignment."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cif import read, THREE2ONE
W = os.getcwd(); D4 = os.path.join(W, "run/dx04")
A = json.load(open(os.path.join(D4, "analysis.json")))
occ = {int(k): v for k, v in A["occlusion_per_residue"].items()}
SPAN = (378, 398)

# --- occlusion null, windows disjoint from the nominated span ---
nums = sorted(occ)
wins = []
for i in range(len(nums) - 20):
    seg = nums[i:i+21]
    if seg[-1]-seg[0] > 30: continue
    if not (seg[-1] < SPAN[0]-0 or seg[0] > SPAN[1]+0):   # overlaps the span
        continue
    wins.append({"start": seg[0], "end": seg[-1],
                 "atoms_lt_4": sum(occ[p]["n_atoms_lt_4"] for p in seg),
                 "min_dist": min(occ[p]["min_dist_all"] for p in seg)})
a4 = np.array([w["atoms_lt_4"] for w in wins])
md = np.array([w["min_dist"] for w in wins])
obs = A["candidates"]["NOM1_loop"]["atoms_within_4A"]
obsd = A["candidates"]["NOM1_loop"]["min_dist_to_polmu_DNA"]
p_atoms = float((a4 >= obs).mean()); p_dist = float((md <= obsd).mean())
print("occlusion null, %d windows DISJOINT from refA %d-%d:" % (len(wins), *SPAN))
print("  atoms<4A: mean=%.2f median=%.1f 95th=%.1f max=%d | observed=%d | p=%.5f"
      % (a4.mean(), np.median(a4), np.quantile(a4,0.95), a4.max(), obs, p_atoms))
print("  min-dist: mean=%.2f median=%.2f 5th=%.2f min=%.2f | observed=%.2f | p=%.5f"
      % (md.mean(), np.median(md), np.quantile(md,0.05), md.min(), obsd, p_dist))
top = sorted(wins, key=lambda w:-w["atoms_lt_4"])[:6]
for w in top: print("   disjoint window refA %d-%d atoms<4A=%d minDist=%.2f"%(w["start"],w["end"],w["atoms_lt_4"],w["min_dist"]))

# --- same-protein deviation null at the nominated positions ---
import csv
rows = list(csv.DictReader(open(os.path.join(W, "superposition.tsv")), delimiter="\t"))
dev = {}
for r in rows:
    dev.setdefault(r["pair"], []).append((int(r["refA_pos_P09838"]), float(r["ca_deviation_angstrom"])))
print("\nper-pair CA deviation, whole chain vs nominated span (refA %d-%d):" % SPAN)
devsum = {}
for pair, vals in dev.items():
    allv = np.array([v for _, v in vals])
    inv = np.array([v for p, v in vals if SPAN[0] <= p <= SPAN[1]])
    devsum[pair] = {"n_all": len(allv), "mean_all": float(allv.mean()), "p95_all": float(np.quantile(allv,0.95)),
                    "n_span": int(len(inv)), "mean_span": float(inv.mean()) if len(inv) else None,
                    "max_span": float(inv.max()) if len(inv) else None}
    print("  %-18s n=%3d meanAll=%.2f p95All=%.2f | span n=%2d mean=%s max=%s" % (
        pair, len(allv), allv.mean(), np.quantile(allv,0.95), len(inv),
        "%.2f"%inv.mean() if len(inv) else "-", "%.2f"%inv.max() if len(inv) else "-"))

# --- order/disorder per structure over the equivalent span ---
STRUCTS = {"4I27":("A","P09838",(378,398)), "1KEJ":("A","P09838",(378,398)),
           "1JMS":("A","P09838",(378,398)), "4I2I":("A","P09838",(378,398)),
           "4M04":("A","Q9NP87",(363,382)), "4YD1":("A","Q9NP87",(363,382)),
           "5TWR":("A","Q9NP87",(363,382)), "2IHM":("A","Q9JIW4",(366,385))}
dis = {}
for pid,(ch,acc,span) in STRUCTS.items():
    d = read(os.path.join(W,"pdb",pid+".cif"), ["_atom_site","_entity_poly_seq","_struct_ref_seq","_entity_poly"])
    obs_auth, ent_of_chain = set(), None
    for a in d["_atom_site"]:
        if a.get("auth_asym_id")==ch and a.get("label_comp_id") in THREE2ONE and a.get("pdbx_PDB_model_num") in (None,"1"):
            obs_auth.add(int(a["auth_seq_id"])); ent_of_chain = a.get("label_entity_id")
    # auth range covered by the construct, from struct_ref_seq
    segs = [r for r in d["_struct_ref_seq"] if ch in (r.get("pdbx_strand_id") or "")]
    cons = []
    for r in segs:
        try: cons.append((int(r["pdbx_auth_seq_align_beg"]), int(r["pdbx_auth_seq_align_end"]), r.get("pdbx_db_accession")))
        except Exception: pass
    in_seqres = [p for p in range(span[0],span[1]+1) if any(b<=p<=e for b,e,_ in cons)]
    present = [p for p in range(span[0],span[1]+1) if p in obs_auth]
    missing = [p for p in range(span[0],span[1]+1) if p not in obs_auth]
    allobs = sorted(obs_auth)
    cons_all = [p for b,e,_ in cons for p in range(b,e+1)]
    frac_chain = len(obs_auth)/max(len(set(cons_all)),1)
    dis[pid] = {"chain":ch,"accession":acc,"span":list(span),"construct_segments":cons,
                "observed_in_span":present,"missing_in_span":missing,
                "n_in_seqres_span":len(in_seqres),
                "frac_span_resolved": len(present)/(span[1]-span[0]+1),
                "frac_chain_resolved": frac_chain,
                "observed_range":[allobs[0],allobs[-1]] if allobs else None,
                "n_observed_chain": len(obs_auth), "n_construct": len(set(cons_all))}
    print("  %s %s span %d-%d: resolved %d/%d (%.2f) | chain resolved %d/%d (%.2f) | in SEQRES span: %d | missing: %s"
          % (pid,acc,span[0],span[1],len(present),span[1]-span[0]+1,dis[pid]["frac_span_resolved"],
             len(obs_auth),len(set(cons_all)),frac_chain,len(in_seqres),
             ",".join(str(x) for x in missing) if missing else "none"))
fa = np.mean([dis[p]["frac_span_resolved"] for p in ("4I27","1KEJ","1JMS","4I2I")])
fb = np.mean([dis[p]["frac_span_resolved"] for p in ("4M04","4YD1","5TWR","2IHM")])
ca = np.mean([dis[p]["frac_chain_resolved"] for p in ("4I27","1KEJ","1JMS","4I2I")])
cb = np.mean([dis[p]["frac_chain_resolved"] for p in ("4M04","4YD1","5TWR","2IHM")])
print("\nORDER/DISORDER: mean fraction of the span resolved  subfamily A = %.4f (n=4 structures), subfamily B = %.4f (n=4)"%(fa,fb))
print("                mean fraction of the whole chain resolved  A = %.4f, B = %.4f"%(ca,cb))
print("                span-minus-chain disorder excess  A = %+.4f, B = %+.4f"%(fa-ca, fb-cb))
json.dump({"occlusion_null_disjoint":{"n_windows":len(wins),"mean_atoms_lt_4":float(a4.mean()),
            "median_atoms_lt_4":float(np.median(a4)),"q95_atoms_lt_4":float(np.quantile(a4,0.95)),
            "max_atoms_lt_4":int(a4.max()),"observed":obs,"p_atoms":p_atoms,
            "mean_min_dist":float(md.mean()),"median_min_dist":float(np.median(md)),
            "q05_min_dist":float(np.quantile(md,0.05)),"min_min_dist":float(md.min()),
            "observed_min_dist":obsd,"p_min_dist":p_dist,"top_windows":top},
           "deviation_summary":devsum,"disorder":dis,
           "order_disorder_summary":{"A_span":float(fa),"B_span":float(fb),
                                     "A_chain":float(ca),"B_chain":float(cb)}},
          open(os.path.join(D4,"nulls.json"),"w"), indent=1)
