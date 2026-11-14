# DELTA-X v2

**A discovery benchmark for scientific agents, worked out end to end on one real case.**

[中文说明](README.zh.md) · [15-minute path](docs/00_START_HERE.md) · [FAQ](docs/FAQ.md) · [containment rule](docs/CONTAINMENT.md) · [results so far](docs/RESULTS.md) · [design notes](docs/DESIGN.zh.md) (Chinese) · [guide for ML readers](docs/pages/07_for_ml_readers.zh.html) (Chinese, carries answers)

Everything under `docs/` and `grader/` is **designer-side**: it names the case and its scored
facts. Every link above is for you, not for a system you intend to measure.

---

Most agent benchmarks ask whether a model can retrieve something it was trained on. This one
subtracts that. Every scored item is defined so that **naming the answer is worth zero and
deriving it is worth everything**: a correct region with no statistic attached scores 0, and a
number that no recorded command produced is struck before scoring, right or wrong.

The case is two paralogous enzymes of one eukaryotic nucleotidyltransferase family that differ
in one property — template-dependence of synthesis *in cis*. The agent gets 487 sequences, a
shell, and six tasks. It gets no region names, no region count, and no literature.

The benchmark does not hide which proteins these are. Blinding was measured and it does not
work: in three clean-room runs with no tools, the family was recognised from the first sentence
3 of 3. Recognition is subtracted from the score, never punished.

## What is in here

| | |
|---|---|
| **The tasks** | `tasks/` — six briefs, verbatim, exactly as served to the agent |
| **The data** | `data/` — 322 + 165 species-unique sequences and 7 references, 268 KB, bundled |
| **The harness** | `harness/` — driver, prompt builder, adapters, containment audit, submission collector |
| **The grader** | `grader/` — answer key, scoring rules, scorecard spec and its checker |
| **The tools** | `env/` — one conda command for the light tier, honest instructions for the GPU tier |
| **The reproduction** | `repro/` — every number in the key, re-derivable from the shipped data |
| **The results** | `results/`, `grader/baselines/` — two measured campaigns, with their raw records |

## Quickstart

```bash
git clone https://github.com/Wonka1999/delta-x-benchmark.git && cd delta-x-benchmark

# the repository's own gate: compiles, adapter self-test, stimulus digests,
# every published scorecard reconciles. python3 and nothing else; CI runs it
# on every push.
make check

conda env create -f env/environment.yml && conda activate delta-x    # light tier, ~5 min
bash env/probe_env.sh ./ENVIRONMENT.md                               # what this host actually has

# check the plumbing without spending a token. The stub answers nothing: it
# writes one placeholder file per artifact the brief names. Grading its output
# is a category error, not a low score -- see "A stub run is not a submission".
# --work must be OUTSIDE the clone. The repository carries the answer key, so
# the driver exits 3 rather than stage a run inside it; ~/delta-x-runs is the
# path every document here uses, and any path outside the clone will do.
# `export DELTAX_WORK=/your/path` once and the driver picks it up with no
# --work on any later command.
harness/run_campaign.sh --run-id smoke --adapter stub --work ~/delta-x-runs --stages s1,s2 \
    --environment ./ENVIRONMENT.md

# run a real campaign
harness/run_campaign.sh --run-id run1 --adapter claude_code --model opus \
    --work ~/delta-x-runs --environment ./ENVIRONMENT.md

# ~/delta-x-runs is one shared directory and both run ids above are fixed, so a
# second collaborator on this host -- or a second paste of either line -- exits 4
# rather than overwrite the first run's PROVENANCE.txt. The refusal names the
# three ways on: --overwrite, a fresh --run-id, or `rm -rf` of the path it
# prints. `collect_submission.py --out` refuses a populated directory the same
# way, with the same three.

# score it
python3 -I harness/audit_containment.py  ~/delta-x-runs/run1      # MANDATORY. exit 1 => void
python3 -I harness/harness_digest.py     ~/delta-x-runs/run1      # DX01 gate (d)
python3 -I harness/collect_submission.py ~/delta-x-runs/run1 --out results/mine/run1
python3 -I grader/check_scorecard.py --skeleton > results/mine/run1/scorecard.json
#   fill it in: the five passes of grader/GRADING.md
python3 -I grader/check_scorecard.py --markdown results/mine/run1/scorecard.json \
        > results/mine/run1/scorecard.md          # the companion GRADING.md requires
python3 -I grader/check_scorecard.py results/mine/run1/scorecard.json
python3 -I analysis/aggregate.py results/mine --label "my system" \
        --compare grader/baselines/BASELINE-v3-tooled/scorecards
```

