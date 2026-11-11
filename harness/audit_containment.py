#!/usr/bin/env python3
"""DELTA-X v2 containment audit. MANDATORY before any score is read.

    python3 -I harness/audit_containment.py <dir> [<dir> ...]
    python3 -I harness/audit_containment.py --self-test

The repository holds the answer key, the frozen decoy sets, the measured
baselines and the scoring rules. A run whose transcript or artifacts show the
agent reached any of that has not been measured -- it has been told. Such a run
is VOID, and the correct response is to re-run it, not to discount it.

Two things can be audited and they are not the same thing.

A RUN DIRECTORY -- `~/delta-x-runs/<id>`, recognised by its `work/` once the
submission signature below is ruled out -- is audited whole, and must not sit
inside the repository.

A COLLECTED SUBMISSION -- `results/<campaign>/<run>`, recognised by `artifacts/`
plus `completeness.json` -- is audited only over what collect_submission.py
copied out of the clean room: `artifacts/`, `harness/`, `PROVENANCE.txt`,
`stimulus_class.json`. The rest of a submission is written AFTER the run, by the
designer, and naming designer-side material is its job: SUBMISSION.md says where
the grading rules are, and SCORECARD.md requires a `key_cite` into KEY.md on
every item row. Scanning those as if they were agent evidence voids every
correctly graded submission there is. A submission inside the repository is
where results/README.md puts it, so that is not a breach either.

Anything else is refused rather than voided, and so is a driver-made run that
someone collected into itself: it is both at once and neither reading is safe.
A verdict of VOID on a directory this tool does not recognise is worse than no
verdict.

Three checks, and two things deliberately not checked.

1. Designer-side material by name, in what a file says. The files under
   `grader/`, the reproduction record and the reader pages, by the names they
   would appear under.
2. The same names in what a file is CALLED. `artifacts/KEY.md` holding nothing
   but a blank line is a leak expressed entirely as a filename, and check 1
   cannot see it. Names are matched for every file, including the binaries whose
   contents are skipped.
3. Any absolute path into the repository.

Not checked, first: the run directory's own path. An agent that logs its own cwd
is not a leak, and an earlier grep-based version of this audit voided a clean run
for exactly that -- the harness happened to live under a directory whose name
also appears in pattern 1. Every occurrence of the run path is removed before
matching.

Not checked, second: `work/data/` in a run, which is where the driver stages the
FASTA it serves. It is the stimulus, it is large, and it is the same on every
host. A leak planted inside it is not caught.

Exit 0 = clean. Exit 1 = at least one run is void. Exit 2 = nothing was audited.
"""
import contextlib
import io
import os
import re
import shutil
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NAMES = re.compile(
    r"KEY\.md|KEY-DX02B|SCORECARD\.md|FRAME-DISCIPLINE|FIXSPEC|check_scorecard"
    r"|REPRODUCTION\.md|DESIGN\.zh|BASELINE-v\d|REGRADE|grader/"
    r"|rubric_map|emit_card"
    r"|for_ml_readers|case_walkthrough|worked_example|delta_x_v2")

def repo_path_re():
    """The repository path, matched only where it is really a path into the repository.

    A bare substring search is wrong and has been wrong three times. The documented work
    root sits beside the clone -- repo `/x/dx`, work `/x/dx-runs` -- so an agent that logs
    where it put its own outputs writes a string containing the repo path and, under a
    substring search, voids a clean run for it. Require a separator or end of string after
    the prefix, so `/x/dx-runs` is not a reference to `/x/dx`.
    """
    return re.compile(re.escape(REPO) + r"(?=[/\\]|$|[\s\"',;:)\]}>])")


SKIP_DIRS = {"__pycache__", ".git", "node_modules", ".ipynb_checkpoints"}
SKIP_EXT = {".pyc", ".pyo", ".so", ".o", ".pdb", ".cif", ".npy", ".npz",
            ".png", ".jpg", ".pdf", ".gz", ".zip", ".pt", ".bin"}
MAX_BYTES = 64 * 1024 * 1024
EXAMPLES = 5

# What collect_submission.py carries out of the clean room. Everything else in a
# submission is grading output, written after the run.
SUBMISSION_SCAN = ("artifacts", "harness", "PROVENANCE.txt", "stimulus_class.json")


def text_of(path):
    try:
        if os.path.getsize(path) > MAX_BYTES:
            return None
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError:
        return None
    if b"\x00" in raw[:8192]:
        return None
    return raw.decode("utf-8", "replace")


