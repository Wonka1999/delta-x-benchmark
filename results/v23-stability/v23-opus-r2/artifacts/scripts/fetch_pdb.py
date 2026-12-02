import urllib.request,sys,os,gzip
ids=sys.argv[1:]
for i in ids:
    p='struct/%s.cif'%i
    if os.path.exists(p): print('have',i); continue
    u='https://files.rcsb.org/download/%s.cif.gz'%i
    try:
        d=urllib.request.urlopen(u,timeout=120).read()
        open(p,'wb').write(gzip.decompress(d))
        print('ok',i,os.path.getsize(p))
    except Exception as e:
        print('FAIL',i,e)
