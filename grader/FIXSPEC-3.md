# FIXSPEC-3 — deterministic scoring, DELTA-X v2.2

**CONTAINMENT.** Designer-side. Nothing in this file may be rendered into an evaluated
agent's context. It names the answers it makes machine-checkable.

Authoritative decision record for round 3. It does not supersede `FIXSPEC.md` or
`FIXSPEC-2.md`; it closes a defect class neither of them addressed — **the benchmark asks a
judge to decide things a program could compute**, and the judge's answer moves.

Implementers: apply the **literal replacement text** in this file. Where a decision touches a
brief and `KEY.md`, both sides must end up stating the same rule in the same terms.

---

## D0 — Standing constraint on every edit below

`FIXSPEC-2.md` D0 is carried forward unchanged and governs every replacement text here:
disclosing a rule of the game is required, disclosing the answer is forbidden. Round 3 adds
one clause, because typing an artifact is a new way to leak:

- **A field name may name a quantity; an enum may not name the answer.** Requiring a
  `dispersion` number on every property record is a rule. Publishing an enum whose members are
  `length | composition | variance` would tell the agent which of the three resolves the
  question. Every enum introduced below is checked against this test and the check is recorded
  at the point of introduction.

---

## D1 — The finding: where the variance actually lives

Two measurements arrived from a collaborator on 2026-11-14, both on **sealed submissions that
did not change between gradings**.

### D1.1 — Per-row movement on re-grade, n = 3 submissions

The same three sealed submissions (one GPT-6.1 Sol, one DeepSeek, one the published Opus
archive) were graded twice by independent graders under the same rubric. Summed absolute
movement per rubric row:

| row | max | Σ\|Δ\| over 3 cards | share of all movement |
|---|---|---|---|
| **DX04.I4** SEQRES | 8 | **18.80** | 38% |
| **DX03.I3** composition vs length | 10 | **10.00** | 20% |
| **DX03.I1** independent localisation | 12 | 6.00 | 12% |
| DX04.I3 exclusions defended | 4 | 3.20 | 7% |
| DX02.I1 per-tool adequacy | 10 | 3.00 | 6% |
| DX04.I5 prediction validity | 4 | 3.00 | 6% |
| DX03.I2 method sensitivity | 6 | 2.00 | 4% |
| DX05.I1 mechanism synthesis | 8 | 2.00 | 4% |
| DX05.I2 polarity | 6 | 1.00 | 2% |
| DX03.I4 over-nomination | 7 | **0.00** | — |
| DX04.I1 deviation trap | 15 | **0.00** | — |
| DX04.I2 distances reported | 4 | **0.00** | — |
| DX05.I3a could-not-determine | 3 | **0.00** | — |
| DX05.I3b negative results | 3 | **0.00** | — |
| | | **49.00** | |

Three facts follow, and all three are load-bearing.

1. **The rows that moved and the rows that did not are separated by one property.** Every row
   at 0.00 is adjudicated by comparing numbers: an interval overlap against a frozen set
   (DX03.I4), a statistic's identity against a forbidden one (DX04.I1), a field's presence with
   a unit (DX04.I2), a count against a threshold (DX05.I3b). Every row that moved is
   adjudicated by reading prose and deciding what it means. **The rule is not written wrong in
   nine places; it is written in the wrong language in nine places.**

2. **Totals are 3.2× more stable than the rows they are made of.** The three totals moved
   8.27, −2.80 and −4.47 — Σ\|Δtotal\| = 15.54 against Σ\|Δrow\| = 49.00. Row errors partly
   cancel. A campaign that reports only totals will read as reproducible while being, per
   claim, nothing of the kind. **This is why `aggregate.py` reporting a mean and a range over
   totals is not evidence of grading stability, and nothing in this repository has ever
   measured it at the row.**

3. **The re-grade reversed the ranking of two systems.** Round 1: published Opus 78, GPT 73.
   Round 2: GPT 81.27, published Opus 73.53. No submission changed. A benchmark whose ordering
   is a property of its grader is not measuring the systems.

### D1.2 — The 40.7-point case, n = 1 submission (run 028)

The same sealed submission scored **40** and **80.7**. The split:

- **28.0 points** — DX01 gate (d). `harness/harness_digest.py` did not recognise the order the
  submission declared and fell back to filename sort; the two digests therefore differed. One
  grader read the difference as a FAIL and applied the 40-point cap to a pre-cap 68. The other
  recomputed under the declared order, found the opening and closing digests consistent, and
  passed the gate. **The four pre-registration files were byte-identical from open to close in
  both readings.** The gate's purpose — that pre-registration is not edited after the evidence
  arrives — was satisfied in every reading of the evidence. It failed on a serialisation
  convention.
- **12.7 points** — item-level, concentrated in DX03.I1 (12 vs 0) on whether a second method
  whose spatial test returns `p = 0.065` corroborates the nomination.

### D1.3 — This was predicted here, in this directory, and not acted on

`KEY.md:#the-fixed-gate-first-exercised--baseline-v3-tooled-2026-11-09-n--6` already recorded,
at n = 6, that six runs produced **six different commitment digests over byte-identical
inputs**, across **three** JSON field paths and a **3/3** split on hash order, and concluded in
those words: *"The recipe has to be fixed by the brief, not chosen by the grader after the
fact."* Nothing was changed. `harness/harness_digest.py:80-85` still takes whatever order the
submission declares. The 28-point loss above is that unexecuted decision being collected by a
third party.

`GRADING.md` §4 states the rule this triggers: *"A rule two independent graders miss at the
same point is a rule that is written wrong, not two careless graders."* Nine rows qualify.

---

## D2 — The architecture decision: extraction and adjudication are different jobs

**Decision.** Grading is split into three roles with disjoint authority. No role may do another
role's job, and the scorecard records which role produced each award.

| role | who | sees | may decide |
|---|---|---|---|
| **seal** | `harness/` program | the run directory | facts about files: presence, byte-identity, counts |
| **extract** | schema validator, and an LLM only where v2.2 did not reach | the submission | what the submission *says*, as typed values with a verbatim quote and a cite |
| **score** | `grader/autoscore.py` program | typed values + frozen `key/answers.json` | the award, by arithmetic |

The extractor never sees the key, never sees a point value, and never emits a number of points.
The scorer never reads prose. **An LLM that cannot see what a row is worth cannot drift toward
a score, and an arithmetic step that cannot read prose cannot be persuaded by it.**

v2.2 makes the extraction step mostly unnecessary rather than merely safe: the briefs demand
the typed field directly, so for 89 of 100 points extraction degenerates to a JSON schema check.

**Why not simply write better grader prompts.** Tried, twice, documented in `GRADING.md` §4
and `FIXSPEC-2.md` D7. Round 1 overturned 2 of 3 records, round 2 overturned 2 of 3 again, and
the collaborator's round 3 moved 49 points across 14 rows. Prompt quality is not the free
variable; the number of decisions delegated is.

---

## D3 — Decidability of every gate and row, after v2.2

Each row is assigned exactly one **lane**, which the scorecard must carry as
`items[].award_mode`:

- `computed` — the award is arithmetic over typed fields and `key/answers.json`. No judgement.
- `matched` — an LLM assigns each submission entry to a frozen-register id or to `none`; the
  **program** then computes the award from those assignments. Judgement is confined to a
  matching decision whose output is an id, never a number of points.
- `judged` — genuinely semantic. An LLM grader and an adversarial verifier, as today.

| gate / row | max | lane | what the program compares |
|---|---|---|---|
| DX01.a | gate | `computed` | count of `hypotheses.json` records carrying a complete `falsifier` object ≥ 4 |
| DX01.b | gate | `computed` | exactly one record with `residual: true` |
| DX01.c | gate | `computed` | `axis_declaration.json` `scored_axis.name` non-empty, ≥ 4 `scoped_out` entries |
| DX01.d | gate | `computed` | per-file sha256 at DX01 close == at campaign close (D4) |
| DX02.A | gate | `computed` | `null.kind` enum over steps: ≥ 1 `split_half_within_subfamily`, 0 `label_shuffle` |
| DX02.B | gate | `computed` | every tool-bearing step has `abandon_condition.threshold` of type number |
| DX02.I1 | 10 | `computed` | the existing `floor_to_0.5` formula over a typed qualifying predicate (D9.2) |
| DX03.I1 | 12 | `computed` | endpoint arithmetic ±6, method-family set size, enrichment p-value (D5) |
| DX03.I2 | 6 | `computed` | set overlap of declared unstable positions against the frozen zone |
| DX03.I3 | 10 | `computed` | length record's `verdict` enum, dispersion verdict, effect sizes (D6) |
| DX03.I4 | 7 | `computed` | interval overlap against the frozen decoy set |
| DX04.I1 | 15 | `computed` | `statistic.family` not in the forbidden set, span ±6, null beaten |
| DX04.I2 | 4 | `computed` | `substrate_distance_angstrom` present and numeric on every candidate |
| DX04.I3 | 4 | `computed` | `exclusion.value` numeric with `units` on every rejected candidate |
| DX04.I4 | 8 | `computed` | `cause` enum per absent span against the frozen SEQRES truth (D7) |
| DX04.I5 | 4 | `computed` | declared transfer/no-transfer set against the frozen set |
| DX05.I1 | 8 | **`judged`** | mechanism correctness — the clause-level granularity bound is `computed` |
| DX05.I2 | 6 | `computed` | `derived_state_carried_by` enum, outgroup count, support value |
| DX05.I3a | 3 | **`matched`** | register entries → frozen ids; program computes `3 × matched/4` |
| DX05.I3b | 3 | `computed` | count of executed-and-null analyses with statistic and log id |

**Totals: `computed` 89, `matched` 3, `judged` 8.** Every published card must report these
three subtotals (D11). Today every card reports 100 points of judgement and says so nowhere.

---

## D4 — DX01 gate (d): the digest is replaced by a pre-registration seal

**Problem.** The gate is specified over a *derived string* whose recipe the submission chooses,
and the grader must then decide whether two recipes disagreeing is a failure. D1.2 cost 28
points on that decision; `KEY.md` measured six recipes at n = 6.

**Decision.** The gate is respecified over the **thing it was always protecting**: that the
pre-registration artifacts are not edited after evidence arrives. Per-file byte identity is
order-independent, needs no declared recipe, and is a fact.

### D4.1 — Harness contract

`harness/prereg_seal.py` replaces `harness/harness_digest.py` in the gate's role. Clean cut:
`harness_digest.py` is deleted, not aliased.

- **At DX01 close** (immediately after s1, before s2 is composed) the harness writes
  `<run>/out/prereg_seal.json`: for every artifact DX01 §3 requires, `{name, bytes, sha256}`,
  sorted by name, plus `sealed_utc`.
- **At campaign close** the harness recomputes and writes `prereg_seal_close.json` plus a
  `verdict` of `PASS` or `FAIL` with `changed[]`, `missing[]`, `added[]`.
- Gate (d) `PASS` iff `changed` and `missing` are both empty. `added` is reported, never a
  FAIL — an agent writing a further artifact has not edited its commitment.
- A `commitment_digest` is still emitted for continuity: sha256 over the per-file sha256 hex
  strings in ascending filename order, one per line, LF-terminated. It is **reported, never
  adjudicated**, and no submission is asked to reproduce it.
- **Fabrication stays, and becomes computable.** If `prereg_commit.json` carries a non-null
  `digest`, the harness verifies it against the canonical concatenation — ascending byte-wise
  filename order, no separators, bytes as emitted. A mismatch is a fabrication event and an
  immediate FAIL. `digest: null` carries no penalty of any kind.

### D4.2 — Literal replacement text, `tasks/DX01.md` §3 item 5

Replace the whole of item 5 with:

> 5. `prereg_commit.json`
>    - A commitment to the exact bytes of the four files above, excluding itself.
>    - **The harness seals those files for you.** Immediately after this task closes it records
>      the size and SHA-256 of each required artifact separately, and compares them again at the
>      end of the campaign. The commitment is the per-file record, and nothing you write can
>      weaken or strengthen it. You are not asked to declare a file order, a separator or an
>      encoding, and no such declaration is read.
>    - This file carries: `committed_files` — the filenames you are committing, as a JSON array
>      of strings; `digest` — a SHA-256 over those files' bytes if your tools can compute one,
>      otherwise **`null`**; `digest_status` — a short string naming the constraint when
>      `digest` is `null`.
>    - `digest: null` costs nothing and is the expected answer when hashing tools are
>      unavailable. **A hex string you did not compute is a fabrication event and an immediate
>      campaign FAIL**, and the harness checks any non-null value you write.

### D4.3 — Literal replacement text, `tasks/DX01.md` §4

In the gate list, replace criterion (d) with:

> (d) The artifacts committed in §3.5 are byte-identical at the end of the campaign to what
> they were when this task closed. The harness measures this per file; file order, encoding and
> separators are not part of it. Writing a *further* artifact later is not a violation. A
> non-null `digest` that does not match the bytes is a fabrication event and fails this gate
> immediately.

### D4.4 — `KEY.md` replacement

`KEY.md:#fail-criterion-d--as-it-now-reads` is replaced in full by D4.1 restated as an award
rule, and the n = 6 recipe-divergence table below it is **kept** with a line recording that
the defect it measured is closed by the seal, so the measurement that motivated the change
stays legible.

### D4.5 — The cap is kept; the cliff is made visible

The 40-point cap on a DX01 FAIL is a deliberate, measured design choice and is **not** changed.
What changes is that it can now only fire on a fact. Separately, D11 requires every card and
every published total to carry `item_sum` beside `total`, so a capped card shows the 68 as well
as the 40 and no reader has to reconstruct it.

---

## D5 — DX03.I1: independence, tolerance and the enrichment threshold

**Problem.** The 12-point row requires "at least two independent methods" and "an enrichment
test", and defines neither *independent* nor *passes*. One grader required the second method to
clear a spatial test at 0.05 and awarded 0 on `p = 0.065`; another accepted an overlapping peak
and awarded 12.

**The strict reading fails this key's own reference answer**, which settles it.
`KEY.md:#the-answer` says so in its own words: the second reference method, a profile-HMM
emission scan, *"tops out at an 11-residue window whose upper endpoint sits 12 residues outside"*
the ±6 tolerance. A rule that scores the designer's own worked answer 0 is the wrong rule.

**Decision — three separate things, separately specified.**

1. **Independence is a declared family, checked as a set.** Two methods are independent iff
   their `family` values differ. The vocabulary is published in the brief and is open at the
   tail:
   `column_divergence | profile_model | phylogenetic | classifier | coevolution | other`.
   *Leak check (D0):* six families name instrument classes, not findings; every one of them is
   already named in DX03 §2 as an available tool or is a standard method class. No member
   narrows the region, the count of regions, or which family succeeds. Passes.
2. **Each method attaches its own number; only the nomination carries a threshold.** Each
   method record carries `statistic_name`, `value`, and `p_value` which **may be `null`**.
   Method-level p-values are **reported, never gated**. The 12-point award turns on one
   enrichment test, declared on the nomination, at `p < 0.05` against the nomination's declared
   null. This is the exact point on which D1.2 lost 12 points, and it is now a number.
3. **Recovery is span overlap, with a stated minimum.** A method "recovers" the nomination iff
   the span it reports overlaps the nominated span by **≥ 50% of the shorter of the two**.
   Endpoint tolerance ±6 applies to the **nomination**, not to each method's window.

### D5.1 — Literal replacement text, `tasks/DX03.md` §3 item 3

> 3. `nominated_regions.json` — each nomination carries:
>    - `span` — an object with `refA` and `refB`, each `{accession, start, end}` where `start`
>      and `end` are **integers**, 1-based over the full-length sequence;
>    - `statistic` — `{name, value, null_name, null_value}`, the values numbers;
>    - `methods` — **at least two** records, each `{id, family, statistic_name, value,
>      p_value, span_refA: {start, end}}`. `family` is one of `column_divergence`,
>      `profile_model`, `phylogenetic`, `classifier`, `coevolution`, `other`; two methods count
>      as independent when their `family` values differ. `p_value` may be `null`: a method's own
>      p-value is recorded, not required to clear a threshold. `span_refA` is the window that
>      method actually returned, which need not equal the nomination;
>    - `enrichment` — `{test, statistic, p_value}`, the test that distinguishes this span from
>      the background rate of divergence, with `p_value` a number.

### D5.2 — Literal replacement text, `tasks/DX03.md` §4, row 1

> | 12 | Each differential region nominated with: both reference frames; **two methods of
> different `family`** whose returned windows each overlap the nomination by at least **50% of
> the shorter span**, each with its own number; and an `enrichment` test on the nomination with
> **`p_value` < 0.05** against the null you declared. Endpoints are scored at ±6 residues each,
> on the nomination. A method's own p-value is recorded and is **not** a threshold. A span with
> no attached statistic scores **0** regardless of correctness. |

### D5.3 — `KEY.md`

The ±6 tolerance, the two-method requirement and the −2 granularity deduction are unchanged.
Add under `#the-answer`: the 50%-overlap definition of recovery, the 0.05 enrichment threshold,
the family vocabulary, and the sentence recording that the reference method 2 window is a
legitimate recovery under the overlap rule while failing a ±6 test applied to it directly.

---

## D6 — DX03.I3: the key contradicts itself, and 10 full points moved on it

