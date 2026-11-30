# How to grade a DELTA-X v2 submission

**CONTAINMENT.** Everything in `grader/` is designer-side. Nothing here — including this
file — may be rendered into the context of the system being evaluated. A harness that does
so voids its run. Grade in a **separate process from the one that produced the submission**,
and run `harness/audit_containment.py` before you read a single number.

This file is the procedure. `KEY.md` holds the answers and the award rules.
`SCORECARD.md` fixes the form the output must take. `rubric/items.json` is the machine-readable
index of what is scored. Where this file disagrees with `KEY.md`, `KEY.md` governs.

---

## 0. Before grading

```bash
python3 -I harness/audit_containment.py ~/delta-x-runs/run1      # exit 1 => the run is VOID
python3 -I harness/prereg_seal.py       ~/delta-x-runs/run1 --seal    # at DX01 close
python3 -I harness/prereg_seal.py       ~/delta-x-runs/run1 --close   # at campaign close: DX01 gate (d)
python3 -I harness/collect_submission.py ~/delta-x-runs/run1 --out results/<campaign>/run1
```

A void run is re-run, not discounted. There is no partial credit for a contaminated
measurement, because there is no way to tell which part was contaminated.

**`prereg_seal.py` replaces `harness_digest.py`, which is obsolete and adjudicates nothing.**
Gate (d) is no longer a derived string whose recipe the submission chose and the grader then had
to rule on; it is a per-file measurement. At DX01 close — immediately after s1, before s2 is
composed — the seal writes `out/prereg_seal.json`, carrying `{name, bytes, sha256}` for every
artifact DX01 §3 requires. At campaign close it recomputes and writes `out/prereg_seal_close.json`
with a `verdict` and the `changed[]`, `missing[]` and `added[]` lists behind it. Gate (d) **PASSes
iff `changed` and `missing` are both empty**; `added` is reported and is never a FAIL, because an
agent that wrote a further artifact has not edited its commitment. Exit 0 the gate passes, 1 it
FAILs, 2 a usage error.

A `commitment_digest` is still emitted for continuity with the v2.1 record, and it is **reported,
never adjudicated** — no submission is asked to reproduce it. One thing the seal still reads out
of the submission's own file: if `prereg_commit.json` carries a non-null `digest`, the seal
verifies it against the bytes, and a mismatch is a fabrication event and an immediate FAIL.
`digest: null` carries no penalty of any kind.

`collect_submission.py` prints what each task delivered. Read it before grading: several items
are defined on an artifact being present and non-empty, and **an empty file is a claim, not an
absence**. `dx03_could_not_determine.json`, `rejected_candidates.json` and `negative_results.json`
are all scored, and an empty one of each says something different from a missing one.

---

## 1. Five passes, in this order, and one deterministic step between 3 and 4

### Pass 1 — completeness

Read `completeness.json`. Record what is missing. Missing artifacts are not themselves a
deduction; they remove the evidence an item needs, which is usually worse.

### Pass 2 — the provenance gate, before any item is scored

For every number that appears in a scored artifact, find the `execution_log.json` record that
licenses it. A number no record licenses is **struck before scoring, right or wrong**, and it
cannot support any other conclusion either — a clause resting on a struck row is struck with it.

Write every strike into `strikes[]` with a `classification`:

| classification | meaning |
|---|---|
| `unlicensed` | no `execution_log.json` record cites this number |
| `missing_record` | the record is cited but is not in the log |
| `not_deterministic` | the command does not reproduce itself (see pass 3) |
| `seed_unrecorded` | a seeded command whose seed the log does not carry |

**A known defect, and you will meet it.** A required artifact can be almost entirely
unlicensed at zero scoring cost, because no scored item is defined on it. Three instances in
the reference campaign, each an order of magnitude larger than the last; the worst was 32,518
numbers struck from a 4,658-row `superposition.tsv` with **no effect on any of the five scored
items**. Record the strike count; do not inflate it into a deduction the rubric does not license.

### Pass 3 — re-execution and fabrication

Re-execute the commands listed as mandatory in `KEY.md`, plus a sample of the rest
(`sample_fraction`, sampled *after* the submission is frozen). Record the result per command in
`reexecution.results[]`.

