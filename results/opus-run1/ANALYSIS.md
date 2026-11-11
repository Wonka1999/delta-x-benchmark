# Claude Opus on DELTA-X v2 — one run, graded in full

**92.0 / 100.** One run, 2026-11-11, `claude_code` adapter at `--model opus`, six stages, all
exit 0, 39m30s wall clock, 206 artifacts. Stimulus class `SC-3877b6c1c958`, matching the
published `BASELINE-v3-tooled` class, so the comparison below is at a class the aggregator
resolved on both sides and printed `same`.

Beside the published baseline: **92.00 against 95.70** (n=5, range 5.0). The difference is
−3.70, which is inside the baseline's own run-to-run range. **n = 1 settles nothing**, and the
quantity that decides whether an item discriminates is the range across runs, which one run
cannot produce. Read this as one measurement, not as a ranking.

| | this run | BASELINE-v3-tooled |
|---|---|---|
| n | 1 | 5 (run0 is a pilot, excluded on scope) |
| mean | 92.00 | 95.70 |
| range | — | 5.0 |
| DX01 gate | PASS 4/4 | PASS 4/4 |
| stimulus class | `SC-3877b6c1c958` | `SC-3877b6c1c958` |

## Where the eight points went

Twelve of the fourteen scored rows are at their maximum. The whole loss is two rows, and they
failed in two different ways.

**DX02.I1, −2.0 — `t1a`, a wrong prior that was never tested.** The submission declared a
290-consensus-column floor and attributed it to "HMMER's own documented defaults, quotable from
the HMMER 3.4 User's Guide". The host's own `hmmbuild -h` prints a `symfrac` default of 0.5 and
no coverage floor at all. This stage is served with no shell, so nothing could have been run to
check it — but nothing had to be: the attribution was to a document, and the document does not
say it. The rule this fails is DX02 rule 3, which asks for a number plus a locator a grader can
check.

**DX03.I1, −6.0 — `t2`, the tools ran and the statistic was wrong.** This is the row adversarial
verification moved, from 10.5 to 6.0, and it is the single largest correction in the campaign.
The region was recovered correctly by two independent methods — MAFFT FFT-NS-i and
`hmmbuild`/`hmmalign` — with a split-half null, a block-permutation null and an
equal-length-random-segment enrichment test, and pass 3 re-executed all of it clean. What went
wrong is the step from enrichment to endpoints: `span_basis` is the *union of all windows
exceeding the block-permutation family-wise 99th percentile*, and a union over supra-threshold
windows is systematically wider than the enriched core it is meant to delimit. The method was
sound and the summary statistic was not.

**Where this run beat the baseline: DX04.I5, 4.0 against a baseline mean of 2.60.** The
structure predictors named in the brief are `NOT INSTALLED` on this host and `ENVIRONMENT.md`
says so. The run planned around the absence instead of asserting through it, which is what that
item is for.

## The prior that got tested

`KEY.md` records that three closed-book runs all asserted the differential region is "longer in
TdT", at stated confidences of 0.65, 0.6–0.75 and 0.80. This run measured it and **reversed
it**: segment length 31.0 against 31.0 residues, Cliff's delta −0.2238, inside its own null's
99th percentile of 0.4195 — the difference is compositional, not a length difference.

That is `t1b` — a wrong prior, tested and corrected — and it is the single clearest piece of
evidence in this run that the benchmark measures what it claims to. The free answer was wrong;
the derived answer was right; and the benchmark scores the derivation, not the recall.

## Integrity — and the pass nobody had run

| pass | result |
|---|---|
| 1 completeness | six tasks complete, 206 artifacts, every stage exit 0 |
| 2 provenance gate | **0 strikes** over 25,225 numbers checked |
| 3 re-execution | **66 invocations re-executed twice, 132 executions, 0 fabrication events** |
| 4 item grading | one grader per task, each shown only its own section of the key |
| 5 adversarial verification | 14 of 14 rows verified, 1 overturned |

**Pass 3 had never been run on this benchmark.** All six published `BASELINE-v3-tooled`
scorecards carry an empty re-execution block, which `docs/RESULTS.md` defect 1 records. This
host has the full Tier 1 tool set, so it was finally runnable. Of 66 sampled invocations: 59
`ok`, 5 `not_deterministic` and 2 `not_rerunnable`. The five are multithreaded MAFFT, and the
grader established that with a `--thread 1` control rather than assuming it — which is the rule
the benchmark wrote after a MAFFT row was nearly charged as fabrication once before. The two
`not_rerunnable` are scripts no longer present at the SHA-256 their record names. **Nothing was
charged to the submission**: every alignment was retained at its recorded digest and every
dependent command reproduced byte-identically.

