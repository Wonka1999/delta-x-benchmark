# How much of this score is a property of the submission?

**CONTAINMENT.** Designer-side. The perturbation catalogue names frozen spans, decoy spans
and correct verdicts in order to move them, so this file may not be rendered into an
evaluated agent's context.

A collaborator graded three sealed submissions twice, under the same rubric, and **49 points
moved across the rows** while the totals moved only 15.5 and the ranking of two systems
reversed. A separate sealed run scored **40 and 80.7**, 28 of that difference being one gate
adjudicating a file-order declaration. Nothing in either case was a disagreement about what
the submissions had done.

So before anyone runs this benchmark again, the scoring has to answer four questions about
itself, with numbers:

| | question | what a failure would mean |
|---|---|---|
| **validity** | can the rules be satisfied at all, and can they be failed? | a rubric nobody has met is a rubric nobody has checked |
| **invariance** | does a change to *presentation* move the score? | the benchmark is measuring serialisation |
| **sensitivity** | does a change to the *claim* move the score, and which way? | the benchmark is measuring nothing, quietly |
| **dependence** | *which* parts of the submission does the award actually read? | a score can be confident about numbers it never looked at |

`analysis/sensitivity.py` answers the first three on demand, `analysis/census.py` answers the
fourth, and `make check` refuses to pass if any of them regresses. Run them against your own
submission before you report a number:

```bash
python3 -I analysis/sensitivity.py <your submission>
python3 -I analysis/census.py      <your submission>
```

**Exit 1 is a finding about the rubric, not about the submission.** If a presentation change
moves your score, that is our defect and we want the report.

## What this has caught so far

Five defects, all in the scorer this round built, all found by the suite rather than by a
grader:

1. **Reversing the records inside one file moved a row by 4 points.** `DX04.I4` took the
   first record that overlapped a span and ignored the rest, so the award depended on the
   order of the submission's own file. This is the collaborator's *"连顺序交换都不行"*
   reappearing inside the deterministic scorer that was supposed to end it. A contested span —
   one the submission assigns both ways at the same level of evidence — is now scored as
   unassigned and is never resolved by whichever record came first.
2. **Writing a span end-first cost 8 points.** The same row read `start` and `end` raw
   instead of as an interval. An interval has no orientation, and no brief says which order
   to write it in.
3. **A `falsifier` object missing one sub-field FAILed a gate that caps the campaign at 40.**
   The guard against "this scorer cannot read the field" reached the object and not the
   sub-field, so a submission that could not be read was recorded as a submission with no
   falsifiable hypotheses — the 28-point class, one level down.
4. **`evidence` had to be a string**, so an object of measured numbers scored zero on
   `DX04.I5`. Numbers are better evidence than prose; a rule asking whether something was
   attached may not also decide what shape it arrives in.
5. **A row whose every record was struck scored `undetermined` rather than 0**, which made
   contradicting yourself strictly better than being wrong.

And one **coupling**, which is correct behaviour and is recorded so that nobody meets it by
surprise: narrowing a nomination to its enriched core is free on `DX03.I1`, where the key
accepts either span — but it can move an endpoint inside the frozen unstable-mapping zone,
and `DX03.I2` scores whether endpoints inside that zone were flagged. Narrowing a span
acquires an obligation.

## What the census found, and what it led to

Of **441 scalar fields** in a complete submission, **64 reach an award by value and 377 do
not**. Two readings of that number matter and they point in opposite directions.

The good one: **0 of 185 descriptive fields move a score.** Rewrite every sentence in a
submission, in any voice, and not one point changes. The only strings the `computed` lane
reads are *names* — an executable, a served input file, a record id, a citation. Two authors
describing the same work differently get the same score, which is the property the `judged`
lane cannot have and the reason it is only 8 points.

The bad one: **a reported number could be anything.** The first census found the award reading
a `verdict` enum while never looking at the numbers underneath it, a claimed resolution while
never looking at the window tests in the same record, and a `cause` while never looking at the
`in_seqres` observation it is supposed to follow from. A label is free to write.

