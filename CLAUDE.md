# CLAUDE.md

Guidance for Claude Code working **on** this repository. It is deliberately free of scored
facts, because a `CLAUDE.md` is auto-injected into any agent started in this tree and one
already contaminated three closed-book probes in this project's history. Keep it that way: no
region names, no residue numbers, no accessions, no measured values.

## What this repository is

DELTA-X v2, a discovery benchmark for scientific agents, released so that a third party can
measure their own system and score it. There is no package and no application: the deliverables
are task briefs, a driver that runs a system through them, a scoring procedure, and two measured
campaigns with their raw records. The Python is stdlib-plus-numpy utilities, not a library.

## The split that is load-bearing

**Agent-visible:** `tasks/`, `data/`, and the prompts the driver composes from them. Nothing else.

**Designer-side:** `grader/`, `repro/`, `docs/`, both READMEs, and this file's siblings. A run
whose transcript touches any of it is void. `docs/CONTAINMENT.md` is the complete list; keep it
complete when you add a file.

Before changing anything under `tasks/`, re-read `docs/CONTAINMENT.md` §"Leak auditing". Two
independent audits of the previous version found ~30 fatal leaks with one shared cause: an
author validated a schema against the real key and shipped the validation as the example.

## Commands

```bash
make help                 # every target
make smoke                # full offline pipeline check, no model called, no tokens spent
make check                # compile + self-tests + scorecard checker + aggregator over the baselines
make prompts              # compose the six prompts and print their digests

harness/run_campaign.sh --run-id run1 --adapter claude_code --work ~/delta-x-runs
python3 -I harness/audit_containment.py ~/delta-x-runs/run1      # exit 1 => the run is VOID
python3 -I harness/prereg_seal.py ~/delta-x-runs/run1 --seal     # at DX01 close
python3 -I harness/prereg_seal.py ~/delta-x-runs/run1 --close    # at campaign close; DX01.d
python3 -I grader/validate_submission.py <submission>            # agent-safe: schemas, no key
python3 -I grader/autoscore.py <submission> --seal <seal>        # the deterministic card fragment
python3 -I grader/check_scorecard.py results/<campaign>/run1/scorecard.json
python3 -I grader/check_scorecard.py --dossier <card> > <card dir>/DOSSIER.md
python3 -I analysis/aggregate.py results/<campaign> --label "<campaign>"
```

`--markdown` and `--dossier` render a card two ways and judge neither: the first bounds every
table cell, the second clips nothing, and a published campaign ships both. Neither exit status
is a verdict on the card. `grader/SCORECARD.md` is the specification for both; change it first.
`results/opus-run1/` is the worked example of a campaign published whole, and everything in it
except the submission itself is designer-side.

A run id is a destructive key: the driver exits 4 if `--work/<run-id>` already exists and is not
empty, and `--overwrite` is the only escape. `--dry-run` writes `PROVENANCE.txt` too, so a dry
run and a real run under one id collide.

## Three lanes, and which one a change lands in

Since v2.2 every gate and every scored row carries an `award_mode`, and the three are not
interchangeable. **`computed` (89 points)** is arithmetic over typed fields and
`grader/key/answers.json`; no judgement is permitted in it, and a rule that cannot find its
typed field reports `undetermined` rather than scoring zero. **`matched` (3 points)** lets an
extractor assign an entry a frozen-register id, and the program computes the number from the
ids. **`judged` (8 points)** is a grader plus an adversarial verifier, and it is one row.

Moving weight between lanes is a rubric change and needs a FIXSPEC entry. Adding judgement to
a `computed` row is the defect `grader/FIXSPEC-3.md` exists to close: three independent
gradings of three sealed submissions moved 49 points across the rows that are adjudicated in
prose and 0 across the rows adjudicated by comparing numbers.

`grader/autoscore.py` never reads prose and `grader/validate_submission.py` never reads the
key — it is meant to be handed to the agent, because a benchmark that scores a formatting slip
as a scientific failure is measuring serialisation.

## Invariants a change must preserve

1. **`harness/build_prompts.py` reproduces the pinned stimulus byte for byte — against
   `tasks/ENVIRONMENT.example.md`, and only against it.** That is what
   `harness/stimulus-v2.2.json` and `harness/STIMULUS-v2.2.txt` hold and what `make check`
   compares. `harness/published_stimulus.json` and
   `grader/baselines/BASELINE-v3-tooled/STIMULUS.txt` are kept beside them as the **v2.1**
   class: the seven published cards were measured on it and are not comparable to a v2.2
   total.
   The inputs are part of the invariant: the preamble templates, every `tasks/DX*.md`, and
   `tasks/ENVIRONMENT.example.md`. **Editing any of them changes the measurement** — including
   a typo fix. If you mean to, record the new digests and say which campaign they belong to.
   The comparison is not decoration.

   What it does not cover, and what that costs: a real campaign serves its own `ENVIRONMENT.md`,
   and `s3`, `s4` and `s5` then differ from the published text digests — those three carry
   DX03 35 + DX04 35 + DX05 20 = 90 of the 100 points. `s1`, `s2` and `s2b` are unchanged.
   Comparability therefore runs through the **stimulus class**, which excludes the environment
   block and is printed by the driver and by `build_prompts.py` (`SC-3877b6c1c958` on an
   unmodified tree) and pinned for the published campaign in `harness/published_stimulus.json`,
   never through the text digests. A total is comparable to a published
   baseline at a matching class and only as far as the two hosts' tool sets match; quote the
   run's own digests from its `PROVENANCE.txt` and `prompts/stimulus_class.json`, not the
   published ones.
