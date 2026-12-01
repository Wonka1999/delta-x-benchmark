# Start here

**CONTAINMENT.** Everything under `docs/` is designer-side. It names the case and some of its
scored facts. Do not place it, or any part of it, in the context of a system being evaluated.

Three paths. Pick one.

---

## A. "I want to see what this is" — 15 minutes

Items 1 and 3 are designer-side and name scored facts; item 2 is a task brief and is
agent-visible by design. Read all three yourself, not through a system you intend to measure.

1. [`docs/RESULTS.md`](RESULTS.md) — what has actually been measured, and what the measurement
   says is wrong with the benchmark. English.
2. [`tasks/DX03.md`](../tasks/DX03.md) — one real task brief, start to finish. It is five pages
   and it is the fastest way to see what "derive it, do not name it" means in practice. English,
   and the only item here that is agent-visible by design.
3. [`docs/pages/07_for_ml_readers.zh.html`](pages/07_for_ml_readers.zh.html) — **Chinese**, and
   the longest of the three. Open it in a browser. One section per scored task, plus the
   zero-weight, report-only DX02B (`tasks/DX02B.md`), whose result is reported beside a campaign
   score and never added to it. Three levels of depth behind a button (plain / standard /
   detailed), defaulting to plain. Written for an ML audience with no biology. If you do not read
   Chinese, 1 and 2 are the whole path.

## B. "I want to run my system against it" — half a day, then compute time

```bash
# 1. tools. DX01/DX02/DX02B need none and DX05 adds nothing; DX03 needs the light
#    tier; DX04 wants a GPU. That is 65 of the 100 points without one.
conda env create -f env/environment.yml && conda activate delta-x
bash env/probe_env.sh ./ENVIRONMENT.md       # writes what THIS host really has

# 2. the repo's own gate, then the plumbing, free. --environment is not optional:
#    without it the prompts are composed against the reference host, not yours.
#    --work must be OUTSIDE this clone, here and in every command below -- that
#    is a constraint, not a style: the repository carries the answer key, so the
#    driver exits 3 rather than stage a run inside it. ~/delta-x-runs is the path
#    every document here uses; any path outside the clone will do, and `make
#    smoke` mktemps its own scratch under the system temp directory for the
#    same reason (override it with WORK=, never inside this tree).
#    `export DELTAX_WORK=/your/path` once and the driver takes it with no --work
#    on any later command -- DELTAX_WORK is read by run_campaign.sh alone.
#    That one path is shared by everyone on the host, and the run ids below are
#    fixed, so a second collaborator -- or a second paste -- exits 4 rather than
#    overwrite the first run's PROVENANCE.txt. The refusal names the three ways
#    on: --overwrite, a fresh --run-id, or `rm -rf` of the path it prints.
#    The stub answers nothing: it writes one placeholder per artifact the brief
#    names. It exercises the plumbing and is not a submission; grading its output
#    is a category error, not a low score.
make check
harness/run_campaign.sh --run-id smoke --adapter stub --work ~/delta-x-runs --stages s1,s2 \
    --environment ./ENVIRONMENT.md
#    a fresh --out every time -- hence the timestamp. A populated --out is
#    refused with exit 4 rather than merged, because a merged submission
#    reports artifacts this run never produced; --overwrite discards instead.
python3 -I harness/collect_submission.py ~/delta-x-runs/smoke --out /tmp/smoke-sub-$(date +%s)

# 3. your adapter. One executable, one page of contract.
cp harness/adapters/evoagenda.sh harness/adapters/mysystem.sh
$EDITOR harness/adapters/mysystem.sh   # <- the block stops here. Inside run_system(),
                                       #    replace the single line marked REPLACE THIS
                                       #    LINE. It is the guard that refuses an unfilled
                                       #    template, so replacing it removes the guard too.
python3 -I harness/check_adapter.py --adapter mysystem   # the acceptance gate
harness/run_campaign.sh --run-id t1 --adapter mysystem --work ~/delta-x-runs --stages s1 \
    --environment ./ENVIRONMENT.md

