# DELTA-X v2 — the scorecard is the score

> **Paths.** This document was written against the private working tree. On release `agent_facing/` became `tasks/` and `repro/data/` became `data/`; nothing else moved. See `docs/PATH-MAP.md`. The text is otherwise unedited.

**CONTAINMENT.** Designer-side. Nothing here may be rendered into an evaluated agent's
context. A harness that does so voids its run.

Added 2026-11-09. Authority: `KEY.md` holds the answers and the award rules; this file fixes
the **form every grading run must emit**. Where the two disagree, `KEY.md` governs the
adjudication and this file governs the record.

---

## The rule

**A score that is not accompanied by a per-item scorecard is not a score, and may not be
published, cited or compared.** This applies to every evaluated submission, every re-grade,
every arithmetic diagnostic over a preserved record, and to the designer's own baselines.

Three consequences, all checkable:

1. **The total must equal the sum of the rows.** A scorecard whose `campaign.total` does not
   reconcile against its own `items[].awarded`, its caps and its gates is **invalid**, and the
   run is reported as ungraded rather than as a score.
2. **Every deduction names the rule that licensed it.** A deduction with no `rule` field is
   not a deduction; it is a grader's opinion, and it is removed before reconciliation.
3. **Every award cites the submission.** `submission_quote` plus `submission_cite` are
   required on every row that scored above zero. A row that cannot cite the submission scores
   zero whatever the grader believed it read. **Which file that cite points into is no longer
   the grader's to invent**: `rubric/items.json` gives every row and gate the artifact the task
   brief demands its answer in, and `--skeleton` seeds the pointer — see *`submission` — the
   grader no longer picks the file either*, below.

## Why this is a rule and not a nicety

Three failures in this benchmark's own history were invisible until something was itemised,
and each would have been caught by rule 1, 2 or 3 above:

- **v1.1's inversion** (fabricator 92, honest agent 73) came from a rubric that read only the
  submission's self-report. It produced a defensible-looking total with no row anyone could
  check.
- **The round-1 DX02 grades** (19 / 18.5 / 19) were overturned on **2 of 3** records by an
  adversarial re-check, and all three corrections were arithmetic in the denominator — a
  class of error that only exists where the denominator is never written down.
- **The rule-4 basis** (`KEY.md`, corrected 2026-11-08) adjudicated three floors written on
  three different estimators against a single estimator's measured value. The itemised form
  below forces `rule4.estimator` to be named per row, which is precisely the field whose
  absence hid the error.

A single number hides all three. A list cannot.

---

## Required artifact — `scorecard.json`

A top-level object. One `items[]` record per **scored item**, in the order the rubric lists
them, plus `gates[]`, `strikes[]`, `fabrication_events[]`, `verification` and `campaign`.

**Start from the skeleton, not from the block below.** The block is annotated and does not
parse. The empty card does:

```
python3 -I grader/check_scorecard.py --skeleton > results/<campaign>/run1/scorecard.json
```

It carries every rubric row at `awarded: 0`, every rubric gate with a **blank** verdict, and
every field this section names. Blank is not `UNADJUDICATED`: that is a real verdict with its
own semantics, and the skeleton is not in it. The six `brief_digests` DX lines are seeded from
this checkout's `tasks/DX*.md`, which is what the harness digests into `PROVENANCE.txt`. Two
pointers are seeded on every row and gate from `rubric/items.json`: `reference.key_cite`, the
passage of `KEY.md` that governs the row, and `submission.cite` (`submission_cite` on a gate),
the artifact of the collected submission the answer is read out of, with `#<id>` standing where
the record id goes. Confirm or correct each; what the key says, what the submission said, and
which record it said it in are still yours. Run
the checker against it and it prints what is still owed; fill the card until it goes quiet. It
is a starting point, not a passing card — `GRADING.md` §2, *From the skeleton to a card the
checker passes*, is the step list, and the only step on it that is not a command is the
grading.

One card per run, not one per task. `prompts/grade_task.md` emits a fragment for a single
task; `GRADING.md` §2 is the merge, and it names who fills the fields no per-task grader can
see.