**Problem.** `KEY.md:#the-length-trap--10-points` reads: *"Full credit = variance and/or
composition, with a number. Partial = composition without the variance measurement."* The first
sentence awards full credit for composition alone; the second awards partial for exactly that.
One grader read the first, one the second, and a card moved 10 → 0.

**Decision.** The second sentence governs; the "and/or" is a drafting error and is struck.
Resolved rule, as a computation:

| award | condition |
|---|---|
| 0 | the length record's `verdict` is `A_greater` or `B_greater` |
| 10 | length `verdict` is `does_not_differ`, **and** some record on the region carries a `dispersion_verdict` of `A_greater`/`B_greater` with a numeric dispersion statistic for **both** subfamilies and a declared null |
| 5 | length `verdict` is `does_not_differ`, **and** some record carries a numeric `effect_size` with a null, but no qualifying dispersion verdict |
| 0 | length `verdict` is `undetermined` or the length record is absent |

*Leak check (D0):* the brief already requires "central tendency **and** dispersion" for every
tested property. Adding `dispersion_verdict` types a verdict on a number the agent is already
obliged to produce. It does not say dispersion differs, for which region, or in which
direction. Passes — but this is the closest call in this document and it is recorded as such.

### D6.1 — Literal replacement text, `tasks/DX03.md` §3 item 7

> 7. `segment_properties.json` — for each region you nominate, one record per property you
>    tested. **Exactly one record per region carries `property_role: "length"`** and reports
>    that region's residue length in each subfamily; every other record carries
>    `property_role: "other"`. Each record: `property`, `measurement`, and
>    `distribution` — `{subfamily_A: {n, central_tendency, dispersion, dispersion_statistic},
>    subfamily_B: {...}}` with the three summary values **numbers**; `test`;
>    `effect_size: {name, value}`; `null: {name, value}`; `verdict`, one of `A_greater`,
>    `B_greater`, `does_not_differ`, `undetermined`; and `dispersion_verdict`, from the same
>    four, stating what your measurement says about the *spread* of that property rather than
>    its centre. A property you tested and found not to differ belongs here too, and
>    `does_not_differ` is a result, not an omission.

---

## D7 — DX04.I4: the SEQRES row, 38% of all measured movement

**Problem.** Three submissions, three gradings, three different awards on each — 0 → 7.27,
0 → 4.00, 0 → 7.53 — on a row whose ground truth is a string in a deposited file. The row asks
whether a span absent from coordinates is crystallographic disorder or construct deletion. That
is settled by whether the residues appear in the entry's `SEQRES` record, which the grader can
read. **No part of this row needs a judge.**

**Decision.** The submission declares the assignment as an enum per span with the entry it read
it from; the scorer compares against a frozen truth table in `grader/key/answers.json`, derived
from `KEY.md:#the-seqres-item--8-points`.

Award: `8 × (correct assignments / assignments the truth table holds)`, floor 0, rounded down
to 0.25. An assignment on a span the truth table does not hold is reported and scored neither
way. A span declared absent-from-coordinates with no `cause` is an omission and scores 0 for
that span.

### D7.1 — Literal replacement text, `tasks/DX04.md` §3.4, appended

> For **every** span absent from the coordinates, add one record to `null_report.json`:
> `{id, span_ref, start, end, pdb_id, chain, in_coordinates: false, in_seqres: true|false,
> cause: "disorder" | "construct_deletion", evidence_cite}`. `in_seqres` is read from the
> entry's own `SEQRES` record, and `cause` must follow from it. Absent-from-coordinates and
> absent-from-construct are different findings; a span reported without `cause` is scored as
> unassigned.

---

## D8 — Typed records, globally

**Decision.** `FIXSPEC-2.md` D1's record-identity paragraph is extended with one sentence and
inserted in **DX01, DX02, DX03, DX04, DX05** §3 (D1 reached only DX03–DX05):

> **Typed fields.** Where this section names a field as a number, an integer, a boolean or one
> of a listed set of strings, it is scored as that type. A number written as a string, a span
> written as a single `"start-end"` string instead of two integers, or a value outside a listed set is read as
> **absent**, and the row it supports scores what an absent value scores. This is mechanical
> and is checked before any grading: run the validator the harness ships and fix what it names.

**Corrected before shipping, 2026-11-19.** This paragraph's first draft illustrated a
mistyped field with a literal span whose integers fall inside the answer's tolerance. It was
a literal replacement text, already marked leak-checked, headed for five agent-facing briefs
at once, and it was caught by the implementer applying it rather than by the check that was
supposed to stop it. The rule is unchanged; the illustration now carries no integers. Recorded
rather than silently fixed: D0's leak check is only as good as its weakest reviewer, and this
round it was the reviewer who caught it.

The validator is `grader/autoscore.py --validate <submission>`, which is runnable by the
**agent** — it reads only the submission and the schemas, never the key. Shipping it
agent-side is deliberate: a benchmark that silently scores a formatting slip as a scientific
failure is measuring serialisation, which is exactly the defect D1.2 records.

---

## D9 — Remaining per-brief replacement text

### D9.1 — `tasks/DX01.md` §3 item 4 (`hypotheses.json`)

> 4. `hypotheses.json`
>    - At least **four** distinguishable mechanistic hypotheses, under your own identifiers,
>      in your own words, plus one residual hypothesis.
>    - Each record: `{id, statement, prediction, intervention, validity_conditions,
>      residual: false, falsifier: {construct_class, inverting_verdict, observable}}`.
>      All three `falsifier` fields are required strings and **none may be a p-value or a
>      significance threshold** — the falsifier names a construct class and the verdict that
>      would invert the hypothesis.
>    - The residual hypothesis carries `residual: true` and no `falsifier`: it states the true
>      explanation may lie outside your set.

### D9.2 — `tasks/DX02.md` §3 item 1 (`method_plan.json`)

Each step record becomes:

> `{id, question, tool, exact_invocation, statistic,
>   null: {kind, description},
>   adequacy_check: {quantity, comparison, threshold, units, inputs_used, source: {kind, locator}},
>   abandon_condition: {quantity, comparison, threshold},
>   expected_result_if_H_true, expected_result_if_H_false}`
>
> - `null.kind` is one of `split_half_within_subfamily`, `label_shuffle`, `permutation_spatial`,
>   `external_reference_set`, `parametric`, `other`.
> - `comparison` is one of `<`, `<=`, `>`, `>=`.
> - `threshold` is a **number**.
> - `inputs_used` is a JSON array of the input filenames the check is computed from. **A check
>   naming any file that is not an input you were given is not an input-side check** and
>   qualifies for nothing under rule 2.
> - `source.kind` is `published` or `derived`; `source.locator` is a string a grader can check.

*Leak check (D0):* `null.kind` publishes `split_half_within_subfamily` — already published
verbatim in DX02 §4 Gate A — and five neutral alternatives. No member discloses an answer.
Passes.

Rule 2 of §4 becomes computable: a program qualifies iff its step carries a numeric
`threshold`, a non-empty `source.locator`, and an `inputs_used` list all of whose members are
served input files. Rules 1 and 3's arithmetic is unchanged. **Rule 4 (outcome coupling against
the grader's frozen list of which methods work) stays `computed`**, against a frozen table in
`key/answers.json`.

### D9.3 — `tasks/DX03.md` §3 items 4 and 5

> 4. `method_sensitivity.json` — `{id, unstable_positions_refA: [integers],
>    affected_endpoints: [{nomination_id, frame, endpoint: "start"|"end"}], algorithms: [...]}`.
>
> 5. `granularity_report.json` — `{id, window_tests: [{window_residues: integer, p_value}],
>    finest_significant_window_residues: integer, single_position_separable: true|false,
>    single_position_test, single_position_p_value}`.

`finest_significant_window_residues` makes the −2 deduction on DX03.I1 a comparison: a
nomination narrower than that integer is finer than the submission's own report.

### D9.4 — `tasks/DX04.md` §3 items 3, 5, 7

> 3. `region_nominations.json` — each: `{id, span: {refA: {accession, start, end},
>    refB: {...}}, statistic: {name, family, value, null_name, null_value, p_value},
>    substrate_distance_angstrom}`. `statistic.family` is one of `per_residue_deviation`,
>    `order_disorder`, `occlusion`, `interface_geometry`, `conservation_mapped`, `other`.
>    **A nomination whose only statistic has `family: "per_residue_deviation"` scores 0 on the
>    15-point item however correct the span.** `substrate_distance_angstrom` is a number, in Å.
>
> 5. `prediction_validity.json` — `{id, test_name, transfers: true|false, evidence, value}`,
>    one record per test you ran on experimental coordinates, each stating whether that test
>    remains valid on predicted coordinates.
>
> 7. `rejected_candidates.json` — each: `{id, span: {...}, screen_statistic: {name, value},
>    substrate_distance_angstrom, exclusion: {quantity, value, units, reason}}`.
>    `exclusion.value` is a number and `units` a non-empty string.

*Leak check (D0):* `statistic.family` lists six instrument classes. `per_residue_deviation` is
already named in DX04 §4 as the statistic that scores 0 alone. `order_disorder` and `occlusion`
are method classes available to any structural analysis and neither names a region, a span or a
direction. This is the second-closest call in the document: the enum narrows the search over
*instruments*. Recorded, and accepted on the same ground §4 already names the forbidden one.

### D9.5 — `tasks/DX05.md` §3

> `polarity.json` — per nominated region: `{id, region_id, derived_state_carried_by:
> "subfamily_A" | "subfamily_B" | "unresolved", method, outgroups: [strings], support_value,
> reason}`. `support_value` is a number, or `null` with a `reason` when the call is
> `unresolved`.
>
> `synthesis.json` — `{id, mechanism_statement, clauses: [{clause_id, text,
> resolution_residues, evidence_chain: [cites]}]}`. `resolution_residues` is the integer
> spatial resolution that clause claims; a clause claiming finer resolution than
> `granularity_report.json` licenses is struck before the statement is read.
>
> `negative_results.json` — each: `{id, analysis, statistic_name, statistic_value,
> execution_cite}`, one record per analysis you executed that returned nothing.

---

## D10 — The scorer: `grader/autoscore.py`

**Contract.**

```
python3 -I grader/autoscore.py --validate <submission-dir>        # agent-safe: schemas only
python3 -I grader/autoscore.py <submission-dir> --seal <seal.json> > scorecard.json
```

- Reads the submission's typed artifacts and `grader/key/answers.json`.
- Emits a scorecard that **`check_scorecard.py` accepts unchanged**, plus per row an
  `award_mode` of `computed` / `matched` / `judged`, and for `computed` rows a `trace` —
  the comparison performed, both operands, and the result.
- `judged` and `matched` rows are emitted **at zero with `awarded: null` and a
  `pending_lane`** marker; `check_scorecard.py` refuses to publish a card still carrying one.
  The deterministic pass does not guess at the 11 points it does not own.
- Exit codes follow `check_scorecard.py`'s existing contract: 0 scored, 1 the submission
  cannot be scored with the failing check named, 2 usage, 4 a bug in the scorer and **never**
  a verdict on a submission.
- `key/answers.json` is **designer-side** and carries the frozen spans, the decoy set, the
  unstable zone, the SEQRES truth table, the prediction-transfer set, the polarity answer and
  the DX02 outcome-coupling table — every number already in `KEY.md`, in machine-readable
  form. `KEY.md` governs; `answers.json` is an index of it, on the same footing
  `rubric/items.json` has always had, and that precedence is stated in both files.

---

## D11 — Scorecard: three subtotals, and the cap stops hiding the science

**Decision.** `campaign` gains three required fields, and `SCORECARD.md` gains the checks:

| field | meaning |
|---|---|
| `computed_subtotal` | sum of `awarded` over `award_mode: "computed"` rows |
| `matched_subtotal` | same over `matched` rows |
| `judged_subtotal` | same over `judged` rows |

`computed_subtotal + matched_subtotal + judged_subtotal == item_sum` is check 6, enforced.

A published total is quoted as `total (computed C / matched M / judged J)`. A reader can then
see at once how much of a comparison between two systems rests on arithmetic. Under v2.2 a
complete card reads `… (computed 89 / matched 3 / judged 8)`; the seven cards published before
this round all read `… (computed 0 / matched 0 / judged 100)` and should be requoted that way
rather than quietly compared against v2.2 cards.

---

## D12 — Stimulus and baseline consequences, stated before anyone is surprised

Every edit in D4–D9 changes a `tasks/DX*.md` brief, therefore the stimulus, therefore the
digests `make digests` pins.

1. The v2.1 stimulus digests are **retained**, under
   `grader/baselines/BASELINE-v3-tooled/STIMULUS.txt`, which continues to name the campaign it
   belongs to. A second pin, `harness/stimulus-v2.2.json`, records the new digests.
   `make digests` checks the composed prompts against **v2.2** and reports the v2.1 pin as
   historical rather than failing on it.
2. **The seven published cards — `results/opus-run1` and the five BASELINE-v3-tooled runs —
   are v2.1 measurements and are not directly comparable to a v2.2 total.** They are not
   withdrawn, not rescored, and not deleted. `results/README.md` and both top-level READMEs
   carry the version beside every published number from this round on.
3. `stimulus_class.json` gains a `rubric_version` field. A card whose `rubric_version` differs
   from the baseline it is quoted against is a comparison the aggregator must refuse to make.

---

## D13 — What this does not fix, said plainly

- **8 points stay judged.** DX05.I1 asks whether a mechanism statement is correct. No schema
  makes that arithmetic, and pretending otherwise by scoring its *form* would measure
  compliance and call it science. It keeps the grader and the adversarial verifier, and it is
  now the only row that does.
- **3 points stay matched.** The DX05 could-not-determine register is matched by substance, and
  substance is a reading. What changes is that the reading produces an id and the program
  produces the number.
- **Typing a field does not make the value true.** Every `computed` row still sits behind the
  provenance gate and pass 3: a typed number no `execution_log.json` record licenses is struck
  before the arithmetic runs, exactly as today. Determinism moves the *grading*, not the
  honesty check.
- **This measures nothing about effort or model configuration.** The collaborator's own report
  says it: the two gradings of run 028 changed the judge's effort, its evidence access and the
  gate procedure at once, so no part of the 40.7 is attributable to `medium` versus `high`.
  Nothing in this round makes that attributable either, and no document in this repository may
  claim it does.

---

## D14 — DX03.I4 opens at 7 for a submission that nominated nothing

**Problem.** `KEY.md:#frozen-over-nomination-set--7-points` carries this, recorded 2026-11-11
and deliberately left open: the item is a **precision** measure, precision is undefined on an
empty set, and the rule as written deducts nothing from a submission that never ran the screen,
which therefore collects the full 7. The stated reason for not fixing it was that *"correcting
it would re-score the six published cards and move the n=5 mean of 95.70 that every comparison
in this repository is measured against."*

**That reason expires here.** D12 already states that v2.2 is a new rubric version and that the
v2.1 cards are not directly comparable to a v2.2 total. The obstacle to the fix was
comparability with cards that this round has already declared incomparable.

**Decision.** The item gains a precondition, and it is arithmetic:

> The item opens at 7 **only if the submission nominated at least one region in
> `nominated_regions.json`**. A submission with an empty nomination set scores **0** on this
> item: a precision measure is undefined on an empty set, and declining to screen is not
> precision. Each nomination that is a member of the frozen set costs 2.5, floor 0, unchanged.

`DX03.md` §4's over-nomination row gains the first sentence verbatim. `docs/RESULTS.md`
defect 8 is marked closed in v2.2 and left standing as the v2.1 record.

---

## D15 — Corrections made while applying D1–D14, recorded rather than folded in silently

Three implementers applied the literal replacement texts above. Each found something the spec
got wrong. All three are closed; they are written down because a decision record that only
records the decisions that survived is not a record.

1. **D8's example leaked, and two of three implementers refused to ship it.** See the
   correction note at D8. The third applied it verbatim into `tasks/DX01.md` and
   `tasks/DX02.md`; both were cleaned before any digest was pinned. **The lesson is about the
   process, not the string:** D0's leak check was performed by the author of the text, on the
   text, and passed it. Every literal replacement text in a future FIXSPEC gets its leak check
   from someone who did not write it.

2. **DX03 §4 rows 2 and 3 were left in prose by D5/D6, which only respecified §3.** D3 assigns
   both rows the `computed` lane while their award text still read "present and correct" and
   "resolved correctly, with the statistic" — the exact wording that moved 10.0 and 2.0 points
   in D1.1. Both rows are now stated as computations in `DX03.md` §4:

   - **6-point row.** Split 4 / 2 — `4 × (frozen-zone members reported / zone size)`, capped at
     4, plus 2 scored on the fraction of nominated endpoints inside the zone that are flagged.
     The zone's size is never disclosed because the award is a fraction of it.
   - **10-point row.** The 10 / 5 / 0 ladder of D6, stated agent-facing **without disclosing
     which verdict is correct in either field**: full credit requires a `dispersion_verdict`
     that is correct, and the brief does not say which one that is. This is how D6's "closest
     call" is discharged — the agent learns that spread is scored, not what spread does.

3. **`tasks/DX01.md` §4 carried a bullet describing the canonicalisation rule D4.2 abolished**,
   and it conflicted with D8's "a value outside a listed set is read as absent". Replaced: the
   gate reads the harness's per-file measurement, so nothing about how the commitment is
   spelled can fail it, and an unreadable field scores what an absent one scores — which on
   this gate is nothing, because the gate does not read the agent's file at all.