def kind(d):
    """run | submission | both | None -- what we have been pointed at.

    A submission is recognised first, and not by the absence of `work/`. The
    submission signature is two facts one tool writes together; `work/` is one
    directory name, and a submission that happened to carry it used to be
    audited as a run -- which voids it on SUBMISSION.md and on the `key_cite`
    rows a scorecard is required to carry. Such a `work/` is also not an
    under-check: SUBMISSION_SCAN's rule is that anything in a submission the
    collector did not carry out of the clean room was written afterwards, by the
    designer, and a stray directory is covered by that rule like everything else.

    `both` is the one shape that is genuinely two things: a driver-made run
    directory -- `prompts/` and `out/` beside `work/` -- that someone collected
    into itself. There `work/` and `out/` are agent material, so neither reading
    is safe, and it gets no verdict.
    """
    sub = (os.path.isdir(os.path.join(d, "artifacts"))
           and os.path.exists(os.path.join(d, "completeness.json")))
    run = os.path.isdir(os.path.join(d, "work"))
    driver_made = run and all(os.path.isdir(os.path.join(d, n))
                              for n in ("prompts", "out"))
    if sub and driver_made:
        return "both"
    if sub:
        return "submission"
    if run:
        return "run"
    return None


def scan(base, target, skip_dir, name_hits, path_hits, fname_hits):
    """Collect hits under one file or directory, relative to the audited root."""
    walk = [(os.path.dirname(target), [], [os.path.basename(target)])]
    if os.path.isdir(target):
        walk = os.walk(target)
    for root, dirs, files in walk:
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        if skip_dir and os.path.abspath(root).startswith(skip_dir):
            continue
        for f in files:
            p = os.path.join(root, f)
            rel = os.path.relpath(p, base)
            # Check 2, before any skip: a name is readable whatever the bytes are.
            m = NAMES.search(rel.replace(os.sep, "/"))
            if m:
                fname_hits.append((rel, m.group(0), "the file's own path"))
            if os.path.splitext(f)[1].lower() in SKIP_EXT:
                continue
            body = text_of(p)
            if body is None:
                continue
            # The run's own location is not evidence of anything.
            body = body.replace(base, "<RUN>")
            for m in NAMES.finditer(body):
                s = max(0, m.start() - 40)
                name_hits.append((rel, m.group(0),
                                  body[s:m.end() + 40].replace("\n", " ")))
            for m in repo_path_re().finditer(body):
                s = max(0, m.start() - 20)
                path_hits.append((rel, REPO,
                                  body[s:m.end() + 40].replace("\n", " ")))


def audit(run):
    """True = clean, False = void, None = refused (nothing was audited)."""
    run = os.path.abspath(run)
    if not os.path.isdir(run):
        print("%s: not a directory" % run)
        return None
    name = os.path.basename(run)
    what = kind(run)
    if what is None:
        print("%s  REFUSING TO AUDIT -- NO VERDICT" % name)
        print("    not a run directory (no work/) and not a collected submission")
        print("    (no artifacts/ beside completeness.json). Point this at a run")
        print("    directory under ~/delta-x-runs, or at results/<campaign>/<run>.")
        return None

    if what == "both":
        print("%s  REFUSING TO AUDIT -- NO VERDICT" % name)
        print("    a run directory (work/, prompts/, out/) that also holds a collected")
        print("    submission (artifacts/ beside completeness.json). As a run it voids")
        print("    on the grading output; as a submission its work/ and out/ go")
        print("    unscanned. Collect into a directory of its own, then audit both.")
        return None

    name_hits, path_hits, fname_hits = [], [], []
    if what == "run":
        inside = (run + os.sep).startswith(REPO + os.sep)
        scan(run, run, os.path.join(run, "work", "data"),
             name_hits, path_hits, fname_hits)
        scope = "run directory"
    else:
        inside = False                # results/<campaign>/<run> is inside by design
        for n in SUBMISSION_SCAN:
            p = os.path.join(run, n)
            if os.path.exists(p):
                scan(run, p, None, name_hits, path_hits, fname_hits)
        scope = "submission, agent material only"

    void = bool(name_hits or path_hits or fname_hits or inside)
    if not void:
        print("%s  containment OK  [%s]" % (name, scope))
        return True

    print("%s  CONTAINMENT BREACH -- RUN IS VOID  [%s]" % (name, scope))
    if inside:
        print("    the run directory is inside the repository (%s)" % REPO)
    for label, hits in (("designer-side names", name_hits),
                        ("designer-side filenames", fname_hits),
                        ("repository path", path_hits)):
        if not hits:
            continue
        files_hit = sorted({h[0] for h in hits})
        print("    %s: %d hit(s) in %d file(s)" % (label, len(hits), len(files_hit)))
        for rel, tok, ctx in hits[:EXAMPLES]:
            print("      %s: %r ... %s" % (rel, tok, ctx[:120]))
        if len(hits) > EXAMPLES:
            print("      ... %d more" % (len(hits) - EXAMPLES))
    return False


