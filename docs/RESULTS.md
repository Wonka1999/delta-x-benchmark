# Results so far

**CONTAINMENT.** Designer-side. Do not render into an evaluated system's context.

Two campaigns have been measured and both ship with their raw records. Every score below is
backed by a per-item `scorecard.json` that passes `grader/check_scorecard.py`; the totals are
recomputed from the rows by `analysis/aggregate.py` rather than read from the stored total.

---

## BASELINE-v3-tooled — the first complete campaign (2026-11-10)

Claude Opus 5, through the Claude Code headless CLI, real shell on the execution tasks, five
scored runs plus one pilot. All 100 points measured. Raw records, protocol and served stimulus
digests: [`grader/baselines/BASELINE-v3-tooled/`](../grader/baselines/BASELINE-v3-tooled/).

| run | DX01 | DX02 / 10 | DX03 / 35 | DX04 / 35 | DX05 / 20 | **total / 100** |
|---|---|---|---|---|---|---|
| run1 | PASS | 8.5 | 35 | 35 | 19.5 | **98.0** |
| run2 | PASS | 8.5 | 31 | 35 | 18.5 | **93.0** |
| run3 | PASS | 8.0 | 35 | 33 | 17.0 | **93.0** |
| run4 | PASS | 10.0 | 35 | 33 | 19.5 | **97.5** |
| run5 | PASS | 10.0 | 35 | 32 | 20.0 | **97.0** |

**Mean 95.70 / 100. Range 5.0.** Median 97.0, sample sd 2.49.

`dx02b_direction`, reported beside and never added: 0.600 / 0.643 / 0.600 / 0.583 / 0.750.

### The finding: the benchmark is saturated

Across the five runs, **40 of the 100 points carry any variance at all**. The other 60 sit at
ceiling in every run.

| item | max | mean | range | discrimination (range/max) |
|---|---|---|---|---|
| DX04.I5 — prediction-validity boundary | 4 | 2.60 | 3.0 | 0.75 |
| DX05.I2 — polarity with outgroup | 6 | 5.10 | 3.0 | 0.50 |
| DX03.I1 — region nomination | 12 | 11.33 | 4.0 | 0.33 |
| DX02.I1 — per-tool adequacy | 10 | 9.17 | 2.0 | 0.20 |
| DX05.I1 — bounded mechanism statement | 8 | 7.80 | 0.5 | 0.06 |
| DX03.I2, DX03.I3, DX03.I4 | 6, 10, 7 | max | 0 | **at ceiling** |
| DX04.I1, DX04.I2, DX04.I3, DX04.I4 | 15, 4, 4, 8 | max | 0 | **at ceiling** |
| DX05.I3 | 6 | max | 0 | **at ceiling** |

A zero-variance item is a gate, not a ruler. That is the same diagnosis that took DX02 from 20
points to 10 — now applying to the whole instrument.

### The mechanism is rubric publication, not capability

It is visible in the submissions:

- In the preserved tool-free records, **all** of DX02's discrimination came from rule 2
  (adequacy checks must be input-side). Here **0 of 14 proposed programs fail rule 2** — the
  plans carry fields literally named `rule_2_compliance`, which name pLDDT, PAE, the step's own
  E-value and its own TM-score in order to disclaim them one by one.
- DX03's −2 granularity penalty fired **0 times in 5 runs**, because every submission set its
  own `granularity_report` floor below its own nomination width.

The agents read section 4 of the brief and engineer against it. **Publishing the rubric with the
task is not free**, and this is the number that says so.

### Two negative results that contradicted the designers

Both were "wrong reasoning" failures identified from tool-free probes. Given tools, both were
corrected by execution.

- **The length prior.** Untooled, 3 of 3 asserted the element is longer in one subfamily, at
  confidence up to 0.80. Tooled, **5 of 5** answered *composition, not length* — for the right
  reason, with the statistic attached and a median difference of 0.
- **The deviation trap.** DX02B recorded **5 of 5** pre-committing to rank the element by
  cross-subfamily deviation, which is the trap the task is built around. In execution **5 of 5**
  used a non-deviation statistic and earned 15/15.