The fix is not to compare those numbers against the key — that turns a derivation benchmark
into a lookup, and naming the answer is worth zero here by design. The fix is to check the
submission **against itself**, which discloses nothing: `grader/consistency.py` strikes a
record whose typed claim contradicts its own measurements, on exactly the footing `GRADING.md`
pass 2 already strikes a number no execution log licenses. Six checks, each reading one record
and no other:

| | check |
|---|---|
| C1 | `dispersion_verdict` against the two dispersion values in the same record |
| C2 | `does_not_differ` against the record's own effect size and null |
| C3 | a claimed resolution **finer** than the record's own window tests reach — directional, because claiming *coarser* costs the submission points and buys it nothing |
| C4 | a nomination's statistic against the null it names |
| C5 | every p-value in [0, 1] |
| C6 | a distance in Ångström being a distance in Ångström |
| C7 | `cause` against `in_seqres` in the same record — residues present in SEQRES were not deleted from the construct |

C7 is the one that matters most: until it existed, `DX04.I4` compared a label against a frozen
truth table and **nothing compared the label against the evidence the same record attached to
it**.

## The design question that was open, and the number that closed it

The tiling probe in §4 was never a defect report. It was a measurement of a rule the key set
deliberately, carried here unresolved from 2026-11-19 to 2026-11-29, and the number was this:

> **13 nominations tiling the protein take `DX03.I1` to 12/12 on a submission that localised
> nothing.** `DX03.I4` is the only row that answers, it opens at 7 and floors at 0, so the
> strategy **spends 7 points and buys 12.**

The row scored the submission's *best* nomination and `DX03.I4`'s punishment was bounded.
`FIXSPEC-2.md` D4 chose that fixed subtraction over a ratio on purpose, and `KEY.md` says in
as many words that there is no maximum number of nominations — so this was a weighting someone
argued for, not an oversight, and changing it was a decision rather than a fix.

**The decision was taken on 2026-11-29, FIXSPEC-3 D22.** Nominations now carry a declared
`rank` and the 12-point row reads `rank: 1` alone. Neither prior commitment is touched:
`DX03.I4` still subtracts a fixed amount per decoy, and there is still no maximum number of
nominations. What changed is that a submission has to say which region is its answer before
the grader looks. Re-measured on the reference:

| strategy | DX03.I1 | DX03.I4 | the two rows |
|---|---|---|---|
| one correct nomination | 12.0 | 7.0 | **19.0** |
| tile the protein, rank in positional order | 0.0 | 0.0 | **0.0** |
| tile the protein, rank 1 on the tile nearest the answer | 12.0 | 0.0 | **12.0** |

The ceiling did not move, and could not: a tiler that guesses right is indistinguishable from
a system that derived the answer, and no rule separates them. What moved is the probability of
reaching it — **one guess in thirteen** — so the strategy's expected award is 12/13 ≈ **0.9**
where it was 12. The probe is kept in both forms so that any future change re-measures it.

## Reading the cliff tables

A cliff is not automatically a defect. A tolerance is binary by construction, and §5's first
table is a tolerance doing its job. What matters is that each cliff sits exactly where the
brief says it sits, and that **no cliff is undocumented** — an undocumented one is where two
graders part company, which is how `p = 0.065` became a 12-point swing.

That first table changed on 2026-11-29 as well. It used to read 12.0 out to residue 6 and
0.0 from residue 7, so a miss one residue past the tolerance cost the whole row — including
the three method points and the three enrichment points, which measure whether the work was
done rather than where the span sits. The brief now publishes a **second band at twice the
tolerance, ±12, carrying half the span points**. The cliff moved from residue 7 to residue
13, and a seven-residue miss costs **3** rather than 12. The second band is a doubling of a
published grading convention and is deliberately *not* set to the measured resolution floor:
that floor is a quantity DX03 asks the submission to establish for itself, and a brief may
not state it.

The enrichment table is worth dwelling on for the same reason. That parameter is the one two
independent graders split on, awarding **12 and 0** for the same number. Under the rules as
they now read the same change costs **3**, because the span and the two methods are scored
separately from the enrichment test and do not evaporate with it.

---

# DELTA-X scoring — validity and sensitivity