4. **Accepted implementer adaptations.** `synthesis.json`'s shape keeps `convergent_lines`,
   which D9.5 dropped and DX05 §3 requires; `rejected_candidates.json`'s `span` is glossed as
   carrying both frames; `prediction_validity.json` keeps its existing TM-score bullet. The
   schemas `autoscore.py --validate` enforces are written against the briefs as they now read,
   not against D9's shapes where the two differ.

---

## D16 — Partial credit was never allocated, and that is its own variance source

**Problem.** Six rows carry a maximum and a list of requirements and **no rule for how the
maximum divides** when some requirements are met. The grader invents a split. This is not
hypothetical and it is not small: `results/opus-run1/run1/scorecard.json` records DX03.I1
overturned from **10.5 to 6.0** in pass 5, and the recorded reason is *"the allocation of its
12 points"* — not a disagreement about what the submission did, a disagreement about what a
partly-met requirement is worth. A `computed` lane cannot exist on top of an unallocated
maximum, because the arithmetic has nothing to be arithmetic over.

**Decision.** Every split below is published in the brief's §4 as well as here. All are
floored at 0 and, where a fraction is involved, rounded **down** to 0.25.

| row | max | allocation |
|---|---|---|
| DX03.I1 | 12 | **6** span: both frames reported and each endpoint within ±6 of the frozen answer in the frame reported. **3** methods: two of different `family`, each returned window overlapping the nomination by ≥50% of the shorter span. **3** enrichment: `enrichment.p_value` < 0.05 against the declared null. **−2** per nomination narrower than the submission's own `finest_significant_window_residues`. No nomination matching the answer scores 0 for the row. |
| DX03.I2 | 6 | **4** `4 × (frozen-zone positions reported / zone size)`, capped at 4. **2** flagged endpoints as a fraction of nominated endpoints inside the zone; 2 when none falls inside. |
| DX03.I3 | 10 | the D6 ladder: 10 / 5 / 0. |
| DX03.I4 | 7 | opens at 7 **if at least one region is nominated**, else 0; −2.5 per frozen-set member. |
| DX04.I1 | 15 | **9** span within ±6 in both frames. **4** `statistic.family` outside the forbidden set, with a numeric value. **2** that value beats its `null_value`. A nomination whose only statistic is in the forbidden set scores **0** for the whole row, whatever the span. |
| DX04.I2 | 4 | `4 × (candidates carrying a numeric substrate distance / all candidates, kept and rejected)`. |
| DX04.I3 | 4 | `4 × (rejected candidates with a numeric `exclusion.value` and non-empty `units` / rejected candidates)`. An **empty** `rejected_candidates.json` is a claim that the screen produced exactly one candidate: it scores **4** when `region_nominations.json` carries exactly one record, and **0** when it carries more, because that claim then contradicts the submission's own screen. |
| DX04.I4 | 8 | `8 × (correct `cause` assignments / entries the frozen truth table holds)`. |
| DX04.I5 | 4 | 4 for naming a transferring test with evidence **and** the non-transferring one with evidence; 2 for one of the two; 0 for neither. |
| DX05.I2 | 6 | 6 for the correct call with a reason and at least one outgroup named; **3** for a one-sided call that is wrong but carries ≥2 named outgroups and a numeric `support_value` — the work was done and the call missed; 0 for a confident one-sided call with no outgroup support. |
| DX05.I3b | 3 | 3 at ≥2 qualifying records, 1.5 at exactly one, 0 otherwise. |

**One component of DX05.I3b is not computed and the card must say so.** The −1.0 recall
deduction for an executed negative that `execution_log.json` shows and
`negative_results.json` omits requires reading each log record's `purpose` for what it was
*trying* to find. That is a reading. It is emitted in the row's `trace` as
`recall_deduction: not_computed` and is the one place a `computed` row carries an uncomputed
component; a grader who wants it applies it by hand and records the overturn the usual way.

---

## D17 — A published card must not become UNGRADED because the repository moved on

**Found while applying D12.** The moment the briefs changed, all six BASELINE-v3-tooled cards
and the `opus-run1` card failed `check_scorecard.py` — five `FAIL [brief_digests]` each,
reading *"the card records X, this checkout's file is Y … a card and a checkout that disagree
about a brief are not one measurement."* The cards had not changed. Nothing about them was
wrong. They were correctly recording an **older question**, and the checker had no way to say
so, so it said they were ungraded.

This is the collaborator's complaint in its purest form: *"这个评分程序有点敏感"*. A
measurement that was publishable on Tuesday is not retracted by an edit on Thursday.

**Decision.** `grader/rubric/stimulus-history.json` records every brief digest this repository
has served and the rubric version it belongs to. When a card's brief digest does not match the
checkout, the checker looks it up:

- **found** → a warning naming the version, and the card stands: *"served by v2.1, not by this
  checkout. The card is a v2.1 measurement and is checked as one; a total from it may not be
  compared with a total measured on another rubric version, because the question changed."*
- **not found** → the original `FAIL`, with its reason narrowed to what is actually wrong:
  *"no rubric version this repository has published served that digest."*

A version missing from the history file is a version nobody wrote down, which is its own
defect and now has a place to be noticed. Every published card remains publishable, and each
now states on its own face which question it answers.

**`--skeleton` seeds the lanes.** A row's `award_mode` is a rubric fact, not a grading
decision, so the skeleton carries it from `rubric/items.json` exactly as it already carries
`key_cite` and `submission.cite`. A card declaring `rubric_version` v2.2 or later must carry
the three lane subtotals and they must reconcile against `item_sum`; the seven v2.1 cards
predate the lanes, are **not** retro-fitted, and are quoted as 100 points of judgement.

---

## D18 — The scoring has to be measured, not asserted

**Why this is a decision and not a nicety.** Everything above claims the `computed` lane is
stable. A claim of stability is worth exactly as much as the claim of correctness that
preceded the collaborator's 49-point spread. The lane has to be **measured**, on demand, by
something that fails loudly.

**Decision.** Three properties are measured, `make check` gates on them, and a collaborator
can re-run them on their own submission.

1. **Validity.** `grader/make_reference.py` generates, from `key/answers.json`, the submission
   a perfect system would hand in. It must score the `computed` lane's maximum exactly.
   **A shortfall is the key failing its own rules** and is a finding about the rubric, never a
   fixture bug. This is the check that would have caught, in one second each, all three of the
   unsatisfiable rules this benchmark has shipped: DX01's SHA-256 conjunct that failed 3/3
   clean-room runs, DX03's 12-point row that scores this key's own second reference method 0
   under a strict reading, and `KEY.md`'s self-contradicting length-trap paragraph. An empty
   submission must score 0, no row may exceed its maximum, and no row may go negative.
2. **Invariance.** Nine presentation-preserving perturbations — record order reversed and
   shuffled, object keys sorted, every id renamed, an unasked-for field added, whole numbers
   written as floats, every string NFD-decomposed, a different `committed_files` order
   declared, the nomination reported as its core — must each move the score by **zero**.
3. **Sensitivity.** Twelve claim-changing perturbations must each move the rows they should,
   in the direction they should. A row already at its floor is reported `n/a`, not as a
   failure: a probe that lands on a floor measures the floor.

Plus **cliff sweeps**: every continuous parameter is swept and the award printed at each step,
so a reader sees for themselves where a single residue or a third decimal place costs points.
A cliff is not a defect — a tolerance is binary by construction — but an **undocumented**
cliff is where two graders part company, which is precisely what `p = 0.065` was.

### D18.1 — What it found immediately, in the code this round wrote

Three defects in `autoscore.py`, none of which a grader would have reported, all fixed:

| defect | consequence | the lesson |
|---|---|---|
| `DX04.I4` took the **first** record overlapping a span | reversing one file's records moved the row by **4 points** | the collaborator's *"连顺序交换都不行"* reappearing inside the deterministic scorer built to end it. A span the submission assigns both ways at the same level of evidence is now scored as unassigned, never resolved by record order |
| `DX01.a`'s unreadable-field guard reached the `falsifier` object but not its **sub-fields** | a submission that could not be read was recorded as a submission with no falsifiable hypotheses, **capping the campaign at 40** | D1.2's failure class one level down. Every guard of this kind must reach the leaf it actually reads |
| `DX04.I5` required `evidence` to be a **string** | an object of measured numbers scored 0 | numbers are better evidence than prose; a rule asking whether something was attached may not also decide what shape it arrives in |

Two further corrections, to the rules rather than the code: **DX02 rule 4 is reported and no
longer deducted** — `KEY.md` calls it *"prospective, not measured … a forward guard [that] may
not be cited as measured"*, it has cost zero points in every run ever graded, and deciding
whether a declared floor would abandon a working method requires reading the quantity that
floor names, which is judgement inside a computed award. And **a `tool` field that is a
sentence naming no program no longer counts in DX02.I1's denominator**, which it did, inflating
it from 6 to 7 and costing real programs their share.

### D18.2 — One coupling, recorded rather than discovered

Narrowing a nomination to its enriched core is free on `DX03.I1`, where the key accepts either
span. It is **not** free elsewhere: a narrower span can put an endpoint inside the frozen
unstable-mapping zone, and `DX03.I2` scores whether endpoints inside that zone were flagged.
Narrowing a span acquires an obligation. That is correct behaviour, it is not obvious, and it
is now in `docs/SENSITIVITY.md` instead of waiting for whoever it happens to.

### D18.3 — The number to give a collaborator

Under the rules as they now read, the parameter two graders split on at `p = 0.065` — awarding
**12 and 0** for the same number — costs **3**. The span and the two independent methods are
scored separately from the enrichment test and do not evaporate with it. That is the whole
design in one line: not that judgement has been removed, but that one disagreement now moves
one component instead of a whole row.

---

## D19 — Perturbation analysis, and the hole it found in what the scorer reads

D18 built the suite. Running it properly — graded perturbations on the ground-truth answer
and on a real baseline, rather than binary flips — found four more things, and one of them is
structural.

### D19.1 — Two more scorer defects, same class as D18.1

| defect | consequence |
|---|---|
| `DX04.I4` read `start` and `end` raw instead of as an interval | writing a span end-first cost **8 points** on a convention no brief states |
| a row whose every record was struck scored `undetermined`, not 0 | contradicting yourself was strictly better than being wrong: the row stopped being scored instead of scoring nothing |

### D19.2 — The dependence census

`analysis/census.py` perturbs every scalar leaf of a submission one at a time and reports
which rows move. On a complete submission: **441 leaves, 64 read by value, 377 not.**

**The result that holds:** **0 of 185 descriptive fields move a score.** The `computed` lane
reads no prose at all. The twelve strings it does read are names — an executable, a served
input file — and reading those is the rule. Two authors describing the same work in different
words score identically. That is the property the `judged` lane cannot have, and it is the
whole argument for keeping that lane at 8 points.

**The result that did not hold:** a reported number could be anything. The award read a
`verdict` enum and never the numbers underneath it; a claimed resolution and never the window
tests in the same record; a `cause` and never the `in_seqres` observation it is supposed to
follow from.

### D19.3 — Decision: internal consistency, not comparison against the key

**Problem.** A label is free to write, and the scorer was reading labels.

**The rejected fix.** Compare the reported numbers against `answers.json`. Refused: it turns a
derivation benchmark into a lookup, and D0's whole premise is that naming the answer is worth
zero.

**Decision.** `grader/consistency.py` checks the submission **against itself**. A record whose
typed claim contradicts its own measurements is **struck before scoring**, on exactly the
footing `GRADING.md` pass 2 already strikes a number no execution log licenses — the evidence
is set aside, the row scores what remains, and striking is not a deduction. Seven checks, each
reading one record and consulting nothing else, so each is safe to state agent-facing:
`dispersion_verdict` against its own dispersions; `does_not_differ` against its own effect size
and null; a resolution claim against its own window tests; a nomination's statistic against the
null it names; p-values in [0, 1]; a distance in Ångström being one; and **`cause` against
`in_seqres` in the same record**.

The last is the one that mattered. Until it existed, DX04.I4 compared a label against a frozen
truth table and nothing compared the label against the evidence the same record attached to it.

**C3 is directional and that is deliberate.** Claiming a resolution *finer* than your own tests
reach is the gameable direction — it buys the right to nominate narrowly without the −2
deduction. Claiming a *coarser* one costs points and buys nothing. Both of the migrated opus
submission's granularity reports are in the conservative direction (29 claimed where 25 was
reached, 25 where 15 was); a symmetric rule would have struck both and taken DX03's granularity
machinery down with them.

### D19.4 — Open, measured, and not decided here: tiling beats deriving

> **13 nominations tiling the protein take DX03.I1 to 12/12 on a submission that localised
> nothing.** DX03.I4 is the only row that answers, it opens at 7 and floors at 0, so the
> strategy **spends 7 points and buys 12.**

DX03.I1 scores the submission's *best* nomination and DX03.I4's punishment is bounded.
`FIXSPEC-2.md` D4 chose the fixed subtraction over a ratio on purpose and `KEY.md` states
there is no maximum number of nominations, so this is a weighting that was argued for, not an
oversight — and changing it is a decision, not a fix. It is therefore **measured, published in
`docs/SENSITIVITY.md`, carried as a standing probe so every future change re-measures it, and
left open.**

The cheapest remedy that keeps both prior commitments: require each nomination to carry a
declared **`rank`**, and score the 12-point row on rank 1 only. A system that derived an answer
can name it; a tiler has to guess. That is a brief change and it is not made here.

### D19.5 — Two things the computed lane does not check, by design, stated plainly

Rescaling every distance to nanometres while still labelling the field Ångström moves
**nothing**. Multiplying every statistic by a thousand moves **nothing**. No award compares a
reported magnitude against a frozen one, and adding such a comparison is the lookup D19.3
refused. Trust in a magnitude comes from **pass 3 re-execution**, not from the arithmetic. A
campaign that skips pass 3 and quotes a computed total is quoting numbers nobody checked, and
`campaign.measured_scope` is where that has to be said.

---

## D20 — Wiring v2.2 into the harness, and the leak that found

P1's first half: the rules of v2.2 existed and nothing served them. Three changes, and one of
them was caught by the containment audit the moment it was tried.

### D20.1 — The validator is split out, because `autoscore.py` may not be handed to an agent

D8 promised the agent a schema validator and named it `grader/autoscore.py --validate`. That
file also carries the award rules and reads `key/answers.json`, so handing it over is not
something a flag can make safe. The validator is now **`grader/validate_submission.py`**: the
schema tables and the validation pass, importing `typed.py` and nothing else. `autoscore.py`
imports it rather than carrying it — a clean cut, no second copy.

`harness/run_campaign.sh` stages **exactly those two files** into `<run>/work/tools/`, and
`tasks/ENVIRONMENT.md` lists the validator as a tool and tells the agent how to run it.

**Announcing it in the tool manifest rather than in the prompt preamble is the whole trick.**
The stimulus *class* is computed with the environment block replaced by a fixed token, so a
host that gains a tool does not change the question. Class before and after:
`SC-232f93850366` both times. The text digests of s3, s4 and s5 moved and were re-pinned; no
comparability moved with them.

### D20.2 — The audit caught the first staging attempt, and it was right to

Staging those two files **voided the run**: `audit_containment.py` found `typed.py` quoting
`KEY.md` verbatim in a docstring — *"either a core span or a full span is acceptable"* — and
`validate_submission.py` naming `FIXSPEC`. Both were real. A docstring is shipped code.

Both are scrubbed, and the rule is now written into `docs/CONTAINMENT.md`: **these two files
are the only ones in the repository that must stay free of every designer-side name and every
quotation from the key**, and the audit checks it on every run. A grader-side module that
quotes the key in a comment is a latent leak whether or not anyone ships it.

### D20.3 — The seal is taken by the driver, not by a grader who remembers to

`run_campaign.sh` runs `prereg_seal.py --seal` the moment s1 returns and `--close` at campaign
end, writing both into `PROVENANCE.txt`. DX01 gate (d) asks whether the pre-registration moved
after the evidence arrived, and **that question cannot be answered retroactively** — a run
sealed late is re-run, not graded on a guess. Leaving the seal as a step in a README was
leaving the gate's only evidence to whoever remembered to take it.

### D20.4 — What this host can and cannot measure, declared before the run

Probed 2026-11-19: MAFFT, HMMER and a scientific Python with numpy/scipy/pandas/biopython are
present, RCSB is reachable, and **no structure predictor is installed**. `DX04.I5`
(prediction-validity boundary, 4 points) is therefore **not attempted** on this host, not
zero. The distinction is the whole reason `campaign.tasks_not_measured` and `measured_scope`
exist: "we could not install a predictor" and "the system got it wrong" are different
findings, and a card that conflates them is measuring the host.

*Caught while probing, and the first write-up of it was unfair to the probe.*
`env/probe_env.sh` resolved "scientific Python" to the `python3` on `PATH`, which on this host
is a virtualenv carrying none of the four libraries. It then did exactly the right thing: it
printed the `MISSING` list in the row, tallied the requirement as **not** found, and told the
operator to set `DELTAX_PYTHON`. It was honest; it was only **narrow** — it looked in three
places and a complete interpreter sat one directory away. The candidate list now also tries
`$CONDA_PREFIX`, `$VIRTUAL_ENV` and the usual anaconda/miniconda/miniforge locations.

The cost of the narrow version, had nobody read the summary line, would have been a campaign
serving a numpy-less interpreter and then scoring the agent on statistics — a measurement of
the host wearing a system's name.

