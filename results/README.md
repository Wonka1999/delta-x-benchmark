# Results

One directory per campaign, one subdirectory per run. `collect_submission.py --out
results/<campaign>/<run-id>` builds the run subdirectory and everything in it that is not
yours to write, so there is nothing to create by hand and nothing to copy first.

```
results/
  <campaign>/
    REPORT.md                 filled from analysis/REPORT_TEMPLATE.md
    ANSWER-SHEET.md           optional: what the system answered, rendered to be read
    aggregate.md              analysis/aggregate.py --out-md
    aggregate.csv             analysis/aggregate.py --out-csv
    run1/
      PROVENANCE.txt          what was actually served: brief, prompt and data digests
      SUBMISSION.md           completeness index, written by collect_submission.py
      completeness.json
      MANIFEST.sha256
      artifacts/              the submission itself, exactly as the run produced it
      harness/                adapter result records and stage logs
      scorecard.json          the score. Without this there is no score.
      scorecard.md            the human-readable companion
      DOSSIER.md              the same card with nothing clipped
    run2/ ...
```

A campaign is at least five runs. One run settles nothing: the quantity that decides whether an
item measures anything is the **range across runs**.

`scorecard.json` is where DX02B lands too, even though it has no rubric row: its two indices,
`dx02b_direction` and `dx02b_errors`, sit in `campaign.reported_beside`, reported next to the
total and never added to it. `--skeleton` pre-seeds both at `null` and the checker accepts
`null` silently, so an ungraded DX02B is indistinguishable from one graded to null unless
`measured_scope` says which.

The run directories these are collected from live together under one shared `--work` path —
`~/delta-x-runs` in every document here. A run id already used there is refused with **exit 4**
rather than overwritten, and so is a populated `collect_submission.py --out`. Both refusals name
the same three ways on: `--overwrite`, a fresh id or `--out`, or `rm -rf` of the path printed.

## Keep the raw records

`artifacts/` is not optional. A score whose submission is not retained cannot be re-checked, and
in this benchmark's history re-checking overturned 2 of 3 grades on two separate occasions — in
one round every correction ran downward, in the other every correction ran upward. A number with
nothing behind it is not a result.

## Before you publish a campaign

```bash
campaign=mine     # the only thing to substitute; the rest pastes as it stands

python3 -I harness/audit_containment.py ~/delta-x-runs/run*     # all clean, or the runs are void
for f in results/$campaign/run*/scorecard.json; do python3 -I grader/check_scorecard.py "$f"; done
python3 -I analysis/aggregate.py results/$campaign --label "$campaign" \
        --out-md results/$campaign/aggregate.md --out-csv results/$campaign/aggregate.csv \
        --compare grader/baselines/BASELINE-v3-tooled/scorecards
```

`aggregate.py` exits 1 if any scorecard fails its own reconciliation, so it works as a gate.

Four things that block is relying on.

The audit's argument is the **run directories**, not this tree. Point it at
`results/<campaign>/<run>` and it audits that instead, in its submission mode: only the material
`collect_submission.py` carried out of the clean room — `artifacts/`, `harness/`,
`PROVENANCE.txt` and `stimulus_class.json` — and it prints `[submission, agent material only]`
so the verdict's scope is on the record. The grading output in the same directory is **not**
scanned: `SUBMISSION.md` names `grader/GRADING.md` and every scorecard row carries a `key_cite`
into `KEY.md`, both by requirement, so reading them as agent evidence would void every correctly
graded submission. A submission sitting inside this repository is correct and is not a breach;
a run directory inside it is. Exit status is 0 clean, 1 void, 2 nothing audited — a script
testing `!= 0` reads a refusal as a breach. Still audit the run directory: it is the object that
carries the transcripts, and it is where a breach is visible.

`--compare` points at six scorecards and summarises five. `scorecard_run0.json` is a pilot whose
own `measured_scope` records DX04 and DX05 as not measured; `aggregate.py` names it and leaves it
out of the campaign summary, because a different scope is a different measurement and not a lower
score. The published `BASELINE-v3-tooled` figure is the five: mean 95.70 / 100, range 5.0.

The comparison holds at a **matching stimulus class** and only as far as the two hosts' tool sets
match. Your runs served your own `ENVIRONMENT.md`, so their s3, s4 and s5 text digests differ
from the published ones by construction — and those three stages carry 90 of the 100 points.
The class excludes the environment block and is the thing to match: the driver prints it,
`prompts/stimulus_class.json` records it, and `collect_submission.py` carries that file into each
run directory here. The published campaign's class is pinned in
`harness/published_stimulus.json`. Quote your own digests out of `PROVENANCE.txt`, not the
published campaign's.

The campaign slot is spelled `<campaign>` wherever it is a placeholder, and the worked examples
throughout this repository — and the driver's own `next:` block — fill it with `mine`.

Then fill `analysis/REPORT_TEMPLATE.md`. The section it will not let you skip is **what was not
measured** — it maps to the scorecard's `measured_scope`, and a score whose scope is not stated
is not comparable to one whose is.

## Two companions beside the card

`check_scorecard.py` renders the card two ways and neither is written by hand:

```bash
python3 -I grader/check_scorecard.py --markdown results/$campaign/run1/scorecard.json \
        > results/$campaign/run1/scorecard.md      # the compact companion, required
python3 -I grader/check_scorecard.py --dossier  results/$campaign/run1/scorecard.json \
        > results/$campaign/run1/DOSSIER.md        # the same card, nothing clipped
```

`scorecard.md` bounds every table cell, which is what makes it readable at a glance and what
makes it lossy: a pass-5 re-derivation runs to two thousand characters and reaches a cell as two
hundred and an ellipsis. `DOSSIER.md` is the same card as sections rather than rows, with no
field clipped and none dropped — both free-text passes, every gate's reasoning, every
adjudication rule, every `borderline` note, every strike and every re-execution result. It is
required of a **published** campaign and not of a working card, because it can be regenerated
from the JSON at any time. `grader/SCORECARD.md` §"The unclipped companion" is the specification.

Both are designer-side, and the dossier is the most dangerous file in a results directory: it
quotes the key at length and in plain prose.

## Published campaigns

The two reference campaigns live under `grader/baselines/` rather than here, because they carry
graded records that quote the key. **`opus-run1/` is the exception, and it is the worked
example**: one campaign kept whole in this directory — submission, score, dossier, campaign
report, and an `ANSWER-SHEET.md` rendering what the system answered on all six tasks. Read it
before publishing your own.

Two multi-system sets are published here:

- **[`v22-ranking/`](v22-ranking/)** — three systems, one run each, 2026-12-01. Kept because what
  it measured was real; **its ranking is withdrawn**, and the next entry is why.
- **[`v23-stability/`](v23-stability/)** — the same three systems, three runs each, with every
  system's answers, harness records and deterministic score. The nine runs put all three
  within-system ranges above this instrument's 6.0 floor and **reverse the top two places** of
  the set above. Start at its [`README.md`](v23-stability/README.md) and
  [`scores.md`](v23-stability/scores.md).

The summary is in [`docs/RESULTS.md`](../docs/RESULTS.md).