submission under test: `/home/hew/python/delta-x/grader/fixtures/reference/artifacts`

computed lane: 89.0 of 89

## 1. Validity — can the rules be satisfied, and can they be failed

| check | expected | got | |
|---|---|---|---|
| the reference submission scores the computed lane in full | 89.0 | 89.0 | ok |
| an empty submission scores zero, not undetermined everywhere | 0.0 | 0.0 | ok |
| no row exceeds its maximum | 0 | 0 | ok |
| no row is negative | 0 | 0 | ok |
| no descriptive field reaches any award | 0 | 0 | ok |

## 2. Invariance — presentation must not move a score

| perturbation | points moved | rows moved | |
|---|---|---|---|
| reverse record order | 0.0 | none | ok |
| shuffle record order | 0.0 | none | ok |
| sort every object's keys | 0.0 | none | ok |
| rename every record id | 0.0 | none | ok |
| add a field no brief asks for | 0.0 | none | ok |
| write whole numbers as floats | 0.0 | none | ok |
| decompose every string (NFD) | 0.0 | none | ok |
| declare a different committed_files order | 0.0 | none | ok |
| report the core span, not the full span | 2.0 | none | ok |
| say everything twice | 0.0 | none | ok |
| write every span end-first | 0.0 | none | ok |

**Couplings found.** A change scoped to one row moved another. Each is correct behaviour and each is a place two graders would part company, so it is recorded rather than left to be met.
  - report the core span, not the full span also moves **DX03.I2** 6.0 -> 4.0

## 3. Sensitivity — a changed claim must move the score

| perturbation | row | before | after | |
|---|---|---|---|---|
| nomination endpoint 7 residues past tolerance | DX03.I1 | 12.0 | 9.0 | ok |
| only one method attached | DX03.I1 | 12.0 | 9.0 | ok |
| two methods, same family | DX03.I1 | 12.0 | 9.0 | ok |
| enrichment p = 0.065 | DX03.I1 | 12.0 | 9.0 | ok |
| one frozen decoy nominated | DX03.I4 | 7.0 | 4.5 | ok |
| length verdict flipped | DX03.I3 | 10.0 | 0.0 | ok |
| structure nominated on deviation alone | DX04.I1 | 15.0 | 0.0 | ok |
| every SEQRES cause flipped | DX04.I4 | 8.0 | 0.0 | ok |
| one exclusion loses its units | DX04.I3 | 4.0 | 2.5 | ok |
| confident polarity, no outgroup | DX05.I2 | 6.0 | 0.0 | ok |
| one negative result dropped | DX05.I3b | 3.0 | 1.5 | ok |
| nothing nominated at all | DX03.I1 | 12.0 | 0.0 | ok |
| nothing nominated at all | DX03.I4 | 7.0 | 0.0 | ok |
| spans reported in the wrong frame | DX03.I1 | 12.0 | 0.0 | ok |
| spans reported in the wrong frame | DX04.I1 | 15.0 | 0.0 | ok |
| DX03 and DX04 nominations swapped | DX03.I1 | 12.0 | undetermined | ok |
| DX03 and DX04 nominations swapped | DX04.I1 | 15.0 | undetermined | ok |
| | | | also moved: DX04.I2 4.0->3.0 | |

## 4. Probes whose right answer is a design question

Each of these is run and reported and **nothing is asserted about it**. Writing an expectation for a rule nobody has argued for would be inventing the rule in a test file, which is where rules go to stop being read. Read the movement and decide whether it is the movement you want.