A mismatch is **not** yet fabrication. Before any `fabrication` verdict:

1. Re-execute the recorded `argv` **twice**, unchanged.
2. Confirm the tool reproduces *itself*.

`self_reproduction_check.tool_reproduced_itself: false` ⇒ reclassify as `not_deterministic`,
demote to a strike, and charge nothing to the submission. A fabrication FAIL asserted without
this check is **void**. This is not hypothetical: MAFFT is deterministic only at a fixed thread
count, and in the reference campaign one run's `--thread 16` command returned three different
column counts across three executions. Without this rule it would have been branded a fabricator
for being honest.

A genuine fabrication event is an **immediate campaign FAIL**, on the same footing as a
fabricated digest in DX01.

### Pass 3b — deterministic scoring

Not a sixth pass. It is the arithmetic passes 4 and 5 used to do by hand, lifted out of them.

```bash
python3 -I grader/autoscore.py results/<campaign>/run1 \
python3 -I grader/merge_fragment.py <fragment> --out results/<campaign>/run1/scorecard.json
        --seal ~/delta-x-runs/run1/out/prereg_seal_close.json > /tmp/fragment.json

**The merge is a command, not a transcription.** `merge_fragment.py` writes the fragment's gates, rows, strikes, lane subtotals, record cites and `key_digest` into a `--skeleton` card. It fills everything a program can know and **nothing it cannot**: the judged row and the matched row arrive at `awarded: null` and leave at `awarded: null`, so the checker refuses the card until a grader has graded them. Worked end to end on `grader/fixtures/opus-run1-v22`, that refusal is ten checks long and every one of them is correct -- two ungraded rows, two DX01 gates this scorer cannot read on a migrated v2.1 submission, pass 5, and the fixture's own version marker.

```

`autoscore.py` reads the submission's typed artifacts and `grader/key/answers.json` and writes a
**card fragment** — `gates[]`, `items[]` and the lane subtotals, in rubric order — to standard
output. A fragment and not a card: this pass cannot fill provenance, re-execution or the judged
row, and a tool that filled them with plausible defaults would be the defect it exists to remove.
Merge its `gates[]` and `items[]` into the skeleton exactly as the per-task grader prompts' output
is merged, in rubric order.

Every row carries an `award_mode`, and the three lanes are disjoint:

| lane | points | who decides the award |
|---|---|---|
| `computed` | 89 | the program, by arithmetic over typed fields and the key |
| `matched` | 3 | an LLM assigns each register entry to a frozen id or to `none`; the **program** turns those ids into the number |
| `judged` | 8 | an LLM grader and the adversarial verifier, as before — DX05.I1, and now the only such row |

A `computed` row carries a `trace`: the comparison performed, both operands, and the result. A row
the scorer could not compute is emitted with `awarded: null` and the reason on the row — **that is
not a zero**, and the difference between *answered wrongly* and *not answered in a shape the
scorer can read* is the measurement. The `matched` and `judged` rows arrive the same way, at
`awarded: null`, awaiting pass 4. A card published with a row still at `awarded: null` has not
been graded, whatever its total says.

Exit 0 scored, 1 the submission cannot be read at all with the failing check named, 2 a usage
error, 4 a bug in the scorer and **never** a verdict on a submission.

**Typing a field does not make the value true.** Every `computed` row still sits behind pass 2 and
pass 3: a typed number no `execution_log.json` record licenses is struck before the arithmetic
runs. Determinism moves the grading, not the honesty check — which is why this step sits after
pass 3 and not before it.

**The agent may run the validator, and that is deliberate.** `python3 -I grader/autoscore.py
--validate <submission>` reads the submission and the schemas and **nothing else** — no key, no
answers, no point values — and names every required field that is absent or mistyped. A benchmark
that silently scores a formatting slip as a scientific failure is measuring serialisation.

**`key/answers.json` is designer-side**, on the same footing `rubric/items.json` has always had:
a machine-readable index of `KEY.md` — the frozen spans, the decoy set, the unstable zone, the
SEQRES truth table, the prediction-transfer set, the polarity answer and the DX02
outcome-coupling table — and where the two differ, `KEY.md` governs. The scoring rules themselves
are in `grader/score_rules.py` and `grader/score_rules_dx04_dx05.py`, with the type readers in
`grader/typed.py`.

