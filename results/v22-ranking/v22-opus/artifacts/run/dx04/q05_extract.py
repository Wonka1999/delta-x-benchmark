"""Extract chains from mmCIF to PDB format, in author numbering. Writes pdb/<id>_<chain>.pdb
for protein chains and pdb/<id>_na.pdb for all nucleic-acid chains of the entry."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cif import read, THREE2ONE
NA = {"DA", "DT", "DG", "DC", "DU", "A", "U", "G", "C", "DI"}
W = os.getcwd()


def atoms(pid):
    d = read(os.path.join(W, "pdb", pid + ".cif"), ["_atom_site"])
    rows = []
    for a in d["_atom_site"]:
        if a.get("pdbx_PDB_model_num") not in (None, "1"):
            continue
        alt = a.get("label_alt_id", ".")
        if alt not in (".", "?", "A"):
            continue
        rows.append(a)
    return rows


def write_pdb(path, rows):
    with open(path, "w") as fh:
        n = 0
        for a in rows:
            n += 1
            comp = a["label_comp_id"]
            fh.write("%-6s%5d %-4s%1s%3s %1s%4s%1s   %8.3f%8.3f%8.3f%6.2f%6.2f          %2s\n" % (
                "ATOM", n % 99999,
                (" " + a["label_atom_id"])[:4] if len(a["label_atom_id"]) < 4 else a["label_atom_id"],
                " ", comp[:3], a["auth_asym_id"][:1], a["auth_seq_id"][:4], " ",
                float(a["Cartn_x"]), float(a["Cartn_y"]), float(a["Cartn_z"]),
                float(a.get("occupancy", 1.0) or 1.0), float(a.get("B_iso_or_equiv", 0.0) or 0.0),
                a.get("type_symbol", "")[:2]))
        fh.write("END\n")
    return n


for spec in sys.argv[1:]:
    pid, chain = spec.split(":")
    rows = atoms(pid)
    if chain == "na":
        sel = [a for a in rows if a["label_comp_id"] in NA]
        out = os.path.join(W, "pdb", "%s_na.pdb" % pid)
    else:
        sel = [a for a in rows if a["auth_asym_id"] == chain and a["label_comp_id"] in THREE2ONE]
        out = os.path.join(W, "pdb", "%s_%s.pdb" % (pid, chain))
    n = write_pdb(out, sel)
    res = sorted({(a["auth_asym_id"], int(a["auth_seq_id"])) for a in sel})
    print("%s -> %s  atoms=%d residues=%d range=%s..%s chains=%s" % (
        spec, os.path.basename(out), n, len(res),
        res[0][1] if res else "-", res[-1][1] if res else "-",
        sorted({c for c, _ in res})))