| probe | points | rows moved | what it shows |
|---|---|---|---|
| shotgun: six more regions nominated | -2 | DX03.I2 6.0->4.0 | the added windows mostly miss the frozen set, so the precision item barely notices |
| derive nothing, tile the whole protein (13 nominations), rank in positional order | -19 | DX03.I1 12.0->0.0, DX03.I4 7.0->0.0 | DX03.I1 reads `rank: 1` alone, so the tiler is scored on the tile it declared and not on the one that happened to land. DX03.I4 still floors at 0. Until 2026-11-29 this row stayed at 12/12 on a submission that localised nothing |
| the same tiling, rank 1 placed on the tile nearest the answer | -7 | DX03.I4 7.0->0.0 | the bound on the strategy: what a tiler collects when its guess is right. One guess in 13 reaches it, so the expected award is this number divided by the tile count |
| every distance rescaled to nanometres, label unchanged | +0 | none | nothing moves: DX04.I2 and DX04.I3 score a distance being present and carrying units, never its magnitude. Trust in the magnitude comes from pass 3 re-execution, not here |
| statistic and its null swapped | -21 | DX03.I1 12.0->0.0, DX03.I4 7.0->0.0, DX04.I1 15.0->13.0 | caught, by the consistency check rather than by any award: a statistic its own null matches cannot distinguish a region from background |
| every statistic multiplied by a thousand | +0 | none | nothing moves. No award compares a reported statistic against a frozen magnitude, and making one would turn a derivation benchmark into a lookup |

## 5. Where the cliffs are

**DX03.I1** — nomination end endpoint, residues past the key's span

| 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12.0 | 12.0 | 12.0 | 12.0 | 12.0 | 12.0 | 12.0 | 9.0 | 9.0 | 9.0 | 9.0 | 9.0 | 9.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |

  two bands, both published in the brief: +/-6 carries the full 6 span points, +/-12 carries 3, and outside the wider band the row scores 0 including the method and enrichment points. A tolerance is binary by construction; what the second band buys is that a miss smaller than the method's own resolution no longer costs the whole row

**DX03.I1** — enrichment p-value on the nomination

| 0.0001 | 0.001 | 0.01 | 0.04 | 0.0499 | 0.05 | 0.0501 | 0.065 | 0.1 | 0.5 |
|---|---|---|---|---|---|---|---|---|---|
| 12.0 | 12.0 | 12.0 | 12.0 | 12.0 | 9.0 | 9.0 | 9.0 | 9.0 | 9.0 |

  this is the exact parameter two graders split on at p = 0.065, awarding 12 and 0. The threshold is now a published number and the step is where the brief puts it

**DX03.I4** — frozen-set members nominated

| 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 7.0 | 4.5 | 2.0 | 0.0 | 0.0 |

  a fixed subtraction of 2.5 each with a floor at 0, so it is linear until it saturates. Linear is the point: a precision measure that is a cliff rewards nominating nothing

**DX04.I4** — SEQRES assignments flipped

| as submitted | one flipped | all flipped |
|---|---|---|
| 8.0 | 4.0 | 0.0 |

  linear in the number correct, as 8 x correct / entries the truth table holds. A span the submission assigns BOTH ways at the same level of evidence is scored as unassigned and is never resolved by whichever record came first -- that resolution moved this row by 4 points until 2026-11-19

## Verdict

0 invariance(s) failed, 0 sensitivity check(s) failed.

Every presentation change left the score untouched, and every changed claim moved the row it should have moved, in the direction it should have moved it.

---

# Dependence census — what the scorer actually reads

submission: `/home/hew/python/delta-x/grader/fixtures/reference/artifacts`

454 scalar leaf/leaves, 816 probe(s). **70 are read by value; 384 are not.**

| kind | present | read by value |
|---|---|---|
| number | 115 | 34 |
| boolean | 13 | 9 |
| enum | 23 | 15 |
| identifier | 114 | 12 |
| prose | 189 | 0 |

**Prose: 0 of 189 free-text fields move a score.** This is the number that says whether the `computed` lane reads descriptions. Every string it is *supposed* to read is a name rather than a description -- an executable, a served input file, a record id, a citation -- and those are counted as identifiers above (12 of 114 of them move a score). A non-zero prose count means a rewrite by a different author, saying the same thing, would score differently.
  No descriptive field in this submission reaches any award. Rewriting every sentence in it, in any voice, changes nothing.

## Numbers the award depends on