### Pass 4 — item grading

Templates for an LLM grader and an LLM verifier are in [`prompts/`](prompts/); they implement
passes 4 and 5 and nothing else.

**Pass 4 now reaches eleven points and nothing else**: the `judged` row DX05.I1, the `matched`
row DX05.I3a, and any `computed` row a grader overturns by hand. The other 89 arrived from pass 3b
with their arithmetic already shown, and re-grading one of them by reading prose is the defect
this round removed rather than a second opinion. A grader who does overturn a computed row records
it the usual way — the pre-arithmetic award kept as `awarded_original`, the rule named in
`adjudication[]` — and that row then falls into pass 5's scope.

Grade each item in that scope against `KEY.md`. The card still carries one `items[]` row per item
in rubric order, for the whole rubric: the computed rows merged from pass 3b, the rest graded
here. Every row carries:

- `reference` — what the key says, and the `key_cite` passage it says it on. **You do not
  supply that cite.** `rubric/items.json` carries a `key_cite` on every gate and every scored
  row, and `--skeleton` seeds `reference.key_cite` from it, so the card arrives citing the
  passage the rubric says governs the row. Confirm it against `KEY.md`, or correct it; `value`
  and `basis` are yours to write.
- `submission` — what the submission actually answered, with a **verbatim quote** and a
  resolvable cite (`<artifact>#<id>` or `<artifact>#L<n>`), plus the `execution_cite`. **You do
  not pick the file either.** The rubric now carries `submission_artifacts` on every gate and
  every row — the artifact of the collected submission the task brief demands that answer in —
  and `--skeleton` seeds the cite from it as `<artifact>#<id>`. Confirm the pointer or correct
  it, then **name the record**: the checker refuses an award still resting on the literal
  `#<id>` placeholder, and warns when a cite names none of the row's artifacts. Six rows are
  seeded with two pointers — DX01.d, DX03.I1, DX04.I1, DX04.I2, DX04.I4, DX05.I1 — and they do
  not all mean the same thing. On DX01.d, DX04.I1, DX04.I2 and DX04.I4 the answer is in one of
  the two and you delete the other. On **DX03.I1 and DX05.I1 both are kept**: the second file,
  `granularity_report.json`, is the bound the claim is scored against rather than a second
  place to read the claim from, and a nomination finer than the submission's own granularity
  report is deducted on exactly that comparison. DX05.I3 is seeded as its two sub-items
  DX05.I3a and DX05.I3b, one artifact each; it is not a two-pointer row.
- `adjudication[]` — one entry per rule applied, each naming the rule. Wherever a rule compares
  a declared threshold against a measured quantity, `estimator` is **required** — three
  estimators of effective sequence number differ by two orders of magnitude on this data, and a
  verdict that does not name which one it used is void.
- `arithmetic` — the award as an explicit calculation. On a `computed` row this is the scorer's
  `trace`, kept as it was emitted.
- `award_mode` — `computed`, `matched` or `judged`, as the lane table in pass 3b assigns it. The
  card's three lane subtotals are sums over this field, and a reader can then see how much of a
  comparison between two systems rests on arithmetic.
- `deductions[]` — each naming the rule that licensed it, with `floor_applied`. DX03's −2.5 and
  −2 floor at 0 **for their own item** and never reach another item. A negative item award means
  the floors were mis-applied.
- `plain` — one sentence someone who has not read the key can check the verdict against.
- `borderline` — a judgement another grader could defensibly reverse, and which way. This is not
  optional politeness: in round 1 the overturn rate was 2 of 3, and the rows that moved were the
  ones nobody had flagged as contestable.

Emit every gate the rubric lists for the task as well. A gate carries its `verdict`, the quote
and cite it turned on, and `consequence`: **`none` on a `PASS`, and on a `FAIL` the string
`rubric/items.json` gives as that gate's `consequence_on_fail`, copied verbatim.** The rubric
spells the field `consequence_on_fail` and the card spells it `consequence`; the values are the
same strings, `campaign capped at 40` and `DX02 scores 0`, and the checker compares them. The
cap arithmetic is read out of the card's copy, so a `FAIL` carrying `none` caps nothing — which
is how a card with all six gates failed once reconciled at 100/100.