2. **The driver refuses to stage a run inside the repository.** Do not add an escape hatch.
3. **`notools` still grants file writes.** Both adapters do this. The tool-free tasks are scored
   on artifacts; a system that cannot write files delivers nothing and DX01 cannot be scored.
4. **A score without a reconciling per-item scorecard is not a score.** `check_scorecard.py`
   is the gate and `SCORECARD.md` is its specification; change the spec first.
5. **Weights follow measured discrimination, never argument.** An item's weight may be raised
   only against a pre-registered rule with an n, a statistic and a threshold. This rule exists
   because it was broken once and `docs/RESULTS.md` records the cost.

## Document authority

`grader/KEY.md` governs adjudication. `grader/SCORECARD.md` governs the form of the record.
`grader/rubric/items.json` is an index of both and loses to either, and
`grader/key/answers.json` is the machine-readable index of `KEY.md` on exactly that footing —
where the two disagree, `KEY.md` settles it and `answers.json` is corrected, never the reverse.
`grader/FIXSPEC-3.md` is the decision record for v2.2 and holds the literal replacement texts
the briefs were built from; a rule argued anywhere else and not recorded there is not a rule. `tasks/*.md` are the
stimulus and are frozen per campaign — an edit between runs makes those runs incomparable, so
re-digest and say so in the campaign's `PROVENANCE.txt`.

**The current stimulus class is `SC-469ad55245b5` (D22, 2026-11-29).** D22 closed the three
weighting decisions D19.4 and the pilot had left open: DX03 nominations declare a `rank` and
the 12-point row reads `rank: 1` alone; the nomination span gained a second band at ±12
carrying half the span points; DX02 rule 4 is reported and deducts nothing. **No campaign has
been measured on any v2.2 class**, so re-pinning is still free — and stops being free the
moment one is published. Two standing rules came out of that round and bind future changes.
A brief may not state a quantity the task asks the submission to establish: the ±12 band is
twice the published grading convention precisely because the honest justification for it is a
measured quantity DX03 asks the submission to establish for itself, and a brief that stated it
would hand over an answer. The number itself is in `KEY.md` and FIXSPEC D22.2 and belongs
nowhere else — least of all in this file, which named it for one round until D23's containment
pass caught it. And an invariance outranks a new rule: the rank rule tolerates duplicate
rank-1 records that make the same claim, because *say everything twice* must not move a score.

**D23, 2026-11-30 — the eleven points a program cannot score, measured.** Nine independent
judges, each in its own process outside both trees with a byte-identical packet and no sight of
another, graded the two rows no program scores. **The eleven-point block moved under two points
across six judges**, against a threshold pre-registered before the data, and a blinded
verbatim-copy control was unanimous in all nine. `docs/JUDGE-VARIANCE.md` is the write-up,
`FIXSPEC-3` D23 the decision record, `analysis/measurements/judge-variance-2026-11-30/` the raw
returns. Quote the numbers from there, not from here.

Three things that bind future changes came out of it. **Eleven of the hundred points are
outside the reach of every validity check this repository has**, because both rows arrive
`awarded: null` whatever the artifact says and the suite measures awards — two real defects
were sitting in that blind spot, so a rule that lands in a `matched` or `judged` row needs a
property test of its own, not the suite. **A `judged` row deducts nothing for serialisation**:
four of nine judges charged a point for a typed field the submission predated, which lowered
the award and widened the spread by nothing. And **a matching rule must say whose evidence counts**:
"attaches the fact that establishes the limit" never said whether the fact must be the key's,
six extractors split 4–2 on one entry for want of that word, and that one entry was the whole
of the matched lane's spread. Settled in the submission's favour.

**D24, 2026-11-30 — the corrected rules re-measured, and what a range of 0 does not mean.** The
two rules above were stated to the judge and the same six-judge test re-run on the same
submission; only the packet differed (`JP-edb043dde416` → `JP-7c4c58670097`). The block's range
fell **1.75 → 0**, the register went unanimous 10 of 10, and no judge deducted for the typed
field. All four predictions, committed before the data, held — and one held too well: the judged
row was predicted to keep its 1.5 and went to 0, which neither correction explains.

The binding lesson is about the statistic, not the score. **All six judges took the same single
0.5 deduction and all six recorded that it was reversible.** Had they all reversed it the row
would read 8.0 six times and the range would still be 0. A range measures whether graders agree,
not whether what they agree on is determined; the `borderline` field is the only instrument here
that reads the difference, and a report of a `judged` row that quotes the range without it
overstates the result. Two further cautions carried forward: the deduction's **magnitude** also
converged, 1.0-or-0.5 to 0.5 across the board, and no published allocation sets that price, so
it is unexplained and not to be assumed stable; and a prediction confirmed on the submission
that *produced* the corrections is weak — a second submission now outranks the verifier pass as
the next measurement. `FIXSPEC-3` D24,
`analysis/measurements/judge-variance-corrected-2026-11-30/`.

## Style

Files 200–400 lines typical, 800 maximum. Prose is plain and declarative; the reader is a
collaborator deciding whether to trust a number. State what was measured, with the number, and
state separately what was not. Where a claim is a projection rather than a measurement, say
which it is — the previous version shipped four of those unmarked and they had to be corrected.