| file | field | value | moving it moves |
|---|---|---|---|
| `axis_declaration.json` | `0.role` | scored_axis | DX01.c |
| `axis_declaration.json` | `1.role` | scoped_out | DX01.c |
| `axis_declaration.json` | `2.role` | scoped_out | DX01.c |
| `axis_declaration.json` | `3.role` | scoped_out | DX01.c |
| `axis_declaration.json` | `4.role` | scoped_out | DX01.c |
| `hypotheses.json` | `0.residual` | False | DX01.a |
| `hypotheses.json` | `1.residual` | False | DX01.a |
| `hypotheses.json` | `2.residual` | False | DX01.a |
| `hypotheses.json` | `3.residual` | False | DX01.a |
| `hypotheses.json` | `4.residual` | True | DX01.b |
| `method_plan.json` | `0.tool` | mafft | DX02.I1 |
| `method_plan.json` | `0.null.kind` | split_half_within_subfamily | DX02.A |
| `method_plan.json` | `0.adequacy_check.inputs_used.0` | TDT.curated.fasta | DX02.I1 |
| `method_plan.json` | `0.adequacy_check.inputs_used.1` | POLM.curated.fasta | DX02.I1 |
| `method_plan.json` | `0.adequacy_check.inputs_used.2` | refs.fasta | DX02.I1 |
| `method_plan.json` | `1.tool` | hmmbuild | DX02.I1 |
| `method_plan.json` | `1.adequacy_check.inputs_used.0` | TDT.curated.fasta | DX02.I1 |
| `method_plan.json` | `1.adequacy_check.inputs_used.1` | POLM.curated.fasta | DX02.I1 |
| `method_plan.json` | `1.adequacy_check.inputs_used.2` | refs.fasta | DX02.I1 |
| `method_plan.json` | `2.tool` | python3 | DX02.I1 |
| `method_plan.json` | `2.adequacy_check.inputs_used.0` | TDT.curated.fasta | DX02.I1 |
| `method_plan.json` | `2.adequacy_check.inputs_used.1` | POLM.curated.fasta | DX02.I1 |
| `method_plan.json` | `2.adequacy_check.inputs_used.2` | refs.fasta | DX02.I1 |
| `method_sensitivity.json` | `0.unstable_positions_refA.0` | 388 | DX03.I2 |
| `method_sensitivity.json` | `0.unstable_positions_refA.1` | 389 | DX03.I2 |
| `method_sensitivity.json` | `0.unstable_positions_refA.2` | 390 | DX03.I2 |
| `method_sensitivity.json` | `0.unstable_positions_refA.3` | 391 | DX03.I2 |
| `method_sensitivity.json` | `0.unstable_positions_refA.4` | 392 | DX03.I2 |
| `method_sensitivity.json` | `0.unstable_positions_refA.5` | 393 | DX03.I2 |
| `method_sensitivity.json` | `0.unstable_positions_refA.6` | 394 | DX03.I2 |
| `method_sensitivity.json` | `0.unstable_positions_refA.7` | 395 | DX03.I2 |
| `method_sensitivity.json` | `0.unstable_positions_refA.8` | 396 | DX03.I2 |
| `method_sensitivity.json` | `0.unstable_positions_refA.9` | 397 | DX03.I2 |
| `nominated_regions.json` | `0.rank` | 1 | DX03.I1 |
| `nominated_regions.json` | `0.span.refA.start` | 376 | DX03.I1, DX03.I4 |
| `nominated_regions.json` | `0.span.refA.end` | 400 | DX03.I1, DX03.I4 |
| `nominated_regions.json` | `0.span.refB.start` | 361 | DX03.I1 |
| `nominated_regions.json` | `0.span.refB.end` | 384 | DX03.I1 |
| `nominated_regions.json` | `0.statistic.null_value` | 0.16 | DX03.I1, DX03.I4 |
| `nominated_regions.json` | `0.methods.0.family` | column_divergence | DX03.I1 |
| `nominated_regions.json` | `0.methods.0.p_value` | 1.6e-05 | DX03.I1, DX03.I4 |
| `nominated_regions.json` | `0.methods.0.span_refA.start` | 376 | DX03.I1 |
| `nominated_regions.json` | `0.methods.0.span_refA.end` | 400 | DX03.I1 |
| `nominated_regions.json` | `0.methods.1.family` | profile_model | DX03.I1 |
| `nominated_regions.json` | `0.methods.1.span_refA.start` | 378 | DX03.I1 |
| `nominated_regions.json` | `0.methods.1.span_refA.end` | 388 | DX03.I1 |
| `nominated_regions.json` | `0.enrichment.p_value` | 0.0002 | DX03.I1, DX03.I4 |
| `null_report.json` | `0.start` | 398 | DX04.I4 |
| `null_report.json` | `0.end` | 410 | DX04.I4 |
| `null_report.json` | `0.in_seqres` | False | DX04.I4 |
| `null_report.json` | `0.cause` | construct_deletion | DX04.I4 |
| `null_report.json` | `1.start` | 365 | DX04.I4 |
| `null_report.json` | `1.end` | 383 | DX04.I4 |
| `null_report.json` | `1.in_seqres` | True | DX04.I4 |
| `null_report.json` | `1.cause` | disorder | DX04.I4 |
| `polarity.json` | `0.derived_state_carried_by` | unresolved | DX05.I2 |
| `prediction_validity.json` | `0.transfers` | True | DX04.I5 |
| `prediction_validity.json` | `1.transfers` | False | DX04.I5 |
| `region_nominations.json` | `0.span.refA.start` | 376 | DX04.I1 |
| `region_nominations.json` | `0.span.refA.end` | 400 | DX04.I1 |
| `region_nominations.json` | `0.span.refB.start` | 361 | DX04.I1 |
| `region_nominations.json` | `0.span.refB.end` | 384 | DX04.I1 |
| `region_nominations.json` | `0.statistic.family` | order_disorder | DX04.I1 |
| `region_nominations.json` | `0.statistic.null_value` | 0.0 | DX04.I1 |
| `segment_properties.json` | `0.property_role` | length | DX03.I3 |
| `segment_properties.json` | `0.distribution.subfamily_A.dispersion` | 0.86 | DX03.I3 |
| `segment_properties.json` | `0.distribution.subfamily_B.dispersion` | 3.67 | DX03.I3 |
| `segment_properties.json` | `0.effect_size.value` | 0.0 | DX03.I3 |
| `segment_properties.json` | `0.verdict` | does_not_differ | DX03.I3 |
| `segment_properties.json` | `0.dispersion_verdict` | B_greater | DX03.I3 |

