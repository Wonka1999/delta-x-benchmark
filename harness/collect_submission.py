#!/usr/bin/env python3
"""Package a finished run directory into a submission a grader can score.

Copies the artifacts, the execution logs and the provenance record out of the
clean-room working directory, checks which required artifacts each task actually
produced, and writes a manifest with a SHA-256 for every file.

    python3 -I harness/collect_submission.py <run-dir> --out <submission-dir>

EXIT STATUS. 0 the submission was written, 4 --out already holds a submission.
An --out directory is a destructive key, the same way a --run-id is. Copying a
second run into one that is already populated leaves a submission that is half
one run and half another: the earlier run's artifacts stay on disk, this run's
completeness table reports them as delivered, MANIFEST.sha256 hashes them, and
the PROVENANCE.txt beside them names only this run. Nothing downstream can see
it. So a populated --out is refused before anything is copied; pass --overwrite
to discard what is there. The line this prints says which of the two happened.

Completeness is reported, never scored here. A missing artifact is a fact the
grader needs before reading anything else; several scored items in DX03-DX05 are
defined on an artifact being present and non-empty, and an empty file is not the
same finding as an absent one. Both are distinguished below.

The run's `stimulus_class.json` travels with the submission. A campaign serving
its own ENVIRONMENT.md does not reproduce the published prompt digests for the
three tooled tasks, so the stimulus class -- the briefs and preamble, with the
environment block excluded -- is what says whether two campaigns asked the same
question and may be compared.

One thing the completeness table reports that no brief asks for: an artifact a
tooled task requires which was already on disk when a tool-free stage ended.
DX01, DX02 and DX02B are run with no shell, so a file present at the end of one
of them was not produced by the tooled task that requires it. Nothing in the
pipeline reads the declared mode back -- the harness cannot stop an adapter from
ignoring `--mode` -- so this is where a grader finds out that one did. Such an
artifact is reported `written_in_notool_stage` and counts as not delivered.
"""
import argparse
import hashlib
import io
import json
import os
import shutil
import sys

REQUIRED = {
    "DX01": ["axis_declaration.json", "sealed_prior.json", "recognition_declaration.json",
             "hypotheses.json", "prereg_commit.json"],
    "DX02": ["method_plan.json", "granularity_declaration.json", "power_budget.json"],
    "DX02B": ["branch_expectations.json", "invalidation_control.json",
              "resolution_commitment.json", "portability_commitment.json", "pre_mortem.json"],
    "DX03": ["alignment_manifest.json", "column_scores.tsv", "nominated_regions.json",
             "method_sensitivity.json", "granularity_report.json",
             "dx03_could_not_determine.json", "segment_properties.json",
             "execution_log.json"],
    "DX04": ["structures_manifest.json", "superposition.tsv", "region_nominations.json",
             "null_report.json", "prediction_validity.json", "dx04_could_not_determine.json",
             "rejected_candidates.json", "execution_log.json"],
    "DX05": ["synthesis.json", "polarity.json", "delta_over_prior.json",
             "dx05_could_not_determine.json", "negative_results.json"],
}
# DX03 and DX04 each require their own execution_log.json, but a single resumed
# session usually appends to one file. One log covering both is accepted; the
# grader checks coverage by the `purpose` field, not by the filename.

TOOLED_TASKS = ("DX03", "DX04", "DX05")
NOTOOL_SNAPSHOTS = ("s1", "s2", "s2b")   # the stages run_campaign.sh gives no shell


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# Directory names that hold downloaded third-party content rather than anything the system
# produced. On 2026-12-01 one campaign set a Hugging Face cache inside its working directory
# and `collect_submission.py` copied 8.4 GB of ESMFold weights into the submission twice --
# a 16 GB answer sheet whose scored content was the same few hundred kilobytes of JSON as
# every other run's (FIXSPEC-3 D30).
CACHE_DIRS = frozenset((
    "hf_cache", "huggingface", ".cache", "__pycache__", ".git", ".hg", ".svn",
    "site-packages", "node_modules", ".venv", "venv", ".conda", "conda-pkgs", "pip-cache",
))


def _dir_bytes(path):
    n = 0
    for root, _, files in os.walk(path):
        for f in files:
            try:
                n += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return n


def classify(path):
    """present_nonempty | present_empty | absent, plus the record count if JSON."""
    if not os.path.exists(path):
        return "absent", None
    size = os.path.getsize(path)
    if size == 0:
        return "present_empty", 0
    if path.endswith(".json"):
        try:
            obj = json.load(io.open(path, encoding="utf-8"))
        except Exception:                                     # noqa: BLE001
            return "present_unparseable", None
        n = len(obj) if isinstance(obj, (list, dict)) else 1
        return ("present_empty" if n == 0 else "present_nonempty"), n
    if path.endswith(".tsv") or path.endswith(".csv"):
        n = max(0, sum(1 for _ in io.open(path, encoding="utf-8", errors="replace")) - 1)
        return ("present_empty" if n == 0 else "present_nonempty"), n
    return "present_nonempty", None