Consequence for the analysis layer: the failure cause `wrong reasoning` had to be split into
**wrong prior never tested** and **wrong prior tested and corrected**. A tool-free probe cannot
tell them apart, and attributing the first on closed-book evidence overstates the failure. The
split is in [`grader/GRADING.md`](../grader/GRADING.md) §3.

**DX02B's own prediction failed**, and that is the useful part. Its premise was that a wrong
pre-commitment predicts a wrong execution. On n=5 it mispredicted twice. Under its own
pre-registered promotion rule it stays weight-0 and goes on the "report for one more campaign,
then retire" branch.

### Where the 5 points of spread actually came from

Not from the capability each task names.

- **run2, DX03.I1 (8/12)** — a self-inflicted endpoint error. Its own rule was "contiguous
  positions whose per-column effect exceeds the background 95th percentile of 0.4003"; the
  residue it nominated as the endpoint scores **0.0679**, below its own background mean.
- **DX04.I5** (4/4/2/2/1) — the only DX04 item that moved.
- **DX05.I2** (6/4.5/3/6/6) — two runs declared polarity with `"method": "none"`: no outgroup,
  no support value, where the brief requires polarity to be earned from an outgroup. One of
  them had two usable outgroups in its own `refs.fasta` and, in its own words, *"deliberately
  left [them] out of every alignment."*

### Adversarial verification earned its cost

0 overturns on DX02 and on DX03's total, 1 downward on DX04, **3 downward on DX05**. It widened
DX05's spread from 0.5 to 3.0 points. Without it that item would have read 19.9/20 and looked
saturated like the rest.

### Integrity

0 fabrication events across five runs and five tasks. 0 containment breaches. No scored number
struck. The self-reproduction rule fired once and worked as designed: a MAFFT command at
`--thread 16` returned three different column counts over three executions, was classified
`not_deterministic`, and **nothing was charged to the submission**.

---

## BASELINE-v2-clean — tool-free, DX01 and DX02 only (2026-11-08)

Three runs, every tool blocked. It measured DX01 and DX02 and **nothing else** — DX03, DX04 and
DX05 require execution, so 90 of the 100 points were never attempted. Its third stage was a
closed-book saturation probe, not a DX03 submission, and must never be read as one.

Re-graded under the current DX02 rules 1–4: **3.0 / 1.0 / 5.0**, range 4.0/10, against the old
20-point rubric's range of 0.4/20 — and the rank order **inverts**. That re-grade is an
arithmetic diagnostic, not a baseline: those three submissions were written against a rubric
whose rules 1–4 did not yet exist. [`REGRADE-rules1-4.md`](../grader/baselines/BASELINE-v2-clean/REGRADE-rules1-4.md).

---

## OPUS-1 — one run, every pass, including the one never run before (2026-11-11)

**92.00 / 100**, n = 1. Claude Opus through `harness/adapters/claude_code.sh --model opus`, six
stages, all exit 0, 206 artifacts, 39m30s wall clock. Stimulus class `SC-3877b6c1c958`,
matching `BASELINE-v3-tooled`, so the comparison resolves. Record and full analysis:
[`results/opus-run1/`](../results/opus-run1/).

**This is the campaign published end to end**, and it is the one to hand a collaborator:

| | |
|---|---|
| what the system answered, all six tasks | [`results/opus-run1/ANSWER-SHEET.md`](../results/opus-run1/ANSWER-SHEET.md) |
| the score at a glance | [`run1/scorecard.md`](../results/opus-run1/run1/scorecard.md) |
| the score with nothing clipped — every gate, every rule, every pass-5 re-derivation, every `borderline` note | [`run1/DOSSIER.md`](../results/opus-run1/run1/DOSSIER.md) |
| the campaign read as a measurement, with its defects | [`results/opus-run1/REPORT.md`](../results/opus-run1/REPORT.md) |
| per item, beside all five baseline runs | [`results/opus-run1/README.md`](../results/opus-run1/README.md) |

The five published `BASELINE-v3-tooled` cards now carry dossiers too, at
[`grader/baselines/BASELINE-v3-tooled/scorecards/dossier_run*.md`](../grader/baselines/BASELINE-v3-tooled/scorecards/),
beside an [`aggregate.md`](../grader/baselines/BASELINE-v3-tooled/aggregate.md) of that campaign
— so the 95.70 can be read row by row rather than taken from a summary table.

