#!/usr/bin/env python3
"""Write one chain of a PDB entry to its own file (ATOM/HETATM for that chain, waters removed).

usage: extract_chains.py OUT_DIR PDB_ID:CHAIN [PDB_ID:CHAIN ...]
Reads analysis4/pdb/<PDB_ID>.pdb, writes OUT_DIR/<PDB_ID>_<CHAIN>.pdb.
"""
import os
import sys

WATERS = {"HOH", "WAT", "DOD"}


def main():
    out_dir, specs = sys.argv[1], sys.argv[2:]
    os.makedirs(out_dir, exist_ok=True)
    for spec in specs:
        pid, chain = spec.split(":")
        src = os.path.join("analysis4", "pdb", f"{pid}.pdb")
        dst = os.path.join(out_dir, f"{pid}_{chain}.pdb")
        n = 0
        with open(src) as fh, open(dst, "w") as out:
            for line in fh:
                if line.startswith(("ATOM", "HETATM")) and line[21] == chain and line[17:20].strip() not in WATERS:
                    out.write(line)
                    n += 1
            out.write("END\n")
        print(f"{dst}\tatoms={n}")


if __name__ == "__main__":
    main()