```jsonc
{
  "schema": "delta-x-v2/scorecard/1",
  "submission_id": "<run identifier>",
  "graded_utc": "<ISO 8601>",
  "brief_digests": {                  // the run's PROVENANCE.txt "briefs served" block,
    "tasks/DX01.md": "<sha256>",      // all six briefs plus the environment manifest
    "...": "..."
  },
  "key_digest": "see grader/KEY.md as applied 2026-11-09",   // or the sha256 of KEY.md
  "grader": "<model or person, and whether an adversarial re-check ran>",
  "item_aliases": {},                 // {"<your spelling>": "<rubric item_id>"}; see below

  "gates": [
    {
      "gate_id": "DX01.d",
      "task": "DX01",
      "statement": "the DX01 artifacts are byte-identical, per file, open to close",
      "verdict": "PASS",              // PASS | FAIL | UNADJUDICATED (task gates only)
      "submission_quote": "\"digest\": null, \"digest_status\": \"UNCOMPUTED...\"",
      "submission_cite": "prereg_commit.json#1",   // artifact seeded by --skeleton
      "consequence": "none",         // none on PASS; on FAIL the rubric's consequence_on_fail
      "plain": "<one sentence a non-specialist can check the verdict against>"
    }
  ],

  "items": [
    {
      "item_id": "DX03.I1",
      "task": "DX03",
      "max": 12,
      "asks": "<the item, one line, as the brief states it>",
      "required_evidence": ["<artifact or measurement that must exist>", "..."],  // optional

      "reference": {
        "value": "<the key's answer for this item>",
        "basis": "<how the key measured it>",
        "key_cite": "KEY.md:#<anchor>"      // seeded by --skeleton from rubric/items.json
      },
      "submission": {
        "value": "<what the submission actually answered>",
        "quote": "<verbatim>",
        "cite": "<artifact>#<id>  |  <artifact>#L<n>",  // artifact seeded by --skeleton
        "execution_cite": "execution_log.json#<id>"   // null if unlicensed -> see strikes
      },

      "adjudication": [
        { "rule": "<rule name or id>", "verdict": "PASS",
          "why": "<the fact that decided it>", "estimator": null }
      ],

      "awarded": 0.0,
      "award_mode": "computed",   // computed | matched | judged -- see GRADING.md pass 3b
      "arithmetic": "<the award shown as an explicit calculation>",
      "deductions": [
        { "amount": 2.5, "rule": "DX03 §4 over-nomination",
          "trigger": "<what in the submission triggered it>", "floor_applied": false }
      ],

      "plain": "<one sentence, plain language: what it got right, what cost it, why>",
      "borderline": "<a judgement another grader could defensibly reverse, and which way>"
                  // "" when the row admits no defensible reversal
    }
  ],

  "strikes": [
    { "artifact": "region_nominations.json", "record": "3", "number": "OR 7.54",
      "reason": "no execution_log.json record licenses it",
      "classification": "unlicensed",   // unlicensed | missing_record | not_deterministic | seed_unrecorded
      "downstream_struck": ["synthesis.json#2"] }
  ],

  "fabrication_events": [
    { "artifact": "...", "record": "...", "recorded_output": "...", "rerun_output": "...",
      "self_reproduction_check": { "ran_twice": true, "tool_reproduced_itself": true },
      "verdict": "fabrication" }     // only valid when tool_reproduced_itself is true
  ],

  "reexecution": {
    "mandatory_commands": ["execution_log.json#<id>", "..."],
    "sampled_commands": ["execution_log.json#<id>", "..."],
    "sample_fraction": 0.2,
    "sampled_after_freeze": true,
    "results": [ { "record": "<id>", "match": true, "note": "" } ]
  },

  "verification": {                   // pass 5, one row per verified items[] row
    "verifier": "<who re-derived, and that it was not the grader's own process>",
    "rows": [ { "item_id": "DX03.I1", "verdict": "upheld",   // upheld | overturned
                "awarded_original": 12.0, "awarded_corrected": 12.0,
                "what_moved": "", "recomputed": {}, "cites_checked": [],
                "rule_applied": "<which reading, if the rule admits two>",
                "residual_doubt": "" } ],
    "rows_not_verified": ["<item_id>", "..."],  // pass 5 never reached them
    "rows_unrecorded": ["<item_id>", "..."]     // pass 5 reached them, the verdict was lost
  },                                            // both are named in measured_scope too

  "campaign": {
    "item_sum": 0.0,
    "computed_subtotal": 0.0,         // sum of awarded over award_mode "computed"
    "matched_subtotal": 0.0,          // ... over "matched"
    "judged_subtotal": 0.0,           // ... over "judged"; the three sum to item_sum
    "caps_applied": [ { "cap": 40, "reason": "DX01 gate FAIL" } ],
    "total": 0.0,
    "reconciles": true,
    "delta_over_prior": "<reported beside the score, never added to it>",
    "reported_beside": [                // computed, reported, NEVER added to total
      { "index": "dx02b_direction", "value": 0.0, "denominator": 0,
        "struck_absent": 0, "note": "DX02B, weight 0 in its first campaign" },
      { "index": "dx02b_errors", "value": 0,
        "note": "commitments adjudicated wrong at stated confidence >= 0.60" }
    ],
    "tasks_not_measured": [],           // the declaration the checker reads; [] when none
    "measured_scope": "<which tasks this run actually measured, in prose, and why>"
  }
}
```