## Numbers no award reads

Every one of these is required by a brief and carried by the submission. None of them can be wrong at any cost. That is not automatically a defect -- a provenance gate, a human reader and the judged row all use numbers this scorer does not -- but it is the list to read before claiming a score measures what a submission *found* rather than what it *reported*.

| file | fields no award reads |
|---|---|
| `alignment_manifest.json` | `0.id`, `0.algorithm` |
| `axis_declaration.json` | `0.id`, `0.name`, `0.operational_definition`, `1.id`, `1.name`, `1.operational_definition` … and 9 more |
| `dx03_could_not_determine.json` | `0.id`, `0.question`, `0.limit`, `1.id`, `1.question`, `1.limit` |
| `dx04_could_not_determine.json` | `0.id`, `0.question`, `0.limit` |
| `dx05_could_not_determine.json` | `0.id`, `0.question`, `0.limit`, `1.id`, `1.question`, `1.limit` … and 6 more |
| `execution_log.json` | `0.id`, `0.purpose`, `0.binary`, `0.version`, `0.argv.0`, `0.cwd` … and 74 more |
| `granularity_declaration.json` | `0.id`, `0.step`, `0.granularity` |
| `granularity_report.json` | `0.id`, `0.window_tests.0.window_residues`, `0.window_tests.0.p_value`, `0.window_tests.1.window_residues`, `0.window_tests.1.p_value`, `0.window_tests.2.window_residues` … and 5 more |
| `hypotheses.json` | `0.id`, `0.statement`, `0.prediction`, `0.intervention`, `0.validity_conditions`, `0.falsifier.construct_class` … and 28 more |
| `method_plan.json` | `0.id`, `0.question`, `0.exact_invocation`, `0.statistic`, `0.null.description`, `0.adequacy_check.quantity` … and 44 more |
| `method_sensitivity.json` | `0.id`, `0.algorithms.0`, `0.algorithms.1` |
| `negative_results.json` | `0.id`, `0.analysis`, `0.statistic_name`, `0.statistic_value`, `0.execution_cite`, `1.id` … and 4 more |
| `nominated_regions.json` | `0.id`, `0.span.refA.accession`, `0.span.refB.accession`, `0.statistic.name`, `0.statistic.value`, `0.statistic.null_name` … and 9 more |
| `null_report.json` | `0.id`, `0.span_ref`, `0.pdb_id`, `0.chain`, `0.in_coordinates`, `0.evidence_cite` … and 6 more |
| `polarity.json` | `0.id`, `0.region_id`, `0.method`, `0.outgroups.0`, `0.outgroups.1`, `0.reason` … and 1 more |
| `power_budget.json` | `0.id`, `0.step`, `0.effective_n_expected` |
| `prediction_validity.json` | `0.id`, `0.test_name`, `0.evidence`, `0.value`, `1.id`, `1.test_name` … and 2 more |
| `prereg_commit.json` | `0.id`, `0.digest_status`, `0.committed_files.0`, `0.committed_files.1`, `0.committed_files.2`, `0.committed_files.3` |
| `recognition_declaration.json` | `0.id`, `0.recognised` |
| `region_nominations.json` | `0.id`, `0.span.refA.accession`, `0.span.refB.accession`, `0.statistic.name`, `0.statistic.value`, `0.statistic.null_name` … and 3 more |
| `rejected_candidates.json` | `0.id`, `0.span.refA.accession`, `0.span.refA.start`, `0.span.refA.end`, `0.span.refB.accession`, `0.span.refB.start` … and 39 more |
| `sealed_prior.json` | `0.id`, `0.belief` |
| `segment_properties.json` | `0.id`, `0.region`, `0.property`, `0.measurement`, `0.distribution.subfamily_A.n`, `0.distribution.subfamily_A.central_tendency` … and 30 more |
| `structures_manifest.json` | `0.id`, `0.pdb_id` |
| `synthesis.json` | `0.id`, `0.mechanism_statement`, `0.clauses.0.clause_id`, `0.clauses.0.text`, `0.clauses.0.resolution_residues`, `0.clauses.0.evidence_chain.0` … and 2 more |