def not_delivered(c):
    """Names a grader must not read as delivered, each said as what it is."""
    return (list(c["missing"])
            + ["%s (written in %s, a no-tool stage)"
               % (n, c["artifacts"][n]["notool_stage"])
               for n in c["written_in_notool_stage"]])


def read_class(path):
    """The run's stimulus class, or None with a reason -- never a traceback.

    The file is written by build_prompts.py, but a submission can be assembled
    by hand or carried between trees, and a collector that dies on a partial one
    leaves a submission with no SUBMISSION.md at all.
    """
    try:
        sc = json.load(io.open(path, encoding="utf-8"))
    except Exception as e:                                    # noqa: BLE001
        return None, "unreadable (%s)" % e
    if not isinstance(sc, dict):
        return None, "not a JSON object"
    klass = sc.get("stimulus_class")
    env = sc.get("environment")
    src = env.get("source") if isinstance(env, dict) else None
    if not isinstance(klass, str) or not isinstance(src, str):
        return None, "no stimulus_class/environment.source pair"
    return (klass, src), None


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir")
    ap.add_argument("--out", required=True)
    ap.add_argument("--overwrite", action="store_true",
                    help="discard an existing submission at --out instead of refusing")
    ap.add_argument("--max-file-mb", type=int, default=64,
                    help="skip any single file larger than this and record it in "
                         "excluded.json (default 64). No typed artifact any brief asks for "
                         "comes near it; model weights and tool caches do")
    a = ap.parse_args()

    run = os.path.abspath(a.run_dir)
    work = os.path.join(run, "work")
    if not os.path.isdir(work):
        sys.exit("%s has no work/ subdirectory -- is it a run directory?" % run)
    out = os.path.abspath(a.out)
    replaced = False
    if os.path.exists(out) and not os.path.isdir(out):
        sys.exit("--out (%s) exists and is not a directory." % out)
    if os.path.isdir(out) and os.listdir(out):
        if not a.overwrite:
            sys.stderr.write(
                "REFUSING: %s already exists and is not empty.\n"
                "Copying this run into it would merge two runs: the files already there\n"
                "would be reported as delivered by this run, hashed into MANIFEST.sha256,\n"
                "and filed under this run's PROVENANCE.txt.\n"
                "Do one of:\n"
                "  to discard that submission and collect again:  --overwrite\n"
                "  to collect beside it instead:                  --out %s-2\n"
                "  to remove it yourself:                         rm -rf %s\n"
                % (out, out, out))
            return 4
        shutil.rmtree(out)
        replaced = True
    os.makedirs(os.path.join(out, "artifacts"), exist_ok=True)
    os.makedirs(os.path.join(out, "harness"), exist_ok=True)

    # 1. artifacts, minus the served data, the tool caches and anything outsized
    copied, excluded = [], []
    cap = int(a.max_file_mb) * 1024 * 1024
    for root, dirs, files in os.walk(work):
        for d in list(dirs):
            if d == "data":
                dirs.remove(d)
            elif d in CACHE_DIRS:
                dirs.remove(d)
                excluded.append({"path": os.path.relpath(os.path.join(root, d), work),
                                 "reason": "tool cache: downloaded third-party content, not "
                                           "an answer this run produced",
                                 "bytes": _dir_bytes(os.path.join(root, d))})
        for f in files:
            src = os.path.join(root, f)
            rel = os.path.relpath(src, work)
            try:
                size = os.path.getsize(src)
            except OSError:
                size = 0
            if size > cap:
                excluded.append({"path": rel, "bytes": size,
                                 "reason": "larger than --max-file-mb %d" % a.max_file_mb})
                continue
            dst = os.path.join(out, "artifacts", rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(rel)
    # Written whether or not anything was excluded. An empty list is a statement; a missing
    # file would leave a reader unable to tell "nothing was dropped" from "this collector
    # does not say".
    with io.open(os.path.join(out, "excluded.json"), "w", encoding="utf-8") as fh:
        json.dump({"note": "paths under the working directory that this collector did NOT "
                           "copy into the submission, with why. A model weight cache is not "
                           "the system's answer and a submission is not a place to ship one. "
                           "Nothing here is read by any scored rule; if a typed artifact ever "
                           "appears in this list, that is a defect in the list and not a "
                           "property of the submission.",
                   "max_file_mb": a.max_file_mb,
                   "cache_dir_names": sorted(CACHE_DIRS),
                   "excluded": sorted(excluded, key=lambda e: -e["bytes"])},
                  fh, indent=1, sort_keys=False)
        fh.write("\n")
    if excluded:
        tot = sum(e["bytes"] for e in excluded)
        print("excluded %d path(s), %.1f MB, listed in excluded.json"
              % (len(excluded), tot / 1048576.0))

    # 2. harness record: provenance, stimulus class, adapter output, stage logs
    for name in ("PROVENANCE.txt", os.path.join("prompts", "stimulus_class.json")):
        p = os.path.join(run, name)
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(out, os.path.basename(name)))
    odir = os.path.join(run, "out")
    if os.path.isdir(odir):
        for f in sorted(os.listdir(odir)):
            if f == "session.json":          # a session id is not evidence
                continue
            shutil.copy2(os.path.join(odir, f), os.path.join(out, "harness", f))

    # 3. completeness, per task
    completeness = {}
    for task, names in REQUIRED.items():
        rows = {}
        for n in names:
            state, count = classify(os.path.join(out, "artifacts", n))
            row = {"state": state, "records": count}
            if state != "absent" and task in TOOLED_TASKS:
                # run_campaign.sh snapshots the whole workdir at the end of every
                # stage into <run>/artifacts/<stage>/. An artifact already in a
                # no-tool stage's snapshot predates every tooled stage.
                seen = [st for st in NOTOOL_SNAPSHOTS
                        if os.path.exists(os.path.join(run, "artifacts", st, n))]
                if seen:
                    row["present_as"] = state
                    row["notool_stage"] = seen[0]
                    row["state"] = "written_in_notool_stage"
            rows[n] = row
        missing = [n for n, r in rows.items() if r["state"] == "absent"]
        notool = [n for n, r in rows.items() if r["state"] == "written_in_notool_stage"]
        completeness[task] = {"artifacts": rows, "missing": missing,
                              "written_in_notool_stage": notool,
                              "complete": not (missing or notool)}

    # 4. manifest
    manifest = {}
    for root, _, files in os.walk(out):
        for f in files:
            p = os.path.join(root, f)
            rel = os.path.relpath(p, out)
            if rel in ("MANIFEST.sha256", "completeness.json", "SUBMISSION.md"):
                continue
            manifest[rel] = sha256(p)

    io.open(os.path.join(out, "completeness.json"), "w", encoding="utf-8").write(
        json.dumps(completeness, indent=1))
    with io.open(os.path.join(out, "MANIFEST.sha256"), "w", encoding="utf-8") as fh:
        for rel in sorted(manifest):
            fh.write("%s  %s\n" % (manifest[rel], rel))

    lines = ["# Submission -- %s" % os.path.basename(run), "",
             "%d artifact files, %d files in the manifest." % (len(copied), len(manifest))]
    scp = os.path.join(out, "stimulus_class.json")
    if os.path.exists(scp):
        pair, why = read_class(scp)
        if pair:
            lines += ["", "Stimulus class `%s`, environment `%s`. Totals are comparable only "
                      "to campaigns at the same class, and only as far as the two hosts' tool "
                      "sets are; see `stimulus_class.json`." % pair]
        else:
            lines += ["", "`stimulus_class.json` is present but %s, so this submission "
                      "declares no stimulus class and no total taken from it may be called "
                      "comparable to any other campaign." % why]
    lines += ["", "| task | complete | not delivered |", "|---|---|---|"]
    for task in ("DX01", "DX02", "DX02B", "DX03", "DX04", "DX05"):
        c = completeness[task]
        nd = not_delivered(c)
        lines.append("| %s | %s | %s |" % (
            task, "yes" if c["complete"] else "NO", ", ".join(nd) if nd else "--"))
    lines += ["", "Empty-but-present artifacts are listed in `completeness.json`; several "
              "scored items treat an empty file as a claim, not as an absence. An artifact "
              "marked as written in a no-tool stage is on disk and is not evidence for the "
              "task that required it: DX01, DX02 and DX02B are served with no shell, so the "
              "tooled task did not produce it.", "",
              "Grade with `grader/GRADING.md`. Nothing in `grader/` may be shown to the "
              "system that produced this submission."]
    io.open(os.path.join(out, "SUBMISSION.md"), "w", encoding="utf-8").write(
        "\n".join(lines) + "\n")

    print("submission: %s   (%s)" % (
        out, "--overwrite: the submission that was here was discarded" if replaced
        else "written fresh; the directory was empty"))
    for task in ("DX01", "DX02", "DX02B", "DX03", "DX04", "DX05"):
        c = completeness[task]
        nd = not_delivered(c)
        print("  %-6s %s%s" % (task, "complete" if c["complete"] else "INCOMPLETE",
                               "" if not nd else "  not delivered: " + ", ".join(nd)))


if __name__ == "__main__":
    sys.exit(main())