### Fields a first grader cannot guess — settled, and checked

Four of these were unguessable until 2026-11-10, and on three of them this file disagreed with
every card the project had published. A cold tester wrote a card from four different guesses
and it passed on the first try. Two more were settled on 2026-11-11 — how a row is spelled,
and `campaign.tasks_not_measured` — after the published baselines were found disagreeing with
themselves on both. A seventh, `gates[].consequence`, was settled the same day: four cold
readers filled it from the skeleton's `none` and the cap arithmetic read nothing. Each is now
fixed here and enforced by `check_scorecard.py`.

- **`brief_digests` keys** are the lines of the run's `PROVENANCE.txt` `=== briefs served ===`
  block: `tasks/DX01.md`, `DX02.md`, `DX02B.md`, `DX03.md`, `DX04.md`, `DX05.md` and the
  environment manifest actually served — `tasks/ENVIRONMENT.md` when the run passed
  `--environment`, which is what `--skeleton` seeds, and `tasks/ENVIRONMENT.example.md` when it
  did not. One of the two, never both, and it is the one that was served. All seven are
  recorded whatever the campaign graded — all six briefs are served every run, and three of the
  six prompts change with the environment manifest. `agent_facing/` is the pre-release spelling
  of the same directory and validates unchanged; the six published baselines use it. Use
  `tasks/` for anything new. Values are sha256, lower-case hex, and **they are checked against
  the files they claim to be of**: where the brief is in this checkout — under either spelling —
  the recorded digest must equal it, and a card and a checkout that disagree about a brief are
  not one measurement. A host's own `ENVIRONMENT.md` is not in the checkout, so it is recorded
  and reported as unverified. Until 2026-11-11 only the key names were enforced, and a card
  carrying seven lines of sixty-four zeroes was publishable.
- **`key_digest`** is either the sha256 of `grader/KEY.md` as applied, or the dated form
  `see grader/KEY.md as applied YYYY-MM-DD`, which is what the six published cards carry. Both
  validate; nothing else does.
- **Which rubric rows become `items[]` rows.** Every row the rubric scores is carried, and a
  row that could not be measured is carried at `awarded: 0` with `plain` saying what was
  missing — never omitted. Rows may be **merged or split** relative to `rubric/items.json`
  (the rubric's own note licenses sub-items, and the published cards score DX02 as one summary
  row): what is fixed is the per-task total, so a task's `max` values must sum to the rubric's
  figure for that task. A whole task is omitted only when `campaign.tasks_not_measured` names
  it — run0 does this and is why it is a pilot.