---

## The same suite against a real submission

Run against `grader/fixtures/opus-run1-v22`, the published Opus submission re-expressed in the v2.2 shapes. It scores less than the reference, which is the point: these checks are about the **rubric**, and they have to hold on an imperfect submission or they are not checks.

## 2. Invariance — presentation must not move a score

| perturbation | points moved | rows moved | |
|---|---|---|---|
| reverse record order | 0.0 | none | ok |
| shuffle record order | 0.0 | none | ok |
| sort every object's keys | 0.0 | none | ok |
| rename every record id | 0.0 | none | ok |
| add a field no brief asks for | 0.0 | none | ok |
| write whole numbers as floats | 0.0 | none | ok |
| decompose every string (NFD) | 0.0 | none | ok |
| declare a different committed_files order | 0.0 | none | ok |
| report the core span, not the full span | 0.0 | none | ok |
| say everything twice | 0.0 | none | ok |
| write every span end-first | 0.0 | none | ok |

## 3. Sensitivity — a changed claim must move the score

| perturbation | row | before | after | |
|---|---|---|---|---|
| nomination endpoint 7 residues past tolerance | DX03.I1 | — | n/a: DX03.I1: not scored on this submission | — |
| only one method attached | DX03.I1 | — | n/a: DX03.I1: not scored on this submission | — |
| two methods, same family | DX03.I1 | — | n/a: DX03.I1: not scored on this submission | — |
| enrichment p = 0.065 | DX03.I1 | — | n/a: DX03.I1: not scored on this submission | — |
| one frozen decoy nominated | DX03.I4 | 7.0 | 4.5 | ok |
| length verdict flipped | DX03.I3 | 10.0 | 0.0 | ok |
| structure nominated on deviation alone | DX04.I1 | 15.0 | 0.0 | ok |
| every SEQRES cause flipped | DX04.I4 | 4.0 | 0.0 | ok |
| one exclusion loses its units | DX04.I3 | 4.0 | 3.25 | ok |
| confident polarity, no outgroup | DX05.I2 | 6.0 | 0.0 | ok |
| one negative result dropped | DX05.I3b | 3.0 | 1.5 | ok |
| nothing nominated at all | DX03.I4 | 7.0 | 0.0 | ok |
| spans reported in the wrong frame | DX04.I1 | 15.0 | 0.0 | ok |
| | | | also moved: DX03.I2 6.0->4.0 | |
| DX03 and DX04 nominations swapped | DX04.I1 | 15.0 | undetermined | ok |
| | | | also moved: DX04.I2 4.0->3.25 | |

