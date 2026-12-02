import json, sys, urllib.request
acc=sys.argv[1]
q={"query":{"type":"terminal","service":"text","parameters":{"attribute":"rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession","operator":"exact_match","value":acc}},
   "return_type":"entry","request_options":{"paginate":{"start":0,"rows":200}}}
req=urllib.request.Request('https://search.rcsb.org/rcsbsearch/v2/query',data=json.dumps(q).encode(),headers={'Content-Type':'application/json'})
try:
    r=json.load(urllib.request.urlopen(req,timeout=60)); print(acc,r.get('total_count'),[x['identifier'] for x in r.get('result_set',[])])
except Exception as e: print(acc,'ERROR',e)
