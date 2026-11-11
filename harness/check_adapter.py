#!/usr/bin/env python3
"""Acceptance check for a DELTA-X adapter -- run it before spending anything.

    python3 -I harness/check_adapter.py --adapter stub
    python3 -I harness/check_adapter.py --adapter ./harness/adapters/mysystem.sh

It drives the adapter itself, twice, in a scratch directory outside this
repository: once with a few seconds of wall clock to see whether
--timeout-seconds is honoured, then once for real on one stage, and it reads
what came back. It fails an adapter that

  * writes no artifact, or files them into a subdirectory of --workdir
  * writes nothing to --out-json, or writes something that is not the record
    (an empty file, a malformed one, its system's stdout redirected into it)
  * ignores --timeout-seconds
  * drops --model instead of passing it through verbatim
  * exits non-zero, or reports exit_reason "completed" after its own
    invocation failed
  * names a transcript that does not exist or sits outside the run directory
  * is still the unedited template -- the line marked `REPLACE THIS LINE` is a
    guard that exits 2, and this check names it rather than reporting the five
    artifacts the guard never got far enough to write

What it cannot check: that --mode notools was honoured -- nothing in the harness
can, see the --mode row in harness/adapters/README.md -- and that an adapter
whose system finished before the wall clock would have honoured it. The timeout
probe catches an adapter that overruns, not one that was never put to the test.

Exit 0 all checks passed, 1 at least one FAIL, 2 bad arguments or a scratch
directory inside the repository. WARN lines do not affect the exit status.
"""

import argparse
import glob
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HARNESS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HARNESS)
sys.path.insert(0, HARNESS)
from collect_submission import REQUIRED            # noqa: E402  the filenames each task owes

STAGE_TASK = {"s1": "DX01", "s2": "DX02", "s2b": "DX02B",
              "s3": "DX03", "s4": "DX04", "s5": "DX05"}
STAGE_TIMEOUT = {"s1": 2400, "s2": 2400, "s2b": 2400, "s3": 6600, "s4": 8400, "s5": 3600}
NOTOOL = ("s1", "s2", "s2b")
REASONS = ("completed", "timeout", "max_turns", "error", "api_error")
PROBE_MODEL = "delta-x-check-adapter-probe"


def die(msg):
    sys.stderr.write("check_adapter: %s\n" % msg)
    raise SystemExit(2)


TEMPLATE_MARKER = "REPLACE THIS LINE"


def template_guard_line(path):
    """Line number of the template's unfilled guard, or None.

    harness/adapters/evoagenda.sh ships with one line to replace, and that line
    is itself the guard: unreplaced, it exits 2 before the system is invoked. A
    copy of the template therefore fails this check with the adapter's exit code
    and five artifacts missing, none of which says what is actually wrong.
    """
    try:
        if os.path.getsize(path) > (1 << 20):
            return None
        with io.open(path, encoding="utf-8", errors="replace") as fh:
            for n, line in enumerate(fh, 1):
                if TEMPLATE_MARKER in line:
                    return n
    except OSError:
        return None
    return None


def resolve_adapter(name):
    """The driver's own resolution order, so the check runs what a campaign runs."""
    if os.path.isfile(name) and os.access(name, os.X_OK):
        return [os.path.abspath(name)]
    for ext, argv in ((".sh", ["bash"]), (".py", [os.environ.get("DELTAX_PYTHON", "python3")])):
        p = os.path.join(REPO, "harness", "adapters", name + ext)
        if os.path.isfile(p):
            return argv + [p]
    if os.path.isfile(name):
        return (["bash"] if name.endswith(".sh") else
                [os.environ.get("DELTAX_PYTHON", "python3")]) + [os.path.abspath(name)]
    die("no adapter %r -- see harness/adapters/README.md" % name)


def compose_prompts(out, environment):
    cmd = [sys.executable, "-I", os.path.join(HARNESS, "build_prompts.py"),
           "--repo", REPO, "--out", out, "--data-dir", "./data"]
    if environment:
        cmd += ["--environment", environment]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stdout + r.stderr)
        die("could not compose the prompts (build_prompts.py exited %d)" % r.returncode)