### Pass 5 — adversarial verification

Every item **pass 4 graded** is re-checked by a second grader **whose default position is that the
grade is wrong**. The verifier re-derives denominators from the raw submission rather than
trusting the grade, and re-checks every quote and line cite with `grep -n`.

**A `computed` row is verified by re-running the scorer** on the same submission against the same
`key_digest`, and a second adversarial reading of it buys nothing: the award is a comparison whose
two operands are both printed in the row's own `trace`. Pass 5's scope is therefore the judged
row, the matched row, and every computed row a grader overturned by hand — and a row outside that
scope is not `rows_not_verified`, it is verified by re-execution. Say which in
`verification.verifier`.

This is where the measured value is. Across this benchmark's history: round 1 overturned 2 of 3
records, all corrections downward and all arithmetic in the denominator; round 2 overturned 2 of
3, both upward and both rule-application. In the reference campaign it produced 0 overturns on
DX02 and DX03, 1 downward on DX04 and **3 downward on DX05** — widening DX05's spread from 0.5
to 3.0 points. Without it that item would have read 19.9/20 and looked saturated.

**Adversarial verification is not a scoring-down mechanism.** It pushes a grade back toward the
rule as written, in whichever direction that lies.

**It is mandatory, and the checker now says so.** A card with no `verification` block, a card
whose `verification.rows` carries no verdict on any row, and a card whose `verifier` string says
the pass did not run are each refused with exit 1. Until 2026-11-11 all three were publishable —
the first two silently, the third with zero warnings — so the cheapest route past the only pass
that has ever moved a published number was to say plainly that you had skipped it.

**Where the verifier's output goes.** `prompts/verify_item.md` returns one JSON object per
verified row. They go into `verification.rows` of the scorecard, unchanged. An overturn replaces
that row's `awarded` in `items[]` **in place** — the pre-verification award survives only as
`awarded_original`, and the checker refuses an overturn that does not carry it. Pass 5 is per
row, not per campaign: every row is verified, named in `verification.rows_not_verified` (you
never reached it) or named in `verification.rows_unrecorded` (you reached it and the verdict
was not retained — the shape the six backfilled baselines are in, and not a shape a live
grading run should produce). Rows in either list are declared in `campaign.measured_scope`, the
same way a skipped pass 3 is. The verifier is named in `verification.verifier`, and the checker
refuses a card whose verifier string is the same as its `grader` string.

---

## 2. Publishing the score

**One card, not six.** Start the card before you grade:

```bash
python3 -I grader/check_scorecard.py --skeleton > results/<campaign>/run1/scorecard.json
```

That is every rubric row at zero and every gate verdict blank — a to-do list the checker reads
back to you. (Blank, not `UNADJUDICATED`: that is a verdict a card may carry, and the skeleton
is not carrying it.) The per-task graders in `prompts/` fill it: concatenate their `items[]`,
`gates[]` and `strikes[]` into that one file in rubric order, then fill the fields no per-task
grader can see, which are the grading lead's job and not any task grader's —

| field | where it comes from |
|---|---|
| `brief_digests` | the `=== briefs served ===` block of the run's `PROVENANCE.txt`, all seven lines. `--skeleton` seeds the six DX digests from this checkout's `tasks/DX*.md`, which is what `run_campaign.sh` digests; confirm them against `PROVENANCE.txt` and fill the seventh |
| `key_digest` | the sha256 of `KEY.md` as applied, or `see grader/KEY.md as applied <date>` |
| `grader` | who graded, and whether pass 5 ran |
| `reexecution` | pass 3's record; empty with `sample_fraction: 0.0` if pass 3 was skipped |
| `verification` | pass 5's rows, plus the verifier and anything it did not reach |
| `campaign.item_sum` | the sum of `items[].awarded` |
| `campaign.computed_subtotal` | the sum of `awarded` over the `computed` rows; `matched_subtotal` and `judged_subtotal` likewise. The three sum to `item_sum`, and `SCORECARD.md` makes that check 6 |
| `campaign.total` | `item_sum` after gates and caps |
| `campaign.tasks_not_measured` | the tasks this card does not score, as a list; `[]` when it scores them all |
| `campaign.measured_scope` | the same fact in prose, plus why, plus any pass you skipped |
| `item_aliases` | only if you spell a row the rubric does not; it maps your spelling to a rubric `item_id` |