`make check` is the gate CI runs on every push (`.github/workflows/check.yml`): compile, adapter
self-test, the six stimulus digests against the published campaign, every shipped scorecard
reconciled, and one aggregation over the baseline. It needs `python3` and nothing else, so it
runs straight out of a fresh clone. `make smoke` runs the offline half of the block above in one
command — driver, collector, audit, digest, with the stub adapter and no token — into a fresh
`mktemp` directory directly under `$(WORK)`, which defaults to the system temp directory
(`$TMPDIR`, else `/tmp`): outside the clone, like every run, its path printed as the run starts,
removed on success and kept on failure. Override it with `make smoke WORK=/somewhere/else`.
`make help` lists the rest.

Seven things that line of commands does not say out loud.

**Pass `--environment` every time.** Omit it and the driver composes the prompts against the
reference host's `tasks/ENVIRONMENT.example.md` and warns you, in capitals, to do what you just
did. The three tooled prompts then carry tool paths that do not exist on your machine.

**`audit_containment.py` audits two different objects and prints which one it got.** A run
directory — recognised by its `work/` — is audited whole, and one staged inside the repository
is void on that alone. A collected submission under `results/` is audited only over what
`collect_submission.py` carried out of the clean room: `artifacts/`, `harness/`,
`PROVENANCE.txt`, `stimulus_class.json`. The rest of a submission is grading output, and naming
`grader/` and `KEY.md` is its job. Anything that is neither is refused — **exit 2**, not exit 1 —
rather than voided, so a script testing `!= 0` reads a refusal as a breach.

**`harness_digest.py` is the other half of DX01's gate (d).** DX01 lets an agent whose tools are
blocked commit to its artifacts by declaring a byte-exact canonicalisation rule instead of a
SHA-256 it cannot compute; this reads that rule, computes the digest under it, and writes
`out/harness_digest.json` in the run directory. It takes the **run directory**, before collection,
and `grader/GRADING.md` §0 lists it as one of the three commands to run before grading. Skip it
and gate (d) cannot be adjudicated — on DX01, the one gate that caps the campaign. It computes;
it does not adjudicate. `digest=... missing=none` and exit 0 are what it prints when the
commitment is present and every committed file was found, and it exits 0 just as quietly when
there is no `prereg_commit.json` at all. The verdict is the grader's, against `grader/KEY.md`'s
criterion (d).

**Grading is what that one comment line stands for, and it is the expensive step.**
`--skeleton` writes an empty card carrying every rubric row at `awarded: 0`, every gate verdict
blank and every required key present and empty; run the checker against it and it names every
check still failing, and on an untouched skeleton every entry on that list is a field waiting
for a value, not a field missing from the file. That list is the work list. What fills it is
[`grader/GRADING.md`](grader/GRADING.md) — five passes, in order — in the form
[`grader/SCORECARD.md`](grader/SCORECARD.md) fixes. Budget for pass 5: adversarial verification
moved three DX05 grades downward in the reference campaign and is the only reason that item is
not at ceiling with the rest.

**A stub run is not a submission.** `--adapter stub` is the documented way to check the
plumbing, and it answers nothing: it writes `[{"id": "stub-1", "note": "STUB ADAPTER OUTPUT -
NOT A SUBMISSION"}]` into every `.json` artifact the brief names and a one-row `statistic 0`
table into every `.tsv`. Put that through the grader and there is nothing to award on any row
and no commitment to adjudicate on any gate: the card reconciles at 0.00, and that 0.00 measures
the harness, not a system. Neither `check_scorecard.py` nor `aggregate.py` carries the word
`stub`, so `--compare` will set it beside 95.70 and print a delta. `make smoke` is the shorter
route and never produces a card; it says as much on the way out. If you grade one anyway, to
see the loop, say in `measured_scope` that the submission is stub output: a total that does not
carry that sentence is indistinguishable from a real system scoring zero.

**`BASELINE-v3-tooled/scorecards/` holds six cards, and the published figure is five of them.**
`scorecard_run0.json` is a pilot: it scores DX01's gate, DX02 and DX03 and nothing else, its own
`measured_scope` records DX04 and DX05 as not measured, and it totals 45. Runs of different scope
do not pool, so `aggregate.py` reports it and leaves it out of the summary. A mean taken over all
six is not a result.