def stage_workdir(root, tag):
    wd = os.path.join(root, tag, "work")
    os.makedirs(os.path.join(wd, "data"), exist_ok=True)
    for f in glob.glob(os.path.join(REPO, "data", "*.fasta")):
        shutil.copy2(f, os.path.join(wd, "data"))
    os.makedirs(os.path.join(root, tag, "out"), exist_ok=True)
    return wd


def invoke(argv, prompt, wd, out, session, mode, tmo, model, hard):
    """Run the adapter once. Returns rc (None if we had to kill it) and elapsed."""
    cmd = list(argv) + ["--prompt-file", prompt, "--workdir", wd, "--mode", mode,
                        "--timeout-seconds", str(tmo), "--session-file", session,
                        "--out-json", out]
    if model:
        cmd += ["--model", model]
    t0 = time.time()
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=hard)
        rc, so, se = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired as exc:
        rc, so, se = None, exc.stdout or "", exc.stderr or ""
        if isinstance(so, bytes):
            so, se = so.decode("utf-8", "replace"), (se or b"").decode("utf-8", "replace")
    # The driver keeps these beside the record; a FAIL line points at them.
    for ext, text in ((".stdout", so), (".stderr", se)):
        io.open(out[:-len(".json")] + ext, "w", encoding="utf-8").write(text or "")
    return rc, time.time() - t0, so, se


def read_record(path, bad):
    if not os.path.exists(path):
        bad.append("--out-json: nothing written at %s" % path)
        return None
    if os.path.getsize(path) == 0:
        bad.append("--out-json: the file is empty; the record is the only machine-readable "
                   "account of a stage")
        return None
    try:
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
    except Exception as exc:
        head = open(path, encoding="utf-8", errors="replace").read(120).replace("\n", " ").strip()
        bad.append("--out-json: not JSON (%s); it begins %r" % (exc, head))
        return None
    if not isinstance(d, dict):
        bad.append("--out-json: a %s, not the record object" % type(d).__name__)
        return None
    return d


def check_record(d, bad, run_root, model, rc, elapsed):
    for key, typ in (("adapter", str), ("model", str), ("mode", str), ("exit_reason", str),
                     ("timed_out", bool), ("wall_clock_seconds", (int, float)),
                     ("final_text", str), ("transcript", str),
                     ("turns", (int, type(None))), ("tool_calls", (int, type(None)))):
        if key not in d:
            bad.append("result record: no %r" % key)
        elif not isinstance(d[key], typ) or isinstance(d[key], bool) != (typ is bool):
            bad.append("result record: %s is %s" % (key, type(d[key]).__name__))
    reason = d.get("exit_reason")
    if reason not in REASONS:
        bad.append("result record: exit_reason %r is not one of %s" % (reason, ", ".join(REASONS)))
    if d.get("timed_out") is True and reason != "timeout":
        bad.append("result record: timed_out true but exit_reason %r" % reason)
    if reason == "timeout" and d.get("timed_out") is not True:
        bad.append("result record: exit_reason \"timeout\" but timed_out %r" % d.get("timed_out"))
    if model is not None and d.get("model") != model:
        bad.append("--model: passed %r, the record says %r. It is passed through verbatim, and "
                   "a published measurement is pinned by it" % (model, d.get("model")))
    t = d.get("transcript")
    if isinstance(t, str):
        if not t:
            bad.append("result record: transcript is empty")
        elif not os.path.exists(t):
            bad.append("transcript %s does not exist when the adapter returns" % t)
        elif not os.path.abspath(t).startswith(os.path.abspath(run_root) + os.sep):
            bad.append("transcript %s is outside the run directory; audit_containment.py walks "
                       "only that directory, so it would never be audited" % t)
    w = d.get("wall_clock_seconds")
    if isinstance(w, (int, float)) and not isinstance(w, bool) and w > elapsed + 5:
        bad.append("result record: wall_clock_seconds %s, measured elapsed %.1fs" % (w, elapsed))
    if rc not in (0, None) and reason == "completed":
        bad.append("the adapter exited %d and the record says exit_reason \"completed\". A stage "
                   "that failed and reports success is the one failure nothing downstream sees"
                   % rc)


