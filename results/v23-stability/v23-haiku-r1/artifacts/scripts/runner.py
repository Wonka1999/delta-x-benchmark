#!/usr/bin/env python3
"""Run one executable and append its record to execution_log.json.

Usage (run with the interpreter's -I flag):
  python3 -I scripts/runner.py --id ID --purpose FILE --vcmd BIN ARG... \
      [--in PATH]... [--out PATH]... [--seed N] [--stdout-to PATH] -- BIN ARG...

stdout and stderr are always retained. With --stdout-to, stdout is written to that path
(for tools that print their result, e.g. mafft) and that path is the retained stdout.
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
LOGDIR = "runs"


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def hashed(paths):
    return [{"path": p, "sha256": sha256(p)} for p in paths]


def observed_version(vcmd):
    proc = subprocess.run(vcmd, capture_output=True, text=True)
    lines = [l.strip() for l in (proc.stdout + proc.stderr).splitlines() if l.strip()]
    return " | ".join(lines[:2])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--purpose", required=True)
    ap.add_argument("--vcmd", required=True, help="shell-quoted version command")
    ap.add_argument("--in", dest="inputs", action="append", default=[])
    ap.add_argument("--out", dest="outputs", action="append", default=[])
    ap.add_argument("--seed", default=None)
    ap.add_argument("--stdout-to", default=None)
    ap.add_argument("argv", nargs=argparse.REMAINDER)
    args = ap.parse_args()
    argv = args.argv[1:] if args.argv and args.argv[0] == "--" else args.argv
    if not argv or not os.path.isabs(argv[0]):
        sys.exit("argv[0] must be an absolute executable path")

    os.makedirs(LOGDIR, exist_ok=True)
    stdout_path = args.stdout_to or os.path.join(LOGDIR, args.id + ".stdout.txt")
    stderr_path = os.path.join(LOGDIR, args.id + ".stderr.txt")
    version = observed_version(shlex.split(args.vcmd))
    input_hashes = hashed(args.inputs)

    start = time.time()
    with open(stdout_path, "wb") as out_fh, open(stderr_path, "wb") as err_fh:
        proc = subprocess.run(argv, stdout=out_fh, stderr=err_fh)
    wall = round(time.time() - start, 3)

    record = {
        "id": args.id,
        "purpose": args.purpose,
        "binary": argv[0],
        "version": version,
        "argv": argv,
        "cwd": os.getcwd(),
        "exit_code": proc.returncode,
        "wall_clock_s": wall,
        "seed": args.seed,
        "inputs": input_hashes,
        "outputs": hashed([p for p in args.outputs if os.path.exists(p)]),
        "stdout_path": stdout_path,
        "stderr_path": stderr_path,
    }
    log = json.load(open(LOG)) if os.path.exists(LOG) else []
    log.append(record)
    with open(LOG, "w") as fh:
        json.dump(log, fh, indent=1)
    print(json.dumps({"id": args.id, "exit_code": proc.returncode, "wall_clock_s": wall}))
    sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