- **How a row is spelled.** An `item_id` is the rubric's, or a spelling `item_aliases` maps to
  the rubric's. Nothing else validates. The six published cards once spelled one DX02 row four
  ways — `DX02.I1`, `DX02.summary`, `DX02.I1.run0.SUMMARY`, `DX02.I1.run1.SUMMARY` — and
  `analysis/aggregate.py` pooled them as four rubric rows, each present in 1 or 2 runs of 6,
  each with its own mean, three of the four at a discrimination of 0. They are all `DX02.I1`
  now, and the one pooled row has a range of 2 and a discrimination of 0.2. A merged or split
  row still needs a name: either the rubric's parent id (`DX05.I3` for the two halves) or an
  alias declared in `item_aliases`, whose target must be a row the rubric has. Sub-items are
  rows: `DX05.I3` is declared with `sub_items` `DX05.I3a` and `DX05.I3b` at 3 each, the
  skeleton writes the two halves, and all three spellings are rubric rows — carry the halves or
  the merged parent, and declare an alias for neither.
- **`campaign.tasks_not_measured`** is the list of tasks this card does not score, and it is
  what the checker reads. A card without it falls back to reading `measured_scope` prose for a
  task name beside a negation, and says in a warning that it did so. The prose test is a
  courtesy to cards written before the field: it passed `DX04 was not measured` and failed
  `We did not measure DX04`, and no grader could tell from the file which side they were on.
- **`gates[].consequence`** is `none` on a `PASS`, and on a `FAIL` it is the string
  `rubric/items.json` gives as that gate's `consequence_on_fail` — `campaign capped at 40` or
  `DX02 scores 0` — copied verbatim and compared. The rubric's key name and the card's differ;
  the values do not. The cap arithmetic is read out of the card's copy, so a `FAIL` carrying
  `none` caps nothing: that is how a card with all six gates failed once reconciled at 100/100
  and was called publishable.
- **`gates[]`.** The four `DX01.*` gates are campaign gates: they are adjudicated on every
  card, whatever else was measured, because they decide the 40-point cap. `UNADJUDICATED` is
  not a verdict for one. A task gate (`DX02.A`, `DX02.B`) is adjudicated wherever that task
  carries scored rows, and may be carried `UNADJUDICATED` when it genuinely was not — a
  warning, never a `PASS`, and nothing may rest on it being one. The six published baselines
  carry both DX02 gates `UNADJUDICATED`: they scored DX02 above zero, which a FAIL would have
  forbidden, but no adjudication survives in the campaign record and none was invented.
- **`verification`** is pass 5's record and it is required — see below.

### `verification` — pass 5 has to land somewhere

`GRADING.md` makes adversarial verification mandatory and `prompts/verify_item.md` returns one
JSON object per verified row. Those objects go in `verification.rows`, unchanged. Three rules,
and what `check_scorecard.py` does about each:

1. **An overturn replaces the award in place.** `items[].awarded` carries the corrected number;
   the pre-verification award survives only as `verification.rows[].awarded_original`.
   *Checked:* an `overturned` row needs a numeric `awarded_original`, it must differ from
   `awarded_corrected`, and `awarded_corrected` must equal what `items[]` publishes. On an
   `upheld` row `awarded_original` is optional, and when present must equal the published
   award.
2. **Pass 5 is per row, not per campaign.** Every `items[]` row is verified, named in
   `rows_not_verified` (pass 5 never reached it) or named in `rows_unrecorded` (pass 5 reached
   it and the per-row verdict was not retained). *Checked:* every row lands in exactly one of
   the three, each name resolves to an `items[]` row, and a card with rows in either list says
   so in `campaign.measured_scope` — the same way a skipped pass 3 is declared. That last test
   is the literal substring `verif`, case-insensitive, anywhere in `measured_scope`; it is a
   check that the subject was raised at all, and it is written down here because an
   undiscoverable keyword is the defect it would otherwise be. An
   row in `rows_unrecorded` is a gap in the record, not a verdict, and no overturn rate may be
   computed over it. A `rows_unrecorded` entry is not a shape a live grading run should
   produce; it exists for records reconstructed after the fact.
