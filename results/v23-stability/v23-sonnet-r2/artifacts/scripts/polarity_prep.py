import sys; sys.path.insert(0,'scripts'); from common import rd
n,s=rd('data/refs.fasta'); d=dict(zip(n,s))
with open('aln/outgroups.fasta','w') as f:
    for k in ['hPollam|Q9UGP5','hPolbeta|P06746']: f.write('>'+k+'\n'+d[k]+'\n')
