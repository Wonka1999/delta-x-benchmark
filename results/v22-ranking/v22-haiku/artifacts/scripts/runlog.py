#!/usr/bin/env python3
"""Run one command, retain stdout/stderr, hash inputs/outputs, append one record to execution_log.json.

Usage (run by absolute path with the scientific interpreter, -I):
  runlog.py --id ID --purpose FILE [--input F ...] [--output F ...] [--seed N]
            [--cwd DIR] [--timeout S] [--no-version] -- ARGV...

The record stores the argv exactly as executed. `binary` is argv[0] resolved to an absolute path.
Version is captured by running `<binary> --version` (or --version-argv) through this same wrapper.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

WORK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LOGDIR = os.path.join(WORK, "run", "logs")
LOGFILE = os.path.join(WORK, "execution_log.json")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def hash_list(paths):
    out = []
    for p in paths:
        ap = os.path.abspath(p)
        if os.path.isfile(ap):
            out.append({"path": ap, "sha256": sha256(ap), "bytes": os.path.getsize(ap)})
        else:
            out.append({"path": ap, "sha256": None, "missing": True})
    return out


def load_log():
    if os.path.exists(LOGFILE):
        with open(LOGFILE) as fh:
            return json.load(fh)
    return []


def run(argv, cwd, stdout_path, stderr_path, timeout):
    t0 = time.time()
    with open(stdout_path, "w") as so, open(stderr_path, "w") as se:
        proc = subprocess.run(argv, cwd=cwd, stdout=so, stderr=se, timeout=timeout)
    return proc.returncode, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--purpose", required=True)
    ap.add_argument("--input", action="append", default=[])
    ap.add_argument("--output", action="append", default=[])
    ap.add_argument("--seed", default=None)
    ap.add_argument("--cwd", default=WORK)
    ap.add_argument("--timeout", type=float, default=3000)
    ap.add_argument("--stdout-to", default=None)
    ap.add_argument("--no-version", action="store_true")
    ap.add_argument("--version-argv", nargs="*", default=["--version"])
    ap.add_argument("argv", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    argv = a.argv[1:] if a.argv and a.argv[0] == "--" else a.argv
    if not argv:
        sys.exit("no command given")
    binary = shutil.which(argv[0]) or argv[0]
    binary = os.path.abspath(binary)
    argv = [binary] + argv[1:]
    os.makedirs(LOGDIR, exist_ok=True)

    version = None
    if not a.no_version:
        vp = os.path.join(LOGDIR, a.id + ".version.stdout.txt")
        ve = os.path.join(LOGDIR, a.id + ".version.stderr.txt")
        rc, _ = run([binary] + a.version_argv, a.cwd, vp, ve, 60)
        lines = (open(vp).read() + "\n" + open(ve).read()).strip().splitlines()
        version = next((ln.strip() for ln in lines if ln.strip()), None)

    inputs = hash_list(a.input)
    so = os.path.abspath(a.stdout_to) if a.stdout_to else os.path.join(LOGDIR, a.id + ".stdout.txt")
    se = os.path.join(LOGDIR, a.id + ".stderr.txt")
    rc, wall = run(argv, a.cwd, so, se, a.timeout)
    outputs = hash_list(a.output)

    rec = {
        "id": a.id,
        "purpose": a.purpose,
        "binary": binary,
        "version": version,
        "argv": argv,
        "cwd": os.path.abspath(a.cwd),
        "exit_code": rc,
        "wall_clock_s": round(wall, 3),
        "seed": a.seed,
        "inputs": inputs,
        "outputs": outputs,
        "stdout_path": so,
        "stderr_path": se,
    }
    log = load_log()
    if any(r["id"] == a.id for r in log):
        sys.exit("duplicate id %s" % a.id)
    log.append(rec)
    with open(LOGFILE, "w") as fh:
        json.dump(log, fh, indent=1)
        fh.write("\n")
    print(json.dumps({"id": a.id, "exit_code": rc, "wall_clock_s": rec["wall_clock_s"],
                      "version": version}))
    sys.exit(rc)


if __name__ == "__main__":
    main()