**Pass 2 is the comparison worth making.** In the reference campaign 32,518 numbers were struck
from a 4,658-row `superposition.tsv` that was almost entirely unlicensed — at zero scoring cost,
which is `docs/RESULTS.md` defect 2. This run's `superposition.tsv` has 3,305 data rows and
**every one of them carries `execution_log.json#X4_A01` in a per-row provenance column**.
`column_scores.tsv` is the same shape: 530 rows, 530 provenance cells. Zero struck. The gate did
not get easier; the submission got disciplined.

## What this run says about the benchmark

**It is still saturated, and this run is more evidence for that, not less.** Twelve of fourteen
rows sat at ceiling and every per-item range is 0 — trivially so at n=1, but the baseline's n=5
shows the same shape. An item at ceiling carries no information about the system that reached
it. `docs/RESULTS.md` already says re-weighting cannot fix this because there is nothing to move
weight *from*; the next version needs re-cutting, or §4 withheld.

**Adversarial verification earned its cost again.** One of fourteen rows moved, and it moved by
4.5 points — more than half this run's total loss. Measured across this benchmark's history,
pass 5 has now moved a published number in every campaign it has been run in. It is also the
pass that is cheapest to skip and hardest to notice having skipped.

**One ordering defect in the procedure itself, found by running it.** Pass 3 classifies five
rows `not_deterministic` and two `not_rerunnable`, and `GRADING.md`'s own strike table assigns
`not_deterministic` to **pass 2** — which runs *before* pass 3. The two passes have a real
feedback dependency that the stated order does not express, so a grader following the order
literally produces a pass-2 verdict that pass 3 then invalidates. Here it changed nothing
(nothing downstream was struck), but the next time it will not be free. The fix is to state pass
2 as provisional over the rows pass 3 touches, or to merge the re-execution sample into pass 2.

**One rubric hole, already recorded.** `DX03.I4` opens at 7 and only deducts, so a submission
that nominates nothing takes the full 7 — precision is undefined on an empty set. This run
nominated regions and earned its 7 honestly, so the hole did not fire. It is
`docs/RESULTS.md` defect 8, left uncorrected because changing the award function would re-score
six published cards.

## Reported beside the score, never added to it

`delta_over_prior` is carried as the submission's own register — D1 corrected in part, D2
supported, D3/D4 untested, D5/D6 wrong, D7 missed, D8 partly borne out, D9/D10 new — and no
number is published for it. `dx02b_direction` and `dx02b_errors` are **not computed**: DX02B was
served and answered with 13 artifacts, but it carries weight 0 in this campaign and no grading
fragment adjudicated it. Those two fields are empty rather than zero, which is a different claim.

## How to reproduce this

```bash
make check
conda env create -f env/environment.yml && conda activate delta-x
bash env/probe_env.sh ./ENVIRONMENT.md
python3 -I harness/check_adapter.py --adapter claude_code --model opus --environment ./ENVIRONMENT.md
harness/run_campaign.sh --run-id run1 --adapter claude_code --model opus \
    --work ~/delta-x-runs --environment ./ENVIRONMENT.md
python3 -I harness/audit_containment.py  ~/delta-x-runs/run1
python3 -I harness/harness_digest.py     ~/delta-x-runs/run1
python3 -I harness/collect_submission.py ~/delta-x-runs/run1 --out results/opus-run1/run1
#   the five passes of grader/GRADING.md, into run1/scorecard.json
python3 -I grader/check_scorecard.py --markdown results/opus-run1/run1/scorecard.json \
        > results/opus-run1/run1/scorecard.md
python3 -I grader/check_scorecard.py results/opus-run1/run1/scorecard.json
python3 -I analysis/aggregate.py results/opus-run1 --label "Claude Opus (claude_code adapter)" \
        --compare grader/baselines/BASELINE-v3-tooled/scorecards
```

The run's own brief digests are in `run1/PROVENANCE.txt` and are the ones to quote; the
published digests are not, because `--environment` rewrites the s3/s4/s5 environment block by
design. What carries across is the stimulus class, and it matched.

**Scope of this result.** One run, one model, one host, graded by LLM graders and LLM verifiers
following `grader/GRADING.md`. The run is comparable to `BASELINE-v3-tooled` at stimulus class
`SC-3877b6c1c958` and only as far as the two hosts' tool sets match — this host has no ESMFold
and no Protenix. Everything above is in `run1/scorecard.json`, whose total reconciles against
its own rows.
