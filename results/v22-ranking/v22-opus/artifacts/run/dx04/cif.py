"""Minimal loop-aware mmCIF reader: returns {category: [rowdicts]} for requested categories."""
import shlex


def read(path, cats):
    want = set(cats)
    out = {c: [] for c in cats}
    lines = open(path, errors="replace").read().splitlines()
    i, n = 0, len(lines)
    while i < n:
        L = lines[i]
        if L.startswith("loop_"):
            i += 1
            tags = []
            while i < n and lines[i].startswith("_"):
                tags.append(lines[i].split()[0])
                i += 1
            cat = tags[0].split(".")[0] if tags else None
            keys = [t.split(".", 1)[1] for t in tags]
            rows = []
            while i < n and not lines[i].startswith(("loop_", "#", "_", "data_")):
                buf = lines[i]
                if buf.strip() == "":
                    i += 1
                    continue
                if buf.startswith(";"):
                    val = [buf[1:]]
                    i += 1
                    while i < n and not lines[i].startswith(";"):
                        val.append(lines[i]); i += 1
                    i += 1
                    rows.append(["\n".join(val)])
                    continue
                toks = shlex.split(buf, posix=False)
                while len(toks) < len(keys) and i + 1 < n:
                    i += 1
                    toks += shlex.split(lines[i], posix=False)
                rows.append(toks)
                i += 1
            if cat in want:
                for r in rows:
                    if len(r) == len(keys):
                        out[cat].append(dict(zip(keys, [x.strip("'\"") for x in r])))
            continue
        if L.startswith("_"):
            cat = L.split(".")[0]
            if cat in want:
                parts = shlex.split(L, posix=False)
                key = parts[0].split(".", 1)[1]
                if len(parts) > 1:
                    val = parts[1].strip("'\"")
                else:
                    i += 1
                    if i < n and lines[i].startswith(";"):
                        v = [lines[i][1:]]
                        i += 1
                        while i < n and not lines[i].startswith(";"):
                            v.append(lines[i]); i += 1
                        val = "\n".join(v)
                    else:
                        val = lines[i].strip().strip("'\"")
                if not out[cat]:
                    out[cat].append({})
                out[cat][0][key] = val
        i += 1
    return out


THREE2ONE = {"ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C", "GLN": "Q",
             "GLU": "E", "GLY": "G", "HIS": "H", "ILE": "I", "LEU": "L", "LYS": "K",
             "MET": "M", "PHE": "F", "PRO": "P", "SER": "S", "THR": "T", "TRP": "W",
             "TYR": "Y", "VAL": "V", "MSE": "M", "SEC": "U", "PYL": "O"}