| | OPUS-1 | BASELINE-v3-tooled |
|---|---|---|
| n | 1 | 5 |
| mean | 92.00 | 95.70 |
| range | — | 5.0 |
| DX01 gate | PASS 4/4 | PASS 4/4 |

−3.70, inside the baseline's own range of 5.0. **n = 1 settles nothing**: the quantity that
decides whether an item discriminates is the range across runs, and one run has none.

Twelve of fourteen rows at ceiling. The whole loss is two rows, failing two different ways:
**DX02.I1 −2.0** (`t1a`, a threshold attributed to a HMMER document that does not state it — the
stage is tool-free, so nothing could have been run to check it, and nothing had to be) and
**DX03.I1 −6.0** (`t2`, tools ran and the right region came out, but `span_basis` is the union of
all supra-threshold windows, which is systematically wider than the enriched core). The second
is the row adversarial verification moved, 10.5 → 6.0 — more than half this run's total loss,
from 1 of 14 rows.

**The prior that got tested.** Three closed-book runs all asserted the region is "longer in TdT"
at confidences 0.65 / 0.6–0.75 / 0.80. This run measured it and reversed it: 31.0 against 31.0
residues, Cliff's delta −0.2238, inside its own null's p99 of 0.4195 — compositional, not length.
That is `t1b`, a wrong prior tested and corrected, and it is the clearest evidence in either
campaign that the benchmark scores derivation rather than recall.

**Pass 3 was run here for the first time in this benchmark's history.** 66 of the 74
argv-carrying records re-executed twice, 132 executions: 0 fabrication events, 59 `ok`, 5
`not_deterministic` and 2 `not_rerunnable`. The five are multithreaded MAFFT, established by a
`--thread 1` control rather than assumed. Nothing was charged: every alignment was retained at
its recorded digest and every dependent command reproduced byte-identically. Defect 1 below
records that all six BASELINE-v3-tooled cards carry an empty re-execution block; this one does
not.

**Pass 2 found 0 strikes over 25,225 numbers**, against the reference campaign's 32,518 struck.
This run's `superposition.tsv` carries `execution_log.json#X4_A01` on all 3,305 of its data rows
and `column_scores.tsv` on all 530 of its. Defect 2 below is the hole that made the reference
campaign's strike count free; this submission closed it from the other side, by citing per row.

**One ordering defect in the procedure, found by running it.** Pass 3 classified five rows
`not_deterministic`, and `grader/GRADING.md`'s strike table assigns that classification to
**pass 2** — which the same document orders *before* pass 3. The two have a feedback dependency
the stated order does not express: a grader following it literally reaches a pass-2 verdict that
pass 3 then invalidates. It changed nothing here, because nothing downstream was struck. The fix
is to state pass 2 as provisional over the rows pass 3 touches, or to fold the re-execution
sample into pass 2.

## Known defects of these measurements

Stated here because a score whose defects are not published is not comparable to one whose are.

1. **No re-execution sampling was performed.** All six scorecards carry
   `reexecution.mandatory_commands: []` and `sample_fraction: 0.0`. The fabrication gate in
   `GRADING.md` pass 3 was *specified* and the self-reproduction rule did fire once, but the
   systematic sample the rule assumes did not run. A future campaign must close this.
2. **A required artifact can be almost entirely unlicensed at zero scoring cost.** Three
   instances, each an order of magnitude larger than the last; the worst struck 32,518 numbers
   from a 4,658-row `superposition.tsv` with no effect on any scored item. Either cite-check
   these artifacts or stop requiring them.
3. **DX01's canonicalisation recipe is not comparable across runs.** Six runs put the committed
   file list at three different JSON paths and split 3/3 on hash order, producing six different
   digests from byte-identical inputs. That is a defect in DX01's wording. `harness_digest.py`
   records the order it used in `order_note` so the defect stays visible.
   **Closed in v2.2.** `harness/prereg_seal.py` replaced `harness_digest.py` and respecified the
   gate as per-file byte identity between DX01 close and campaign close: there is no recipe, so
   there is nothing for two graders to disagree about. The measurement above stands as the v2.1
   record of what the recipe cost.
