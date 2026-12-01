"""Download mmCIF entries from RCSB into ./pdb (one file per entry)."""
import os, sys, urllib.request
W = os.getcwd()
for pid in sys.argv[1:]:
    dst = os.path.join(W, "pdb", pid + ".cif")
    url = "https://files.rcsb.org/download/%s.cif" % pid
    urllib.request.urlretrieve(url, dst)
    print("%s -> %s (%d bytes)" % (url, dst, os.path.getsize(dst)))
