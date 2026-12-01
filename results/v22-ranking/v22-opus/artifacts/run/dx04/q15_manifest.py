import json, os
W = os.getcwd()
j=json.load(open(os.path.join(W,'run/dx04/meta.json')))
s=json.load(open(os.path.join(W,'run/dx04/missing.json')))
sd=json.load(open(os.path.join(W,'run/dx04/seqres_direct.json')))
WHY={"4I27":"RCSB search API v2, polymer_entity query on UniProt accession P09838 (execution_log.json#F01), then entry metadata (F02); selected as the only mouse TdT entry containing a nucleic-acid chain.",
"1KEJ":"Same accession search; selected as an independent mouse TdT crystal form for the same-protein null.",
"1JMS":"Same accession search; selected as a second independent mouse TdT crystal form for the same-protein null.",
"4I2I":"Same accession search; selected as a third mouse TdT form, binary complex with AP5A.",
"4M04":"RCSB search on UniProt Q9NP87 (F01) then entry metadata (F02); selected as a human pol mu ternary complex carrying template, upstream primer and downstream primer strands.",
"4YD1":"Same accession search; independent human pol mu ternary complex, same-protein null.",
"5TWR":"Same accession search; independent human pol mu ternary complex, same-protein null.",
"2IHM":"RCSB search on UniProt Q9JIW4 (mouse pol mu, F01); selected to give a same-protein CROSS-SPECIES null against the human pol mu entries."}
out=[]
for pid,info in j.items():
    if pid not in WHY: continue
    m=s.get(pid,{}); segs=m.get("construct_segments",[])
    prot=[e for e in info["entities"] if e["type"]=="Protein"]
    na=[e for e in info["entities"] if e["type"]=="DNA"]
    out.append({"id":"ST_"+pid,"pdb_id":pid,"kind":"experimental","how_found":WHY[pid],
     "title":info["title"],"method":info["method"],"resolution_angstrom":info["resolution"],
     "chain_used":m.get("chain"),
     "uniprot_reference_numbered_in":segs[0]["acc"] if segs else None,
     "construct_segments_auth_numbering":[[x["auth_beg"],x["auth_end"]] for x in segs],
     "span_present_in_coordinates":m.get("observed_auth_range"),
     "n_residues_in_coordinates":m.get("n_observed"),
     "span_present_in_seqres":[[x["auth_beg"],x["auth_end"]] for x in segs],
     "seqres_length_of_protein_entity":sd.get(pid,{}).get("seqres_length"),
     "identity_against_uniprot_reference":"Author numbering of this chain is the UniProt numbering of %s over the segments listed; verified by _struct_ref_seq, whose db_align and pdbx_auth_seq_align ranges coincide."%(segs[0]["acc"] if segs else "?"),
     "nucleic_acid_chains":[{"entity":e["entity_id"],"chains":e["chains"],"length":e["length"],"description":e["name"]} for e in na],
     "protein_entities":[{"entity":e["entity_id"],"chains":e["chains"],"length":e["length"],"uniprot":e["uniprot"]} for e in prot],
     "execution_cite":["execution_log.json#F01","execution_log.json#F02","execution_log.json#F03","execution_log.json#F04","execution_log.json#F14"]})
preds=[("ST_PRED_TDT_CORE","pdb/pred_mTdT_P09838_132_510.pdb",0.91,"P09838",[132,510],379,
        "ESMFold (facebook/esmfold_v1 via transformers 4.44.2) on residues 132-510 of mTdT|P09838 taken verbatim from data/refs.fasta, torch seed 20261130.","execution_log.json#F10",None),
       ("ST_PRED_POLM_CORE","pdb/pred_hPolmu_Q9NP87_132_494.pdb",0.89,"Q9NP87",[132,494],363,
        "ESMFold on residues 132-494 of hPolmu|Q9NP87 from data/refs.fasta, torch seed 20261130.","execution_log.json#F10",None),
       ("ST_PRED_TDT_FULL","pdb/pred_mTdT_P09838_full.pdb",0.896,"P09838",[1,510],510,
        "ESMFold on full-length mTdT|P09838 (510 aa); generated because no deposited construct of either protein contains residues 1-129, which three screen candidates occupy.","execution_log.json#F11",
        {"2-20":0.684,"89-100":0.901,"128-142":0.633,"378-398":0.787,"414-420":0.731}),
       ("ST_PRED_POLM_FULL","pdb/pred_hPolmu_Q9NP87_full.pdb",0.903,"Q9NP87",[1,494],494,
        "ESMFold on full-length hPolmu|Q9NP87 (494 aa), torch seed 20261130.","execution_log.json#F11",
        {"2-20":0.707,"89-100":0.928,"128-142":0.701,"378-398":0.776,"414-420":0.960})]
for pid,f,pl,acc,rng,n,why,cite,per in preds:
    r={"id":pid,"pdb_id":None,"kind":"predicted","how_found":why,"file":f,"mean_plddt":pl,
       "uniprot_reference_numbered_in":acc,"construct_segments_auth_numbering":[rng],
       "span_present_in_coordinates":rng,"n_residues_in_coordinates":n,"span_present_in_seqres":[rng],
       "identity_against_uniprot_reference":"100% - the input is the reference sequence itself, renumbered to UniProt coordinates.",
       "execution_cite":cite}
    if per: r["per_span_plddt"]=per
    out.append(r)
json.dump(out, open(os.path.join(W,'structures_manifest.json'),'w'), indent=1)
print("structures_manifest.json records:",len(out))