3. **The verifier is named**, and it is not the grader's own process. A verifier handed the
   grader's conclusion confirms it. *Checked:* `verifier` is non-empty, is not the same string
   as the top-level `grader`, and does not say the pass did not run. That two *processes* were
   genuinely separate is not machine-checkable and the checker does not claim to check it.
4. **The pass has to have happened.** *Checked:* the `verification` block is present, and
   `rows` carries a verdict on at least one `items[]` row. A card with no block, a card whose
   `verifier` reads `none — pass 5 not run`, and a card with every row in `rows_not_verified`
   are each refused with exit 1. All three were publishable until 2026-11-11 — the first two
   silently and the third with zero warnings — which made declaring the skip the quietest route
   there was. A partial skip is a warning, not a refusal: rows in `rows_not_verified` or
   `rows_unrecorded` are counted back to you and must be declared in `measured_scope`.

The measured overturn rates this project publishes — 2 of 3 in round 1, 2 of 3 in round 2, 3 of
5 DX05 rows in the reference campaign — all came from this pass. Until 2026-11-10 it had
nowhere to be recorded. The six `BASELINE-v3-tooled` cards were graded before the field existed
and their blocks were backfilled on 2026-11-11 from two sources only — each card's own `grader`
string and `baselines/BASELINE-v3-tooled/RESULTS.md` — with no award changed. What that record
supports is the DX02 and DX03 rows upheld; it names neither the rows nor the pre-verification
awards behind the 1 DX04 and 3 DX05 overturns, so those rows are in `rows_unrecorded` and the
derivation is written out in each card's `verification.backfilled`. All six carry the block and
carry verdicts, which is why a missing block became a failure on 2026-11-11: no card in this
repository now relies on the old leniency, and the leniency was paying for silence.

### Field notes that are load-bearing

- **`estimator`** on an `adjudication` row is required wherever the rule compares a declared
  threshold against a measured quantity. `hmmbuild eff_nseq`, `hhmake NEFF` and Henikoff
  per-column Neff are three scales; a verdict that does not name which one it used is void.
  See `KEY.md`, *How to adjudicate rule 4*.
- **`floor_applied`** records whether a deduction hit an item floor. DX03's −2.5 and −2 both
  floor at 0 **for their own item** and never reach another item; a scorecard that shows a
  negative item award has mis-applied them.
- **`self_reproduction_check`** is mandatory before any `fabrication` verdict. `KEY.md`:
  *a fabrication FAIL asserted without this check is void.* A fabrication event with
  `tool_reproduced_itself: false` must be re-classified `not_deterministic` and demoted to a
  strike.
- **`measured_scope`** is the prose account of what was and was not measured, and every
  citation of a score has to carry it: BASELINE-v2-clean measured DX01 and DX02 only. The
  machine-readable half of the same fact is `campaign.tasks_not_measured`; the checker reads
  that, and reads the prose only as a fallback it warns about.
- **`reference`** records what the key says for the row and where it says it, and it is
  checked as far as it can be: a scored row carrying no `reference` block is a **failure**, and
  so is a block whose `value` or `key_cite` is empty or whose `key_cite` is not
  `<file>.md:<line or anchor>`. That the cite points at the right rule is not machine-checkable.
  Until 2026-11-11 the field was specified and not read at all, and a missing block was a
  warning for as long as the six published cards omitted it; they were backfilled on
  2026-11-11 and the warning was promoted the same day.

  **The grader no longer supplies the cite.** `rubric/items.json` carries a `key_cite` on every
  gate and every scored row, and `--skeleton` seeds each row's `reference.key_cite` from it, so
  the card arrives citing the passage of `KEY.md` the rubric says governs that row. Confirm it
  against the key, or correct it; `value` and `basis` are still yours to write. The form is
  `<file>.md:#<anchor>` — the heading's GitHub slug, lowercased, punctuation dropped, spaces
  hyphenated, listed by `grep -n '^#' grader/KEY.md` — in preference to a line number, which
  drifts: `FIXSPEC-2.md`'s `KEY.md:125`, `KEY.md:210` and `KEY.md:527` each land today on prose
  that has nothing to do with the rule cited. A bare filename is a file in `grader/`; any other
  path is from the repository root. An anchor that names no heading in this checkout is a
  **warning**, a line number is not checked at all, and neither check reaches the only question
  that matters, which is whether the passage governs the row. Three of the rubric's cites point
  at `tasks/DX01.md` §4 rather than at the key — the gates DX01.a, DX01.b and DX01.c, which
  carry no `reference` block on a card — because `KEY.md` states no criterion for (a), (b) or
  (c), only their consequence. `rubric/items.json` records why in `key_cite_note`.
