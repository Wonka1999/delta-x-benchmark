#!/usr/bin/env python3
"""Download mmCIF files from RCSB into pdb/."""
import os, sys, urllib.request
for pid in sys.argv[1:]:
    dest = f"pdb/{pid}.cif"
    urllib.request.urlretrieve(f"https://files.rcsb.org/download/{pid}.cif", dest)
    print(pid, os.path.getsize(dest))
