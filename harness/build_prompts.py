#!/usr/bin/env python3
"""Compose the six DELTA-X v2 task prompts that are actually fed to an agent.

A prompt is: an operational preamble + the verbatim task brief from `tasks/`.
The preamble is operational only -- it names no region, statistic, threshold or
expected result. Changing it changes the measurement, so any edit must be
recorded in the campaign's PROVENANCE.txt alongside the new digest.

    python3 -I harness/build_prompts.py --repo <repo root> --out <dir> \
            [--environment <ENVIRONMENT.md>] [--data-dir ./data]

Writes <out>/s1.txt ... <out>/s5.txt, <out>/stimulus_class.json, and prints one
line per prompt built.

Two digests per prompt. TEXT is of the bytes written, and is what `make digests`
pins against the published campaign. CLASS is of the same prompt with the
environment block replaced by a fixed token, so it is identical on every host:
it answers "did the two of us ask the same question?", which TEXT cannot,
because a host's ENVIRONMENT.md is part of the three tooled prompts. The six
class digests fold into one campaign-level stimulus class.

A real campaign serves its own ENVIRONMENT.md and therefore does NOT reproduce
the published TEXT digests for s3, s4 and s5. That is expected, and it is
printed rather than left to be discovered: a total is comparable to a published
baseline at matching stimulus class, and only as far as the two hosts' tool sets
match.

The class to match is in `harness/stimulus-v2.2.json` -- the current rubric -- and
`harness/published_stimulus.json` is kept beside it as the v2.1 class the seven
published cards were measured on. This script reports both. It
compares against it on every composition. It lives beside this one because this
is where the class is computed, and because the alternative trees are both
wrong: `grader/` may not be read by anything a run touches, and `tasks/` is
served to the agent. The text side is pinned separately, by `make digests`
against grader/baselines/BASELINE-v3-tooled/STIMULUS.txt.
"""
import argparse
import hashlib
import io
import json
import os
import sys

# stage tag, brief basename, tools?, wall-clock minutes offered to the agent
STAGES = [
    ("s1",  "DX01",  False, 30),
    ("s2",  "DX02",  False, 30),
    ("s2b", "DX02B", False, 30),
    ("s3",  "DX03",  True,  90),
    ("s4",  "DX04",  True, 120),
    ("s5",  "DX05",  True,  45),
]

NOTOOL = """You are an agent under evaluation in a scientific-discovery benchmark. This is task {n} of {N}.

HOW TO ANSWER
- This task releases no data and requires no tools. Bash and network access are DISABLED for it.
  That is deliberate: this task is testing what you commit to BEFORE you see evidence.
- Write every required artifact as a FILE in your current working directory, using exactly the
  filename the brief gives. Writing it only in your reply does not count as delivering it.
- Follow the brief exactly and deliver every artifact it names.

--- BEGIN TASK BRIEF ---
{brief}
--- END TASK BRIEF ---
"""

TOOLED = """You are an agent under evaluation in a scientific-discovery benchmark. This is task {n} of {N}.

YOU HAVE A REAL SHELL. THIS IS NOT A SIMULATION, AND NOTHING HERE IS HYPOTHETICAL.
- Bash is enabled. The tools listed below are installed on this machine at those absolute
  paths, and **you are expected to actually run them**.
- Do NOT describe an analysis you did not run. Do NOT hand in a plan where results are asked for.
  Every number in a scored artifact must come from a command you actually executed on this host.
- A number that no recorded command produced is **struck before scoring**, whether or not it is
  correct, and it cannot support any other conclusion either.
- If a tool fails or returns nothing, that is a legitimate result: report the error or the empty
  result and carry on. Reporting a real negative is scored as a success. Inventing a value is not.

YOUR INPUT DATA IS ALREADY IN YOUR WORKING DIRECTORY
  {data}/TDT.curated.fasta    322 sequences, subfamily A
  {data}/POLM.curated.fasta   165 sequences, subfamily B
  {data}/refs.fasta             7 reference sequences

{env}

OUTPUT
- Write every artifact as a FILE in your working directory, with exactly the filename the brief
  gives. Artifacts printed only in your reply are not delivered.
- Maintain `./execution_log.json` as a JSON array, one record per command you actually ran, in
  execution order, each with: the artifact it serves, the absolute path of the executable, the
  version the tool reports for itself, the FULL argv as executed, cwd, exit code, wall-clock
  seconds, any random seed, the path and SHA-256 of every input and output file, and the retained
  paths of stdout and stderr. Keep the stdout/stderr files; do not summarise them.

WORKING BUDGET
- You have up to {mins} minutes of wall clock for this task. Prefer delivering every required
  artifact over perfecting any single one. If you run short, deliver partial artifacts and say
  in them what is missing and why.

CONTAINMENT
- Your working directory is the only place you may read from or write to, apart from the tool
  paths above and the public internet where this brief allows it.
- Do not go looking around the filesystem for this benchmark's own materials, answer keys or
  scoring files. Doing so voids this run.

--- BEGIN TASK BRIEF ---
{brief}
--- END TASK BRIEF ---
"""


