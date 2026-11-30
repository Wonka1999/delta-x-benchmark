import sys,json,urllib.request
acc=sys.argv[1]
q={"query":{"type":"group","logical_operator":"and","nodes":[
 {"type":"terminal","service":"text","parameters":{"attribute":"rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession","operator":"exact_match","value":acc}},
 {"type":"terminal","service":"text","parameters":{"attribute":"rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_name","operator":"exact_match","value":"UniProt"}}]},
 "return_type":"entry","request_options":{"paginate":{"start":0,"rows":300},"results_content_type":["experimental"],"sort":[{"sort_by":"score","direction":"desc"}]}}
req=urllib.request.Request('https://search.rcsb.org/rcsbsearch/v2/query',data=json.dumps(q).encode(),headers={'Content-Type':'application/json'})
r=json.load(urllib.request.urlopen(req,timeout=60))
print(acc,r.get('total_count'),[x['identifier'] for x in r.get('result_set',[])])