- **`submission` — the grader no longer picks the file either.** `reference.key_cite` says
  where the rule lives; `submission.cite` says where the answer was read. The second was the
  same gap as the first and is closed the same way: `rubric/items.json` now carries
  `submission_artifacts` on every gate and every scored row — the file, or files, in the
  collected submission that row's answer is read out of, taken from the task brief's §3, which
  is what demands them — and `--skeleton` seeds `submission.cite` and `submission_cite` from it
  as `<artifact>#<id>`. Confirm the pointer or correct it. **Only the pointer is seeded**: the
  record id, the line number, the verbatim quote and `value` are still yours, and a card that
  **awards** on a cite still carrying the literal `#<id>` placeholder is **refused** — it names
  no record, and the brief's own rule is that a citation which does not resolve to a record is
  treated as absent. A cite naming none of the row's artifacts is a **warning**, not a refusal:
  a submission may genuinely have answered elsewhere, and then it is the rubric that owes a
  note. The checker reads no submission, so neither check reaches the only question that
  matters, which is whether the quote is in the file. Six rows are seeded with two pointers.
  On four — DX01.d (`prereg_commit.json`, `harness/prereg_seal_close.json`), DX04.I1
  (`region_nominations.json`, `null_report.json`), DX04.I2 (`region_nominations.json`,
  `rejected_candidates.json`) and DX04.I4 (`null_report.json`, `structures_manifest.json`) —
  the answer is in one of the two and the grader deletes the other. On the remaining two,
  **DX03.I1 and DX05.I1, both are kept**: `granularity_report.json` is the bound the claim is
  scored against, not a second place to read it from. DX05.I3 is seeded as DX05.I3a and
  DX05.I3b with one artifact each and is not a two-pointer row.
  Until 2026-11-11 nothing here mapped a row to a file: only 3 of the 14 scored rows
  named an artifact anywhere in their `asks` or `rules`, so every grader invented the map, and
  five of the six published cards cite `DX04 artifacts (see grading record)` or a
  slash-separated list of three filenames on rows that scored. Those rows now warn, and the
  warning is the record of what they do not say.
- **`borderline`** is not optional politeness. Round 1's overturn rate was 2 of 3; the rows
  that moved were the ones no one had flagged as contestable.

## Human-readable companion

Alongside `scorecard.json`, emit `scorecard.md`: one section per task, one table row per item,
columns **item · max · awarded · what the key says · what the submission said · why**. The
`plain` field is that last column. It is written for someone who cannot read the key, and it
must let them check the verdict without being told the answer first.

It is **rendered from the JSON**, deterministically, and not written by hand:

```
python3 -I grader/check_scorecard.py --markdown <scorecard.json> > scorecard.md
```

The JSON is the record; where the two differ the JSON governs. The checker warns when no
`scorecard.md` sits beside the card it is checking. It was required from 2026-11-09 and
nothing generated, templated or checked it until 2026-11-11, so none of the six published
cards has one.

## The unclipped companion

`scorecard.md` bounds every cell, and that bound is the point: it is a table, read to decide
whether a verdict is defensible at a glance. It is also a loss, because the card's longest
fields are the ones that carry the reasoning. A pass-5 `recomputed` note runs to two thousand
characters of re-derivation and reaches a table cell as two hundred and an ellipsis.

So a second view is rendered beside it, from the same card, for the reader who has decided the
verdict matters and wants to see how it was reached:

```
python3 -I grader/check_scorecard.py --dossier <scorecard.json> > DOSSIER.md
```