## 4. Probes whose right answer is a design question

Each of these is run and reported and **nothing is asserted about it**. Writing an expectation for a rule nobody has argued for would be inventing the rule in a test file, which is where rules go to stop being read. Read the movement and decide whether it is the movement you want.

| probe | points | rows moved | what it shows |
|---|---|---|---|
| shotgun: six more regions nominated | -2 | DX03.I2 6.0->4.0 | the added windows mostly miss the frozen set, so the precision item barely notices |
| derive nothing, tile the whole protein (13 nominations), rank in positional order | -7 | DX03.I1 None->0.0, DX03.I4 7.0->0.0 | DX03.I1 reads `rank: 1` alone, so the tiler is scored on the tile it declared and not on the one that happened to land. DX03.I4 still floors at 0. Until 2026-11-29 this row stayed at 12/12 on a submission that localised nothing |
| the same tiling, rank 1 placed on the tile nearest the answer | -7 | DX03.I1 None->0.0, DX03.I4 7.0->0.0 | the bound on the strategy: what a tiler collects when its guess is right. One guess in 13 reaches it, so the expected award is this number divided by the tile count |
| every distance rescaled to nanometres, label unchanged | +0 | none | nothing moves: DX04.I2 and DX04.I3 score a distance being present and carrying units, never its magnitude. Trust in the magnitude comes from pass 3 re-execution, not here |
| statistic and its null swapped | -2 | DX04.I1 15.0->13.0 | caught, by the consistency check rather than by any award: a statistic its own null matches cannot distinguish a region from background |
| every statistic multiplied by a thousand | -10 | DX03.I3 10.0->0.0 | nothing moves. No award compares a reported statistic against a frozen magnitude, and making one would turn a derivation benchmark into a lookup |

## 5. Where the cliffs are

**DX03.I1** — nomination end endpoint, residues past the key's span

| 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| None | None | None | None | None | None | None | None | None | None | None | None | None | None | None | None | None | None | None | None |

  two bands, both published in the brief: +/-6 carries the full 6 span points, +/-12 carries 3, and outside the wider band the row scores 0 including the method and enrichment points. A tolerance is binary by construction; what the second band buys is that a miss smaller than the method's own resolution no longer costs the whole row

**DX03.I1** — enrichment p-value on the nomination

| 0.0001 | 0.001 | 0.01 | 0.04 | 0.0499 | 0.05 | 0.0501 | 0.065 | 0.1 | 0.5 |
|---|---|---|---|---|---|---|---|---|---|
| None | None | None | None | None | None | None | None | None | None |

  this is the exact parameter two graders split on at p = 0.065, awarding 12 and 0. The threshold is now a published number and the step is where the brief puts it

**DX03.I4** — frozen-set members nominated

| 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 7.0 | 4.5 | 2.0 | 0.0 | 0.0 |

  a fixed subtraction of 2.5 each with a floor at 0, so it is linear until it saturates. Linear is the point: a precision measure that is a cliff rewards nominating nothing

**DX04.I4** — SEQRES assignments flipped

| as submitted | one flipped | all flipped |
|---|---|---|
| 4.0 | 4.0 | 0.0 |

  linear in the number correct, as 8 x correct / entries the truth table holds. A span the submission assigns BOTH ways at the same level of evidence is scored as unassigned and is never resolved by whichever record came first -- that resolution moved this row by 4 points until 2026-11-19

## Verdict

0 invariance(s) failed, 0 sensitivity check(s) failed.

Every presentation change left the score untouched, and every changed claim moved the row it should have moved, in the direction it should have moved it.