# 4. the real thing, n>=5 runs. One run settles nothing: the quantity that
#    decides whether an item discriminates is the RANGE across runs.
for i in 1 2 3 4 5; do
  harness/run_campaign.sh --run-id run$i --adapter mysystem \
      --work ~/delta-x-runs --environment ./ENVIRONMENT.md
done
```

Step 3 is the one step on this page that is not a paste-and-go sequence, and the block marks
where: `$EDITOR` is the stop. Run the gate before that edit and it fails on the template itself —
`is still the unedited template`, naming the marker's line — rather than reporting five artifacts
the guard never got far enough to write.

Step 3's `check_adapter.py` is the gate, and it is not decoration. Counting files in
`artifacts/s1` is not enough. It drives the adapter itself, twice, in a scratch directory outside
this repository — once on a short wall clock to see whether `--timeout-seconds` is honoured, then
once for real on `s1` — and it fails an adapter that writes no artifact or files them into a
subdirectory, writes nothing or the wrong shape to `--out-json`, ignores `--timeout-seconds`,
drops `--model`, exits non-zero, names a transcript that does not exist, or is still the unedited
template. Exit 0 pass, 1 FAIL, 2 bad arguments. `make adapter-check ADAPTER=mysystem` is the same
check, and `make check` runs it over `stub` — not over yours, so run it yourself. The one thing it
cannot check is whether `--mode notools` was honoured; nothing in the harness can.

A failed stage does not stop the campaign, because one bad task must not discard the other five,
so the driver exits non-zero only when the whole campaign produced nothing. Its closing summary —
`campaign: 6 stage(s) run, 3 non-zero, 0 skipped, 43 artifact file(s)` — is where a half-dead run
shows up, and a half-dead run is still exit 0. The artifacts are the signal.

A run id is a destructive key and the driver now enforces it: `--run-id run1` into a directory
that already exists and is not empty **exits 4** rather than overwriting `PROVENANCE.txt`. Use a
fresh id, or `--overwrite` to discard the earlier run. `--dry-run` writes `PROVENANCE.txt` too,
so dry-running an id and then running it for real hits the same refusal.

Read [`harness/adapters/README.md`](../harness/adapters/README.md) before writing the adapter —
the four things people get wrong are listed there, and three of them silently change what is
being measured rather than failing.

## C. "I want to grade a submission" — read two files

1. [`grader/GRADING.md`](../grader/GRADING.md) — the five-pass procedure, in order.
2. [`grader/SCORECARD.md`](../grader/SCORECARD.md) — the form the output must take.

Then:

```bash
python3 -I harness/audit_containment.py  ~/delta-x-runs/run1    # exit 1 => VOID, re-run it
python3 -I harness/prereg_seal.py        ~/delta-x-runs/run1 --seal   # at DX01 close
python3 -I harness/prereg_seal.py        ~/delta-x-runs/run1 --close  # DX01 gate (d)
python3 -I harness/collect_submission.py ~/delta-x-runs/run1 --out results/mine/run1
python3 -I grader/autoscore.py results/mine/run1 \
        --seal ~/delta-x-runs/run1/out/prereg_seal_close.json \
        > results/mine/run1/fragment.json                        # 89 of the 100 points
#  STOP HERE if the fragment says "comparable": false. It names the stages that
#  produced no answer -- killed mid-run, never attempted, or ended in a way the
#  checker cannot read -- and every row defined on them comes back undetermined,
#  not zero. Such a campaign has no total: its computed_item_sum is the sum of the
#  rows that ran. Re-run it, or report it as the partial run it is. This is the
#  single most common way a long campaign produces a number that looks fine and
#  measures the infrastructure instead of the system.
python3 -I grader/merge_fragment.py results/mine/run1/fragment.json \
        --out results/mine/run1/scorecard.json   # builds the card; no transcription by hand