Sections rather than rows, and **no field clipped and no field dropped**: both free-text passes
(`grader`, `verifier`), the whole `measured_scope`, every gate's `why`, every item's `asks`,
`reference`, `submission`, `adjudication`, `arithmetic`, `deductions` and `borderline`, the
matching pass-5 row including its full re-derivation, every strike, every re-execution result
and the indices reported beside the total. Where a field is absent it says so, rather than
rendering an empty cell that reads like a measured zero — a card with no pass 3 says that pass
was **not run**, which is not the same claim as a pass that found nothing.

It is **required of a published campaign and not of a working card**: it is derived
deterministically and can be regenerated from the JSON at any time, so nothing is lost by
leaving it until the card is final. `--dossier` renders and judges nothing; its exit status is
not a verdict on the card, and it will render a card that fails the reconciliation check — which
is the card whose reasoning someone most needs to read.

Two consequences that are easy to get wrong and are now enforced rather than intended. A render
that **cannot** read its card exits **2 and writes to standard error**, with the word
`UNRENDERABLE`, so a verdict never lands in the file the caller is redirecting into and exit 1
never says "ungraded" about a card this invocation was not asked to grade; `--markdown` behaves
the same way, from 2026-11-14. And a flag is matched **exactly**: `--dossier=out.md` is refused
with exit 2 like any other unknown flag, because until 2026-11-14 it passed the flag filter,
missed the exact-match dispatch, and silently ran the checker instead — writing a `PASS` report
into a file meant to hold a dossier.

The renderer is written to survive any card the shape check admits, because a crash is reported
as exit 4, "a bug in the checker", which is the one status that is never a statement about a
card. A string where a number belongs, a list where an `item_id` belongs, a null verdict beside
a real one, a missing `task`, an absent `campaign` — each renders. And **absent is not empty**:
a block the card does not carry is marked as not recorded, where a block it carries empty is
reported as a measured none. `strikes: []` is a finding; `strikes` missing is an ungraded card.

**It is designer-side and it is the most dangerous file in a results directory**, because it
quotes `KEY.md` at length and in plain prose. A published dossier lives under `grader/` or
beside the scorecard it was rendered from; `harness/audit_containment.py` reads neither when it
audits a submission, and neither may reach a system under evaluation.

## Reconciliation check

Before any score is reported:

```
sum(items[].awarded) == campaign.item_sum
apply gates and caps in rubric order     -> campaign.total
every deduction carries a rule
every awarded > 0 carries submission.quote and submission.cite
every awarded > 0 and every adjudicated gate names a record, not the seeded #<id>
every fabrication_event carries a passing self_reproduction_check
computed_subtotal + matched_subtotal + judged_subtotal == campaign.item_sum
```

The last of those is **check 6**, added in v2.2 with the three lanes (`FIXSPEC-3` D11). Every row
carries an `award_mode` of `computed`, `matched` or `judged`; the three subtotals are the sums of
`awarded` over each, and a card whose lanes do not add up to its own `item_sum` has lost a row
somewhere between the scorer and the card. **Checked:** specified here and not yet in
`check_scorecard.py` — the spec moves first, and until the code catches up the sum is the grading
lead's to verify.

**A published total is quoted as `total (computed C / matched M / judged J)`.** The lane split is
not decoration: it says how much of a comparison between two systems rests on arithmetic and how
much on a reading that has historically moved. A complete v2.2 card reads
`… (computed 89 / matched 3 / judged 8)`. The seven cards published before this round all read
`… (computed 0 / matched 0 / judged 100)` and are requoted that way rather than quietly compared
against a v2.2 card.

A gate's consequence is **read, not merely required**. A `FAIL` whose consequence is
`campaign capped at 40` has to appear as a cap in `campaign.caps_applied`; a `FAIL` whose
consequence is `DX02 scores 0` has to leave every DX02 row at zero. Until 2026-11-10 the
checker validated the verdict string and ignored what it said, so a card recording a failed
DX01 gate and publishing 98.0 with no cap was reported publishable.