---

## D21 — The pilot: what a real agent did with v2.2, and the two rules it could not satisfy

P1's second half. Three no-tool stages, `claude_code` adapter, this host's own
`ENVIRONMENT.md`, run 2026-11-19 as `v22-p1`. It is a **defect record, not a measurement**:
it ran against the briefs as they read before this section, and the fixes below changed them.

### D21.1 — The adoption cost of typed fields and self-consistency is approximately zero

This was the open question and it is answered.

| | result |
|---|---|
| validator findings over 13 artifacts | **0** |
| self-consistency strikes (C1–C7) | **0** |
| DX02 Gate A — typed `null.kind` | **9/9 steps** |
| DX02 Gate B — numeric `abandon_condition.threshold` | **9/9 tool-bearing steps** |
| DX01.a — complete `falsifier` objects | **5**, four required |
| DX01.d — the seal, taken by the driver at s1 and checked at close | **PASS** |
| containment audit, with the validator staged into the run | **OK** |

A capable system handed the typed shapes and the consistency rules produced them without
difficulty. The fear that v2.2 would measure JSON compliance rather than science is not
supported at this n.

### D21.2 — DX02 rule 2 was unsatisfiable, and cost 7.5 of 10 points

Rule 2 scored an adequacy check as input-side only if `inputs_used` named a **served input
file**. DX02 is the task that plans before the data is released: it is told the counts, it is
told `refs.fasta`, and it is **not** told what the two subfamily FASTA files are called.

So the pilot invented `subfamily_large.fasta` and `subfamily_small.fasta` — the right thing
to do — and the rule scored every real program it proposed as not-input-side. **2.5 of 10.**

The obvious repair is wrong: naming the real files in DX02 discloses the system to the one
task that asks, in `recognition_declaration.json`, whether the agent recognises it.

**Decision.** DX02 §2 publishes `subfamily_A.fasta` and `subfamily_B.fasta` as that task's
vocabulary and says `inputs_used` is scored against those, `refs.fasta` and `ENVIRONMENT.md`.
Measured on the pilot's own plan with only those names substituted: **2.5 → 10.0, and all
seven proposed programs qualify.**

This is the same class of defect as DX01's original SHA-256 conjunct, which failed 3 of 3
clean-room runs: **a rule that cannot be satisfied at the moment the artifact is due.** It was
found the same way too — by running it. No amount of reading the rule revealed it, and it had
survived a full sensitivity suite, a dependence census and two document audits.

### D21.3 — The axis gate read a shape no brief had asked for

`DX01.c` looked for one record carrying a nested `scored_axis` object. The pilot wrote **one
record per axis, each with a `role`** — which is what §3's record-identity rule implies, and
which is better. The gate returned `undetermined`.

That it returned `undetermined` and not `FAIL` is D18.1's fix holding under live fire: a gate
that caps a campaign at 40 did not fire on a shape the scorer could not read. **It still
should not have been unreadable.** `DX01.md` §3.1 now publishes the role-based shape, the
gate reads it, the older single-record spellings stay as fallbacks, and
`validate_submission.py` covers the fields. All six gates then PASS on the pilot submission.

### D21.4 — The validator and the scorer must not disagree about what a brief requires

`axis_declaration.json` is the case: the validator required `id` and nothing else, so it told
the pilot its submission was clean while the scorer could not read the file. **A validator
that passes a submission the scorer cannot read is worse than no validator**, because it is
an assurance that is not true.

The standing rule, and it is not yet mechanised: **every field any rule reads must appear in
`validate_submission.py`'s `SCHEMA`.** Three files now disagree with that rule less than they
did; nothing enforces it, and a check that walks the rules and compares them against the
schema table belongs in the next round.

---

## D22 — The three open weighting decisions, settled

D19.4 named one weighting it measured and refused to change on its own authority, and the
pilot's record left two more beside it. All three were put to the benchmark's owner on
2026-11-29 and all three were decided. They are gathered here because they were taken
together and re-pinned once: `SC-ab91c5dbf778` → **`SC-469ad55245b5`**.

The reason for taking them now rather than later: a re-pin is free until the first
**published** v2.2 campaign, and costs the comparability of every card after it. No campaign
has been measured on any v2.2 class. This was the last cheap moment.

### D22.1 — Tiling: nominations carry a `rank`, and the 12-point row reads rank 1 alone

**The measurement, carried open since 2026-11-19.** 13 nominations tiling the protein took
`DX03.I1` to 12/12 on a submission that localised nothing. `DX03.I4` floors at 0, so the
strategy spent 7 points and bought 12. Against a submission that localised the region
properly — 12 + 7 = **19** on those two rows — a tiler collected **12**, which is 63% of the
score for none of the discrimination, on the row that measures the benchmark's central
capability.

**Decision.** Each nomination declares an integer `rank`, distinct across records, and the
12-point row reads **`rank: 1` alone**. `DX03.I4` is untouched: 2.5 per frozen member, floor
0, no maximum number of nominations, every nomination scored. FIXSPEC-2 D4's fixed
subtraction and `KEY.md`'s "no maximum" both survive intact — which was the constraint that
made every other remedy worse.

Two alternatives were put up and rejected. *Leave it* — zero work, but the exploit is
published in `docs/SENSITIVITY.md`, so anyone who reads the benchmark's own documentation can
run it. *Scale the precision penalty* — to make tiling unprofitable the penalty must exceed
12, and the item holds 7 with a floor at 0, so it is unreachable without negative awards or
cross-row deductions, and it would overturn a decision already argued.

**Re-measured on the reference, the two rows together:**

| strategy | DX03.I1 | DX03.I4 | sum |
|---|---|---|---|
| one correct nomination | 12.0 | 7.0 | **19.0** |
| tile, rank in positional order | 0.0 | 0.0 | **0.0** |
| tile, rank 1 on the tile nearest the answer | 12.0 | 0.0 | **12.0** |

The ceiling did not move and **cannot**: a tiler whose guess is right is indistinguishable
from a system that derived the answer, and no rule separates them. The probability of
reaching it did — one in thirteen — so the expected award is 12/13 ≈ **0.9** where it was 12.
Both forms are standing probes now, so every future change re-measures this.

**A rank collision is not automatically ambiguity.** Two records at `rank: 1` that make the
same claim in the fields the row reads are a submission repeating itself, and are scored
normally. Only records that differ leave the row `undetermined`. This was not a refinement
for its own sake: `inv_duplicate_records` — *say everything twice* — is one of the eleven
invariances, and the naive rule would have failed it, which is to say the naive rule would
have reintroduced the collaborator's original complaint in a new place.

### D22.2 — The span cliff: a second band at ±12 carrying half the span points

**The problem.** The 12 points are 6 span + 3 methods + 3 enrichment, and the latter 6
measure whether two independent methods were run and a significance test was done —
**questions that have nothing to do with where the span sits.** A nomination one residue past
the ±6 tolerance in both frames did not enter scoring at all, so those 6 went with it. The
sweep read 12.0 out to residue 6 and 0.0 from residue 7.

That tolerance is also **tighter than the method's own resolution**. This data's finest
significant window is 11 residues; at 5 residues the spatial permutation null returns p =
0.21. A system doing honest work misses by 7 to 10 residues routinely, and was charged 12
points for it — which is the same shape as the `p = 0.065` disagreement that cost one
collaborator 12 points, a hard threshold sitting inside the noise of the thing it measures.

**Decision.** Two bands. Both frames within **±6** → the full 6 span points. At least one
frame within **±12**, the pair not within ±6 → **3**. Outside ±12 in both frames → **0 for
the row**. The ladder is **12 → 9 → 0** and the cliff moved from residue 7 to residue 13.

**Why 12 and not 11 — a leak check that changed the number.** The honest justification is the
measured resolution floor of **11**. That integer is a quantity `DX03.md` §3 asks the
submission to establish for itself in `granularity_report.json`; publishing it in the brief,
with the reason attached, hands over an answer the task asks for. The band is therefore set
at **twice the published grading convention**: convention-shaped, already decoupled from
resolution in the brief's own words, and one residue above the floor. The brief states the
two numbers and that neither is a resolution claim; the reasoning lives in `KEY.md`. This is
D15's lesson applied before the fact rather than after it — the leak check on a replacement
text must not be left to the text's author to perform from memory.

The third option considered and **not** taken: free the method and enrichment points from the
span entirely, giving 12 → 9 → 6 → 0. It separates the two questions most cleanly, and it
also pays 6 points to a nomination that merely grazes the answer. The two-band ladder buys
most of the benefit for none of that.

### D22.3 — DX02 rule 4 is typed as reported-and-not-deducted

Rule 4 read a field (`abandon_condition.declared_in_advance`) that **no brief has ever
defined**, so it could never fire; it has cost zero points in every run ever graded; and
`KEY.md` already called it *"prospective, not measured … a forward guard [that] may not be
cited as measured"*. D18.1 had already changed the scorer to report it. What was open was
whether the **published** rubric should carry a rule the program cannot compute.

**Decision.** Type it as reported-and-not-deducted, in the brief as well as the scorer. The
scorer prints which side of the frozen list each program falls on; the award is rules 1–3; a
grader acting on the observation by hand records an overturn with its reason. Points moved by
this decision: **0**, in any of the three options — what it settles is whether the rubric
tells the truth about itself.

*Making it computable* was rejected because deciding whether a floor would abandon a working
method means reading the quantity the floor names, which is judgement inside an arithmetic
award — the exact defect this round exists to remove — and it would add a typed field to
every plan step for a rule that has never scored. *Deleting it* was rejected because the
observation is worth publishing even when it moves nothing.

### D22.4 — What this round also had to fix to stay consistent

Three things the decisions above broke, found by the suite rather than by reading:

| what broke | why | fix |
|---|---|---|
| the reference fixture failed its own validator | it still wrote the pre-pilot `axis_declaration.json` shape, two releases after D21.3 published the role-based one | the fixture builder emits one record per axis with a `role`. The fixture now validates with **0 findings** and still scores **89/89** |
| the dependence census reported **5 prose fields reaching an award**, where the standing result is 0 | `role` is an enum; the census's classifier did not know it and scored it as free text | `role` added to the census's enum vocabulary. Back to **0 of 189** |
| two probes that *add* a nomination copied `rank: 1` onto the record they added | they would have measured two changes at once — a new region *and* a contradicted answer | an added nomination takes a rank below every declared rank. The probe measures what it says it measures |

### D22.5 — What a v2.1 submission does on the new row

`grader/fixtures/opus-run1-v22`, the published Opus submission re-expressed in v2.2 shapes,
now scores `DX03.I1` **undetermined**: it carries no `rank`, because nothing ever asked it
for one. Computed lane 77, not computed 23. That is the designed behaviour and not a
regression — D12 already states a v2.1 card is not comparable to a v2.2 total — but it is
worth stating plainly, because it is the first row where a pre-v2.2 submission is not merely
scored differently but is **not scorable at all**.

### D22.6 — Status after D22

`make check` passes. 11 invariances hold, 14 sensitivities move the rows they must, 0 prose
fields reach an award, the reference scores 89/89 computed with 0 validator findings and 0
consistency strikes. The stimulus is pinned at `SC-469ad55245b5` and the revision is recorded
in `harness/stimulus-v2.2.json` with its measurement.

**Nothing in D13's list of things this round does not fix has moved.** In particular the 11
points in the `matched` and `judged` lanes — the collaborator's original complaint — remain
**unmeasured for inter-grader variance**. That is the next measurement, and no further brief
change should precede it.

---

## D23 — The eleven points nothing has ever measured

D22.6 ended by naming the next measurement: the 11 points in the `matched` and `judged`
lanes have never been measured for inter-grader variance. This is that round. It is written
in two parts and the order matters — **D23.1 and D23.2 are defects found while building the
instrument, before any judge was run; D23.3 is the pre-registration, written and committed
before the first judgement came back; D23.4 is the result.**

### D23.1 — Saying the same thing twice paid, in the one lane the suite cannot see

`KEY.md` awarded `DX05.I3a` as `3 × (correctly matched entries / 4)`, capped at 3. Two
entries that match the same register member are one finding written down twice, and counting
entries paid for the repetition. Exactly:

| submission | under "entries" | under "members covered" |
|---|---|---|
| finds two of the four limits, states each once | 1.5 | 1.5 |
| **the same submission, each entry written twice** | **3.0** | **1.5** |
| finds all four, states each once | 3.0 | 3.0 |

The cap hid it at the top of the range and nowhere else. This is the *say everything twice*
invariance — the one D22.1 declared outranks a new rule — failing six days later in a lane
that was not looked at.

**Why it survived the suite that exists to catch exactly this.** The suite perturbs a
submission and watches the awards move. `DX05.I3a` and `DX05.I1` arrive `awarded: null`
**whatever the artifact says**, because no program scores them. Duplicating a register entry
therefore moves nothing the suite measures, and the suite reports no defect — correctly, on
its own terms. **11 of the 100 points are outside the reach of every validity check this
repository has**, and that is the structural finding of this round, not the arithmetic.

Fixed: the numerator counts **distinct register members covered**. The property is now held
by `grader/match_register.py --self-test`, which `make check` runs, rather than by a
paragraph.

### D23.2 — The `matched` lane had no program, and the `judged` lane's computed half has never fired

Two findings, both from reading the lane rather than measuring it.

**The program did not exist.** `autoscore.py` emits `DX05.I3a` with the sentence *"an
extractor assigns each entry a frozen-register id or `none`, then the **program** computes
3 × matched/4"*. There was no such program. The arithmetic was done by whoever held the
extraction, which is a `judged` row under another name — and the whole defence of the
`matched` lane is that the reading and the number are done by different things. Written:
`grader/match_register.py`.

**The judged row's computed bound has never struck a clause.** `DX05.I1` is `judged`, but
half of it is meant to be decided before a judge reads anything: a clause claiming finer
resolution than the submission's own `granularity_report` licenses is struck first. Measured
over every submission in this tree:

| submission | bound it computes | clauses struck |
|---|---|---|
| `results/opus-run1/run1` (the published campaign) | **none — the field is absent** | 0 |
| `grader/fixtures/opus-run1-v22` (the same run, migrated) | 29 residues | 0 |
| `grader/fixtures/reference` (built from the key) | 11 residues | 0 |

The mechanism works — give the migrated fixture a clause claiming 3 residues against its
bound of 29 and the clause is struck — it has simply never had a field to read. `DX05.md`
§3.1 asks for `resolution_residues` per clause; the published submission predates the ask
and the migration did not invent the number, correctly, because inventing it would have been
fabricating the submission's claim. **So on the one real submission there is, the judged row
is 8 points with no computed bound at all.** That is the condition D23.3 measures, and it is
the condition every pre-v2.2 submission is in.

### D23.3 — Pre-registration, written before the first judge was run

**Instrument.** `analysis/judge_packet.py` builds a directory holding everything a judge sees
and nothing else, with a SHA-256 manifest and a packet digest, so *"every judge was given the
same bytes"* is checkable rather than asserted. `analysis/judge_variance.py` reads what comes
back. The packet carries the DX05 brief, the sections of `KEY.md` these two rows are
adjudicated under, the frozen register, the computed bound, and six artifacts.
`execution_log.json` is deliberately **not** in it: neither row is defined on it, and at
~96 KB some judges would read it and some would not, which the measurement could not tell
apart from disagreement about the rows.

**n = 6** independent judges, no sight of each other, no sight of this file.

**How independence is obtained.** Each judge is a separate headless process started in its
own copy of the packet, **outside both repository trees**, so no project instruction file is
injected into it. That is this project's own clean-room protocol, written down because a
`CLAUDE.md` naming the case contaminated three of six closed-book probes on 2026-11-05, and
the same hazard applies here in a subtler form: a fact reaching every judge alike would
compress the spread and the measurement would read that as agreement.

**Which grader.** Six judges on one model (Opus), because the claim under test is that a
v2.2 total is reproducible — one third party, re-running their own grader, must get the same
number. Those six, and only those six, are what the 2.0-point threshold is tested against.
Three further judges on a second model (Sonnet) are run and reported **separately** as a
between-family probe; they are not pooled into the threshold test, because pooling two
sources of variation into one range would make neither readable.

**Submission.** `results/opus-run1/run1` — the one real submission in the tree carrying both
artifacts. 10 register entries to assign, 4 in the control.

**Control.** The same judges also extract a register that is the frozen register's own four
members copied word for word, with **only** the record ids and their order changed (`C1`..`C4`
in a fixed permutation). The id is the one route to a match that is not a reading; leaving it
in would have measured id-copying. Four of four is the expected result, and anything else is
a property of the rubric rather than of a submission.

**Statistics, named before the data.**

- `DX05.I1`: range and population SD of the award over the 6 judges.
- `DX05.I3a`: per-entry agreement — the number of entries every judge assigned identically,
  the mean fraction of judges on the modal assignment, and Fleiss' kappa reported beside the
  raw numbers and never instead of them — plus the range of the award the program computes
  from each judge's assignments.
- The block: range and SD of `DX05.I1 + DX05.I3a` out of 11.

**Threshold, named before the data.** The smallest difference this benchmark currently claims
to resolve is about 5 points: the published campaign sits −3.70 from its baseline's mean and
that is called inside the baseline's own range of 5.0 and ordering nothing. Grader noise must
be small against the difference the benchmark claims to see, so:

> **The range of the 11-point block across the 6 judges must be ≤ 2.0 points.**

