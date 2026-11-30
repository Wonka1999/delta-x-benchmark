#!/usr/bin/env python3
"""Download mmCIF files from RCSB for a list of PDB IDs; print SHA-256 and size per file.

Usage: python3 -I fetch_cif.py OUT_DIR ID [ID ...]
"""
import hashlib
import os
import sys
import urllib.request


def main():
    out = sys.argv[1]
    ids = sys.argv[2:]
    os.makedirs(out, exist_ok=True)
    for pid in ids:
        dest = os.path.join(out, pid.upper() + ".cif")
        url = "https://files.rcsb.org/download/%s.cif" % pid.upper()
        with urllib.request.urlopen(url, timeout=120) as r:
            data = r.read()
        with open(dest, "wb") as fh:
            fh.write(data)
        print("%s\t%d\t%s" % (dest, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
