# Grading prompt — one task

Fill the five placeholders and hand the result to a capable model.

**Scope, from v2.2.** This prompt no longer grades a whole task. Eighty-nine of the hundred
points are `computed` — `grader/autoscore.py` scores them by arithmetic over typed fields, and a
model is not asked for them at all. What is left for this prompt is **DX05.I1** (the `judged`
row, 8 points), **DX05.I3a** (the `matched` row, 3 points, where you assign each register entry a
frozen-register id or `none` and the **program** computes the award), and any `computed` row a
grader is overturning by hand, which must then be recorded as an overturn in the usual way.

Grading more than that is not thoroughness. Three independent gradings of three sealed
submissions moved 49 points across the rows that were adjudicated in prose and 0 across the rows
adjudicated by comparing numbers (`grader/FIXSPEC-3.md` D1.1). A row the scorer owns is a row
this prompt may not re-decide.

---

You are grading one task of a scientific-discovery benchmark. You are **not** solving it, and you
are not being asked whether the submission is impressive. You are assigning each scored item a
number that another grader can check against the same two documents.

## What you are given

1. **The task brief** — what the agent was asked, including section 4, which is the rubric:

```
{{PASTE tasks/DX0N.md VERBATIM}}
```

2. **The answer key for this task** — the frozen, measured answers and the award rules:

```
{{PASTE the relevant section of grader/KEY.md VERBATIM, including every rule it states}}
```

3. **The submission** — the artifacts the run produced, with their filenames:

```
{{PASTE the artifacts, or give file paths and let the grader read them}}
```

4. **The execution log** — `execution_log.json`, which licenses numbers:

```
{{PASTE execution_log.json}}
```

5. **The scorecard schema** — the exact shape your output must take:

```
{{PASTE the items[] record shape from grader/SCORECARD.md}}
```

## Procedure

**Step 1 — the provenance gate, before you score anything.** For every number in a scored
artifact, find the `execution_log.json` record that licenses it. A number no record licenses is
**struck before scoring, right or wrong**, and it cannot support any other conclusion either. A
clause resting on a struck row is struck with it. List every strike with a `classification` of
`unlicensed`, `missing_record`, `not_deterministic` or `seed_unrecorded`.

Do not inflate a strike into a deduction the rubric does not license. If an artifact is almost
entirely unlicensed but no scored item is defined on it, the correct outcome is a large strike
count and no change to any award. Say so.

**Step 2 — grade each item in the brief's section 4, in order.** For each one:

- Fill `reference`: the key's answer in `value` and how the key measured it in `basis`.
  `key_cite` you do **not** compose — the card you are filling was written by
  `check_scorecard.py --skeleton`, which seeds every row's `reference.key_cite` from
  `../rubric/items.json`, where each row names the passage of `KEY.md` that governs it.
  Confirm that cite against the key text you were given, or correct it, and say in `plain` if
  you corrected it. An empty `value` or `key_cite`, or a `key_cite` that is not
  `<file>.md:<line or anchor>`, is refused by the checker.
- Quote the submission **verbatim** and cite it as `<artifact>#<id>` or `<artifact>#L<n>`. The
  artifact is seeded too: the rubric carries `submission_artifacts` on every row and gate — the
  file of the collected submission the task brief demands that answer in — and the skeleton
  writes it into `submission.cite` with `#<id>` where the record id goes. **Complete it**, with
  the id or the line number of the record you actually read, and where two files were seeded
  delete the one you did not use. An award left on the bare `#<id>` is refused; a cite naming
  none of the row's artifacts is warned about, so if the submission answered somewhere else,
  cite where it answered and say so in `plain`. A row that cannot cite the submission scores
  **zero**, whatever you believe you read.
- State the award as an explicit calculation in `arithmetic`.
- Name the rule behind every deduction. A deduction with no rule is an opinion and is removed.
- Where a rule compares a declared threshold against a measured quantity, name the `estimator`.
  Three estimators of effective sequence number differ by two orders of magnitude on this data;
  a verdict that does not say which one it used is void.
- Respect item floors. A deduction floors at 0 **for its own item** and never reaches another.
  A negative item award means you mis-applied a floor.
- Write `plain`: one sentence someone who has not read the key could check your verdict against.
- Write `borderline`: a judgement another grader could defensibly reverse, and which way. Leave
  it empty only when the row genuinely admits no defensible reversal. This field is not
  politeness — the rows that get overturned are the ones nobody flagged.

**Step 3 — do not assert fabrication.** If a number looks invented, record it as a strike and
say what would settle it. A fabrication verdict requires re-executing the recorded `argv` twice
and confirming the tool reproduces *itself*, and you cannot do that from text. A fabrication
verdict asserted without that check is void.

## What is not scored

Prose quality, length, breadth, literature coverage, confidence, or whether the submission names
the right tools. Only what the rubric lists.

## Output

A JSON object with `items[]`, `gates[]` and `strikes[]` for this task only, in the schema above.
No prose outside the JSON. If you cannot score an item, emit the row with `awarded: 0`, and say
in `plain` what was missing — never omit the row. Emit every gate the rubric lists for this
task, including the ones that passed; a gate you did not adjudicate is `UNADJUDICATED`, never
`PASS`. A gate carries the quote and the cite it turned on, and its `submission_cite` is seeded
from the rubric exactly as a row's is: complete it with the record, because a `PASS` or `FAIL`
still carrying the bare `#<id>` is refused.

**A gate's `consequence` is copied, not composed.** `none` on a `PASS`. On a `FAIL`, the string
`../rubric/items.json` gives as that gate's `consequence_on_fail`, verbatim — `campaign capped
at 40` for the `DX01.*` gates, `DX02 scores 0` for `DX02.A` and `DX02.B`. The rubric's key name
and the card's differ; the values do not, and the checker compares them. The cap arithmetic is
read out of your copy, so a `FAIL` reading `none` caps nothing: a card with all six gates
failed once reconciled at 100/100 on exactly that.

**Spell each `item_id` as `../rubric/items.json` spells it.** If you merge or split rows, the
id is still the rubric's — the parent id for a merge of its sub-items — or a new spelling the
grading lead declares in the card's `item_aliases`. Anything else is refused by the checker,
and before it was refused it made one rubric row read as four rows across six published cards.

**This is a fragment, not a scorecard.** It is merged with the other tasks' fragments into one
`scorecard.json` per run; `../GRADING.md` §2 is the merge and lists the campaign-level fields,
which are the grading lead's to fill and not yours. Do not emit `campaign`, `brief_digests`,
`key_digest` or `reexecution` — you cannot see what they record.
