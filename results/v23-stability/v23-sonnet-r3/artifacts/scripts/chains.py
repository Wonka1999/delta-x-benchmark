for pid in ('1JMS','4I27','4QZ9','5D49','4M04','4LZD','5TWQ','2IHM'):
    with open('pdb/chain/%s_A.pdb'%pid,'w') as f:
        for l in open('pdb/%s.pdb'%pid):
            if l.startswith('ATOM  ') and l[21]=='A' and l[17:20].strip() not in ('DA','DC','DG','DT','DU','A','C','G','U'): f.write(l)
        f.write('END\n')
print('ok')