#  the eleven matched and judged points arrive as awarded: null and stay null until
#  a grader fills them: the five passes of grader/GRADING.md, in order.
#  check_scorecard.py prints UNGRADED on the merged card until those passes are
#  done -- the nulls, the DX01.d gate cite and pass 5's verdicts. That refusal is
#  the tool working, not the pipeline failing: 89 points are arithmetic and the
#  other 11 are not, and the card says which is which rather than guessing.
python3 -I grader/check_scorecard.py --markdown results/mine/run1/scorecard.json \
        > results/mine/run1/scorecard.md       # the companion GRADING.md requires
python3 -I grader/check_scorecard.py results/mine/run1/scorecard.json
python3 -I analysis/aggregate.py results/mine --label mine \
        --compare grader/baselines/BASELINE-v3-tooled/scorecards
```

`prereg_seal.py` is DX01's gate (d), and it replaced `harness_digest.py`. The gate asks whether
the pre-registered artifacts were edited after the evidence arrived, and it now asks that as a
per-file measurement rather than through a derived string whose file order the submission
declared — which is what left a grader adjudicating a serialisation convention. `--seal` at DX01
close writes `out/prereg_seal.json`, `{name, bytes, sha256}` per required artifact; `--close` at
campaign close recomputes into `out/prereg_seal_close.json` with a `verdict` and the `changed[]`,
`missing[]` and `added[]` lists behind it. Both take the **run directory**, before collection,
like the audit above them. The gate PASSes iff `changed` and `missing` are empty; a further
artifact written later is `added`, reported and never a FAIL. Exit 0 the gate passes, 1 it FAILs,
2 a usage error. A `commitment_digest` is still printed for continuity and is reported, never
adjudicated. A declared `digest` of `null` costs nothing; a non-null one that does not match the
bytes is a fabrication event and an immediate FAIL.

`autoscore.py` is new in v2.2 and it scores 89 of the 100 points by arithmetic. It reads the
submission's typed artifacts and `grader/key/answers.json` and writes a **card fragment** —
`gates[]`, `items[]` and the lane subtotals — to standard output, for merging into the skeleton
in rubric order. Every row carries an `award_mode` of `computed` (89 points), `matched` (3) or
`judged` (8), and every computed row carries the comparison it made with both operands. What is
left for a human or an LLM grader is eleven points and anything they overturn by hand.
`python3 -I grader/validate_submission.py <submission>` is a separate program reading the
submission and the schemas and **nothing else** — no key, no answers, no point values — so it is
safe to hand to the system being evaluated, and it names every required field that is absent or
mistyped. The rules themselves live in `grader/score_rules.py` and
`grader/score_rules_dx04_dx05.py`, the type readers in `grader/typed.py`, and the answer index
`grader/key/answers.json` is designer-side like everything else under `grader/`.

The audit here is on the **run directory** — the prompts, transcripts and work tree the driver
left behind — and it runs before collection. Pointed at the collected submission instead it
audits that, over the agent material only, and prints which of the two it got. A submission under
`results/` is inside the repository by design and that is not a breach; a run directory inside it
is. Exit status is 0 clean, 1 void, 2 nothing audited, so a script testing `!= 0` reads a refusal
as a breach.

`results/mine/run1` above is `results/<campaign>/<run-id>`, and `mine` is the campaign name —
the driver's own `next:` block prints it with `# rename 'mine' to your campaign`. It is yours to
choose and nothing derives from it; choose it once, because it is the directory two
collaborators' result trees drift apart in. `results/README.md` is the layout.

Two artifacts have near-identical names in different tasks: **`nominated_regions.json` is
DX03's** and **`region_nominations.json` is DX04's** (`tasks/DX03.md` §3, `tasks/DX04.md` §3,
and the per-task lists in `harness/collect_submission.py`). Cite the wrong one and the checker
passes the card anyway — it checks that a cite is there, never that it points at the right
task's file. The names cannot be fixed by renaming them: each brief is embedded verbatim in the
prompt that was served, so an edit to either moves that stage's digest and the run no longer
compares to the published campaign. The collected submission's `completeness.json` lists the
artifacts per task, and is the check.