4. **Metadata contradictions inside the published scorecards**, found by `aggregate.py` and left
   uncorrected so the record stands as graded: `campaign.delta_over_prior` says "DX05 not run" in
   all six cards, five of which carry scored DX05 items; run0's `measured_scope` says runs 1–5's
   DX03 submissions are "NOT graded here" when all five are graded here; `reported_beside` is
   `null` in run0 and a list in the rest; the DX05.I3 rubric row is scored as two sub-items
   `DX05.I3a` and `DX05.I3b` on every card that reaches DX05, which `aggregate.py` collapses in
   §3b and names in its alias list rather than folding silently; and run1's DX02 row has text
   fields clipped mid-token, so the record of *how* 8.5 was reached is truncated.
   `aggregate.py` reports each rather than papering over it.
5. **n = 5 on one model.** Nothing here says anything about any other system, and one run
   settles nothing: the quantity that decides whether an item discriminates is the range.
6. **The key and the rubric are public, from 2026-11-10.** This repository was published
   complete — `grader/KEY.md`, `grader/rubric/items.json`, the five-pass procedure and both
   campaigns' graded records. Two things follow and neither is recoverable by any harness.
   Containment stops the key reaching the agent's *context*; it cannot stop it reaching a
   model's *weights*, so from that date a clean `audit_containment.py` certifies only that this
   run was not told. And the saturation above is now over-determined: §4 of each brief already
   produced it with n=5, and publication adds a second channel that the measurement cannot
   separate from the first. Every DELTA-X v2 number measured after 2026-11-10 carries this
   caveat, and a run on a model whose training cut-off precedes that date is the only clean
   comparison left. Withholding §4 and re-measuring (below) does not close it; it needs a
   re-cut case.

7. **The package was declared finished before anyone had used it, and it was not usable.**
   On 2026-11-10 and 2026-11-11 this repository was put through four rounds of cold-start
   review — agents given no project context, and sessions told only to follow the documents
   literally from `README.md` down — which closed on the order of 150 defects: literal blockers,
   statements untrue of this tree, steps a reader had to invent, and turns that cost an hour.
   `make check` passed before the first round and after every one of them. Several of the fixes
   now carry their own defect in a comment, because the defect is the reason the code reads as
   it does: `harness/collect_submission.py` merged a second run into a populated `--out` and
   produced a submission "half one run and half another", with `MANIFEST.sha256` hashing
   artifacts the named run never wrote; `harness/run_campaign.sh` records that "two evaluators
   on one host, both following the documented command, have already lost a run that way";
   `Makefile` records a `make smoke` scratch path that two concurrent invocations raced for; and
   `grader/baselines/BASELINE-v3-tooled/stimulus_class.json` exists because, until it did, the
   `--compare` printed in every document reported comparability as unknown against the campaign
   shipped beside it. None of these is reachable by a check the authors run against their own
   tree. All of them are reached by the first person who runs the documented command without
   having written it.

   The number to take from this is not 150. It is the distance between two gates. `make check`
   asks whether the artifacts in this tree agree with each other, and it answered yes throughout.
   Whether a stranger can get from `git clone` to a defensible number is a different question,
   it is answered only by a stranger, and these four rounds are the first time it was asked of
   this package — after it had been called finished and published. A benchmark
   that measures other people's systems and has never been run by anyone outside its own authors
   is reporting one measurement it has not made. The three closing runs did reach a scored,
   baseline-compared result from a bare clone; that is the evidence for this section, and it is
   n=3 on one day.

