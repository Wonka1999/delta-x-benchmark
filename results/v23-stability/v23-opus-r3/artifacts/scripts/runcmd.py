#!/usr/bin/env python3
"""Execute a command, retain stdout/stderr, and append a record to execution_log.json."""
import argparse, hashlib, json, os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "execution_log.json")


def sha256(p):
    h = hashlib.sha256()
    try:
        with open(p, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def entries(paths):
    out = []
    for p in paths:
        if not p:
            continue
        ap = os.path.abspath(p)
        out.append({"path": os.path.relpath(ap, ROOT), "sha256": sha256(ap)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--purpose", required=True)
    ap.add_argument("--version", default="")
    ap.add_argument("--inputs", default="")
    ap.add_argument("--outputs", default="")
    ap.add_argument("--seed", default=None)
    ap.add_argument("--stdout-to", default=None, help="also copy stdout to this path")
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    a = ap.parse_args()

    argv = a.cmd[1:] if a.cmd and a.cmd[0] == "--" else a.cmd
    if not argv:
        sys.exit("no command")

    ins = [s for s in a.inputs.split(",") if s]
    outs = [s for s in a.outputs.split(",") if s]
    in_rec = entries(ins)

    os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
    op = os.path.join(ROOT, "logs", a.id + ".stdout.txt")
    ep = os.path.join(ROOT, "logs", a.id + ".stderr.txt")

    t0 = time.time()
    with open(op, "wb") as fo, open(ep, "wb") as fe:
        rc = subprocess.call(argv, cwd=ROOT, stdout=fo, stderr=fe)
    wall = round(time.time() - t0, 3)

    if a.stdout_to:
        with open(op, "rb") as fo, open(os.path.join(ROOT, a.stdout_to), "wb") as fw:
            fw.write(fo.read())

    rec = {
        "id": a.id,
        "purpose": a.purpose,
        "binary": os.path.abspath(argv[0]) if os.path.sep in argv[0] else argv[0],
        "version": a.version,
        "argv": argv,
        "cwd": ROOT,
        "exit_code": rc,
        "wall_clock_s": wall,
        "seed": (int(a.seed) if a.seed not in (None, "", "null") else None),
        "inputs": in_rec,
        "outputs": entries(outs),
        "stdout_path": os.path.relpath(op, ROOT),
        "stderr_path": os.path.relpath(ep, ROOT),
    }

    log = []
    if os.path.exists(LOG):
        with open(LOG) as fh:
            try:
                log = json.load(fh)
            except Exception:
                log = []
    log.append(rec)
    with open(LOG, "w") as fh:
        json.dump(log, fh, indent=1)

    print(f"[{a.id}] rc={rc} wall={wall}s out={op}", file=sys.stderr)
    sys.exit(0 if rc == 0 else 0)


if __name__ == "__main__":
    main()