DX02B is graded, but not into `items[]`: its weight is 0, so it gets no rubric row. Its two
indices — `dx02b_direction` and `dx02b_errors`, defined in `tasks/DX02B.md` §4 — go in
`campaign.reported_beside`, which `--skeleton` pre-seeds at `null`. The checker accepts `null`
silently, so a DX02B left ungraded leaves no trace; say so in `measured_scope` if you leave it.

`--skeleton` is where the card starts: it writes an empty card with every rubric
row at `awarded: 0`, every gate verdict blank — the empty string, which is not the documented
`UNADJUDICATED` verdict and is rejected as such — and every required key present and empty. Run
the checker against that empty card and it names every check still failing — every one of them a
field waiting for a value rather than a field missing from the file. Everything between there and
a publishable card is `grader/GRADING.md`'s five passes and the deterministic step between 3
and 4 — `autoscore.py` fills 89 of the 100 points, and the remaining eleven are done by hand.
The other mechanical part of the output is the
companion: `--markdown` renders `scorecard.md` from the finished JSON, and the checker warns when
it is not there. `check_scorecard.py` is a gate on the **form**:
it tells you the total reconciles against its own rows and nothing at all about whether the rows
are right.

`--compare` points at six cards and summarises five. `scorecard_run0.json` is a pilot whose
`measured_scope` records DX04 and DX05 as not measured; `aggregate.py` names it and leaves it out,
because a different scope is a different measurement rather than a lower score.

The comparison is valid at a **matching stimulus class**, and only as far as the two hosts' tool
sets match. Serving your own `ENVIRONMENT.md` — which step 2 tells you to do — changes the s3,
s4 and s5 prompt text, so your run's text digests will not equal the published ones and are not
supposed to. The class is what carries across: it excludes the environment block, the driver
prints it (`SC-3877b6c1c958` on an unmodified tree), and it is recorded in the run's
`prompts/stimulus_class.json` and carried into the submission. The baseline declares its own in
`grader/baselines/BASELINE-v3-tooled/stimulus_class.json`, re-derived from the pin in
`harness/published_stimulus.json`, so the `--compare` above resolves both sides and prints `same`
on an unmodified tree. When the two differ `aggregate.py` refuses to print a delta at all, and
`--pool-across-stimulus-classes` prints it on condition that you say so in the report.
Quote your run's own digests, from its `PROVENANCE.txt`, not the published campaign's.

---

## The five things that make this benchmark different

1. **Recognition is subtracted, not punished.** The case is not blinded — blinding was measured
   and it failed, 3 of 3. Instead every item is defined so that knowing the answer is worth
   nothing: a correct span with no statistic attached scores 0.
2. **Numbers must be licensed.** A number no recorded command produced is struck before
   scoring. Honest negatives score; invented positives fail the campaign.
3. **The obvious statistic is wrong.** DX04 is built around a measured trap: screening by
   per-residue deviation ranks two mechanistically irrelevant regions ahead of the right one,
   and the same protein's own two crystals differ by more at that position than the two
   subfamilies do.
4. **Resolution is a scored claim.** The data supports ~10–20 residues and no finer; a
   nomination finer than the submission's own permutation null licenses is deducted.
5. **The score is a list, not a number.** A total that is not accompanied by a reconciling
   per-item scorecard may not be published.

## A warning about the published rubric

This repository publishes the scoring rules **with** the tasks. The reference campaign measured
what that does: submissions came back carrying fields named after the rules, DX02's rule 2 went
from being the entire source of discrimination to failing 0 of 14 times, and the benchmark
saturated at a mean of 95.7/100 — a v2.1 measurement, and not directly comparable to a v2.2 total.

If you want a measurement that discriminates, **do not hand your system `grader/`, and consider
whether the §4 blocks in `tasks/` should be withheld too.** Section 4 of each brief is the
rubric. It ships inside the task because the task was designed to be answerable in good faith —
not because publishing it is free. [`docs/RESULTS.md`](RESULTS.md) has the numbers.
