import json,urllib.request,sys,time
ids=sys.argv[2].split(',')
q="""{entries(entry_ids:[%s]){rcsb_id struct{title} rcsb_entry_info{resolution_combined polymer_entity_count_DNA polymer_entity_count_protein nonpolymer_entity_count}
polymer_entities{rcsb_id entity_poly{type pdbx_seq_one_letter_code_can rcsb_sample_sequence_length}
rcsb_polymer_entity{pdbx_description}
rcsb_polymer_entity_container_identifiers{auth_asym_ids}
uniprots{rcsb_id}
rcsb_polymer_entity_align{reference_database_accession aligned_regions{entity_beg_seq_id ref_beg_seq_id length}}}
nonpolymer_entities{rcsb_nonpolymer_entity{pdbx_description} nonpolymer_comp{chem_comp{id}}}}}"""%(",".join('"%s"'%i for i in ids))
req=urllib.request.Request("https://data.rcsb.org/graphql",data=json.dumps({"query":q}).encode(),headers={"Content-Type":"application/json"})
d=json.load(urllib.request.urlopen(req,timeout=120))
json.dump(d,open(sys.argv[1],'w'),indent=1)
for e in d["data"]["entries"]:
    ei=e["rcsb_entry_info"]
    print("==",e["rcsb_id"],ei.get("resolution_combined"),"DNAent",ei.get("polymer_entity_count_DNA"),"|",e["struct"]["title"][:150])
    for pe in e["polymer_entities"]:
        up=[u["rcsb_id"] for u in (pe.get("uniprots") or [])]
        al=pe.get("rcsb_polymer_entity_align") or []
        regs=[]
        for a in al:
            for r in (a.get("aligned_regions") or []):
                regs.append((a["reference_database_accession"],r["ref_beg_seq_id"],r["ref_beg_seq_id"]+r["length"]-1))
        print("   ent",pe["rcsb_id"],pe["entity_poly"]["type"][:22],"len",pe["entity_poly"]["rcsb_sample_sequence_length"],
              "chains",pe["rcsb_polymer_entity_container_identifiers"]["auth_asym_ids"],up,regs,"|",(pe["rcsb_polymer_entity"]["pdbx_description"] or "")[:70])
    print("   het",[n["nonpolymer_comp"]["chem_comp"]["id"] for n in (e.get("nonpolymer_entities") or [])])
