import json,urllib.request,sys
def post(q):
    req=urllib.request.Request('https://search.rcsb.org/rcsbsearch/v2/query',data=json.dumps(q).encode(),headers={'Content-Type':'application/json'})
    r=urllib.request.urlopen(req,timeout=60).read().decode()
    return json.loads(r) if r.strip() else {'result_set':[],'total_count':0}
def get(u): return json.loads(urllib.request.urlopen(u,timeout=60).read())
res={}
for name,acc in (('mTdT','P09838'),('hTdT','P04053'),('bTdT','P06526'),('hPolmu','Q9NP87'),('mPolmu','Q9JIW4')):
    q={"query":{"type":"group","logical_operator":"and","nodes":[
      {"type":"terminal","service":"text","parameters":{"attribute":"rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession","operator":"exact_match","value":acc}},
      {"type":"terminal","service":"text","parameters":{"attribute":"rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_name","operator":"exact_match","value":"UniProt"}}]},
      "return_type":"entry","request_options":{"paginate":{"start":0,"rows":200}}}
    ids=[x['identifier'] for x in post(q).get('result_set',[])]
    res[name]={'accession':acc,'entries':[]}
    for i in ids:
        e=get('https://data.rcsb.org/rest/v1/core/entry/'+i)
        info=e.get('rcsb_entry_info',{})
        res[name]['entries'].append({'id':i,'method':[m['method'] for m in e.get('exptl',[])],'resolution':info.get('resolution_combined'),
          'polymer_entity_count_nucleic_acid':info.get('polymer_entity_count_nucleic_acid'),'polymer_entity_count_protein':info.get('polymer_entity_count_protein'),
          'deposited_atom_count':info.get('deposited_atom_count'),'nonpolymer':info.get('nonpolymer_entity_count')})
json.dump(res,open('pdb/search_results.json','w'),indent=1)
for k,v in res.items():
    print(k,v['accession'],len(v['entries']))
    for e in v['entries']: print('  ',e['id'],e['method'],e['resolution'],'NA entities',e['polymer_entity_count_nucleic_acid'])