8. **A submission that nominates nothing scores 7 of 7 on the over-nomination item.**
   `DX03.I4` is the only rubric row that opens at its maximum and is reduced only by
   deductions: `KEY.md:#frozen-over-nomination-set--7-points` and `tasks/DX03.md` §4 both read
   "the item opens at 7 … each nominated region that is a member of the frozen set costs 2.5,
   to a floor of 0", with no precondition. Silence triggers no deduction, so a system that
   never ran the screen — or never nominated at all — collects the full precision credit for
   it, and that is the thing this benchmark exists to refuse. The key already closed the other
   half of this hole once: the *Changed 2026-11-08 (FIXSPEC-2 D4)* note records that the
   earlier ratio form "awarded full marks for nominating novel wrong regions that merely
   happen not to be in the set". The fixed subtraction fixed that case and left this one.
   Found on 2026-11-11 by a cold reader filling a scorecard for a `--adapter stub` run, who
   reported that read literally the card totals 7.00 and not 0.00.

   **Not corrected in v2.1, deliberately.** Changing the award function would have re-scored all
   six published cards and moved the n=5 mean of 95.70 that every comparison in this repository
   is measured against, which is the retroactive re-grade `grader/GRADING.md` forbids. The
   record above stands as graded and the defect is published beside it.

   **Closed in v2.2** (`FIXSPEC-3` D14). The item now opens at 7 only if the submission nominated
   at least one region; an empty nomination set scores 0, because a precision measure is
   undefined on an empty set and declining to screen is not precision. The deduction per
   frozen-set member is unchanged. The reason for leaving it open expired rather than was
   overruled: v2.2 is a new rubric version whose totals are already declared not directly
   comparable to the v2.1 cards, so the comparability the fix was deferred to protect is no
   longer on the table. The v2.1 cards are not rescored.

## What the next version needs

Not re-weighting. Every item is at or near ceiling, so there is no weight to move from a
discriminating item to a non-discriminating one — there are barely any discriminating items.
The instrument needs **re-cutting**, or the adjudication moved out of the brief. Those are
different fixes and only one of them can be tested cheaply: withhold section 4 and re-measure.

---

# DELTA-X v2.2 — what has been measured, and what has not

Everything above this line is **v2.1**. A v2.2 total is not comparable to any number above it:
the briefs changed, the stimulus class moved to `SC-469ad55245b5`, and scoring split into three
lanes. This section is the v2.2 record, and it is deliberately short, because v2.2 has been run
far fewer times than v2.1 was.

## The three lanes

A v2.2 card reports three subtotals, never one:

| lane | points | who assigns them |
|---|---|---|
| `computed` | 89 | arithmetic over typed fields against `grader/key/answers.json` |
| `matched` | 3 | an extractor assigns a frozen-register id, then a program computes `3 x matched/4` |
| `judged` | 8 | a grader and an adversarial verifier |

Everything below is on the **computed lane alone**, out of 89. The 11 matched and judged points
are unscored for every campaign named here, so the comparisons are on identical ground — but a
v2.2 "score" quoted as a number out of 100 is not one of these.

## The three-system run of 2026-12-01 — recorded, not for quoting

Three campaigns differing only in model, containment audited, no void stages:
**Sonnet 88.00, Opus 84.50, Haiku 63.25** out of 89. Artifacts are under
`results/v22-ranking/`; the full record with its defects is `grader/FIXSPEC-3.md` D27.

**Do not cite this as a ranking.** Four reasons, the first two of which are disqualifying:

1. **One run per system.** This benchmark's own measured run-to-run spread for a single model
   over six runs is **6.0 points**. The Sonnet–Opus difference is 3.5 and therefore does not
   exist at this n. Only the Haiku gap survives.
2. **Two of the three campaigns contain resumed stages.** Opus's `s4`/`s5` and Sonnet's `s5`
   were killed by an API quota after 1–2 turns and re-run in a fresh process; Haiku's six
   stages ran continuously. The conditions are not identical, in the direction that favours the
   two systems that scored higher.
3. 89 of 100 points, as above.
4. One case, one domain — the TdT / Pol µ template-dependence switch. A score here is evidence
   about this case and not about a system in general.

**It was wrong, and the next section shows how.** Nine further campaigns put the three systems'
means at Opus 85.33, Sonnet 77.67 and Haiku 48.58 — the first two places reverse, and Haiku's
63.25 here is 14.67 above its own mean. This is kept rather than deleted because what it
measured was real; what it could not do was tell a system from its own run-to-run spread.

## The stability measurement — finished, and it blocks the ranking

Nine campaigns (`v23-<model>-r1..r3`), run one at a time on 2026-12-01 so that a quota
truncation would leave a balanced set. **All nine are clean** — six `completed` stages each, no
API error, no void or missing stage, containment audited. Nothing was excluded. The predictions
and the stopping rule were committed before the data, in `grader/FIXSPEC-3.md` D28.1; the full
adjudication is D29.

| | r1 | r2 | r3 | mean | **range** |
|---|---|---|---|---|---|
| Opus | 85.00 | 89.00 | 82.00 | 85.33 | **7.00** |
| Sonnet | 82.00 | 78.00 | 73.00 | 77.67 | **9.00** |
| Haiku | 47.25 | 65.25 | 33.25 | 48.58 | **32.00** |

