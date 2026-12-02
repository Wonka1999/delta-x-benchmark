#!/usr/bin/env python3
"""Order/disorder statistic aggregated over all available structures of each
subfamily, with a window-position permutation null computed in each structure."""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TDT = [("4QZ9","A"),("4I27","A"),("5D49","A"),("1JMS","A")]
POLM = [("4M04","A"),("4YD1","A"),("4LZD","A"),("2IHM","A")]

def meta(pid,ch): return json.load(open(os.path.join(ROOT,f"dx04/struct_{pid}_{ch}.json")))

def sets(m):
    sr=set()
    for a,b in m["seqres_uniprot_runs"]: sr.update(range(a,b+1))
    ob=set()
    for a,b in m["coords_uniprot_runs"]: ob.update(range(a,b+1))
    return sr, ob

def frac(sr,ob,lo,hi):
    tot=[u for u in range(lo,hi+1) if u in sr]
    return (sum(1 for u in tot if u in ob)/len(tot), len(tot)) if tot else (None,0)

def main():
    span={"TDT":(377,395),"POLM":(362,380),"POLM_MOUSE":(364,382)}
    out={"per_structure":[],"summary":{}}
    for tag,lst in (("TDT",TDT),("POLM",POLM)):
        fr=[]
        for pid,ch in lst:
            m=meta(pid,ch); sr,ob=sets(m)
            lo,hi = span["POLM_MOUSE"] if pid=="2IHM" else span[tag]
            f,k=frac(sr,ob,lo,hi)
            w=hi-lo+1
            nulls=[]
            lo_,hi_=min(sr),max(sr)
            for s in range(lo_,hi_-w+2):
                g,kk=frac(sr,ob,s,s+w-1)
                if g is not None and kk==w: nulls.append(g)
            nv=np.array(nulls)
            p=float(((nv<=f).sum()+1)/(len(nv)+1)) if len(nv) else None
            out["per_structure"].append({"subfamily":tag,"pdb_id":pid,"chain":ch,
                "uniprot":m["uniprot_accession"],"span":[lo,hi],
                "ordered_fraction":round(f,4),"n_seqres_positions":k,
                "n_windows_in_null":int(len(nv)),
                "null_mean_ordered_fraction":round(float(nv.mean()),4),
                "p_value_lower_tail":round(p,6)})
            fr.append(f)
        out["summary"][tag]={"n_structures":len(fr),"mean_ordered_fraction":round(float(np.mean(fr)),4),
                             "min":round(float(np.min(fr)),4),"max":round(float(np.max(fr)),4)}
    a=out["summary"]["TDT"]["mean_ordered_fraction"]; b=out["summary"]["POLM"]["mean_ordered_fraction"]
    out["summary"]["order_gap_TDT_minus_POLM"]=round(a-b,4)
    print(json.dumps(out,indent=1))
    json.dump(out,open(os.path.join(ROOT,"dx04/ordermulti.json"),"w"),indent=1)

if __name__=="__main__": main()
