"""Repeat the occlusion screen on ESMFold-predicted coordinates, and measure the substrate
distance for candidate spans that no deposited construct contains."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from q07_analyse import read_pdb, read_matrix
W = os.getcwd(); D4 = os.path.join(W, "run/dx04")
na = np.array([[float(l[30:38]),float(l[38:46]),float(l[46:54])]
               for l in open(os.path.join(W,"pdb/4M04_na.pdb")) if l.startswith("ATOM")])
CAND = {"NOM1_loop":(378,398),"C1_128_142":(128,142),"C2_2_20":(2,20),
        "C3_414_420":(414,420),"C4_277_283":(277,283),"C5_238_243":(238,243),"C6_89_100":(89,100)}
res = {}
for model in ("pred_mTdT_P09838_full","pred_mTdT_P09838_132_510"):
    _, coords, _ = read_pdb(os.path.join(W,"pdb","%s.pdb"%model))
    t,u = read_matrix(os.path.join(D4,"mat_%s_4M04_A.txt"%model))
    occ={}
    for (ch,num),X in coords.items():
        Xp = t + (u.dot(X.T)).T
        d = np.sqrt(((Xp[:,None,:]-na[None,:,:])**2).sum(-1))
        occ[num]={"min":float(d.min()),"n4":int((d<4.0).sum())}
    print("=== %s (%d residues)"%(model,len(occ)))
    out={}
    for name,(lo,hi) in CAND.items():
        pres=[p for p in range(lo,hi+1) if p in occ]
        if not pres:
            print("  %-12s %3d-%3d : not in this model"%(name,lo,hi)); continue
        mind=min(occ[p]["min"] for p in pres); n4=sum(occ[p]["n4"] for p in pres)
        out[name]={"span":[lo,hi],"n_res":len(pres),"min_dist":mind,"atoms_lt_4":n4}
        print("  %-12s %3d-%3d res=%2d minDist=%7.2f atoms<4A=%4d"%(name,lo,hi,len(pres),mind,n4))
    nums=sorted(occ); wins=[]
    for i in range(len(nums)-20):
        seg=nums[i:i+21]
        if seg[-1]-seg[0]>30: continue
        wins.append({"start":seg[0],"end":seg[-1],
                     "n4":sum(occ[p]["n4"] for p in seg),"min":min(occ[p]["min"] for p in seg)})
    dis=[w for w in wins if w["end"]<378 or w["start"]>398]
    a4=np.array([w["n4"] for w in dis]); md=np.array([w["min"] for w in dis])
    obs=out["NOM1_loop"]["atoms_lt_4"]; obsd=out["NOM1_loop"]["min_dist"]
    p4=float((a4>=obs).mean()); pd=float((md<=obsd).mean())
    print("  null over %d disjoint 21-res windows: atoms<4A mean=%.1f max=%d -> observed=%d p=%.5f ; minDist median=%.2f -> observed=%.2f p=%.5f"
          %(len(dis),a4.mean(),a4.max(),obs,p4,np.median(md),obsd,pd))
    top=sorted(dis,key=lambda w:-w["n4"])[:4]
    for w in top: print("     top disjoint window %d-%d atoms<4A=%d minDist=%.2f"%(w["start"],w["end"],w["n4"],w["min"]))
    res[model]={"candidates":out,"null":{"n_windows":len(dis),"mean_atoms_lt_4":float(a4.mean()),
                "max_atoms_lt_4":int(a4.max()),"median_min_dist":float(np.median(md)),
                "observed_atoms_lt_4":obs,"p_atoms":p4,"observed_min_dist":obsd,"p_min_dist":pd,
                "top_disjoint":top}}
json.dump(res, open(os.path.join(D4,"pred_occ.json"),"w"), indent=1)