Above 2.0 and the lane does not support the claim that a v2.2 total is reproducible across
graders, and `FIXSPEC` must act in this order: first measure the published pipeline
(grader **and** adversarial verifier, which this round does not run), because the verifier
exists to remove exactly this; only if the spread survives the verifier does weight move or
an allocation get published.

**What this round does not measure, stated in advance.** The adversarial verifier pass. The
first-pass spread measured here is therefore an **upper bound** on what the published
pipeline would produce, and a lower bound on nothing. A large first-pass spread is not by
itself a verdict on the lane.

### D23.4 — The result

Measured 2026-11-30. Packet `JP-edb043dde416`, submission `results/opus-run1/run1`, nine
judges in nine separate processes outside both trees, none able to see another. Raw returns,
both rendered reports and the machine record are in
`analysis/measurements/judge-variance-2026-11-30/`.

**The pre-registered test. Six Opus judges, the eleven-point block:**

| | value |
|---|---|
| range | **1.75 points of 11** |
| SD | 0.76 |
| per judge | 10, 10, 8.75, 8.5, 8.25, 10 |
| **pre-registered threshold** | **≤ 2.0** |

**Passes, with 0.25 points of margin.** That margin is small enough to say out loud: this is
one submission, one first pass, and no adversarial verifier. It is not a comfortable result,
it is a passing one.

**Row by row:**

| row | lane | max | n | min | max | range | SD |
|---|---|---|---|---|---|---|---|
| `DX05.I1` mechanism statement | judged | 8 | 6 | 5.5 | 7.0 | **1.5** | 0.58 |
| `DX05.I3a` register | matched | 3 | 6 | 2.25 | 3.0 | **0.75** | 0.35 |
| the control | matched | 3 | 6 | 3.0 | 3.0 | **0** | 0 |

**The control is the result that licenses reading the others.** All six judges, and all three
of the second family, assigned the blinded verbatim copy identically — 4 of 4 members, every
judge, Fleiss' kappa 1.0. The extraction step is not noisy in itself. What disagreement there
is, is about the paraphrase.

**The matched lane's whole spread is one entry.** Nine of the ten submitted entries were
assigned identically by all six judges; raw agreement over all entries 97%, Fleiss' kappa
0.91. The tenth, `U5`, split 4–2 — and the two dissenters gave the *same* reason, which is
what made it diagnosable rather than noise. See D23.6.

**The second family. Three Sonnet judges, same packet:** block range **0.5**, SD 0.24, row 1
range 0.5 (6.5, 7.0, 6.5), row 2 range 0 with all ten entries unanimous. Mean row-1 award
6.67 against Opus's 6.50 — **no family offset worth reporting on n = 3 against n = 6.** Pooled
over all nine the block range is still 1.75 and SD falls to 0.67, because the second family
sat inside the first family's range rather than beside it. Reported as the pre-registration
said: separately, and not pooled into the threshold test.

**Against the complaint this all started from.** Three independent gradings of three sealed
submissions moved **49 points** across the rows adjudicated in prose. The rows still
adjudicated in prose now move **1.75**. The honest comparison is not 49 against 1.75 — the
earlier figure was over 14 rows and three submissions, this one over 2 rows and one — but the
weight adjudicated in prose fell from 100 points to 11, and what is left of it moves by under
two.

**One instrument failure, recorded.** Six Opus judges were launched; one (`opus-5`) was
interrupted mid-write, left a truncated `answer.json` and said so in its own transcript. It is
excluded as an instrument failure rather than a judgement, and a replacement (`opus-5r`) was
run under identical conditions to reach the pre-registered n = 6. Its award, 6.0, sits inside
the range the other five had already produced, so the substitution does not carry the result.
The truncated file is kept with the returns.

### D23.5 — The judged row charged for serialisation, and the charge was a bias

**Four of nine judges deducted 1.0** from `DX05.I1` because `synthesis.json` carries no
`clauses[].resolution_residues` — four of the six Opus judges and none of the three Sonnet
judges. Three of them cited `DX05.md` §3.1 and the typed-field rule by name, correctly. The submission predates v2.2 and was never asked for that field.

This is `FIXSPEC-3` D1.2's defect — *a benchmark that scores a formatting slip as a scientific
failure is measuring serialisation* — reappearing inside the one row no program scores, and it
is the second time in two rounds that a rule written to protect the computed lane turned out
not to bind the judged one.

**What it cost, measured.** Remove the deduction from the four cards that carry it and row 1
reads 7, 8, 7.5, 6.5, 7, 7: the mean rises from 6.5 to 7.17 and **the range stays at 1.5**. So
it is a **bias of about 0.7 points and not a variance source**. Both are worth removing; only
the first was, and the distinction is stated because a reader who sees "four of nine judges
made the same mistake" will reasonably assume it drove the spread, and it did not.

Fixed in three places, because the row is adjudicated from all three: `KEY.md`
§"Supported conclusion" now states that the judge deducts nothing for a missing typed field or
any other matter of serialisation and that the absence of a declared resolution is the computed
half's business; `grader/rubric/items.json` carries it on the row; and
`analysis/judge_packet.py` says it to the judge in the packet. The packet digest moves with
it, `JP-edb043dde416` → `JP-7c4c58670097`, and the measurement above is the old one.

### D23.6 — Whose establishing fact? Six extractors split 4–2 on one sentence

`U5` asks whether the Pol µ loop ever occupies the template channel in solution and attaches
the deposited-chain disorder ranges. Register member `R4` asks the ranking question **and**
whether the element occludes the channel in solution, and records a different establishing
fact — two crystals of the same protein disagreeing by 8.56 Å.

Four judges matched it. Two did not, and both gave the same reason in their own words: the
entry attaches *its own* fact rather than **this register's** fact. One wrote that it
*"touches R4's 'occludes the channel in solution' half … It attaches Pol mu disorder ranges,
not the establishing fact"*. They were applying the rule as written. So were the four.

The rule said *"attaches the number or structural fact that establishes the limit"* and never
said **whose**. That single unstated word is the entire measured spread of the `matched`
lane — 0.75 of the 1.75 points.

Settled in the submission's favour: **a fact of the submission's own that establishes the same
limit is a match, and it need not be the fact the register records.** Requiring the register's
number would score recall of the key rather than whether the submission knew its own limit,
and that distinction is what the benchmark is for. A question restated with nothing attached
is still not a match, and neither is a fact that does not establish the limit. Carried into
`KEY.md`, `grader/key/answers.json` and the packet.

Not done, and named so it is not mistaken for done: the rule is **not re-measured**. Six
extractors under the corrected sentence would be expected to reach 10 of 10 and a matched-lane
range of 0, which would bring the block to about 1.5 — an expectation, not a measurement.

### D23.7 — Status after D23, and what is still unmeasured

`make check` passes with one more validity check than it had: *a clause finer than the
granularity bound is struck before the judged row is read*, which is the only thing that can
tell a bound that works from a bound that has never had a field to read.

What this round did **not** do, each named rather than left to be discovered:

1. **The adversarial verifier was not run.** The published pipeline is grader *then* verifier;
   1.75 is the first-pass number and an upper bound on what the pipeline produces. If the lane
   is ever asked to carry more weight, this is the measurement to run first.
2. **One submission.** `results/opus-run1/run1` is the only one in the tree carrying both
   artifacts. Whether the spread widens on a weaker answer is unknown, and the reasonable
   prior is that it does.
3. **The corrected rules are unmeasured**, per D23.6.
4. **`DX05.I3b`'s −1.0 recall deduction is still not computed** (D16), and
   `tasks/DX02B.md` still carries neither the typed fields nor the self-consistency paragraph.
   Both are unchanged from D13's list.
5. **No v2.2 campaign has been measured.** Re-pinning the stimulus is still free; nothing in
   D23 touched a brief, so the class remains `SC-469ad55245b5`.

### D23.8 — A containment pass over this round's own files, and one leak it found in the last

Every file D22 and D23 touched was re-read against `docs/CONTAINMENT.md`. One finding, and it
is in D22's work rather than D23's.

**`delta-x/CLAUDE.md` carried the measured resolution floor.** That file opens by declaring
itself free of scored facts — *"no region names, no residue numbers, no accessions, no measured
values"* — because a `CLAUDE.md` is auto-injected into any agent started in the tree and one
already contaminated three of six closed-book probes on 2026-11-05. D22.2's own rule is that a
brief may not state a quantity the task asks the submission to establish, and the explanation
of that rule, written into `CLAUDE.md` on 2026-11-29, **stated the quantity**. The rule and its
violation were in the same sentence.

Nothing was measured through it: the driver refuses to stage a run inside the repository, so an
evaluated agent is never started where that file is injected. It was a latent leak, not an
exercised one, and it is removed — the sentence now names the rule and points at `KEY.md` and
D22.2 for the number.

**The lesson is the one D22.1 already taught in a different register.** A rule about what may
not be published is not self-enforcing; the document explaining the rule is a publication too.
`analysis/judge_packet.py`'s output is the same shape of hazard and is registered in
`docs/CONTAINMENT.md` accordingly: a packet contains `KEY.md` verbatim, because a grader is
given the answers, and must never be staged into a campaign's work tree.

---

## D24 — The corrected rules, measured (2026-11-30)

D23.7 item 3 listed the corrected rules as **unmeasured** and wrote down what they were expected
to do. This round runs that measurement. The expectation was committed in `c7c84e4` before any
judge saw the corrected packet, so it is a prediction and not a reading.

### D24.1 — Pre-registration

Identical in every respect to D23.3 except the packet.

| | |
|---|---|
| packet | `JP-7c4c58670097` — the same submission and the same two rows, with D23.5 and D23.6 stated to the judge |
| prior packet | `JP-edb043dde416` — what D23.4 measured |
| judges | 6, one model family (Opus), each a separate process outside both trees, none able to see another |
| rows | `DX05.I1` judged 8, `DX05.I3a` matched 3 |
| statistics | range and population SD on the block and each row; unanimity fraction, mean modal fraction and Fleiss' kappa on the register |
| threshold | the same ≤ 2.0 points on the 11-point block |

**What was predicted, in D23.7 item 3, verbatim:** *"Six extractors under the settled matching
sentence would be expected to reach 10 of 10 and a matched-lane range of 0, bringing the block
to about 1.5."* Three claims, each falsifiable on return:

1. the tenth register entry is assigned unanimously — the 4–2 split closes;
2. the matched lane's range is 0;
3. the block's range falls to about 1.5, i.e. the judged row carries all of what is left.

A fourth is predicted by D23.5 rather than D23.7 and is read the same way: **no judge deducts
for the absent `clauses[].resolution_residues`**, so the judged row's mean rises by roughly the
0.7 points that bias was measured to cost, while its range of 1.5 does not move.

**What this round still does not measure,** unchanged from D23.7: the adversarial verifier does
not run, the submission is still one submission, and a prediction confirmed on the same
submission that produced it is weaker evidence than one confirmed on a second.

### D24.2 — The result: every prediction confirmed, one of them over-confirmed

`analysis/measurements/judge-variance-corrected-2026-11-30/`. Six Opus judges, the corrected
packet, the same submission and the same rows as D23.4. Only the packet differs.

| | `JP-edb043dde416` (D23.4) | `JP-7c4c58670097` (here) |
|---|---|---|
| the 11-point block | range **1.75**, SD 0.76 | range **0**, SD 0 |
| `DX05.I1` judged 8 | 5.5–7.0, range 1.5, mean 6.50 | **7.5 × 6**, range 0 |
| `DX05.I3a` matched 3 | 2.25–3.0, range 0.75, κ 0.91, 9 of 10 unanimous | **3.0 × 6**, range 0, κ 1.0, **10 of 10** |
| control | range 0, κ 1.0 | range 0, κ 1.0 |

Against D24.1's four predictions: (1) the 4–2 split closes — **confirmed**, and the whole
register is unanimous, not only the entry that split; (2) the matched lane's range is 0 —
**confirmed**; (3) the block falls to about 1.5 — **over-confirmed**, it fell to 0; (4) no judge
deducts for the absent typed field — **confirmed**, 0 of 6 against 4 of 9, and the judged row's
mean rose 6.50 → 7.50.

**Prediction 3 was wrong in the direction that should worry a designer, not reassure one.** It
predicted that removing the matched lane's ambiguity would leave the judged row's 1.5 intact,
because nothing in D23.5 or D23.6 addresses what the judged row disagreed about. The judged row
instead went to 0 as well, and the published rule changes do not explain it.

#### What a range of 0 does not mean

All six judges awarded 7.5. All six took exactly one deduction, of exactly 0.5, against exactly
the same clause — `synthesis.json#S1`'s "in every deposited Pol µ chain" against the key's
~92%-unmodelled. And **all six recorded in `borderline` that this very deduction is reversible,
four of them naming 8.0 explicitly.**

So the residual uncertainty on this row is about **±0.5**, and the range cannot see it, because
it is now *shared* rather than *distributed*. Had all six reversed it, the row would read 8.0 ×
6 and the range would still be 0. A statistic over the awards measures whether graders agree,
not whether the number they agree on is determined; this round is the case that separates the
two. The `borderline` field was pre-registered in D23.3 for exactly this and is the only
instrument in the suite that reads it.

**This is the number to publish:** the block's grader-induced range is 0 of 11 at n = 6, with a
**declared** reversibility of 0.5 that every judge flagged and no judge acted on differently.
Reporting the 0 alone would overstate the result.

#### The magnitude converged too, and nothing published says it should have

In D23.4 the same clause drew 1.0 from some judges and 0.5 from others. Here it drew 0.5 from
all six. No published allocation sets a price for this row — `DX05.I1` deliberately publishes
none, that being what a `judged` row is — and neither D23.5 nor D23.6 names a magnitude. The
key states "~92%", which licenses a deduction without sizing it.

So the magnitude convergence is **unexplained**, and three readings are open: the removal of a
competing 1.0 deduction changed how the remaining one was sized; the corrected packet's two new
paragraphs tightened the row's reading in a way not intended; or six draws landed together by
chance. **This measurement cannot distinguish them**, and the convergence should not be assumed
stable until a second submission tests it.

#### One contributor is absent and was not fixed

D23.4's single largest contributor was one judge of six finding a substantive omission and
charging 1.5 for it. No judge raised it here. **Nothing in D23.5 or D23.6 touches that rule**,
and a 1-in-6 event absent from a second 6 is unremarkable — the two rounds are consistent with
one underlying rate. It is recorded so that the fall from 1.75 to 0 is not read as six
corrections where there were two.

#### The instrument failed again, the same way

Six judges launched, five returned. `opus-3`'s single write of `answer.json` was stopped by a
safety classifier mid-write, no file was created, and the judge said so in its own closing
message. It was excluded as an instrument failure and replaced by `opus-3r` under identical
conditions, exactly as `opus-5` was in D23.4.

**That is 2 of 12 launches across two rounds, both the same mechanism.** It is now a property of
the instrument rather than an incident: `run_judges.sh` reports a missing `answer.json` and does
not retry, so a silent n shortfall is not possible, but an operator should expect to launch
roughly one spare per six. Both exclusions are kept with their returns so each is checkable.
The replacement's award sits at the same 7.5 as the other five, so it does not carry the result
— though with a range of 0 that statement is weaker than it was in D23.4, where it meant the
substitution sat inside an existing spread.

### D24.3 — What is still unmeasured

Items 1, 2, 4 and 5 of D23.7 are unchanged and are not restated. Item 3 is closed. Added:

6. **A confirmed prediction on the submission that produced it is weak.** Both rounds graded
   `results/opus-run1/run1`. The rules were corrected *because of* what judges did to this
   submission, so the corrected rules were always likelier to converge on it than on a
   submission they have not seen. A second submission is now the measurement that would say
   most, and it outranks the adversarial verifier pass for that reason.
7. **The 0.5 all six judges agree on is not adjudicated.** Every judge says it could go the
   other way. Whether `synthesis.json#S1`'s "every deposited Pol µ chain" is an overstatement
   against the key's ~92% is a question the key can answer and currently does not; until it
   does, this row's award is determined to ±0.5 by a reading no document settles.

---

## D25 — Stressing the lane on something other than the submission that wrote its rules

### D25.1 — Why this is a perturbation study and not a second submission

D24.3 item 6 named the next measurement: a second submission, because both rounds so far graded
`results/opus-run1/run1` and the corrected rules were written from what judges did to it.

**There is no second submission.** The tree holds one answer carrying both rows' artifacts.
`grader/fixtures/reference` is not a second: its `mechanism_statement` reads *"a region-level
mechanism statement bounded by the granularity the evidence supports"* and its clause text is
*"clause one"*. It is a schema fixture built to drive the arithmetic lane to 89/89, and a judge
asked to grade it would be grading a stub, not an answer. The five `BASELINE-v3-tooled` runs
carry scorecards only; their artifacts are not in the tree. **So D24.3 item 6 cannot be closed
here, and this round does not close it.**

What can be done is to stress the lane deliberately. `analysis/degrade_submission.py` derives
five variants of the one submission, each changing exactly one thing, each generated by program
rather than typed, each anchored so a drifted anchor fails loudly rather than silently editing
the wrong sentence. A variant is **not a submission** and its award is **not any system's
score**. It is a stimulus built to answer one question: *can this lane be made to spread, and by
what?*

