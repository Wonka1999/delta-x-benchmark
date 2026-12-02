import json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
ids=sys.argv[2:]
def f(i):
    try:
        d=json.load(urllib.request.urlopen(f'https://data.rcsb.org/rest/v1/core/entry/{i}',timeout=60))
        inf=d['rcsb_entry_info']
        return [i,d['struct']['title'],str(inf.get('resolution_combined')),str(inf.get('polymer_entity_count_nucleic_acid')),str(inf.get('polymer_entity_count_protein')),d['exptl'][0]['method'],str(inf.get('deposited_polymer_monomer_count'))]
    except Exception as e: return [i,'ERROR '+str(e)]
with ThreadPoolExecutor(8) as ex: rows=list(ex.map(f,ids))
open(sys.argv[1],'w').write('\n'.join('\t'.join(r) for r in rows)+'\n')