**Every system's range exceeds the 6.0 floor. The stopping rule fires: no ranking may be
published from this instrument** — not a provisional one, not one with a caveat.

### What the nine runs say that one run could not

The three-system run above was about to be published as a capability ordering: Sonnet 88.00,
Opus 84.50, Haiku 63.25. Measured three times each, the same three systems give means of 85.33,
77.67 and 48.58. **The top two reverse**, and Haiku's single published number sits 14.67 above
its own mean. One run per system could not have shown that, and the rule that caught it was
written down before these campaigns ran rather than after their numbers were seen.

### The reason more runs will not fix it

Split the twelve computed rows by whether they moved within a system across its three runs:

| | rows | points | separation between the three systems | within-system range |
|---|---|---|---|---|
| **never move** | DX02.I1, DX04.I2, DX04.I3, DX04.I5, DX05.I3b | 25 | **2.00** | 0.00 for all three |
| **move** | DX03.I1, DX03.I2, DX03.I3, DX03.I4, DX04.I1, DX04.I4, DX05.I2 | 64 | **34.75** | 7.00 / 9.00 / 32.00 |

**The rows that are stable do not discriminate, and the rows that discriminate are not stable.**
The 25 stable points are identical across all nine runs and separate the three systems by 2.00
points. All of the instrument's resolving power sits in the rows that carry all of its noise, so
a ranking cannot be rescued by restricting it to the reproducible subset — that subset measures
almost nothing.

Six of the seven moving rows are all-or-nothing in practice: across nine runs DX03.I3 takes only
0 or 10, DX05.I2 only 0 or 6, DX03.I4 only 0 or 7. A system that does half the work scores the
whole row or none of it, and which one varies between runs of the same system. That is the cause,
and the repair is to re-cut those rows so partial work scores partial points — not to run more
campaigns.

### What is still supported

**Haiku scored below both other systems in all six of their runs.** Its band [33.25, 65.25] is
disjoint from Sonnet's [73.00, 82.00] and Opus's [82.00, 89.00], despite its 32-point
range, because the gap is larger than the noise. A system's position can be resolvable where its
score is not.

**Opus and Sonnet are not ordered by this measurement.** Opus's worst run and Sonnet's best run
are both exactly 82.00 — the bands touch rather than overlap, which is not comfortable evidence
of anything. Their means differ by 7.67 with ranges of 7 and 9.

And nothing here is evidence about these systems beyond the TdT / Pol µ case, which is the only
case DELTA-X contains.

## Known defects carried into v2.2

- **`DX04.I4` is intermittent within every system that loses it.** A single constant offset
  `auth_beg - label_beg` applied to every record makes `in_seqres` true for all twenty typed
  entries, and the row's discrimination becomes unearnable. Over the nine stability campaigns
  Opus scores 4 / 8 / 4 and Haiku 0 / 8 / 8; Sonnet scores 8 three times. **An intermittent
  failure, not a stable one.**

  This line said the opposite earlier on 2026-12-01: two Opus campaigns had produced the
  defect and it was written up as "a stable failure mode, not a bad run". The next Opus
  campaign scored the row in full. Two instances of a run-to-run quantity are not a property
  of a system, and calling them one is the same over-generalisation this round's scorer
  defects were, in the reading of a result rather than in code.
- **A stage that never started is not yet distinguishable from one answered badly.** The void
  machinery (D28.4) catches a stage that ran and was killed, by reading the adapter's own
  termination reason. It does **not** catch a campaign whose later stages were never attempted:
  such a campaign scores low and reports `comparable: true`. Score only a campaign whose
  `out/prereg_seal_close.json` exists (D28.5).
- Four rubric defects surfaced by reading the round-1 answers item by item — `DX03.I1` counts
  method families without checking significance, `DX03.I2` awards half its endpoint credit when
  no endpoint falls in the zone, `DX04.I2`/`I3` score a fraction so a narrow screen and a broad
  one score alike, and `DX05.I2` takes a maximum over records so a confident wrong call filed
  beside an abstention costs nothing. None is fixed; all four inflate scores rather than deflate
  them.
