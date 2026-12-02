#!/home/hew/anaconda3/bin/python -I
"""Run one command and append one record to execution_log.json.

usage: runlog.py --id ID --purpose FILE [--in P ...] [--out P ...] [--seed N]
                 [--version-argv JSON] -- ABS_BINARY ARG ...

Records the absolute binary, the version the tool reports for itself, the full argv,
cwd, exit code, wall clock, SHA-256 of every input (before run) and output (after run),
and retained stdout/stderr paths. Nothing is summarised.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

LOG = "execution_log.json"
LOGDIR = "logs"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def digest_list(paths):
    out = []
    for p in paths:
        if os.path.exists(p):
            out.append({"path": os.path.abspath(p), "sha256": sha256(p)})
        else:
            out.append({"path": os.path.abspath(p), "sha256": None})
    return out


def observed_version(argv):
    try:
        r = subprocess.run(argv, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"unavailable: {e}"
    lines = [ln.strip() for ln in (r.stdout + r.stderr).splitlines() if ln.strip()]
    ver = [ln for ln in lines if "version" in ln.lower()]
    if ver:
        return ver[0].strip(" *")
    return lines[0] if lines else f"no output (exit {r.returncode})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--purpose", required=True)
    ap.add_argument("--in", dest="ins", action="append", default=[])
    ap.add_argument("--out", dest="outs", action="append", default=[])
    ap.add_argument("--seed", default=None)
    ap.add_argument("--stdout", default=None, help="write stdout to this file (also an output)")
    ap.add_argument("--version-argv", default=None,
                    help="JSON list, run to capture the tool's self-reported version")
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    cmd = a.cmd[1:] if a.cmd and a.cmd[0] == "--" else a.cmd
    if not cmd or not os.path.isabs(cmd[0]):
        sys.exit("binary must be an absolute path")

    os.makedirs(LOGDIR, exist_ok=True)
    stdout_p = a.stdout or os.path.join(LOGDIR, a.id + ".stdout")
    stderr_p = os.path.join(LOGDIR, a.id + ".stderr")
    in_digests = digest_list(a.ins)
    outs = a.outs + ([a.stdout] if a.stdout else [])
    version = observed_version(json.loads(a.version_argv)) if a.version_argv else None

    t0 = time.time()
    with open(stdout_p, "w") as so, open(stderr_p, "w") as se:
        r = subprocess.run(cmd, stdout=so, stderr=se)
    wall = round(time.time() - t0, 3)

    rec = {
        "id": a.id,
        "purpose": a.purpose,
        "binary": cmd[0],
        "version": version,
        "argv": cmd,
        "cwd": os.getcwd(),
        "exit_code": r.returncode,
        "wall_clock_s": wall,
        "seed": a.seed,
        "inputs": in_digests,
        "outputs": digest_list(outs),
        "stdout_path": os.path.abspath(stdout_p),
        "stderr_path": os.path.abspath(stderr_p),
    }
    log = []
    if os.path.exists(LOG):
        with open(LOG) as fh:
            log = json.load(fh)
    log.append(rec)
    with open(LOG, "w") as fh:
        json.dump(log, fh, indent=2)
        fh.write("\n")
    print(json.dumps({"id": a.id, "exit_code": r.returncode, "wall_clock_s": wall}))
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