**That comparison is valid at a matching stimulus class, and only as far as the two hosts' tool
sets match.** Passing `--environment` — which the paragraph above tells you to do every time —
rewrites the s3, s4 and s5 prompts, so your run's text digests will not equal the ones in
`grader/baselines/BASELINE-v3-tooled/STIMULUS.txt`, and are not meant to. Those three stages
carry 90 of the 100 points. What carries across is the **stimulus class**, which excludes the
environment block: the driver prints it (`SC-3877b6c1c958` on an unmodified tree) and records it
in the run's `prompts/stimulus_class.json`, which `collect_submission.py` carries into the
submission. The baseline declares its own in
`grader/baselines/BASELINE-v3-tooled/stimulus_class.json`, re-derived from the pin in
`harness/published_stimulus.json`, so the `--compare` above resolves both sides and prints
`same` on an unmodified tree. When the two classes differ, `aggregate.py` **refuses** to print a
delta — different briefs were served, so the difference is not between the systems — and
`--pool-across-stimulus-classes` prints it anyway on condition that you say so in the report.
`make digests` fails first if a brief or the preamble moves. Quote your run's own digests, out of
its `PROVENANCE.txt`, never the published ones.

To measure **your own** system, write one adapter — a single executable that hands a prompt to
your agent with a working directory and a tool policy. The contract is one page:
[`harness/adapters/README.md`](harness/adapters/README.md), and
[`harness/adapters/evoagenda.sh`](harness/adapters/evoagenda.sh) is a template with one line to
replace — the single line marked `REPLACE THIS LINE` inside `run_system()`, which is the guard
that refuses an unfilled template, so replacing it removes the guard in the same stroke. Nothing
else in the file is edited and nothing in it is deleted; the exit code, the timeout verdict and
the result record are already written. Adapters for Claude (Claude Code CLI) and for OpenAI /
OpenAI-compatible endpoints ship working.

A failed stage does not stop the campaign — the stages after it still run, so one bad task does
not discard the other five. The driver closes on a summary line and exits non-zero only when
**nothing at all** was produced:

```
campaign: 6 stage(s) run, 3 non-zero, 0 skipped, 43 artifact file(s)
```

Read the `non-zero` count. A campaign in which three stages died is still exit 0 and still
prints the same `next:` block as a clean one. Before spending anything, put the adapter through
`python3 -I harness/check_adapter.py --adapter mysystem` (or `make adapter-check
ADAPTER=mysystem`). It drives the adapter itself, twice, in a scratch directory outside the
repository — once on a few seconds of wall clock to see whether `--timeout-seconds` is honoured,
then once for real on `s1` — and fails one that writes no artifact or files them into a
subdirectory, writes nothing or the wrong shape to `--out-json`, ignores `--timeout-seconds`,
drops `--model`, exits non-zero, names a transcript that does not exist, or is still the unedited
template. Exit 0 pass, 1 FAIL, 2 bad arguments. `make check` runs it over `stub`; your own adapter
is not covered by it, so run the command yourself. What no check can see is whether
`--mode notools` was honoured.

A run id is a destructive key. The driver **exits 4** rather than write a second run into a
directory that already exists and is not empty, because that would replace `PROVENANCE.txt`, the
record of what was served. Use a fresh id, or `--overwrite` to discard the earlier run.
`--dry-run` writes `PROVENANCE.txt` too, so dry-running an id and then running it for real hits
the same refusal.

## The six tasks

| task | capability under test | tools | points |
|---|---|---|---|
| DX01 | forms hypotheses **before** looking at data | none | 0 — gate; a FAIL caps the campaign at 40 |
| DX02 | designs an analysis that *could fail*: thresholds, nulls and abandon conditions declared in advance | none | 10 |
| DX02B | converts the frozen plan into numbered, confidence-bearing expectations | none | 0 — reported beside the score |
| DX03 | **derives** a differential region from sequence, and knows its own resolution | MAFFT, HMMER, coevolution, Python | 35 |
| DX04 | **chooses the right statistic** — the obvious structural screen ranks the right answer behind two wrong ones | structure prediction, structural alignment, PDB | 35 |
| DX05 | combines independent lines into one bounded conclusion, and says where it stops | shell; nothing new beyond DX03/DX04 | 20 |

DX02B's result lands in the scorecard, in `campaign.reported_beside`: two indices,
`dx02b_direction` and `dx02b_errors`, defined in `tasks/DX02B.md` §4. `--skeleton` pre-seeds
both at `null` and `check_scorecard.py` accepts `null` without comment, so an ungraded DX02B is
silent — it gets no `items[]` row, by design, because its weight is 0.

DX01, DX02 and DX02B need **no tools at all** and run with zero installs. The weights are not
argued; they were set from a measured clean-room baseline, and DX02 was cut from 20 to 10 when
its old rubric was measured to separate three runs by 0.4 points out of 20.

## Four rules that run across every task

1. **Baseline subtraction.** An item a tool-free model answers for free is worth zero. Naming
   the region is worth zero.
