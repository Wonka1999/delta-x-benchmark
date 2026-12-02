import sys, json, urllib.request
ids=sys.argv[1].split(',')
q='''query($ids:[String!]!){entries(entry_ids:$ids){rcsb_id struct{title} rcsb_entry_info{resolution_combined experimental_method polymer_entity_count} 
 polymer_entities{rcsb_polymer_entity{pdbx_description} entity_poly{pdbx_seq_one_letter_code_can rcsb_entity_polymer_type} rcsb_polymer_entity_container_identifiers{auth_asym_ids reference_sequence_identifiers{database_accession database_name}} rcsb_entity_source_organism{ncbi_scientific_name}}}}'''
req=urllib.request.Request('https://data.rcsb.org/graphql',json.dumps({'query':q,'variables':{'ids':ids}}).encode(),{'Content-Type':'application/json'})
d=json.load(urllib.request.urlopen(req,timeout=60))
json.dump(d,open(sys.argv[2],'w'),indent=1)
for e in d['data']['entries']:
    ents=[]
    for p in e['polymer_entities']:
        ac=[r['database_accession'] for r in (p['rcsb_polymer_entity_container_identifiers'].get('reference_sequence_identifiers') or [])]
        ents.append((p['rcsb_polymer_entity']['pdbx_description'][:30],p['entity_poly']['rcsb_entity_polymer_type'],p['rcsb_polymer_entity_container_identifiers']['auth_asym_ids'],ac,len(p['entity_poly']['pdbx_seq_one_letter_code_can'])))
    print(e['rcsb_id'],e['rcsb_entry_info']['resolution_combined'],e['struct']['title'][:90],ents)