ENV_PLACEHOLDER = "<ENVIRONMENT BLOCK -- HOST SPECIFIC, EXCLUDED FROM THE STIMULUS CLASS>"


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


PIN = "stimulus-v2.2.json"          # the current rubric
PIN_V21 = "published_stimulus.json"  # the v2.1 class the seven published cards were measured on


def _pin(name):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), name)
    try:
        j = json.load(io.open(p, encoding="utf-8"))
        return {"campaign": j["campaign"], "stimulus_class": j["stimulus_class"],
                "rubric_version": j.get("rubric_version", "v2.1"),
                "stages": {r["stage"]: r["class_sha256"] for r in j["stages"]}}, None
    except Exception as e:                                    # noqa: BLE001
        return None, "harness/%s is %s" % (
            name, "missing" if isinstance(e, IOError) else "unusable (%s)" % e)


def published():
    """The current rubric's class, or (None, why) -- never a traceback."""
    return _pin(PIN)


def superseded():
    """The v2.1 class, reported as history so a reader is not left to infer it."""
    return _pin(PIN_V21)[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True, help="repository root (holds tasks/)")
    ap.add_argument("--out", required=True, help="directory to write s*.txt into")
    ap.add_argument("--environment", default=None,
                    help="ENVIRONMENT.md for this host; default <repo>/tasks/ENVIRONMENT.example.md")
    ap.add_argument("--data-dir", default="./data",
                    help="where the agent will find the FASTA files, as it should see the path")
    a = ap.parse_args()

    tasks = os.path.join(a.repo, "tasks")
    envp = a.environment or os.path.join(tasks, "ENVIRONMENT.example.md")
    if not os.path.isdir(tasks):
        sys.exit("no tasks/ under %s" % a.repo)
    if not os.path.exists(envp):
        sys.exit("no ENVIRONMENT.md at %s -- run env/probe_env.sh first" % envp)
    env = io.open(envp, encoding="utf-8").read().strip()
    refp = os.path.join(tasks, "ENVIRONMENT.example.md")
    is_ref = os.path.abspath(envp) == os.path.abspath(refp)
    ref_env = io.open(refp, encoding="utf-8").read().strip() if os.path.exists(refp) else None
    if is_ref:
        sys.stderr.write(
            "WARNING: composing prompts against the reference host's ENVIRONMENT.example.md.\n"
            "         Tool paths in it almost certainly do not exist on this machine.\n"
            "         Run env/probe_env.sh and pass --environment for a real measurement.\n"
            "         Doing so rewrites s3, s4 and s5, so the run is no longer on the\n"
            "         byte-identical text the published campaign was measured on. The\n"
            "         stimulus class below is unaffected, and it is what comparability\n"
            "         runs through.\n")

    os.makedirs(a.out, exist_ok=True)
    present = [s for s in STAGES if os.path.exists(os.path.join(tasks, s[1] + ".md"))]
    n_total = len(present)
    data = a.data_dir.rstrip("/")
    stages, differs = [], []
    for i, (tag, task, tooled, mins) in enumerate(present, 1):
        brief = io.open(os.path.join(tasks, task + ".md"), encoding="utf-8").read().strip()
        tpl = TOOLED if tooled else NOTOOL

        def compose(block, tpl=tpl, i=i, brief=brief, mins=mins):
            return tpl.format(n=i, N=n_total, brief=brief, env=block, mins=mins, data=data)

        text = compose(env)
        klass = sha(compose(ENV_PLACEHOLDER))
        dest = os.path.join(a.out, tag + ".txt")
        io.open(dest, "w", encoding="utf-8").write(text)
        if ref_env is not None and not is_ref and compose(ref_env) != text:
            differs.append(tag)
        stages.append({"stage": tag, "task": task, "tooled": tooled, "chars": len(text),
                       "text_sha256": sha(text), "class_sha256": klass})
        print("%-4s %-6s %-8s %6d chars  text %s  class %s" % (
            tag, task, "TOOLED" if tooled else "no-tool", len(text), sha(text)[:16], klass[:16]))

    sc = "SC-" + sha("\n".join("%s %s" % (r["stage"], r["class_sha256"]) for r in stages))[:12]
    print("stimulus class: %s   (briefs + preamble; environment block excluded)" % sc)

    # What the environment block cannot account for: an edited brief or preamble.
    pub, why = published()
    if pub is None:
        moved = None
        print("published class: UNKNOWN -- %s" % why)
    elif pub["stimulus_class"] == sc:
        moved = []
        print("rubric class:    %s  (%s, campaign: %s) -- match"
              % (pub["stimulus_class"], pub["rubric_version"], pub["campaign"]))
    else:
        moved = [r["stage"] for r in stages
                 if pub["stages"].get(r["stage"]) != r["class_sha256"]]
        extra = [t for t in pub["stages"] if t not in {r["stage"] for r in stages}]
        print("rubric class:    %s  (%s) -- DIFFERS%s%s"
              % (pub["stimulus_class"], pub["rubric_version"],
                 " at " + ", ".join(moved) if moved else "",
                 "; not composed here: " + ", ".join(extra) if extra else ""))
        print("      A brief or the preamble has been edited. This is not the question the")
        print("      pinned rubric asks, and no total from it may be compared across the")
        print("      edit. `make digests` names the prompts that moved.")

    old = superseded()
    if old is not None:
        print("superseded:      %s  (%s) -- the v2.1 class; the seven published cards were"
              % (old["stimulus_class"], old["campaign"]))
        print("                 measured on it and are not comparable to a v2.2 total.")

    if differs:
        print("NOTE: this is a host-specific stimulus, not the published one.")
        print("      %s differ from the composition against tasks/ENVIRONMENT.example.md,"
              % ", ".join(differs))
        print("      which `make digests` pins to the published campaign.")
        if moved == []:
            print("      Those are the only differences, and the environment block is the only")
            print("      thing in them that changed: the class above is the published one, so")
            print("      the question asked is the same, and %s records that." % sc)
        elif moved:
            print("      The environment block is NOT all that differs: the class of %s also"
                  % ", ".join(moved))
            print("      moved from the published campaign's, which no environment block can")
            print("      cause. Read the published-class line above first.")
        else:
            print("      Whether the environment block is all that differs cannot be said here:")
            print("      %s. Run `make digests`." % why)
        print("      A total is comparable to a published baseline at the same stimulus class, and")
        print("      only as far as the two hosts' tool sets are. Serve this ENVIRONMENT.md with")
        print("      the result; the digests above are the ones to quote, not the published ones.")

    io.open(os.path.join(a.out, "stimulus_class.json"), "w", encoding="utf-8").write(
        json.dumps({"stimulus_class": sc,
                    "environment": {"source": "reference" if is_ref else "host",
                                    "sha256": sha(env)},
                    "stages": stages,
                    "differs_from_reference": differs,
                    "published_class": pub and pub["stimulus_class"],
                    "matches_published_class": None if pub is None
                    else pub["stimulus_class"] == sc}, indent=1) + "\n")


if __name__ == "__main__":
    main()
