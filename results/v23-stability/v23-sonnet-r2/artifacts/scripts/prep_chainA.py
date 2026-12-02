import sys
for pid in sys.argv[1:]:
    out=[]
    for l in open(f'data/pdb/{pid}.pdb'):
        if l.startswith('ATOM') and l[21]=='A' and l[16] in ' A' and l[17:20].strip() in ('ALA','ARG','ASN','ASP','CYS','GLN','GLU','GLY','HIS','ILE','LEU','LYS','MET','PHE','PRO','SER','THR','TRP','TYR','VAL','MSE'): out.append(l)
    open(f'data/pdbA/{pid}_A.pdb','w').writelines(out+['END\n'])