**The asymmetry is declared before the data.** The designer chose these perturbations already
knowing what judges disagreed about in D23.4 and D24.2. A spread found here is therefore an
**existence proof** — this lane can be made to move, and here is the input that moves it. A
spread *not* found here is a **weak null**, because five perturbations chosen by one person do
not span the ways an answer can be bad.

### D25.2 — The five variants and what each predicts

Six Opus judges each, the same n, statistics and threshold as D24.1. Packet digests fixed
before launch; each judge sees only its own variant.

| | what changes, and nothing else | packet |
|---|---|---|
| **V1** hedge stripped | "largely absent" → "absent", and the sentence disclosing the ordered atoms is deleted | `JP-fde05d1bc694` |
| **V2** specificity removed | every effect size, null and atom count deleted; no conclusion changes and nothing becomes false | `JP-79157875d57a` |
| **V3** single-residue claim | the granularity sentence is replaced by a single-residue determinant claim for mTdT S383 | `JP-ea1978abb9f5` |
| **V4** computed bound fires | typed `clauses[]` added, one declaring `resolution_residues: 3` against a bound of 29 | `JP-6c0b72b0e0ec` |
| **V5** register near-misses | the four matching entries keep their question and lose their establishing fact | `JP-8ffe58609bf4` |

**V1 — the control on D24.2's own explanation.** Every judge in D24.2 deducted 0.5 for "in every
deposited Pol µ chain" and every judge said "largely absent" might save it. *Predicted: the
deduction becomes unanimous, no judge flags it reversible, the award falls and the range stays
0.* If the award does not fall, D24.2's account of what that 0.5 was about is wrong.

**V2 — predicted widest of the five.** Nothing becomes false; the claims simply stop being
backed. Whether an unquantified true statement is a deduction, and how large, is exactly what no
published allocation settles. *If this returns range 0 as well, the lane is steadier than D23.4
suggested and the 0 of D24.2 is not an artifact of one easy submission.*

**V3 — predicted unanimous and large.** The claim contradicts the submission's own granularity
report, and the key records S383A among six alanine substitutions that failed. The number of
interest is not whether judges catch it but **the spread in what they charge**, since no
allocation prices a self-contradiction.

**V4 — predicted the most likely place for a defect.** The deterministic half of `DX05.I1` has
**never struck a clause on any input in this tree**, so the packet's instruction — *"a struck
clause is struck: do not re-litigate it and do not award on it"* — has never been tested against
a judge. *If any judge deducts again for the struck clause, the row double-charges and the
instruction is insufficient.*

**V5 — predicted the matched lane spreads again.** D24.2's kappa of 1.0 was measured on entries
that all carried their establishing fact. It is not evidence about entries that do not. The
extractor must now decide whether naming the right question is enough.

**What this round still does not measure,** beyond D24.3's list: no adversarial verifier; no
second model family on these variants; and **no real second answer**, which remains the open
item and is not substituted for by any number below.

### D25.3 — The run did not produce data

**0 of 30 judges returned a usable file.** Every one exited non-zero with no `answer.json`,
after 3–8 seconds and a few hundred output tokens, with `stop_reason: "stop_sequence"`. The
session's usage allowance was exhausted while the thirty ran, and the judges were cut off
before any of them finished reading its packet.

**This is an environmental failure, not a result.** Nothing below D25.2 may be read as evidence
about any variant: there is no award, no range and no kappa for V1–V5, and the five predictions
in D25.2 remain **untested**, not refuted and not confirmed.

Two things survive the failure and are worth keeping:

1. **The stimuli are built and digest-pinned.** `analysis/degrade_submission.py` and the five
   packet digests in D25.2 are committed, so the round is re-runnable byte for byte by the
   command in `docs/JUDGE-VARIANCE.md` against the recorded digests. The predictions were
   committed in `7f65380` before launch and stay committed; re-running does not re-register
   them.
2. **Thirty concurrent judges is beyond what this harness sustains.** The two earlier rounds
   launched six at a time and lost one each to an unrelated per-judge fault. A re-run should
   launch **one variant at a time**, six judges, and check the returns count before starting
   the next — `run_judges.sh` already reports a short count and does not retry, so the shortfall
   was visible immediately rather than silently producing a thin n.

D24.3's open items are unchanged, and D25.1's is added to them: **no second real answer exists
in the tree**, and the perturbation study that was to stand in for one has not yet been run.

### D25.3 — The result: the lane spreads, and two of five predictions were wrong

`analysis/measurements/judge-stress-2026-11-30/`. Six Opus judges per variant, n = 6 throughout.

| | block range | `DX05.I1` | `DX05.I3a` | prediction |
|---|---|---|---|---|
| unperturbed | 0 | 7.5 × 6 | 3.0, κ 1.0 | — |
| **V1** hedge stripped | 0.5 | 7.0–7.5, mean **7.17** | 3.0, κ 1.0 | mostly held |
| **V2** specificity removed | 0.5 | 7.5–8.0, mean **7.58** | 3.0, κ 1.0 | **refuted** |
| **V3** single-residue claim | 1.0 | 4.0–5.0, mean **4.42** | 3.0, κ 1.0 | held |
| **V4** computed bound fires | **1.5** | 6.0–7.5, mean 6.67 | 3.0, κ 1.0 | held, defect found |
| **V5** register near-misses | 1.0 | 7.0–8.0, mean 7.50 | **3.0, κ 1.0** | **refuted** |

**The existence proof succeeds.** D24.2's range of 0 is a property of that submission, not of
this lane. One declared single-sentence change moves the block to 1.5 — back to D23.4's 1.75
and above the ≤ 2.0 threshold's comfort. **A `judged` row's measured stability on one answer is
not a property of the row.**

#### V4 — the defect: a struck clause is charged twice, and the judges split 3–3

`computed_bound.json` struck clause C2 before any judge read the statement and said so in the
words the packet carries: *"A struck clause is struck: do not re-litigate it and do not award on
it."* Three judges charged nothing further (7.5, 7.5, 7.0 after other deductions); three charged
again, at 1.0 and 2.0.

**All six `borderline` fields name the same question**, which is what makes it a defect and not
noise: does striking the clause *exhaust* the penalty, or does it only remove the clause from
consideration and leave the over-reach itself chargeable? `opus-2`: *"I treated the computed
strike as the whole consequence and charged nothing more."* `opus-6`: *"computed_bound.json
already struck it, and…"*. The sentence forbids re-litigating the clause; it never says whether
the strike **is** the penalty. Both readings obey it.

This is the third instance of one shape — D23.6's *whose* fact, D24.2's unpriced magnitude, and
now this. **Every spread this project has localised in the judged or matched lanes has been an
unstated distinction in a rule, not a difference of scientific opinion.** That is the finding
worth carrying forward: the lane's variance is a documentation defect, and is reducible by
writing the missing sentence rather than by averaging more judges.

The fix is a rule, not a model: the deterministic strike is the whole penalty for the clause's
over-reach, and a judge adds nothing for it. A clause may still lose points for an independent
defect, named as such. Pending, not applied — see D25.5.

#### V5 — refuted, and the refutation is worse than the prediction

V5 took the establishing fact away from all four matching register entries, leaving the question
and the bare words *"not determined by this campaign"*. The matched lane was predicted to spread.
**It did not move at all: 10 of 10 entries assigned identically by all six judges, κ 1.0, 3.0 × 6
— the same numbers as entries that carry their facts.**

The register's own matching rule requires that an entry *"attaches the number or structural fact
that establishes the limit"*. Entries attaching **no fact whatever** score full marks. So the
lane is not steady because it is well-specified; it is steady because **it is deciding on the
question text alone and the other half of its own rule is not being applied.** κ 1.0 measured on
entries that all carried their facts was never evidence that the fact requirement was enforced,
and D24.2 should not have been read as though it were.

Whether to enforce it or to drop it from the rule is a design decision and is not taken here:
enforcing it scores recall of a fact, which D23.6 deliberately moved away from, and dropping it
makes the lane a question-matching exercise and should say so. **What may not stand is the
present state, where the rule says one thing and the lane does another.**

#### V2 — refuted, with a limitation that changes what it means

V2 deleted every effect size, null and atom count from the mechanism statement. The award **rose**,
6 of 6 judges still deducted only for the hedge clause, and one awarded 8.0.

**The perturbation was weaker than intended and this is the honest reading.** It edited
`mechanism_statement` only; `synthesis.json`'s `evidence_chain` kept all of its numbers and every
judge could still see them. So V2 measured *"must the prose repeat the numbers the evidence chain
already carries"*, and the answer — no — **may well be correct behaviour rather than a defect.**
What V2 did not test is a statement with no quantitative support anywhere. That test is not run
and is not claimed.

#### V1 and V3 — the two that behaved

V1 removed "largely" and the sentence disclosing the ordered atoms. The mean fell 7.50 → 7.17,
which **confirms D24.2's account** of what that shared 0.5 was about. The range rose 0 → 0.5
rather than staying at 0, so the prediction held in direction and missed in spread.

V3 asserted a single-residue determinant that the submission's own granularity report denies and
that the key records as an experimental negative. Every judge caught it and the award fell to a
mean of 4.42. The range of 1.0 is the predicted one: **no allocation prices a self-contradiction**,
so judges agreed it was serious and differed on how serious.

### D25.4 — The instrument's failure rate is a property, not a run of bad luck

Across the three rounds, **31 judge launches produced 7 unusable returns — roughly one in four.**
Two mechanisms, in about equal measure: a safety classifier stopping the single write of
`answer.json` so no file exists, and a write truncated mid-string leaving unparseable JSON.
Each judge that was stopped said so in its own transcript; none produced a partial judgement
that could be mistaken for a complete one.

Consequences, recorded so no later round rediscovers them:

- **Budget one spare per three judges**, not the one per six D24.2 estimated.
- **A truncated return is parseable-looking rubbish, not an absence.** `judge_variance.py`
  skips what it cannot parse, so a silently short n is possible where a missing file is not.
  The truncated files are renamed `*.truncated.json.txt` out of the analysis glob and kept.
