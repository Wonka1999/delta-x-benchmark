import urllib.request,sys,os
for pid in sys.argv[2].split(','):
    p=os.path.join(sys.argv[1],pid+".cif")
    urllib.request.urlretrieve("https://files.rcsb.org/download/%s.cif"%pid,p)
    print(pid,os.path.getsize(p))
