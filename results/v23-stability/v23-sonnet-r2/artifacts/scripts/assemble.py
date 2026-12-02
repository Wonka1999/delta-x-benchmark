import json, re, numpy as np, os
L=json.load(open('execution_log.json'))
sup=[r for r in L if r['id'] in ('analyze_regions',)]
L=[r for r in L if r['id'] not in ('analyze_regions',)]
for r in sup: r['superseded_reason']='script edited after this run (parameterised / held-out single-position test); no reported number comes from it'
import hashlib
def sha(p):
    h=hashlib.sha256(); h.update(open(p,'rb').read()); return h.hexdigest()
if sup: json.dump(sup,open('execution_log_superseded.json','w'),indent=1)
for r in L:
    if r['id']=='mafft_auto': r['outputs']=[{'path':'logs/mafft_auto.stdout','sha256':sha('logs/mafft_auto.stdout')}]
json.dump(L,open('execution_log.json','w'),indent=1)
def strat(i):
    t=open(f'logs/{i}.stderr',errors='ignore').read(); m=re.search(r'Strategy:\n\s*(.+)\n',t); return m.group(1).strip() if m else None
def ncol(p):
    n=0;first=True
    for l in open(p):
        if l.startswith('>'):
            if not first: break
            first=False
        elif not first: n+=len(l.strip())
    return n
byid={r['id']:r for r in L}
man=[]
for i,alg in [('mafft_auto',None),('mafft_linsi',None),('mafft_fftns2',None),('hmmalign_all','hmmalign to profile of L-INS-i alignment (hmmbuild --symfrac 0.5)')]:
    r=byid[i]; out=r['outputs'][0]['path'] if i!='hmmalign_all' else 'aln/hmmalign.afa'
    sha=[o['sha256'] for o in r['outputs'] if o['path']==out][0]
    man.append({'id':'AL_'+i,'input_file':'aln/combined.fasta (data/TDT.curated.fasta + data/POLM.curated.fasta + hPolmu|Q9NP87 + mPolmu|Q9JIW4 from data/refs.fasta; 489 sequences)',
     'exact_command':' '.join(r['argv']),'algorithm_selected':alg or strat(i) or 'see stderr','column_count':ncol(out),'output_file':out,'sha256':sha,
     'primary_alignment':i=='mafft_linsi','execution_log':'execution_log.json#'+i})
json.dump(man,open('alignment_manifest.json','w'),indent=1)
d=np.load('aln/linsi.npz'); nq=d['nullq']; gA=d['gapA']; gB=d['gapB']; isA=d['isA']
ng=1-(gA*isA.sum()+gB*(~isA).sum())/len(isA); sc=np.where(ng>=0.1)[0]
frac95=float(np.mean(nq[sc]>=0.95)); S=json.load(open('aln/final_summary.json')); G=json.load(open('granularity_report.json'))[0]
MS=json.load(open('method_sensitivity.json'))[0]; NR=json.load(open('nominated_regions.json'))[0]
wt={t['window_residues']:t['p_value'] for t in G['window_tests']}
cnd=[
 {'id':'CD1','cannot_determine':'Residue-level cross-subfamily correspondence (which hPolmu residue pairs with which mTdT residue) inside the nominated span.',
  'number':MS['n_unstable_inside_nominated_refA_span'],'number_meaning':'refA positions inside the nominated span whose aligned refB partner differs across the four alignments, out of %d span positions'%(NR['span']['refA']['end']-NR['span']['refA']['start']+1),
  'supporting':{'unstable_positions':MS['unstable_inside_span'],'total_unstable_refA_positions':MS['n_unstable']},'execution_log':['execution_log.json#sens_map','execution_log.json#final_analysis']},
 {'id':'CD2','cannot_determine':'A span boundary finer than the window resolution of the statistic; single-column claims.',
  'number':G['finest_significant_window_residues'],'number_meaning':'finest window (alignment columns) significant against the column-permutation null; p at w=5 is %.4f and at w=3 is %.4f (not < 0.05)'%(wt[5],wt[3]),
  'execution_log':['execution_log.json#final_analysis']},
 {'id':'CD3','cannot_determine':'Direction of change (which subfamily gained or lost the feature).',
  'number':0,'number_meaning':'outgroup sequences used in any alignment or statistic (hPollam|Q9UGP5 and hPolbeta|P06746 in refs.fasta were not analysed; no ancestral reconstruction was run)','execution_log':['execution_log.json#mafft_linsi']},
 {'id':'CD4','cannot_determine':'Coevolution between candidate regions: not run, because the effective sample is far below the pre-declared floor.',
  'number':0.5,'number_meaning':'DX02 floor for Meff/L (sequences per residue); measured Meff at 80%% identity: subfamily A 39.76, subfamily B 48.53 (L-INS-i, columns with weights from colstats), so Meff/L is about 0.08 and 0.09 for aligned length near 510','execution_log':['execution_log.json#colstats_linsi']},
 {'id':'CD5','cannot_determine':'Whether any single column is differential by statistical significance alone.',
  'number':frac95,'number_meaning':'fraction of scorable columns (n=%d) whose A-vs-B JSD exceeds the 95th percentile of the within-subfamily split-half null; a large share passes so significance does not discriminate'%len(sc),'execution_log':['execution_log.json#colstats_linsi']},
 {'id':'CD6','cannot_determine':'Agreement of a profile-HMM statistic with the nominated span: its top window lies elsewhere.',
  'number':0,'number_meaning':'residues of overlap between the profile_model top window (refA %s) and the nominated span (refA %d-%d)'%('-'.join(map(str,NR['methods'][2]['span_refA'].values())),NR['span']['refA']['start'],NR['span']['refA']['end']),'execution_log':['execution_log.json#analyze_q0.99']},
 {'id':'CD7','cannot_determine':'Whether the differential span causes the difference in template-dependence (mechanism); only sequence data were analysed.',
  'number':0,'number_meaning':'experimental or structural measurements used','execution_log':[]}]
json.dump(cnd,open('dx03_could_not_determine.json','w'),indent=1)
print(json.dumps(man,indent=0)[:1500]); print(frac95)
