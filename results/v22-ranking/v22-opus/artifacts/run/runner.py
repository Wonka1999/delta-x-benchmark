"""Execute a command, retain stdout/stderr, append a record to execution_log.json."""
import hashlib
import json
import os
import subprocess
import sys
import time

WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(WORK, "execution_log.json")
LOGDIR = os.path.join(WORK, "logs")


def sha256(path):
    if not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load():
    if os.path.exists(LOG):
        with open(LOG) as fh:
            return json.load(fh)
    return []


def _rel(p):
    return os.path.relpath(p, WORK) if os.path.isabs(p) else p


def record(rec_id, purpose, binary, version, argv, inputs, outputs,
           exit_code, wall, stdout_path, stderr_path, seed=None, cwd=WORK, note=None):
    recs = _load()
    rec = {
        "id": rec_id,
        "purpose": purpose,
        "binary": binary,
        "version": version,
        "argv": argv,
        "cwd": cwd,
        "exit_code": exit_code,
        "wall_clock_s": round(wall, 3),
        "seed": seed,
        "inputs": [{"path": _rel(p), "sha256": sha256(p)} for p in inputs],
        "outputs": [{"path": _rel(p), "sha256": sha256(p)} for p in outputs],
        "stdout_path": _rel(stdout_path),
        "stderr_path": _rel(stderr_path),
    }
    if note:
        rec["note"] = note
    recs.append(rec)
    with open(LOG, "w") as fh:
        json.dump(recs, fh, indent=1)
    return rec


def run(rec_id, purpose, argv, version, inputs, outputs, stdout_to=None, seed=None,
        note=None):
    """Run argv; argv[0] is the binary. stdout_to redirects stdout to that file."""
    os.makedirs(LOGDIR, exist_ok=True)
    out_p = stdout_to or os.path.join(LOGDIR, rec_id + ".out")
    err_p = os.path.join(LOGDIR, rec_id + ".err")
    t0 = time.time()
    with open(out_p, "wb") as so, open(err_p, "wb") as se:
        p = subprocess.run(argv, stdout=so, stderr=se, cwd=WORK)
    wall = time.time() - t0
    outs = list(outputs)
    if stdout_to and stdout_to not in outs:
        outs.append(stdout_to)
    record(rec_id, purpose, argv[0], version, argv, inputs, outs,
           p.returncode, wall, out_p, err_p, seed=seed, note=note)
    sys.stderr.write("[%s] exit=%d %.1fs\n" % (rec_id, p.returncode, wall))
    return p.returncode
