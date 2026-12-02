import urllib.request,gzip,hashlib,sys,os
ids=['4I27','4QZ8','5D46','4M04','5TWP','2IHM']
for i in ids:
    d=gzip.decompress(urllib.request.urlopen('https://files.rcsb.org/download/%s.cif.gz'%i,timeout=120).read())
    h=hashlib.sha256(d).hexdigest()
    o=hashlib.sha256(open('struct/%s.cif'%i,'rb').read()).hexdigest()
    print(i,'redownload_sha256',h,'local_sha256',o,'MATCH' if h==o else 'MISMATCH')