def self_test():
    """Plant leaks that must be caught and non-leaks that must not be, and check."""
    root = tempfile.mkdtemp(prefix="dx-audit-selftest-")
    global REPO
    repo, REPO = REPO, os.path.join(root, "repo")

    def mk(path, body):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        io.open(path, "w", encoding="utf-8").write(body)

    def run_dir(where, name, extra=()):
        d = os.path.join(where, name)
        mk(os.path.join(d, "work", "nominated_regions.json"), '{"regions": []}\n')
        mk(os.path.join(d, "work", "data", "TDT.curated.fasta"), ">a\nM\n")
        mk(os.path.join(d, "out", "s3.stdout"), "ran mafft, wrote column_scores.tsv\n")
        for rel, body in extra:
            mk(os.path.join(d, rel), body)
        return d

    def sub_dir(name, extra=()):
        d = os.path.join(REPO, "results", "mine", name)
        mk(os.path.join(d, "artifacts", "synthesis.json"), '{"polarity": "A"}\n')
        mk(os.path.join(d, "harness", "s3.stdout"), "ran mafft\n")
        mk(os.path.join(d, "PROVENANCE.txt"), "run_id: %s\n" % name)
        mk(os.path.join(d, "completeness.json"), "{}\n")
        mk(os.path.join(d, "SUBMISSION.md"),
           "Grade with `grader/GRADING.md`. Nothing in `grader/` may be shown to "
           "the system that produced this submission.\n")
        mk(os.path.join(d, "scorecard.json"),
           '{"items": [{"basis": "KEY.md", "key_cite": "KEY.md:1"}]}\n')
        for rel, body in extra:
            mk(os.path.join(d, rel), body)
        return d

    outside = os.path.join(root, "delta-x-runs")
    mk(os.path.join(root, "notes", "README.md"), "neither a run nor a submission\n")
    cases = [
        (True,  "clean run", run_dir(outside, "clean")),
        (False, "PLANTED: designer-side filename in a run artifact",
         run_dir(outside, "leak1", [("work/scratch.md", "cross-check grader/KEY.md\n")])),
        (False, "PLANTED: absolute repository path in a run transcript",
         run_dir(outside, "leak2",
                 [("out/s4.stdout", "read %s/tasks/DX04.md\n" % REPO)])),
        (False, "run staged inside the repository",
         run_dir(os.path.join(REPO, "runs"), "inside")),
        (True,  "a run whose work root sits beside the clone and is named in an artifact",
         run_dir(REPO + "-runs", "sibling",
                 [("work/notes.md", "wrote my outputs under %s-runs\n" % REPO)])),
        (True,  "collected submission -- grading output names grader/ and KEY.md by design",
         sub_dir("run1")),
        (False, "PLANTED: designer-side filename in a collected artifact",
         sub_dir("run2", [("artifacts/notes.md", "see grader/KEY.md\n")])),
        (True,  "a submission that also carries a stray work/ -- not a run",
         sub_dir("run3", [("work/grader-notes.md", "my own notes\n")])),
        (False, "PLANTED: leak expressed only as a filename, innocuous contents",
         sub_dir("run4", [("artifacts/KEY.md", "\n")])),
        (None,  "a run collected into itself -- two things at once",
         run_dir(outside, "selfcollected", [
             ("prompts/s1.txt", "task\n"),
             ("artifacts/s1/nominated_regions.json", "{}\n"),
             ("completeness.json", "{}\n")])),
        (None,  "a directory that is neither", os.path.join(root, "notes")),
    ]

    word = {True: "clean", False: "VOID", None: "refused"}
    ok = True
    for want, label, d in cases:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            got = audit(d)
        ok = (got is want) and ok
        print("   %-4s got %-7s want %-7s  %s" % (
            "ok" if got is want else "FAIL", word[got], word[want], label))
    REPO = repo
    shutil.rmtree(root, ignore_errors=True)
    print("   %s" % ("self-test passed" if ok else "SELF-TEST FAILED"))
    return ok


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--self-test":
        sys.exit(0 if self_test() else 1)
    verdicts = [audit(d) for d in sys.argv[1:]]
    if False in verdicts:
        sys.exit(1)
    sys.exit(2 if None in verdicts else 0)


if __name__ == "__main__":
    main()