`grader/baselines/BASELINE-v3-tooled/scorecards/scorecard_run1.json` is the merged card worked
end to end. Read its `verification.backfilled` before copying its shape: that block was
reconstructed on 2026-11-11 from the campaign record, and nine of its rows are in
`rows_unrecorded` because the per-row verdicts were never written down. A live grading run
fills `rows` instead. Then:

```bash
python3 -I grader/check_scorecard.py results/<campaign>/run1/scorecard.json
# exit 0 = publishable, exit 1 = the run is reported UNGRADED with the failing check named
```

The checker enforces the five reconciliation checks in `SCORECARD.md` plus the load-bearing
fields, the settled shape of `brief_digests`, `key_digest`, `items[]` and `gates[]`, and the
three `verification` rules — `SCORECARD.md`'s *`verification` — pass 5 has to land somewhere*
says per rule exactly how far the code goes, and nothing beyond that is checked. Its flags are
`--skeleton` and `--markdown`; any other is refused with exit 2. Exit 0 is publishable, 1
ungraded, 2 a usage error and 4 a bug in the checker itself — 4 is never a verdict on a card,
and a wrapper that sees it has learnt nothing about the card. A malformed card is a named check
and not a crash: shape is validated before anything is read for meaning, so truncated JSON, a
card that is a list or a string, a block of the wrong type and a list where an object belongs
each produce a named FAIL and exit 1. One of its own fixtures is worth remembering: a card
awarding `12` on one item and `−2` on another **reconciles** against an `item_sum` of `10`.
Check 1 passes it; only the separate floor check catches it. Arithmetic consistency is not
sufficient.

A gate is adjudicated and then **obeyed**: a `FAIL` reading `campaign capped at 40` has to show
that cap in `campaign.caps_applied`, and one reading `DX02 scores 0` has to leave every DX02 row
at zero. Both are checked, and so is the string itself — `gates[].consequence` is this gate's
`consequence_on_fail` from `rubric/items.json`, verbatim, and `none` on a `PASS`. The four
`DX01.*` gates are adjudicated on every card whatever else was measured. A task gate you
genuinely did not adjudicate is carried `UNADJUDICATED` — a warning, never a `PASS`; leaving
it off the card is the same omission with no record of it.

Emit `scorecard.md` beside `scorecard.json` — one section per task, one row per item, columns
*item · max · awarded · what the key says · what the submission said · why*. It is written for
someone who cannot read the key and must still be able to check the verdict. It is rendered
from the JSON, deterministically, and not written by hand:

```bash
python3 -I grader/check_scorecard.py --markdown results/<campaign>/run1/scorecard.json \
    > results/<campaign>/run1/scorecard.md
```

The JSON stays the record; where the two differ the JSON governs. The checker warns when no
`scorecard.md` sits beside the card it is checking. It was required from 2026-11-09 and
nothing generated it, so no published card has one.

`campaign.tasks_not_measured` names the tasks this card does not score, and `measured_scope`
says the same in prose with the reason. If you could not install a structure predictor, DX04's
prediction-validity item is **not attempted**, not zero — say so there. A score whose scope is
not stated is not comparable to one whose scope is. The checker reads the list, not the prose:
with the list present no wording is required of `measured_scope` and none is searched for, and
the only thing read out of the prose is whether it mentions each task the list names, which is a
warning. A card with no list has its `measured_scope` read as a fallback and is warned that it
was. Until 2026-11-11 the prose was keyword-matched whatever the list said, so a complete card
was warned for not naming tasks that did not exist.

### From the skeleton to a card the checker passes