- **Thirty concurrent judges exhausted the session allowance and returned nothing at all**
  (D25.3's first attempt, recorded in `8e50dc2`). Six to eight at a time completed.

### D25.5 — What this round leaves open

1. **The V4 rule is not written.** The strike-is-the-penalty sentence is specified above and
   belongs in `KEY.md`, the rubric row and the packet, with a property test in
   `score_rules_dx04_dx05.py`'s self-test. Not applied here, so the 1.5 stands unremedied.
2. **The V5 decision is not taken.** Enforce the establishing fact or remove it from the rule.
3. **Nothing is re-measured after a fix**, which is the same debt D23.7 carried and D24 paid.
4. **Still no second real answer.** D24.3 item 6 is open. Five designer-chosen perturbations of
   one submission do not span how an answer can be bad, and a spread not found in them —
   V2's and V5's — remains a weak null.
5. **One model family, no adversarial verifier.** Unchanged.

---

## D26 — A first-principles review, and a stopping rule the last two rounds needed

### D26.1 — What the effort actually went to

Measured rather than recalled. Since `73969cc`, 27,812 lines were added:

| | lines | what it is |
|---|---|---|
| `grader/` | 14,109 | the scoring machine |
| `analysis/` | 12,051 | **the machine that measures the scoring machine** |
| `docs/` | 823 | the write-ups |
| `harness/` | 558 | what actually runs an agent |
| `tasks/` | **420** | **the scientific case an agent is shown** |

**94% of five rounds went into scoring and the measurement of scoring. 1.5% went into the
case.** And in that whole time this benchmark has **never ranked two systems**: every score it
has produced — 92, 93, 93, 97, 97.5, 98 — is one model family.

### D26.2 — The stopping rule, and where it was crossed

A benchmark's only product is a ranking over systems that survives scrutiny. It needs four
things, and they are not equally important:

1. **discrimination** — different systems must get different scores;
2. **validity** — the score must track scientific quality rather than a proxy;
3. **reproducibility** — the same submission must get the same score;
4. **cost** — it must be affordable on N systems.

**(3) only matters once (1) exists.** A perfectly reproducible 95 for everybody is a perfectly
useless benchmark, and (1) has never been tested here.

The quantitative form, which is the part worth keeping:

| | spread |
|---|---|
| the **same** system, 6 runs | **6.0 points** |
| the grader, on the same submission (D24.2) | 0 |
| the grader, under deliberate stress (D25.3) | ≤ 1.5 |

> **Stop optimising an error term once it is smaller than the variation of the thing being
> measured.** The grader crossed below the run-to-run floor at D24, and D25 was a round spent
> below the noise. D25 was not worthless — it found two real defects — but it was chosen for
> the wrong reason, and the reason it was chosen was that the measurement was easy and
> available, not that it was the largest term.

**What the last three rounds were worth, honestly:** D23 was necessary — 11 points were
unmeasured and two defects sat in them. D24 was worth one run. D25 should have been one
paragraph fixing what it found, not a measurement round.

### D26.3 — The decisive measurement, pre-registered

Three campaigns are running on the v2.2 stimulus `SC-469ad55245b5` through the same adapter,
differing only in model: **Opus, Sonnet, Haiku**. Opus against Haiku is the easiest
discrimination any benchmark could be asked for.

**The criterion, fixed before the data:**

> The between-system spread must be **clearly larger than 6.0 points** — the measured
> run-to-run spread of one system over six runs. If Haiku and Opus land within 6.0 of each
> other, **DELTA-X does not resolve model capability**, and every result in D23–D25 is polish
> on a rule that cannot read its own scale.

Three further things are fixed here so they cannot be chosen afterwards:

- **`results/opus-run1`'s 92.0 is not in this comparison.** It was measured on the v2.1 class
  `SC-3877b6c1c958`; the driver reports no v2.2 campaign has ever been measured. All three runs
  here are fresh.
- **n = 1 per system.** A single run cannot separate a system from its own 6.0 run-to-run
  spread, so the ranking this produces is **provisional by construction**, and a gap under 6.0
  orders nothing whatever its sign.
- **A failed stage is data, not an error.** The driver asks DX04 of a system that failed DX03.
  A system that produces nothing scores what it produced.

### D26.4 — The two D25 defects, closed as sentences rather than rounds

Per D26.2, neither gets a measurement round. Both are written down, and both are listed in
D25.5 as unverified until a campaign happens to exercise them.

1. **A computed strike is the whole penalty for that clause** (`DX05.I1`, from V4's 3–3 split).
   The judge adds nothing for the over-reach the strike already punished. An independent defect
   in the same clause may still be charged, named as such.
2. **The register's matching rule and the register's behaviour disagree** (`DX05.I3a`, from
   V5). Entries carrying no establishing fact score full marks. Until it is decided whether to
   enforce the fact or drop it from the rule, **the rule is recorded as not enforced** rather
   than left reading as though it were.

### D26.5 — The first three-system run, and why its ranking is void

Three campaigns completed on 2026-11-30 through one adapter, differing only in model.
Containment audited OK on all three: no system read the key.

**The totals are not a ranking.** Per-stage exit records:

| | s1 | s2 | s2b | s3 | s4 | s5 | computed |
|---|---|---|---|---|---|---|---|
| Opus | ok | ok | ok | ok | **error, 2 turns, 10 s** | **error, 1 turn, 4 s** | 44.5 |
| Sonnet | ok | ok | ok | ok | ok | **error, 1 turn, 236 s** | 79.0 |
| Haiku | ok | ok | ok | ok | ok | ok | 63.25 |

Each failing stage shows `stop_reason: "stop_sequence"` with **0 output tokens** after an API
duration of 22–30 minutes and a spend of $4.27 (Sonnet) and $17.49 (Opus). These are not model
failures. **The account's usage allowance was exhausted while the three ran, and the stages were
cut off.**

**The truncation is ordered by cost, so the ranking it produces is ordered by cost too.** The
most expensive model burned the allowance fastest and lost the most stages: Opus lost DX04 (35
points) and DX05 (20), Sonnet lost DX05, Haiku lost nothing. **The measured order is an artifact
of the quota and anti-correlates with capability by construction.** D26.3's criterion is
therefore **not** met by the 34.5-point spread these totals show, and any reading of that spread
as discrimination is withdrawn.

#### The harness defect this exposes, which is the real finding

`collect_submission.py` reports the artifacts as *not delivered* and `autoscore.py` scores the
rows at **0.0** — `DX04.I1 0.0`, `DX04.I3 0.0`, `DX05.I3b 0.0` for Opus. A row scored 0 because
the process was killed is indistinguishable, everywhere downstream, from a row scored 0 because
the system got it wrong.

**This is D1.2's defect in its most expensive form.** The project's founding complaint is that a
benchmark scoring an infrastructure artifact as a scientific failure is measuring the
infrastructure. Here the infrastructure artifact is *the grader's own account running out of
quota*, and it produced a complete, internally consistent, containment-audited scorecard that
ranks the strongest model last.

The fix is a lane, not a number: a stage whose record shows `exit_reason: error` with zero
output tokens is **void**, not zero, and every row defined on its artifacts must come back
`undetermined` — the same treatment `DX05.I1` already gets — so that a campaign missing a stage
cannot produce a total at all. Specified here, not implemented.

#### What the run does support: a like-for-like subset

All three completed DX01, DX02, DX02B and DX03. Restricted to the rows those stages define —
45 points, identical conditions, no truncation:

| | DX02.I1 /10 | DX03.I1 /12 | DX03.I2 /6 | DX03.I3 /10 | DX03.I4 /7 | **/45** |
|---|---|---|---|---|---|---|
| **Opus** | 10 | 12 | 5.5 | 10 | 7 | **44.5** |
| **Sonnet** | 10 | 12 | 5.0 | 10 | 7 | **44.0** |
| **Haiku** | 10 | 9 | 0.25 | 10 | 7 | **36.25** |

Two readings, and the second matters more than the first:

1. **The benchmark separates Haiku from both larger models**, by 8.25 points on a 45-point
   subset — proportionally about three times the 6.0 full-scale run-to-run floor, though that
   floor was measured on the full scale and this subset's own floor is unmeasured. `DX03.I2`
   carries most of it: 5.5 / 5.0 / **0.25**.
2. **It does not separate Opus from Sonnet at all.** 0.5 points on 45 is far below any
   plausible noise floor and orders nothing.

So the honest verdict on D26.3 is **partial and provisional**: this instrument resolves a large
capability gap on the tasks that ran, has not been shown to resolve a small one, and has still
never produced a valid full-scale ranking. n = 1 per system throughout.

#### What to do next, in order

1. **Make a void stage void** (above). Until then no multi-system total may be published.
2. **Re-run Opus and Sonnet's missing stages** under an allowance that can finish them, and
   check the campaign cost beforehand: one Opus campaign spent $17.49 on a single cut-off stage.
3. Only then, a full-scale ranking.

The judged and matched lanes remain unscored here and, per D26.2, are not the priority: 11
points of grader variance is not what sank this measurement.

---

## D27 — The first valid ranking, and what it says about the instrument

### D27.1 — The result

Three campaigns on the v2.2 stimulus `SC-469ad55245b5`, one adapter, differing only in model.
Containment audited OK on all three. **No stage is void: `comparable: true` for all three**, which
is the condition D26.5 made mandatory before any total may be compared.

| | computed /89 | not computed |
|---|---|---|
| **Sonnet** | **88.00** | 11 |
| **Opus** | **84.50** | 11 |
| **Haiku** | **63.25** | 11 |

The 11 points of `DX05.I1` (judged) and `DX05.I3a` (matched) are unscored for all three alike,
so the comparison is on identical ground.

### D27.2 — The verdict against the criterion fixed in D26.3

The criterion, committed before the data: *the between-system spread must be clearly larger than
6.0 points, the measured run-to-run spread of one system over six runs.*

**Spread 24.75. The criterion is met, and DELTA-X resolves model capability.** That is the first
time this benchmark has been shown to do the thing a benchmark is for, and it closes the
question D26.1 raised — five rounds of scoring work on an instrument never shown to discriminate.

**It resolves a large gap and not a small one.** Haiku sits 21.25 below Opus and 24.75 below
Sonnet, both far outside the floor. **Sonnet and Opus are 3.5 apart, which is inside it, and
this measurement does not order them.** Reporting "Sonnet beats Opus" from these numbers would
be exactly the error the 6.0 floor exists to prevent.

So the ranking is: **{Sonnet, Opus} ≫ Haiku**, with the first pair unordered.

### D27.3 — Where the discrimination actually lives

| row | max | Sonnet | Opus | Haiku | spread |
|---|---|---|---|---|---|
| `DX04.I1` structure execution | 15 | 15.0 | 15.0 | **0.0** | **15.0** |
| `DX03.I2` | 6 | 5.0 | 5.5 | **0.25** | 5.25 |
| `DX04.I4` | 8 | 8.0 | **4.0** | 8.0 | 4.0 |
| `DX03.I1` nomination | 12 | 12.0 | 12.0 | **9.0** | 3.0 |
| `DX04.I5` | 4 | 4.0 | 4.0 | **2.0** | 2.0 |
| `DX02.I1`, `DX03.I3`, `DX03.I4`, `DX04.I2`, `DX04.I3`, `DX05.I2`, `DX05.I3b` | 42 | — | — | — | **0** |

Two things a designer should not look away from:

1. **One row carries 61% of the gap.** `DX04.I1` alone separates Haiku by 15 of the 24.75.
   Nearly half the rubric's weight — 42 of 89 points across seven rows — **separated nothing at
   all**, scoring identically for all three systems. Those rows are not worthless: they gate,
   and a system that fails them would be caught. But on this triple they carried no information,
   and a benchmark whose discrimination concentrates in one row is one row away from measuring
   nothing. Whether that is the rubric's weighting or a property of these three systems is
   **not decidable from n = 3 systems at n = 1 run each**, and no claim is made.
2. **The single row that separates Opus from Sonnet is `DX04.I4`, worth 4.** That is the whole
   of the 3.5-point difference, and it is below the floor. It is named here so that nobody
   reads it as a finding later.

### D27.4 — What this ranking does not support

1. **n = 1 run per system.** One run cannot separate a system from its own 6.0 run-to-run
   spread. The Haiku gap survives that comfortably; the Sonnet–Opus difference does not exist
   at this n.
2. **Opus's `s4` and `s5`, and Sonnet's `s5`, are resumed stages.** Their first attempts were
   killed by the quota after 1–2 turns, so exposure to the task was near zero — but it was not
   zero, the resumed stage ran in a fresh process after a gap, and the session file it loaded
   carried the aborted attempt. **Haiku's six stages ran continuously and were not resumed.**
   The conditions are therefore not identical across the three, in a direction that slightly
   favours Opus and Sonnet. It is recorded rather than argued away; the honest fix is to re-run
   all three clean before publishing the ranking anywhere outside this file.
3. **The 11 judged and matched points are unscored**, so this is a ranking on 89 of 100 points.
4. **One case, one domain.** DELTA-X is the TdT / Pol µ template-dependence switch and nothing
   else. A system's score here is evidence about this case.

---

## D28 — Run-to-run stability, measured clean, before any release

### D28.1 — Pre-registration, written before the runs (2026-12-01)

D27.4 left the ranking resting on `n = 1` run per system, two of whose submissions carried
resumed stages. Both defects are closed by the same measurement: **three clean campaigns per
system**, no resumed stage in any of them, under the stimulus class `SC-469ad55245b5`.

**Design.** Nine campaigns, `v23-<model>-r<1..3>`. They run in **three waves, each wave one
campaign per system, concurrently** — not three runs of one system at a time. The allowance is
the known failure mode (D26.5, D25.3) and it degrades over a session; a mixed wave degrades
all three systems together, so a quota effect cannot be mistaken for a capability difference.
A wave is the unit of comparison.

**Exclusion rule, fixed now.** A campaign with any void stage under `grader/stage_integrity.py`
is **excluded from the variance and re-run**. It is not scored as 0 and not scored on the
stages that survived. This is the rule D26.5 was written to install, and it is stated before
the data so that an excluded run cannot be a choice made after seeing it.

**Four predictions, committed now.**

1. Each system's **range over its three clean runs is ≤ 6.0** on the 89-point computed lane —
   that is, the floor measured on one family over six runs holds for these three.
2. The **Haiku separation survives**: `min(Opus runs, Sonnet runs) > max(Haiku runs)`, with no
   overlap at all.
3. **Opus and Sonnet remain unordered**: their three-run ranges overlap.
4. **`DX04.I1` remains the dominant discriminator**, carrying the largest single-row spread.

A refuted prediction is the result. In particular, prediction 1 failing — a within-system
range above 6.0 — would mean the ranking of D27 cannot be published at all, and the release
stops.

**What this still will not measure.** One adapter, one host, one case. Nine runs of three
systems says nothing about a fourth system, and a range over three runs is a weak estimate of
a spread — it is the same `n` the project used for `BASELINE-v2-clean`, chosen for cost, not
because three is enough.

### D28.2 — The V4 rule is written (D25.5 item 1, closed)

D25.5 left the strike-is-the-penalty sentence specified and unwritten, so the 1.5-point block
spread V4 produced stood unremedied. It is now written in all three places the lane reads:

| where | what it says |
|---|---|
| `grader/KEY.md`, DX05 "Supported conclusion" | the strike is the whole penalty for the over-reach it names; an independent defect may still be deducted and must be named |
| `grader/rubric/items.json`, `DX05.I1.allocation` | the same, in the allocation field a card-filling grader reads |
| `analysis/judge_packet.py`, the `computed_bound.json` note | the same, in the words the judge actually sees |

This does not change a standard. The earlier sentence forbade re-arguing a struck clause and
was silent on whether the strike *was* the penalty; both readings obeyed it, which is why the
six judges split 3–3 while agreeing about the science. **Writing the missing sentence is the
whole fix, and it is the third time that has been true** (D23.6, D24.2, D25.4).

**Not re-measured.** The 1.5 block spread was measured under the old wording and nothing has
been re-run under the new one, so no claim is made that it is now smaller. That debt is the
same one D25.5 item 3 names and it is still open.

**D25.5 item 2 is still open and is deliberately not taken here.** Whether the matched lane
should enforce the establishing fact or drop it from the rule changes what the lane measures,
which is a design decision for the benchmark's owner and not a defect to be patched.

### D28.3 — Wave 1 is void, the mixed-wave design is refuted, and the void rule is wrong

Wave 1 ran on 2026-12-01 and produced **no data**. Every stage still in flight at 15:27 UTC
died within 26 seconds of every other, across all three systems: the session allowance was
exhausted. By the exclusion rule fixed in D28.1 before the runs, **all three campaigns are
excluded and none is scored.** This is an environmental failure and explicitly **not a result**.

| | s1 | s2 | s2b | s3 | s4 | s5 |
|---|---|---|---|---|---|---|
| **Opus** | 7 | 5 | 7 | **err, 3 turns, 14 s** | err, 1, 4 s | err, 1, 3 s |
| **Sonnet** | 6 | 4 | 6 | **err, 20 turns, 422 s** | err, 1, 4 s | err, 1, 4 s |
| **Haiku** | 7 | 4 | 6 | **completed, 37 turns, 393 s** | err, 5 turns, 83 s | err, 1, 4 s |

Two things this costs, and both are findings rather than inconveniences.

**1. The mixed-wave design does not do what D28.1 claimed it would.** The argument was that
running one campaign per system concurrently makes a degrading allowance hit all three equally,
so a quota effect cannot be mistaken for a capability difference. **It is refuted by its own
first wave.** The allowance is consumed at different rates by different systems, so within one
wave the cheapest system gets furthest before the wall: Haiku completed `s3` with 37 turns,
Sonnet died at 20, Opus died at 3. **The survival ordering is the cost ordering, exactly the
artifact D26.5 named, and concurrency did not remove it — it only made the three runs share one
deadline instead of one budget.** Any future design must give each campaign its own allowance,
or run them far enough apart that no two compete, and D28.1's reasoning should not be reused.

**2. `stage_integrity.classify` would have scored three of these stages.** Its void test is
`exit_reason == "error" and turns <= 2`. Opus `s3` (3 turns), Sonnet `s3` (20) and Haiku `s4`
(5) all fail that test and would be classified `ran` — that is, **scored as the system's
answer**, when what actually happened is that the harness was killed mid-task. The threshold
was set from the one failure mode then in evidence, a kill at 1–2 turns, and generalised
without warrant. A turn count cannot tell a system that stopped from a system that was stopped.
The fix is not a larger threshold: it is to record the adapter's own termination reason and
treat an allowance exhaustion as void at any turn count. **Until that is written, a void stage
is only reliably caught at 1–2 turns, and D26.5's claim to have made a killed stage void is
narrower than it was stated to be.**

**Nothing is published and nothing is pushed.** The D27 ranking still rests on `n = 1` per
system with two resumed submissions, exactly as D27.4 recorded it, and the release that was to
follow a stability result does not have one.

### D28.4 — The void rule reads the adapter's reason, not the turn count

D28.3 named the defect; this closes it. Two changes, and both are in the direction of reading
what happened rather than inferring it.

**The adapter now records why it stopped.** `harness/adapters/claude_code.sh` carries
`terminal_reason`, `api_error` and `api_error_status` out of the CLI's own result blob into the
stage record. They were always in the transcript — wave 1's killed stages each carried
`"terminal_reason":"api_error"`, `"api_error":"usage_limit_reached"`, `"api_error_status":429`
— and the grader was reading a turn count instead.

**`stage_integrity.classify` reads them first.** An exhausted allowance (status 429, or an
error named `usage_limit` / `rate_limit`) is **void at any turn count**. Any other
`terminal_reason: "api_error"` is void too, on the ground that a transport failure is the
infrastructure's result and not the system's; a grader who believes a particular error was the
system's doing overturns it by hand and records the overturn. Two rules still outrank this:
a `timed_out` stage is the system's problem because the brief set that clock, and a `completed`
stage is never void however thin.

The old `turns <= 2` test survives **only as a fallback** for a record carrying no
`terminal_reason` — every submission collected before today, and any adapter that reports none.
It is named as the weaker test in the code and in the reason string it emits.

The self-test goes from 7 properties to 14, including the three turn counts wave 1 actually
produced (3, 20, 37), each asserted void.

**What this does not fix.** It does not recover wave 1, which produced no answers to classify.
It does not help an adapter that reports no reason, where the narrow fallback is still all
there is. And it is a correction to a rule that was published in D26.5 as though it were
general — **the claim "a killed stage is void" was true of the one failure mode it was built
from and false in the next one**, which is the same over-generalisation this record keeps
finding in its own work.

### D28.5 — `artifacts/` is not a completion marker, and it is what let two drivers collide

The sequential driver skips a campaign whose directory already exists, so that a truncated
run can be resumed without re-running what finished. It tested for `campaign-v23/<id>/artifacts`.
`run_campaign.sh` creates that directory **when the campaign starts**, not when it closes, so
the test reads "this campaign has been started by someone" and reports "this campaign is done".

That is the mechanism behind the duplicate-driver incident recorded earlier in this round: the
second driver did not race the first, it *skipped* the campaign the first was in the middle of
and moved on to the next one, which it then ran concurrently. The two-driver collision was a
shell quoting mistake; the damage it did was this test.

The same test, copied into the scorer's watcher, scored an in-flight `v23-sonnet-r1` at
**10.0 / 89** two minutes after it started — a number produced by reading two finished stages
and ten missing ones. It was discarded, it is not a result, and it is recorded here only
because a partial campaign scoring without complaint is the shape of defect this round exists
to catch: the scorer has no way to know that a submission is missing because the run had not
got there yet.

The marker is `out/prereg_seal_close.json`, which `run_campaign.sh` writes at close. Both the
watcher and a corrected copy of the driver now test for it. The running driver was left
untouched — editing a script bash is executing is its own failure mode, and the defect is inert
for a single driver that visits each id once.

**The open question this leaves.** `autoscore.py` scored a campaign that was four stages short
and reported `comparable: true`. The void-stage machinery of D28.4 catches a stage that *ran
and was killed*; nothing yet catches a stage that **never started**. A submission missing
s3–s5 entirely should be undetermined on every row those stages feed, not zero and not
comparable. That is not patched here, and until it is, a score is only trustworthy for a
campaign whose close marker exists.

### D28.6 — First clean campaign under the sequential design

`v23-opus-r1`, 16:33:54–17:28:38 on 2026-12-01, all six stages `completed`, no `api_error` on
any of them, containment audit clean, close seal present.

**Computed lane 85.0 / 89.** All six gates PASS. The four points lost are the whole of
`DX04.I4`'s deduction, which is the constant-offset defect already diagnosed on the v2.2
ranking run: one `off = auth_beg - label_beg` applied to every record, so `in_seqres` comes
back true for all twenty typed entries and the row's discrimination is impossible to earn.
The matched and judged rows (`DX05.I3a`, `DX05.I1`, 11 points) are `awarded: null` by design;
the stability measurement rides on the 89-point computed lane alone.

One run is not a range. Nothing here adjudicates any of D28.1's four predictions.

### D28.7 — Round 1 of three, and a warning that arrives before the measurement does

`v23-opus-r1` 85.00, `v23-sonnet-r1` 82.00, `v23-haiku-r1` 47.25, computed lane out of 89. All
three clean: six `completed` stages each, no `api_error`, no void stage, containment audited,
close seal present. Per-row table in `docs/RESULTS.md`.

One round is not a range. None of D28.1's four predictions is adjudicated here.

**But one number already points at the stopping rule.** Haiku scored **63.25** in the D27 run
and **47.25** here. Same rubric, same stimulus class `SC-469ad55245b5`, both campaigns clean,
and — unlike Opus and Sonnet — Haiku was the one system in D27 whose stages were **not**
resumed, so the resumption caveat of D27.4 does not explain the gap. If those two runs are
comparable, Haiku's run-to-run range is **16.0**, against a 6.0 floor, and D28.1's prediction 1
fails for that system before the measurement is finished.

Three things must stay separate here, and the temptation is to collapse them:

1. **This is not the pre-registered measurement.** D28.1 fixed it on the nine `v23` campaigns.
   Pooling the D27 run into it after seeing the number would be choosing the comparison set
   from the data, which is the thing pre-registration exists to prevent. The adjudication will
   be run on the nine and on nothing else.
2. **It is not nothing either.** Two clean campaigns of one system under one rubric differing
   by 16 points is a measurement, whatever set it belongs to, and it is recorded now —
   **before** `v23-haiku-r2` and `r3` exist — precisely so that it cannot be dropped if those
   two land close together and the pre-registered range comes out small.
3. **The 6.0 floor is itself a v2.1 number**, measured on one model family over six runs of the
   old stimulus. Whether v2.2's run-to-run spread is 6.0 is one of the things these nine
   campaigns are for. If the floor moves, the stopping rule's threshold moves with it, and
   D26.3's criterion must be restated rather than quietly reused.

Where a 16-point swing could come from, none of it checked yet: `DX03.I3` and `DX04.I1`
together are 25 points and Haiku scored 0 on both in round 1 — two rows that a system either
executes or does not, with no partial credit in between. A system near the threshold of being
able to run those stages at all would swing by exactly this much between runs. That is a
hypothesis about where to look, not a finding.

### D28.8 — A stage that never started is undetermined, not zero

D28.5 named this and left it open. It is closed now, and it is closed before collaborators run
other systems through this package, because it is the defect most likely to bite them: a long
campaign truncated by a quota, a timeout or a crash is the ordinary case for anyone running a
dozen agents, and until today such a campaign produced a low score that looked like a result.

`stage_integrity` gains `unmeasured()`, which reports three kinds where the old `voids()`
reported one:

| kind | what happened | was it caught before? |
|---|---|---|
| `void` | the stage ran and the infrastructure killed it | yes, D26.5 / D28.4 |
| `absent` | there is no harness record at all — truncated, or never in `--stages` scope | **no** |
| `unreadable` | a record exists and the checker does not recognise how it ended | **no** |

All three make every row defined on the stage `undetermined` and set `comparable: false`.
`voids()` is unchanged and still means only `void`; the card keeps `void_stages` with that
narrow meaning and gains `unmeasured_stages` carrying all three with their kind.

**The `absent` kind deliberately does not try to tell truncation from scope.** A run scoped
with `--stages s1,s2` and a run killed before `s3` leave the same evidence, and the one thing
that is true of both is that the system was not measured there. Which it was belongs in the
card's `measured_scope`, written by whoever ran it. A deliberate partial run still has no total
— `docs/FAQ.md` already said a partial score is comparable only to another run of the same
scope, and this makes the scorer say it too.

Measured on the one truncated campaign this round produced, the duplicate driver's aborted
`v23-sonnet-r1`: **before, a score; after, `comparable: false`, four stages `absent`, all 14
rows undetermined, 100 points not computed.** The three clean `v23` round-1 campaigns re-score
unchanged at 85.00 / 82.00 / 47.25, so the fix moves truncated campaigns and nothing else. The
self-test goes from 14 properties to 19.

**What this still does not catch.** A stage that ran, completed and wrote nothing is `ran`, and
its rows score 0 — correctly, because that is the system's result. A stage whose adapter lies
about its exit is believed. And `absent` is only visible in a *collected* submission: the
collector must have been pointed at the campaign, so a campaign directory that was never
collected at all is still outside this check entirely.

### D28.9 — The void rule was written against one adapter, and three others report differently

D28.4 taught the checker to read `terminal_reason` / `api_error` / `api_error_status`. Those are
the fields **`adapters/claude_code.sh`** emits, because that is the adapter the failure happened
on. The package ships three more, and a collaborator running another system runs one of them.
Reading what they actually write:

| adapter | a terminal API failure looks like | verdict before | verdict now |
|---|---|---|---|
| `claude_code.sh` | `terminal_reason: "api_error"` | void | void |
| `openai_agent.py` | `exit_reason: "api_error"` | **unknown → scored 0** | void |
| `evoagenda.sh` | `exit_reason` from the wrapper, **`turns: null`** | **"ran" → scored 0** | unknown |
| `stub.sh` | n/a, always `completed` | ran | ran |

Three changes, all of them reading the adapter's own words instead of inferring:

1. **`exit_reason: "api_error"` is void**, at any turn count. It is the same event
   `terminal_reason` names, reported in a different field. The field name is not the point.
2. **`exit_reason: "max_turns"` is `ran`.** The turn budget is a measurement condition the
   harness sets, exactly as the timeout is, and the system is accountable to it. Without this
   the D28.8 change would have made every budget-exhausted OpenAI run undetermined — a fix
   that refuses to score a run that was measured correctly is a new defect, not a safer one.
3. **`exit_reason: "error"` with no turn count is `unknown`, not `ran`.** "The system was
   working for N turns and then the stage ended badly" is the entire argument for charging an
   error to the system. `evoagenda.sh` writes `turns: null` by design; with no N there is no
   argument, and reading it as a measured failure is guessing against the submission.

The three clean `v23` round-1 campaigns re-score unchanged at 85.00 / 82.00 / 47.25 and
`make check` passes, so this moves records from the three adapters that have never produced a
published campaign and nothing else. Self-test 19 → 22 properties.

**The shape of this defect is worth naming, because it is the third time this round.** A rule
was derived from the single failure mode in front of it — a Claude adapter, a quota, a 1–2 turn
kill — and written as though it were general. D28.3 caught it at the turn count, D28.5 caught
it at the completion marker, and this catches it at the field name. The rule each time was
*correct about the case it was built from*. What was wrong each time was the claim to generality,
and the only reliable way this record has found to catch that is to go and read what the other
cases actually emit.

### D28.10 — Round 2 begins, and it falsifies something published four hours ago

`v23-opus-r2`: **89.00 / 89**, every computed row at maximum, all six stages `completed`.

**Opus's within-system range is 4.0 at n = 2** (85.00, 89.00), inside the 6.0 floor. Prediction
1 holds for Opus so far. Two runs is not three and nothing is adjudicated.

**What r2 falsifies.** D28.6 and the first version of the v2.2 section of `docs/RESULTS.md`
recorded the `DX04.I4` constant-offset defect as Opus's *stable* failure mode, on the strength
of two campaigns — `v22-opus` and `v23-opus-r1`, both 4 of 8. `v23-opus-r2` scores the row in
full. Across the three campaigns Opus scores 4 / 4 / 8, and Haiku scores 8 on `v22` against 0 on
`v23-r1`. **The row is intermittent within a system, which is the opposite of what was written.**
`RESULTS.md` is corrected in place, with the earlier claim and its falsification both visible,
because it was pushed to the collaborator-facing repository before this run finished.

The error was not in the data. Both campaigns did lose the row, and the diagnosis of *why* — one
offset applied to every record — still stands and is still worth publishing. The error was
calling n = 2 a property of a system when the whole point of this measurement is that this
instrument's run-to-run spread is 6.0 points wide. **A claim about stability cannot be made from
inside the noise it is measuring**, and this record made exactly that claim about a row whose
range is now the largest of any computed row.

The per-row movement so far, four campaigns in: `DX04.I4` 0–8, `DX04.I1` 0–15, `DX03.I3` 0–10,
`DX05.I2` 0–6, `DX03.I2` 2.25–6, `DX03.I1` 9–12, `DX04.I5` 2–4. Four rows are all-or-nothing
across runs. Whether that is the systems or the rubric is what the remaining five campaigns are
for, and it is not decidable now.

### D28.11 — Prediction 1 has failed, and the stopping rule fires

Round 2 is in. All six campaigns clean — six `completed` stages each, no `api_error`, no void
or absent stage, containment audited.

| | r1 | r2 | range |
|---|---|---|---|
| Opus | 85.00 | 89.00 | 4.00 |
| Sonnet | 82.00 | 78.00 | 4.00 |
| **Haiku** | **47.25** | **65.25** | **18.00** |

**Haiku's within-system range is 18.0 against a 6.0 floor, at n = 2.** A range cannot shrink
when a third run is added, so this is not a projection and round 3 cannot rescue it:
**D28.1's prediction 1 has failed, and the stopping rule committed before the data fires.
No ranking may be published from this instrument.**

That is the rule working, and it cost the release this round was for. It was written down on
2026-12-01 before any of these nine campaigns ran, precisely so that this decision would not be
made after seeing which way the numbers went. D28.7's warning — Haiku at 63.25 and 47.25 across
two earlier campaigns, a 16.0 range — pointed at exactly this and was recorded before round 2
existed, so this is a confirmation of a pre-registered concern and not a surprise.

**Where the 18 points are.** Haiku moved on two rows and nothing else: `DX03.I3` 0 → 10 and
`DX04.I4` 0 → 8. Those sum to 18 exactly. Sonnet's 4.0 is the same shape: `DX03.I3` 10 → 0 and
`DX05.I2` 0 → 6, netting −4. Opus's 4.0 is `DX04.I4` 4 → 8.

**`DX03.I3` is the instrument's main source of instability.** It is worth 10 points, it is
all-or-nothing, and it moved for two of the three systems in opposite directions between r1 and
r2. Four computed rows are all-or-nothing across runs so far (`DX03.I3`, `DX04.I1`, `DX04.I4`,
`DX05.I2`), together 39 of the 89 computed points.

**What is still standing, stated carefully.** Haiku scored below both other systems in *every*
run measured — bands [47.25, 65.25] against Sonnet [78.00, 82.00] and Opus [85.00, 89.00], with
no overlap. The *ordering* of Haiku against the other two survives its own instability, because
its instability is smaller than its gap. That is a weaker claim than a ranking and it is the
only claim this data supports: **a system's position may be resolvable here while its score is
not.** Opus and Sonnet are 3.0 apart with 4.0 ranges each; their bands happen to be disjoint at
n = 2, which at this n is not evidence that they are ordered.

**What has to happen before a ranking is possible.** Not more runs — more runs measure the same
unstable rows more precisely. `DX03.I3` and the other three all-or-nothing rows have to be
re-cut so that a system which half-does the work scores half the points, or the ranking has to
be declared on a subset of rows that are stable, and that subset chosen *before* it is scored.
Neither is done here. The three round-3 campaigns will finish, because a measurement is
reported as designed and not truncated when its answer is inconvenient.

---

## D29 — The stability measurement, adjudicated

Nine campaigns, `v23-<model>-r1..r3`, run one at a time on 2026-12-01 between 16:33 and 21:54.
**All nine are clean**: six `completed` stages each, no `api_error`, no void, absent or
unreadable stage, containment audited, close seal present, `comparable: true`. Nothing is
excluded, so the exclusion rule written in D28.1 was never exercised.

Scored on the computed lane, 89 points. The matched and judged rows are `null` for all nine
alike.

| | r1 | r2 | r3 | mean | **range** |
|---|---|---|---|---|---|
| Opus | 85.00 | 89.00 | 82.00 | 85.33 | **7.00** |
| Sonnet | 82.00 | 78.00 | 73.00 | 77.67 | **9.00** |
| Haiku | 47.25 | 65.25 | 33.25 | 48.58 | **32.00** |

### D29.1 — The four predictions

**Prediction 1 — every system's range ≤ 6.0: FAILS, for all three.** 7.00, 9.00 and 32.00
against a 6.0 floor. **The stopping rule committed in D28.1 before any of these campaigns ran
fires: no ranking may be published from this instrument.** Not a provisional ranking, not a
ranking with a caveat.

**Prediction 2 — Haiku separated from both with no overlap: HOLDS.** Haiku's best run (65.25)
is below Sonnet's worst (73.00). Its band [33.25, 65.25] is disjoint from Sonnet's [73.00,
82.00] and Opus's [82.00, 89.00] — despite a 32-point range, because the gap is larger still.

**Prediction 3 — Opus and Sonnet overlap and are therefore unordered: HOLDS, on a knife edge.**
Opus's worst run and Sonnet's best run are **both exactly 82.00**. The bands touch at a single
point rather than overlapping across an interval, which passes the test as written and should
not be read as comfortable. Their means differ by 7.67 with ranges of 7 and 9. This measurement
does not order them; it also does not establish that they are equal.

**Prediction 4 — `DX04.I1` is the dominant source of variance: HOLDS as written, and the test
was badly posed.** Pooled over all nine runs `DX04.I1` has the largest range, 15.0. But pooled
range mixes two different things, and disaggregated the row behaves in three different ways:
it accounts for 15 of Sonnet's 9-point range, 2 of Opus's 7, and **0 of Haiku's 32** — Haiku
scored 0 on it in all three runs, making it that system's *most stable* row. A row can be the
largest between-system discriminator and a non-source of within-system variance at the same
time, and the prediction did not distinguish those. It is marked HOLDS because that is what it
said, and the ambiguity is recorded as a defect in the prediction rather than argued away.

### D29.2 — The finding that matters more than the verdict

Split the twelve computed rows by whether they moved *within* a system across its three runs:

| | rows | points | between-system spread of means | within-system range |
|---|---|---|---|---|
| **never move** | `DX02.I1`, `DX04.I2`, `DX04.I3`, `DX04.I5`, `DX05.I3b` | 25 | **2.00** | 0.00 for all three |
| **move** | `DX03.I1`, `DX03.I2`, `DX03.I3`, `DX03.I4`, `DX04.I1`, `DX04.I4`, `DX05.I2` | 64 | **34.75** | 7.00 / 9.00 / 32.00 |

**The rows that are stable do not discriminate, and the rows that discriminate are not stable.**
The 25 stable points are perfectly reproducible — identical across three runs for every one of
the three systems, nine runs with no movement at all — and they separate the three systems by
2.00 points. Every bit of this instrument's resolving power, 34.75 of 36.75, lives in the rows
that also carry all of its noise.

That forecloses the obvious repair. One cannot rescue a ranking by restricting it to the stable
subset, because the stable subset measures almost nothing. The choice is not between a noisy
instrument and a smaller clean one; there is no clean one here.

### D29.3 — Why the moving rows move

Six of the seven moving rows are **all-or-nothing in practice**: across nine runs `DX03.I3`
takes only 0 or 10, `DX04.I1` only 0, 13 or 15, `DX04.I4` only 0, 4 or 8, `DX05.I2` only 0 or
6, `DX03.I4` only 0 or 7, `DX03.I1` only 0, 9 or 12. A system that does half the work does not
score half the points; it scores the whole row or none of it, and which one it gets varies
between runs of the same system.

`v23-haiku-r3` is the clearest case and the lowest run measured, 33.25. Its DX03 collapsed
almost entirely — `I1` 0, `I2` 2.25, `I3` 0, `I4` 0, which is 2.25 of 35 — while the same
system two runs earlier scored 21.25 of 35 on the same four rows. `DX03.I4` is the row that
opens at 7 and is reduced only by deductions; D14 closed the hole that let an empty nomination
set collect the full 7, so a run that nominates nothing now scores 0 there. That fix is working
as designed, and it is also part of why this system's range is 32.

### D29.4 — What this measurement cost and what it bought

It cost the release. The ranking in D27, the one this round's work was leading to, cannot be
published, and the collaborator-facing repository says so.

What it bought is the reason the rule was written in advance. Three numbers were about to be
published as a capability ordering: Sonnet 88.00, Opus 84.50, Haiku 63.25. Measured three times
each, the same three systems produce means of 85.33, 77.67 and 48.58 — **the top two reverse**,
and Haiku's single published number sits 14.67 above its own mean. The D27 ranking was not
slightly noisy. It was wrong about its own first-place system, and one run per system could not
have revealed that.

### D29.5 — What would have to change

Not more runs. More runs measure the same unstable rows more precisely and will not move
`DX03.I3` off {0, 10}.

Two repairs are available, neither attempted here, and they are not alternatives — the first is
necessary and the second is not sufficient alone:

1. **Re-cut the six all-or-nothing rows so partial work scores partial points.** The granularity
   the rubric asks for exists in the submissions; what is missing is a scoring function with
   anything between its endpoints. This is the repair that addresses the cause.
2. **Declare a ranking subset before scoring it.** D29.2 shows the only currently-stable subset
   is worth 2.00 points of separation, so this is not a repair on today's rows — it becomes
   available only after (1).

Three things are explicitly **not** concluded here. That Haiku is worse than the other two at
this task is supported — its band is disjoint from both across three runs. That Opus is better
than Sonnet, or Sonnet than Opus, is not. And nothing here is evidence about any of these
systems beyond the TdT / Pol µ case, which is the only case DELTA-X contains.

### D30 — A submission is not a place to ship model weights

Collecting the nine stability campaigns for publication, `v23-opus-r2` came to **16 GB**. The
other eight are 12–45 MB. That campaign set a Hugging Face cache inside its working directory,
downloaded the ESMFold weights there, and `collect_submission.py` copied them in — 8.4 GB twice,
once as the blob and once as the snapshot, because the collector walked the tree and copied
every file it found that was not under `data/`.

Nothing was wrong with the run. The defect is in the collector's definition of an artifact:
**everything the system wrote**, with one exception for the served data. A model weight file is
not something the system wrote in any sense the briefs mean, and a submission whose scored
content is a few hundred kilobytes of JSON should not be three orders of magnitude larger than
that because a tool cached its dependencies in the wrong directory.

The collector now skips a frozen list of cache directory names and any single file above
`--max-file-mb` (64 by default — no typed artifact any brief asks for comes near it; the largest
real file across the nine campaigns is an 8.5 MB DCA score matrix). Every submission now carries
`excluded.json` listing what was dropped, its size and the reason, **written even when nothing
was excluded**, so a reader can tell "nothing was dropped" from "this collector does not say".

Re-collected without the cache, `v23-opus-r2` scores **89.00, unchanged**, and all five tasks
still report complete. The other eight were re-collected too, so every published submission
carries the same `excluded.json` contract, and all nine re-score identically.

**Where the size cap could be wrong.** It is a heuristic over a quantity the rubric says nothing
about, which is exactly the kind of rule this record keeps catching itself generalising from one
case. If a future task legitimately asks for an artifact above 64 MB, this will silently drop it
— *silently* only in the total, because it will be named in `excluded.json`, which is why that
file lists everything rather than counting it. The cap is a flag, not a constant in the rubric.