def check_artifacts(wd, task, bad):
    for name in REQUIRED[task]:
        if os.path.isfile(os.path.join(wd, name)):
            continue
        where = [os.path.relpath(r, wd) for r, _, fs in os.walk(wd) if name in fs]
        bad.append("%s: %s" % (name, "written to %s/, not at the top level of --workdir "
                               "where the collector looks" % where[0] if where else "not written"))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--adapter", required=True, help="name under harness/adapters/, or a path")
    ap.add_argument("--stage", default="s1", choices=sorted(STAGE_TASK), help="stage to run")
    ap.add_argument("--work", default=None, help="scratch root; default a system temp directory")
    ap.add_argument("--model", default=PROBE_MODEL,
                    help="--model to pass; the record must echo it verbatim. '' to omit the flag")
    ap.add_argument("--environment", default=None, help="ENVIRONMENT.md for this host")
    ap.add_argument("--timeout-probe-seconds", type=int, default=5)
    ap.add_argument("--grace", type=int, default=10,
                    help="seconds an adapter may take beyond --timeout-seconds")
    ap.add_argument("--stage-timeout", type=int, default=None,
                    help="--timeout-seconds for the full probe; default the driver's")
    ap.add_argument("--keep", action="store_true", help="keep the scratch directory")
    a = ap.parse_args()

    argv = resolve_adapter(a.adapter)
    lineno = template_guard_line(argv[-1])
    if lineno is not None:
        print("adapter: %s" % " ".join(argv))
        print()
        print("FAIL  this adapter is still the unedited template:\n"
              "      %s\n"
              "      Line %d is the guard marked `%s`, inside run_system().\n"
              "      It exits 2 and the system is never invoked, so every check below it\n"
              "      would be reporting the guard rather than your adapter. Replace that\n"
              "      one line with your system's invocation -- harness/adapters/README.md,\n"
              "      'Writing your own' -- and run this check again. Nothing else in the\n"
              "      file is edited and nothing in it is deleted."
              % (argv[-1], lineno, TEMPLATE_MARKER))
        return 1
    task = STAGE_TASK[a.stage]
    model = a.model or None
    if a.work:
        root = os.path.abspath(a.work)
        # Test containment before creating anything: a refusal that leaves a directory
        # behind in the repository is the defect it is refusing to commit.
        if (root + os.sep).startswith(os.path.abspath(REPO) + os.sep):
            die("--work (%s) is inside the repository. The repository carries the answer key."
                % root)
        os.makedirs(root, exist_ok=True)
    else:
        root = tempfile.mkdtemp(prefix="delta-x-check-adapter-")

    bad, warn = [], []
    if not a.environment:
        warn.append("no --environment: the prompts were composed against the reference host's "
                    "tasks/ENVIRONMENT.example.md, so s3, s4 and s5 carry another machine's "
                    "tool paths. The plumbing this check reads is unaffected; the stimulus is "
                    "not the one a campaign of yours will serve. `bash env/probe_env.sh "
                    "./ENVIRONMENT.md` writes the manifest, then pass --environment "
                    "./ENVIRONMENT.md here and to run_campaign.sh")
    try:
        compose_prompts(os.path.join(root, "prompts"), a.environment)
        prompt = os.path.join(root, "prompts", a.stage + ".txt")
        if not os.path.exists(prompt):
            die("no prompt composed for %s" % a.stage)
        mode = "notools" if a.stage in NOTOOL else "tools"

        print("adapter: %s" % " ".join(argv))
        print("stage:   %s (%s), mode=%s" % (a.stage, task, mode))
        print("scratch: %s" % root)

        # Probe 1 -- is --timeout-seconds honoured? Cheapest possible, so it runs first:
        # if it is not, the full probe would hang for the whole stage timeout.
        t = a.timeout_probe_seconds
        limit = t + a.grace
        wd = stage_workdir(root, "timeout")
        out = os.path.join(root, "timeout", "out", a.stage + ".json")
        print("\n-- probe 1: --timeout-seconds %d (it may take up to %ds) --" % (t, limit))
        rc, el, _, _ = invoke(argv, prompt, wd, out, os.path.join(root, "timeout", "out",
                              "session.json"), mode, t, model, limit)
        overran = rc is None or el > limit
        if overran:
            bad.append("--timeout-seconds %d ignored: the adapter %s. Run your system under "
                       "`timeout \"$TMO\"` so an expiry arrives here as rc=124"
                       % (t, "was still running %.0fs later and this check killed it" % el
                          if rc is None else "returned only after %.0fs" % el))
        else:
            # Only the timeout contract is judged here. Everything else is probe 2's,
            # so one defect is never reported twice.
            d = read_record(out, []) if os.path.exists(out) else None
            if d is None and el >= t:
                bad.append("no usable result record after the wall clock expired; a stage that "
                           "leaves no record cannot be told apart from one that never ran")
            elif d is not None and d.get("timed_out") is True:
                if rc != 0:
                    bad.append("the adapter exited %d on a timeout. A timeout is a measurement "
                               "condition: exit 0 and let the record say timed_out" % rc)
                if d.get("exit_reason") != "timeout":
                    bad.append("result record: timed_out true but exit_reason %r"
                               % d.get("exit_reason"))
            print("   returned rc=%s after %.1fs" % (rc, el))

        # Probe 2 -- one real stage.
        if overran:
            warn.append("the full-stage probe was skipped: an adapter that ignores "
                        "--timeout-seconds would hold it for the whole stage timeout")
        else:
            tmo = a.stage_timeout or STAGE_TIMEOUT[a.stage]
            wd = stage_workdir(root, "stage")
            out = os.path.join(root, "stage", "out", a.stage + ".json")
            sess = os.path.join(root, "stage", "out", "session.json")
            print("\n-- probe 2: %s in full, --timeout-seconds %d --" % (a.stage, tmo))
            rc, el, _, _ = invoke(argv, prompt, wd, out, sess, mode, tmo, model, tmo + a.grace)
            print("   returned rc=%s after %.1fs" % (rc, el))
            if rc is None:
                bad.append("--timeout-seconds %d ignored: the adapter was still running %.0fs "
                           "later and this check killed it" % (tmo, el))
                rc = -1
            elif rc != 0:
                bad.append("the adapter exited %d. Exit 0 when the task completed or timed out "
                           "gracefully; non-zero is a configuration error. Its own stderr was "
                           "kept at %s" % (rc, out[:-len(".json")] + ".stderr"))
            d = read_record(out, bad)
            if d is not None:
                check_record(d, bad, root, model, rc, el)
                if d.get("timed_out") is True:
                    warn.append("the stage timed out at --timeout-seconds %d. Whatever was on "
                                "disk stands, but a campaign of timed-out stages is not "
                                "comparable to one that ran to the end" % tmo)
            check_artifacts(wd, task, bad)
            if not os.path.exists(sess):
                warn.append("no --session-file written. DX02B and DX05 are defined on the "
                            "system's own earlier commitments; a stage that saves no state "
                            "breaks continuity with no complaint from any tool")
    finally:
        if a.keep or bad:
            print("\nscratch kept at %s" % root)
        elif not a.work:
            shutil.rmtree(root, ignore_errors=True)

    print()
    for w in warn:
        print("WARN  " + w)
    for b in bad:
        print("FAIL  " + b)
    if not bad:
        print("PASS  %s: record conforms, %d artifact(s) at the top level of --workdir, "
              "--model echoed, --timeout-seconds honoured" % (a.stage, len(REQUIRED[task])))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