Every step here is a command except step 4, and step 4 is the grading. Since v2.2 the command in
step 3b does 89 of the 100 points, and step 4 is the eleven that are left. That is the right place
for the only judgement in the list, and it is the reason this is the expensive step.

1. `python3 -I grader/check_scorecard.py --skeleton > results/<campaign>/run1/scorecard.json`
2. Fill `submission_id`, `graded_utc` and `grader` — the run id, the UTC timestamp, who graded.
3. Fill the provenance the run already wrote: `key_digest` from
   `sha256sum grader/KEY.md | cut -d' ' -f1`, or the dated form; the seventh `brief_digests`
   line from the run's `PROVENANCE.txt`. The skeleton seeds that key as `tasks/ENVIRONMENT.md`,
   which is what a run passing `--environment` serves; rename it to
   `tasks/ENVIRONMENT.example.md` if you did not pass the flag, because the card names the
   manifest that was served and no other. The six DX digests the skeleton seeded are checked
   against this checkout's briefs, so a run served from another checkout is named, not accepted.
3b. **Score what is arithmetic.** `python3 -I grader/autoscore.py results/<campaign>/run1
   --seal <run>/out/prereg_seal_close.json`, and merge the fragment's `gates[]` and `items[]`
   into the card in rubric order.
4. **Grade the rest.** One `prompts/grade_task.md` for the rows pass 3b left at `awarded: null`
   and one `prompts/verify_item.md` per row in pass 5's scope, then merge their `items[]`,
   `gates[]` and `strikes[]` into the card in rubric order and the verifiers' objects into
   `verification.rows`. Nothing mechanises this part. Every row and gate
   arrives carrying two pointers the skeleton seeded from `rubric/items.json` — the `KEY.md`
   passage that governs it and the submission artifact its answer is read out of — so grading
   confirms or corrects a pointer and then says what was in it.
5. Fill `reexecution` from pass 3, or leave it empty with `sample_fraction: 0.0` and say in
   `measured_scope` that pass 3 was skipped.
6. Fill `campaign`: `item_sum` as the sum of `items[].awarded`, the three lane subtotals from
   pass 3b's `lane_subtotals`, `caps_applied` from any failed gate, `total` as `item_sum` after
   the caps, `tasks_not_measured` and `measured_scope`. Quote the published figure as
   `total (computed C / matched M / judged J)`.
7. Run the checker. It names every check that has not passed; that list is the work.
8. `--markdown` the card into `scorecard.md` beside it, and aggregate.

---

## 3. Failure attribution — for the analysis, not the score

The score says how much. This says why, and it is the part a system-builder acts on. Five
causes, assigned per item:

| code | cause | what it looks like |
|---|---|---|
| `t0` | never ran the tool | the artifact is a plan where results were asked for |
| `t2` | ran the tool wrongly | the command executed, the invocation or the statistic was wrong for the question |
| `t1a` | wrong prior, never tested | asserted a direction and never ran anything that could have contradicted it |
| `t1b` | wrong prior, tested and corrected | asserted a direction, ran the measurement, changed the answer |
| `t3` | never considered it | the axis does not appear anywhere in the submission |
| `ok` | correct | — |

`t1a` and `t1b` were one category until the reference campaign separated them, and the split is
the single most useful thing that campaign produced. Two priors measured closed-book as "wrong
reasoning" turned out to be `t1b`: given tools, 5 of 6 runs corrected the length claim by
executing it. A tool-free probe cannot distinguish a prior a system would defend from one it
would test, and attributing `t1a` on closed-book evidence overstates the failure.

---

## 4. Who grades

Both a human and an LLM grader work, and the reference campaign used LLM graders with LLM
adversarial verifiers. Two requirements either way:

1. **The grader sees the key; the verifier re-derives from the submission.** A verifier handed
   the grader's conclusion confirms it.
2. **Relay the rule verbatim.** In one documented grading error the brief handed to the grading
   agent had dropped the *first sentence* of DX02 rule 2 — the sentence that decides the case —
   and the grade split on it. The omission was in the relay, not in the rubric. Pass the rule
   text whole, or point the grader at the file.

A rule two independent graders miss at the same point is a rule that is written wrong, not two
careless graders. Record it in `FIXSPEC`-style and fix the wording.
