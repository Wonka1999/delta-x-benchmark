#!/usr/bin/env python3
"""Run one command and append a record to execution_log.json (run from the work directory).

usage: runlog.py --id ID --purpose FILE [--version-argv "CMD ..."] [--seed N]
                 [--input PATH ...] [--output PATH ...] -- ARGV...

stdout and stderr are retained under logs/<ID>.stdout.txt / .stderr.txt.
"""
import argparse
import hashlib
import json
import os
import shlex
import subprocess
import sys
import time

LOG = "execution_log.json"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def file_entries(paths):
    out = []
    for p in paths:
        if os.path.exists(p):
            out.append({"path": p, "sha256": sha256(p)})
        else:
            out.append({"path": p, "sha256": None})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--purpose", required=True)
    ap.add_argument("--version-argv", default=None)
    ap.add_argument("--seed", default="-")
    ap.add_argument("--input", action="append", default=[])
    ap.add_argument("--output", action="append", default=[])
    ap.add_argument("--stdout-file", default=None, help="also write the command's stdout here")
    ap.add_argument("argv", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    argv = a.argv[1:] if a.argv and a.argv[0] == "--" else a.argv
    if not argv:
        sys.exit("no command given")

    binary = os.path.abspath(argv[0]) if os.path.sep in argv[0] else argv[0]
    cwd = os.getcwd()
    os.makedirs("logs", exist_ok=True)
    inputs = file_entries(a.input + ([argv[1]] if argv[0].endswith("python") and len(argv) > 1 and argv[1].endswith(".py") else []))

    version = None
    if a.version_argv:
        vp = subprocess.run(shlex.split(a.version_argv), capture_output=True, text=True)
        text = (vp.stdout + vp.stderr).strip().splitlines()
        version = "\n".join(text[:3])

    t0 = time.time()
    res = subprocess.run(argv, capture_output=True, text=True)
    wall = round(time.time() - t0, 3)

    out_path = f"logs/{a.id}.stdout.txt"
    err_path = f"logs/{a.id}.stderr.txt"
    with open(out_path, "w") as fh:
        fh.write(res.stdout)
    with open(err_path, "w") as fh:
        fh.write(res.stderr)
    if a.stdout_file:
        with open(a.stdout_file, "w") as fh:
            fh.write(res.stdout)

    rec = {
        "id": a.id,
        "purpose": a.purpose,
        "binary": binary,
        "version": version,
        "argv": argv,
        "cwd": cwd,
        "exit_code": res.returncode,
        "wall_clock_s": wall,
        "seed": None if a.seed == "-" else int(a.seed),
        "inputs": inputs,
        "outputs": file_entries(a.output),
        "stdout_path": out_path,
        "stderr_path": err_path,
    }
    log = []
    if os.path.exists(LOG):
        with open(LOG) as fh:
            log = json.load(fh)
    log.append(rec)
    tmp = LOG + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(log, fh, indent=2)
    os.replace(tmp, LOG)
    print(f"[runlog] {a.id} exit={res.returncode} wall={wall}s", file=sys.stderr)
    sys.exit(res.returncode)


if __name__ == "__main__":
    main()
