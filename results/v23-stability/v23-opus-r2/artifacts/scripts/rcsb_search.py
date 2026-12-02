import json,urllib.request,sys
def post(url,q):
    r=urllib.request.Request(url,data=json.dumps(q).encode(),headers={'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r,timeout=60))
out={}
for acc in ['P09838','Q9NP87','P04053','Q9JIW4']:
    q={"query":{"type":"terminal","service":"text","parameters":{
        "attribute":"rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession",
        "operator":"exact_match","value":acc}},
       "return_type":"polymer_entity","request_options":{"paginate":{"start":0,"rows":100}}}
    try:
        r=post("https://search.rcsb.org/rcsbsearch/v2/query",q)
        ids=[h['identifier'] for h in r.get('result_set',[])]
    except Exception as e:
        ids=['ERROR:%s'%e]
    out[acc]=ids
    print(acc,len(ids),ids)
json.dump(out,open('struct/rcsb_hits.json','w'),indent=1)
