import sys; sys.path.insert(0,'scripts'); from common import rd
a=rd('aln/all.fasta'); r=rd('data/refs.fasta')
with open('aln/pol_in.fasta','w') as o:
    for k,v in a.items(): o.write('>'+k+'\n'+v+'\n')
    for k in ['hPollam|Q9UGP5','hPolbeta|P06746']: o.write('>'+k+'\n'+r[k]+'\n')
