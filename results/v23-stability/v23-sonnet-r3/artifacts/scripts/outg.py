import sys
sys.path.insert(0,'scripts')
from pdbparse import refs
R=refs()
with open('pol/outgroups.fasta','w') as f:
    for n in ('hPollam','hPolbeta'): f.write('>OUT|%s\n%s\n'%(n,R[n]))
print({n:len(R[n]) for n in ('hPollam','hPolbeta')})