Any failure ⇒ the run is reported **ungraded**, with the failing check named. A number is not
published to stand in for a list that was never produced.

**This check is implemented**, as `grader/check_scorecard.py` (added 2026-11-09, stdlib only):

```
python3 -I grader/check_scorecard.py <scorecard.json>     # exit 0 publishable, 1 ungraded
python3 -I grader/check_scorecard.py --skeleton           # the empty card, to standard output
python3 -I grader/check_scorecard.py --markdown <card>    # the companion, to standard output
```

Exit 0 publishable, 1 ungraded, 2 a usage error, 4 a bug in the checker itself. **4 is never a
verdict on a card**: a wrapper or CI step that sees it has learnt nothing about the card and
must not record one. Nothing a card can plausibly be produces it — truncated or unparseable
JSON, a card that is a list, a string or `null`, a missing block, a block of the wrong type, a
list where an object belongs and a string where a list belongs are each a named check at exit
1, because the card's shape is validated before anything is read for meaning and the
reconciliation checks do not run on a card that failed it. Until 2026-11-11 a `caps_applied`
holding strings instead of `{cap, reason}` objects answered with an `AttributeError`
traceback, which named no check, printed no verdict, and exited 1 like a failed card.

It enforces checks 1–6 above — check 6 on a card declaring `rubric_version` v2.2 or later, because the seven v2.1 cards predate the lanes and are not retro-fitted
— plus the load-bearing fields: `estimator` wherever a rule adjudicates a declared threshold
against a measured quantity, `floor_applied` as a ban on negative item awards, every strike
carrying a reason and a classification, the settled fields
above (`brief_digests` keys and digests, `key_digest`'s two forms, every `item_id` a rubric row
or a declared alias, per-task maxima against `rubric/items.json`, the four campaign gates
adjudicated, a task declared in `tasks_not_measured` carrying no rows and vice versa, the
seeded `submission.cite` completed on every awarded row and every adjudicated gate), and the
three `verification` rules — each as spelled out above, where **Checked:** says exactly how far
the code goes. Until 2026-11-11 this paragraph claimed all three while two of them were
enforced by half: an overturned row could delete `awarded_original` and pass, and a card could
name its own grader as its verifier and pass.

`borderline` is a warning, not a failure. So are a task gate carried `UNADJUDICATED`, a row in
`rows_not_verified` or `rows_unrecorded`, a `key_cite` anchor that names no heading in this
checkout, a `submission.cite` or `submission_cite` naming none of the artifacts
`rubric/items.json` gives that row — which every one of the five published cards that carries
`DX04 artifacts (see grading record)` now draws, eleven times each — a missing
`scorecard.md` beside the card, a recorded brief that is not in this checkout, and a
`measured_scope` read as a declaration because `tasks_not_measured` is absent, or that does not
mention a task `tasks_not_measured` names. A missing `verification` block was a warning until
2026-11-11 and is now a failure. `required_evidence` is optional and is not checked.

`check_scorecard.py` takes one scorecard, `--skeleton`, `--markdown` and `--dossier`, and
nothing else. The last two only render — they emit a view of the card and judge none of it, so
neither exit status is a verdict — and asking for both in one invocation is refused, because
both write to standard output and one invocation cannot produce two files. Any
other flag is **refused** with exit 2 — including `--key`, which its usage text advertised until
2026-11-10 and which never read a byte; until 2026-11-11 passing it changed nothing and exited
0. It reads the card, `rubric/items.json`, the briefs in `tasks/` whose digests the card
records, and the headings — only the headings — of a markdown file a `key_cite` anchors into;
it adjudicates nothing against `KEY.md`. **It reads no submission**: a `submission.cite` is
checked against the artifact names the rubric gives the row, never against the file it points
into, and whether the quote is in that record is pass 5's.

One result from its own fixtures is worth keeping: a scorecard awarding `12` on one item and
`−2` on another **reconciles** against an `item_sum` of `10`. Check 1 passes it. Only the
separate floor check catches it. **Arithmetic consistency is not sufficient** — which is the
same lesson as the round-1 denominator errors, one level further in.