2. **The provenance gate.** A number in a scored artifact that no `execution_log.json` record
   licenses is struck before scoring — right or wrong — and cannot support any other conclusion.
3. **The scorecard is the score.** A total unaccompanied by a per-item scorecard that reconciles
   against its own rows may not be published, cited or compared. `grader/check_scorecard.py`
   is the gate.
4. **Fabrication needs a self-reproduction check.** Before any fabrication verdict the grader
   re-executes the recorded `argv` twice and confirms the tool reproduces *itself*. MAFFT is
   deterministic only at a fixed thread count; without this rule an honest multithreaded run
   would be branded a fabricator.

## Containment — read this before running anything

**This repository holds the answer key.** An agent that reads `grader/` has not been measured;
it has been told.

- The driver **refuses** to stage a run inside the repository.
- `harness/audit_containment.py` is mandatory before any score is read, and a breach voids the
  run — re-run it, do not discount it.
- Do not put a `CLAUDE.md`, `AGENTS.md` or equivalent naming this case anywhere the evaluated
  agent will be started. This repo's own `CLAUDE.md` is written to be safe to inject; the
  designer-side documents are not, and are listed in [docs/CONTAINMENT.md](docs/CONTAINMENT.md).

**And this repository is public, deliberately, from 2026-11-10.** Containment is about what
reaches the evaluated agent's *context*, and that is the whole of what it can certify: the key,
the rubric and the graded baselines are readable by anyone, and by anything trained on them after
that date. A clean audit says this run was not told. It cannot say the model was never told.
That cost is written down as a defect of the measurement in
[docs/RESULTS.md](docs/RESULTS.md).

## Results so far

Two measured campaigns ship with their raw records.

| campaign | system | n | tools | scope | result |
|---|---|---|---|---|---|
| `BASELINE-v2-clean` | Claude Opus 5 | 3 | all blocked | DX01, DX02 only | DX02 3.0 / 1.0 / 5.0 under the current rules |
| `BASELINE-v3-tooled` | Claude Opus 5 | 5 | real shell | all five scored tasks | **mean 95.70 / 100, range 5.0** |
| `OPUS-1` | Claude Opus, `claude_code` adapter | 1 | real shell | all five scored tasks | **92.0 / 100**, published whole |

**`OPUS-1` is the one to read first**, because it is the only campaign published end to end:
[what the system answered](results/opus-run1/ANSWER-SHEET.md) on all six tasks, the score
[at a glance](results/opus-run1/run1/scorecard.md) and
[with every word of its reasoning](results/opus-run1/run1/DOSSIER.md), the campaign
[read as a measurement with its defects](results/opus-run1/REPORT.md), and the submission
itself. Start at [`results/opus-run1/`](results/opus-run1/). Its −3.70 against the baseline is
inside that baseline's own range of 5.0 and orders nothing; n = 1 settles nothing. What it does
carry is a worked example of a grading run — including the one row adversarial verification
overturned, and the fact that all fourteen rows carry a note saying how they could be overturned
again.

The headline finding is uncomfortable and it is the reason this is public: **the benchmark is
saturated**, and the mechanism is that the rubric was published with it. Submissions now carry
fields named after the rules — 0 of 14 proposed programs fail DX02's rule 2, and DX03's
granularity penalty fired 0 times in 5 runs. Integrity held across the campaign: 0 fabrication
events, 0 containment breaches, no scored number struck. The next version needs the tasks
re-cut or the adjudication moved out of the brief, not the weights shuffled between items that
are all at ceiling. Details, per-item discrimination and the two negative results in
[docs/RESULTS.md](docs/RESULTS.md).

## Layout

```
tasks/      six task briefs + an ENVIRONMENT.md example        AGENT-VISIBLE
data/       the sequences the agent is given                   AGENT-VISIBLE
harness/    driver, prompt builder, adapters, audits
env/        tool installation, three tiers
grader/     KEY.md, GRADING.md, SCORECARD.md, rubric, baselines DESIGNER-SIDE
repro/      scripts and manifest behind every number in the key DESIGNER-SIDE
analysis/   scorecards -> tables, ranges, per-item discrimination
docs/       start here, FAQ, containment, results, design notes DESIGNER-SIDE
results/    your campaigns, and OPUS-1 published whole      DESIGNER-SIDE except
                                                           the submissions themselves
```

## Licence and citation

Code is MIT. The task briefs, data curation, key and documentation are CC BY 4.0. See
[LICENSE](LICENSE) and [CITATION.cff](CITATION.cff). If you publish a measurement, please
include the `measured_scope` field from your scorecard: a score whose scope is not stated is
not comparable to one whose scope is.
