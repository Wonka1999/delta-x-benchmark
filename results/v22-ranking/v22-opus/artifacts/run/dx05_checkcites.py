"""Check that every citation in the DX05 artifacts resolves under the briefs' citation rule."""
import json, os, re
files = {f: json.load(open(f)) for f in os.listdir('.') if f.endswith('.json') and f != 'execution_log.json'}
log = {r['id'] for r in json.load(open('execution_log.json'))}
ids = {f: ({r.get('id') for r in v} if isinstance(v, list) else set()) for f, v in files.items()}
tsvlen = {f: sum(1 for _ in open(f)) - 1 for f in ('column_scores.tsv', 'superposition.tsv')}
bad, total = [], 0
for f in ('synthesis.json', 'polarity.json', 'delta_over_prior.json',
          'dx05_could_not_determine.json', 'negative_results.json'):
    for cite in re.findall(r'[A-Za-z0-9_]+\.(?:json|tsv)#[A-Za-z0-9_.\-]+', json.dumps(files[f])):
        total += 1
        fn, rid = cite.split('#')
        if fn == 'execution_log.json':
            ok = rid in log
        elif fn.endswith('.tsv'):
            ok = rid.startswith('L') and rid[1:].isdigit() and 1 <= int(rid[1:]) <= tsvlen.get(fn, 0)
        else:
            ok = fn in ids and rid in ids[fn]
        if not ok:
            bad.append((f, cite))
print("citations checked: %d ; unresolved: %d" % (total, len(bad)))
for b in bad:
    print("  UNRESOLVED", b)
print("tsv data-line counts:", tsvlen)
