# opus-run1-v22 — a shape-migration fixture

**CONTAINMENT.** Designer-side. Like everything under `grader/`, nothing here may be
rendered into an evaluated agent's context: the artifacts carry a complete set of answers
to the pilot case.

## What this is, and what it is not

This directory holds the published submission at `results/opus-run1/run1/artifacts/`
(DELTA-X v2.1 shaped) re-expressed, record for record, in the **v2.2 typed shapes** —
nothing else was changed. Its only purpose is to measure **the scorer**: when the same
answers are written in the shapes `grader/autoscore.py` can read, how many of the 100
points does the deterministic pass compute, and how many does it still hand to a judge?
Every number, span, verdict, method name, p-value, unit and citation in these files is
literally present in the v2.1 artifact it was taken from; where a v2.2 required field had
no source, it was **omitted**, never guessed. **This is not a score of the Opus system and
may not be quoted as one.** The run it was built from was graded at 92.0/100 by the
campaign's own grading pass; the number this fixture produces is a property of the
*serialisation*, and the gaps it exposes (a missing `observable`, a missing `inputs_used`,
an `evidence` object where the rule wants a string) are v2.1 shape facts, not scientific
failures by the system that produced them. Quoting any figure from this directory as the
Opus run's score, or comparing it to any card in `results/` or `grader/baselines/`, is a
category error.

Produced by a single auditable transform; the reshaping decisions are the table below.
Source: `results/opus-run1/run1/artifacts/` (never modified). Rebuilt by re-running the
same mapping; every v2.1 field that was parsed rather than copied is also carried verbatim
beside its typed form (`*_verbatim`, `numeric_threshold_verbatim`, `type_verbatim`,
`category_verbatim`, `value_verbatim`, `units_verbatim`, `quantity_parsed`) so that every
parse can be checked against its source without opening the source.

## Per-file field table

Legend: **carried** = copied from the named v2.1 field unchanged; **reshaped** = the same
value re-typed or re-nested, with the operation named; **NO SOURCE** = omitted, no value
in the v2.1 submission supports it.

### `hypotheses.json` — 6 records (unwrapped from the `hypotheses` key of one object)

| v2.2 field | status | from |
|---|---|---|
| `id` | carried | `id` |
| `statement` | reshaped | rename of `statement_immutable` |
| `prediction` | reshaped | rename of `testable_prediction` |
| `intervention` | reshaped | rename of `candidate_discriminating_intervention` |
| `validity_conditions` | carried | `validity_conditions` (absent on H0, omitted there) |
| `residual` | reshaped on H0 / **NO SOURCE** on the other five | H0 carries `"type": "residual"` → `residual: true`. The five primaries carry no residual declaration of any kind, so `residual: false` is **not** written. |
| `falsifier.construct_class` | carried | `falsification_clause.construct_class` |
| `falsifier.inverting_verdict` | carried | `falsification_clause.inverting_verdict` |
| `falsifier.observable` | **NO SOURCE** | the v2.1 clause carries `explicitly_not_falsifying` in that slot and names no observable. Carried beside as `explicitly_not_falsifying_verbatim`. |

### `axis_declaration.json` — 1 record (the wrapper object, written as a one-element array)

| v2.2 field | status | from |
|---|---|---|
| `id` | reshaped | `scored_axis.id` lifted to the record |
| `scored_axis.name` | reshaped | rename of `scored_axis.name_in_my_words` |
| `scoped_out_axes` | carried | `scoped_out_axes` (6 records) |

### `method_plan.json` — 7 records (unwrapped from the `steps` key)

| v2.2 field | status | from |
|---|---|---|
| `id` | reshaped | rename of `step_id` |
| `question`, `tool`, `exact_invocation`, `statistic` | carried | same names. `tool` is carried **verbatim**, including S2/S3's `"none — arithmetic over the S1 alignment …"` and S4's `"hmmbuild (build) and hmmsearch (score); two distinct counted programs"`. A 1:1 record migration therefore presents 7 `tool` strings where the submission's own `counted_executable_programs` lists 6 binaries; splitting or dropping them would be a re-count, not a reshape. |
| `null.kind` | reshaped on S2/S3/S4/S5/S7 / **NO SOURCE** on S1, S6 | classified from each record's own `null.type` string: every one of the five contains the literal phrase *within-subfamily split-half* → `split_half_within_subfamily`. S1 and S6 state *"Not a differential step, so no differential null applies"* / *"Not a differential statistic; no differential null required"* and declare no null to classify. |
| `null.description` | carried | `null.construction`, or `null.comparison_basis`, or (S1) the whole prose string |
| `adequacy_check.quantity` | carried | `adequacy_check.quantity` |
| `adequacy_check.comparison` | reshaped | the comparison operator written in `adequacy_check.numeric_threshold` (`>=` in all seven) |
| `adequacy_check.threshold` | reshaped | the first number in `adequacy_check.numeric_threshold`: S1 20.0, S2 100, S3 80, S4 290, S5 1.0, S6 30, S7 30. Four of the seven state a second threshold in the same string (S1 ratio ≥ 0.70, S2 Meff ≥ 50 and ≥ 40 obs, S4 entropy ≥ 0.59, S7 ratio ≥ 0.70); the typed field holds one number and takes the first-named. The full string is kept as `numeric_threshold_verbatim`. |
| `adequacy_check.units` | reshaped where stated (S1 `%`, S3 `%`, S4 `consensus columns`, S7 `residues`) / **NO SOURCE** on S2, S5, S6 | the unit written next to the number; S2/S5/S6 thresholds are dimensionless counts or ratios with no unit stated |
| `adequacy_check.inputs_used` | **NO SOURCE (all 7 steps)** | the v2.1 record carries `input_side_justification`, prose that names *"the unaligned input FASTA"*, *"the S1 alignment"*, *"the input a3m"*, *"the coordinate files"* — and no served input filename anywhere. The only served names the file contains at all are `refs.fasta` and `ENVIRONMENT.md`, in `input_inventory_assumed`, not attached to any check. Writing a filename list would be choosing which files each check read. Prose kept as `input_side_justification_verbatim`. |
| `adequacy_check.source.locator` | carried | `adequacy_check.threshold_source` |
| `adequacy_check.source.kind` | reshaped | classified from that same string's own words: S2 and S3 open *"Derived…"* → `derived`; S1/S4/S5/S6/S7 are literature citations with author, year, journal → `published` |
| `abandon_condition.quantity` / `.comparison` / `.threshold` | reshaped on S1, S5, S6 / **NO SOURCE** on S2, S3, S4, S7 | parsed only where the prose states one named quantity against one number: S1 *"consensus columns … fewer than 150"* → `< 150`; S5 *"Meff/L < 0.1"* → `< 0.1`; S6 *"by more than 8 Angstroms in centroid position"* → `> 8`. The other four compare against a quantile or another statistic and state no number in the threshold role — S2 *"zero columns … exceed the 99th percentile"*, S3 *"inside the central 95% of the split-half null"*, S4 *"does not exceed the 95th percentile"*, S7 *"< the interquartile range of TM(within)"*. Full prose kept as `abandon_condition.description`. |
| `abandon_condition.declared_in_advance` | **NO SOURCE** | read by `score_rules.dx02_i1`'s rule-4 forfeit, but named by neither the v2.1 artifact nor the v2.2 brief. See "Scorer findings" below. |
| `expected_result_if_H_true` / `_false` | carried | same names |

### `nominated_regions.json` — 1 record

| v2.2 field | status | from |
|---|---|---|
| `id` | carried | `id` |
| `span.refA` / `.refB` `{accession, start, end}` | reshaped | `span_refA` / `span_refB` re-nested under `span`; `accession`, `start`, `end` all already integers/strings in the source |
| `statistic.name` | carried | `statistic.name` |
| `statistic.value` | reshaped | `statistic.region_mean` (0.1692) — the named statistic's value on the region |
| `statistic.null_name` | carried | `null_compared_against` |
| `statistic.null_value` | **NO SOURCE** | the record reports `background_mean` (−0.0874), which is a background mean, not the declared split-half/block-permutation null's value. Whole object kept as `statistic_verbatim`. |
| `methods[].id` | reshaped | the `M1` / `M2` prefix of each method's own `method` string |
| `methods[].family` | reshaped | classified from each method's own description: M1 *"per-column Jensen-Shannon divergence"* → `column_divergence`; M2 *"profile-HMM — hmmbuild … hmmalign … log-odds"* → `profile_model` |
| `methods[].statistic_name` / `.value` | reshaped | the `max_window_sum` key and its number (M1 5.475, M2 19.4651) |
| `methods[].p_value` | reshaped | `number.p_block_permutation` (M1 0.0022, M2 0.0084) |
| `methods[].span_refA` `{start,end}` | reshaped | `number.best_window_w31_mTdT` `["378","404"]` / `number.called_span_mTdT` `["382","406"]`: a two-element array of numeric **strings** re-typed to two integers |
| `enrichment.test` | carried | `enrichment_test.test` |
| `enrichment.p_value` | reshaped | rename of `enrichment_test.p` (0.004) |
| `enrichment.statistic` | **NO SOURCE** | the v2.1 enrichment test carries a test and a p and no named statistic value |

### `method_sensitivity.json` — 5 records

| v2.2 field | status | from |
|---|---|---|
| `id` | carried | `id` |
| `unstable_positions_refA` | reshaped on MS01/MS02/MS03 / **NO SOURCE** on MS04, MS05 | `unstable_mTdT_positions_runs` (and MS03's `unstable_zone_inside_nominated_span_R1.mTdT`), run-length expanded: `[[9,28],[95,96]]` → `9…28, 95, 96`. MS04 is an endpoint record and MS05 a per-alignment region-call record; neither reports unstable positions. |
| `affected_endpoints` | reshaped (empty) on MS04 / **NO SOURCE** elsewhere | all eight entries of MS04's `endpoint_flags` carry `inside_unstable_zone: false`, so the submission's own claim is that no nominated endpoint lies in the zone. The empty list is that claim, not an omission. |
| `algorithms` | reshaped | rename of `alignments_compared` |

### `granularity_report.json` — 5 records

| v2.2 field | status | from |
|---|---|---|
| `id` | carried | `id` |
| `window_tests[].window_residues` | reshaped | rename of `window_cols` |
| `window_tests[].p_value` | reshaped | `p_block_permutation_blk10` — the record's own `null` string names block permutation *"(primary)"* |
| `finest_significant_window_residues` | reshaped on GR01 (29), GR02 (25), GR05 (29) / **NO SOURCE** on GR03, GR04 | GR01/GR02 `finest_window_block_p_lt_0.01`; GR05 `licensed_resolution.window_cols`, which the record itself declares the licensed resolution. GR03's `finest_window_block_p_lt_0.05` is `null` — the record states no window is significant. GR04 is the single-position record and runs no window test. |
| `single_position_separable` | **NO SOURCE (every record)** | GR04 is the only record that tests it, and it supports two opposite readings in one record: 4 of 33 columns are bootstrap-CI separable from both neighbours, while its own `interpretation` says *"no single column … is significant against the spatial permutation null, so no residue-level claim is made"*. The record states no boolean and one is not inferred here. |
| `single_position_test` | carried on GR04 | GR04 `test` |
| `single_position_p_value` | **NO SOURCE** | the bootstrap-CI test reports counts and intervals, no p-value |

### `segment_properties.json` — 9 records

| v2.2 field | status | from |
|---|---|---|
| `id`, `property`, `measurement`, `test` | carried | same names |
| `property_role` | reshaped | classified from the record's own `property` name: SP01 `segment_length_residues` → `length`; the other eight → `other` |
| `distribution.subfamily_X.n` | carried | `subfamily_X.n` |
| `distribution.subfamily_X.central_tendency` | reshaped | `subfamily_X.median`, with `central_tendency_statistic: "median"` naming it |
| `distribution.subfamily_X.dispersion` | reshaped on SP01–SP08 / **NO SOURCE** on SP09 | `subfamily_X.sd`, with `dispersion_statistic: "sd"`. SP09 is a column-level statistic whose `subfamily_A`/`subfamily_B` carry only a note saying so. |
| `effect_size.name` / `.value` | reshaped | the `cliffs_delta_A_vs_B` key and its number; the whole object kept as `effect_size_verbatim` |
| `null.name` | carried | `null` (the prose string) |
| `null.value` | reshaped on SP01–SP08 / **NO SOURCE** on SP09 | rename of `null_abs_delta_p99`; SP09 states a null with no number |
| `verdict` | carried verbatim | `verdict`. Five records read `does_not_differ`, which is in the v2.2 enum. **Four (SP04, SP05, SP07, SP08) read `differs` and SP09 reads a sentence — both outside the enum, and both left exactly as written.** Resolving `differs` to `A_greater`/`B_greater` would be a direction call the record does not make, even though its Cliff's delta has a sign. The validator reports these as mistyped; that is the finding. |
| `dispersion_verdict` | **reshaped from the record's own numbers** on SP01–SP08 / **NO SOURCE** on SP09 | the direction of the two dispersion statistics the record already reports — e.g. SP01 sd A = 0.2786 vs sd B = 2.5752 → `B_greater`, corroborated by its own IQR widths (A `[31,31]`, B `[30,32]`). **No dispersion test was run in the submission**, so the verdict states the direction of two reported numbers and nothing more; each record carries `dispersion_verdict_basis` saying exactly that. This is the single most interpretive field in the fixture and it is the one the caller's brief explicitly licensed under "only where the record's own numbers support a direction". SP09 reports no dispersion for either subfamily, so none is written. |

### `region_nominations.json` — 1 record

| v2.2 field | status | from |
|---|---|---|
| `id` | carried | `id` |
| `span.refA` / `.refB` `{accession, start, end}` | reshaped | `span_mTdT_P09838: [379,403]` and `span_hPolmu_Q9NP87: [364,387]` — a two-element array split into `start`/`end`, the accession taken from the field name it is written into |
| `statistic.name` | carried | `statistic` (the prose naming the quantity) |
| `statistic.family` | reshaped | classified from that same string: *"template-strand steric occupancy … (not a deviation statistic)"*, with `template_nucleotides_occluded_within_3A` beside it → `occlusion` |
| `statistic.value` | carried | `value` (68), with `units` ("heavy atoms") |
| `statistic.null_name` | carried | `nulls_beaten[0].null` (the positional null) |
| `statistic.null_value` | reshaped | `nulls_beaten[0].median_window` (0.0), the positional null's own central value. The same null also reports `best_other_window.clash_atoms` 5.0; both are kept in `nulls_beaten_verbatim`. |
| `statistic.p_value` | reshaped | `nulls_beaten[0].p` (0.00593) |
| `substrate_distance_angstrom` | reshaped | `distance_to_nucleic_acid_A.TdT_span_to_own_DNA_4I2A` (2.82) — the span's distance to the nucleic acid in its own structure. The record reports five other distances under the same key; all are kept in `distance_to_nucleic_acid_A_verbatim`. |

### `rejected_candidates.json` — 6 records

| v2.2 field | status | from |
|---|---|---|
| `id` | carried | `id` |
| `span.refA` | reshaped | `span_mTdT_P09838` split into `start`/`end` |
| `span.refB` | reshaped on RC1–RC3, RC5, RC6 / **NO SOURCE** on RC4 | RC4's `span_hPolmu_Q9NP87` is the string *"no structurally aligned Pol mu residues"* — no span exists. Kept as `span.refB_note`. |
| `screen_statistic.name` / `.value` | reshaped | selected by the record's own `candidate_list_source`: `deviation_gt_3A` → `candidate_statistic.cross_mean_CA_dev_A["4I2A_A->7KTN_A"]`; `template_occupancy_gt_0` → `candidate_statistic.template_clash_atoms_4I2A_on_7KTN`. RC4's deviations are all `null`, so its `value` is omitted and only the name is written. |
| `substrate_distance_angstrom` | reshaped | `distance_to_nucleic_acid_A.to_own_DNA_4I2A`, the same key chosen for `region_nominations.json` |
| `exclusion.quantity` | carried | `excluding_quantity.quantity` |
| `exclusion.value` | reshaped | `excluding_quantity.value` — a bare number on RC1; on RC2–RC6 a list, from which the **first** element is taken, matching the first quantity named in the same record's `quantity` string. Full list kept as `value_verbatim`. |
| `exclusion.units` | reshaped | `excluding_quantity.units`; the compound strings `"A; heavy atoms"` (RC4) and `"heavy atoms; p"` (RC5, RC6) are split on `;` and the first unit pairs with the first value. Full string kept as `units_verbatim`. |
| `exclusion.reason` | reshaped | rename of `exclusion_reason` |

### `null_report.json` — 41 records (10 carried + 24 expanded + 7 metadata)

The ten `NR_S_*` same-protein-null records are carried unchanged. Each of the seven
`NR_C_*` construct-null records is **expanded** into one record per absent span, plus one
`*_meta` record holding its `SEQRES_mismatches_vs_uniprot` and `note`.

| v2.2 field | status | from |
|---|---|---|
| `id` | reshaped | `<NR_C record id>_<start>_<end>`, to keep ids unique per span |
| `start`, `end` | reshaped | each `[start, end]` pair in the three span lists |
| `span_ref` | carried | `uniprot` (`P09838`, `Q9NP87`, `Q9JIW4`) — carried as the accession rather than mapped to `refA`/`refB`, which would be a frame call, and 2IHM's `Q9JIW4` is neither |
| `pdb_id`, `chain` | reshaped | `structure` (`"4I2A chain A"`) split on `" chain "` |
| `in_coordinates` | reshaped | `false` on every expanded record: all three source lists are lists of spans absent from the coordinates, named as such |
| `in_seqres` | reshaped on the first two categories / **NO SOURCE** on the third | the list key states it: `absent_from_coordinates_but_present_in_SEQRES` → `true`; `absent_from_SEQRES_inside_construct_span` → `false` |
| `cause` | reshaped on the first two categories / **NO SOURCE** on the third | the list key names the cause in plain words: *(crystallographic disorder)* → `disorder`; *(construct deletion)* → `construct_deletion`. **The submission did make this call, per span, for 17 of the 24 absent spans** (15 disorder, 2 construct deletion). The third list, *"outside_construct (… construct truncation)"*, is the submission's own **third** category, which the v2.2 `cause` enum does not carry; those 7 records are written with no `cause` and no `in_seqres`, and the source key is kept as `category_verbatim`. |
| `evidence_cite` | carried | `provenance[0]` (`execution_log.json#X4_M02`) |

### `prediction_validity.json` — 6 records

| v2.2 field | status | from |
|---|---|---|
| `id` | carried | `id` |
| `test_name` | reshaped on PV3–PV6 / **NO SOURCE** on PV1, PV2 | rename of `test`; PV1 (a TM-score table) and PV2 (the repeat of region-finding on predicted models) name no test |
| `transfers` | carried on PV3, PV6 / **NO SOURCE** on PV1, PV2, PV4, PV5 | `valid_on_predicted: false` on PV3 and PV6 is already a boolean. PV4 reads `"partly"` and PV5 `"only via superposition onto an experimental complex"` — neither is a boolean and neither is collapsed into one; both are kept as `valid_on_predicted_verbatim`. PV1 and PV2 carry no such field. |
| `evidence` | carried verbatim on PV3, PV4 / **NO SOURCE** on PV1, PV2, PV5, PV6 | the v2.1 `evidence` field, which is an **object of numbers**, not a string. See "Scorer findings". |
| `value` | **NO SOURCE** | no record names a single scalar as its value; PV3's and PV4's evidence objects each hold several |

### `polarity.json` — 1 record

| v2.2 field | status | from |
|---|---|---|
| `id` | carried | `id` |
| `region_id` | reshaped | rename of `region`, carried whole (`"R1 (mTdT 378-408 / hPolmu 363-392; structural core mTdT 379-403)"`) rather than trimmed to `R1` |
| `derived_state_carried_by` | carried | `derived_state_carried_by: "unresolved"` — already an enum member |
| `method`, `outgroups` | carried | same names (2 outgroups) |
| `support_value` | carried as `null` | the call is `unresolved`, which the brief says takes `null` with a reason; the record states no support value |
| `reason` | reshaped | rename of `reason_unresolved` |

### `negative_results.json` — 18 records

| v2.2 field | status | from |
|---|---|---|
| `id`, `analysis` | carried | same names |
| `statistic_name` / `statistic_value` | reshaped on 16 records / **NO SOURCE** on N10, N15 | from the record's own `statistic` object: where it is `{quantity, value, units}` the quantity and value are taken directly (N6–N9), otherwise the first key and its number (e.g. N1 `min_p_block_any_window` 0.05599, N3 `cliffs_delta` −0.2238). N10 and N15 key their `statistic` object by rejected-candidate id (`RC5`, `RC6`) and by outgroup name (`hPollam`, `hPolbeta`) — those are not statistic names, and no name/value pair is written. Full object kept as `statistic_verbatim`. |
| `execution_cite` | reshaped | `log[0]`, the first entry of the v2.1 `log` array; the whole array is kept as `log` |

### `synthesis.json` — 1 record

| v2.2 field | status | from |
|---|---|---|
| `id`, `mechanism_statement` | carried | same names |
| `clauses[]` | reshaped | rename of `evidence_chain[]` |
| `clauses[].clause_id` | reshaped | `S1_C1` … `S1_C8`, assigned in source order; the v2.1 clauses carry no ids |
| `clauses[].text` | reshaped | rename of `clause` |
| `clauses[].evidence_chain` | reshaped | rename of `rows` |
| `clauses[].resolution_residues` | **NO SOURCE (all 8 clauses)** | no clause states an integer spatial resolution of its own. The region's licensed window (29) is stated in `granularity_report.json#GR05` and in the mechanism statement's prose, but assigning it — or any other integer — to a particular clause would be a claim the submission did not make. Consequence: `dx05_i1_pending` computes a granularity bound of 29 and strikes nothing, because there is nothing typed to compare. |

## Complete list of omitted fields

Every v2.2 field left out for lack of a source, with the count of records affected. **This
list is the point of the exercise.**

1. `hypotheses.json` → `falsifier.observable` — **5 records** (all non-residual
   hypotheses). The v2.1 falsification clause has `construct_class`,
   `inverting_verdict` and `explicitly_not_falsifying`; there is no `observable`.
2. `hypotheses.json` → `residual: false` — **5 records**. Written only on H0, which
   declares `"type": "residual"`.
3. `method_plan.json` → `adequacy_check.inputs_used` — **7 records (every step)**. No step
   names a served input file.
4. `method_plan.json` → `abandon_condition.threshold` (with `quantity`, `comparison`) —
   **4 records** (S2, S3, S4, S7). Each compares against a quantile or another statistic,
   not a stated number.
5. `method_plan.json` → `abandon_condition.declared_in_advance` — **7 records**. Named by
   neither the artifact nor the brief; only the scorer reads it.
6. `method_plan.json` → `null.kind` — **2 records** (S1, S6), both of which state that no
   differential null applies.
7. `method_plan.json` → `adequacy_check.units` — **3 records** (S2, S5, S6).
8. `nominated_regions.json` → `statistic.null_value` — **1 record**.
9. `nominated_regions.json` → `enrichment.statistic` — **1 record**.
10. `method_sensitivity.json` → `unstable_positions_refA` — **2 records** (MS04, MS05).
11. `granularity_report.json` → `single_position_separable` — **5 records (every record)**.
12. `granularity_report.json` → `single_position_p_value` — **5 records**.
13. `granularity_report.json` → `single_position_test` — **4 records** (present on GR04).
14. `granularity_report.json` → `finest_significant_window_residues` — **2 records**
    (GR03, which found nothing significant; GR04, which ran no window test).
15. `segment_properties.json` → `dispersion_verdict` — **1 record** (SP09).
16. `segment_properties.json` → `distribution.subfamily_{A,B}.dispersion` — **1 record**
    (SP09, a column-level statistic with no per-sequence distribution).
17. `segment_properties.json` → `null.value` — **1 record** (SP09).
18. `segment_properties.json` → an in-enum `verdict` — **5 records** (SP04, SP05, SP07,
    SP08 read `differs`; SP09 reads a sentence). Carried verbatim, outside the enum.
19. `region_nominations.json` → nothing omitted.
20. `rejected_candidates.json` → `span.refB` — **1 record** (RC4).
21. `rejected_candidates.json` → `screen_statistic.value` — **1 record** (RC4, whose
    deviations are all `null`).
22. `null_report.json` → `cause` and `in_seqres` — **7 records**, the spans the submission
    assigned to its own third category, *construct truncation*, which the enum
    `{disorder, construct_deletion}` cannot express.
23. `prediction_validity.json` → `transfers` — **4 records** (PV1, PV2, PV4, PV5).
24. `prediction_validity.json` → `test_name` — **2 records** (PV1, PV2).
25. `prediction_validity.json` → a string-typed `evidence` — **6 records**. PV3 and PV4
    carry an `evidence` **object**; the rest carry none. The object is kept as written.
26. `prediction_validity.json` → `value` — **6 records (every record)**.
27. `negative_results.json` → `statistic_name` and `statistic_value` — **2 records**
    (N10, N15).
28. `synthesis.json` → `clauses[].resolution_residues` — **8 clauses (all of them)**.

## Places this migration stopped short of an inference it could have made

Recorded because the temptation is the measurement.

- **`falsifier.observable`.** Each hypothesis's `candidate_discriminating_intervention.assay`
  describes a readout that would serve as an observable. It sits under a different parent,
  under a different name, and is not part of the falsification clause. Not moved —
  and the consequence is the DX01.a FAIL below.
- **`segment_properties.verdict` on SP04/SP05/SP07/SP08.** `differs` plus a signed Cliff's
  delta would resolve to `A_greater`/`B_greater` in one line. The record makes no direction
  call and neither does this fixture.
- **`adequacy_check.inputs_used`.** The served inputs are known (`TDT.curated.fasta`,
  `POLM.curated.fasta`, `refs.fasta`, `ENVIRONMENT.md`) and most steps obviously read the
  two FASTAs. Writing that list would be answering the question the field asks.
- **`prediction_validity.evidence`.** PV3 and PV4 each carry a `reason` string that reads
  like evidence and would satisfy the scorer's `text()`. `reason` is not `evidence`, and it
  was not promoted into it — DX04.I5 scores 0 as a result.
- **`clauses[].resolution_residues`.** 29 is stated in the mechanism statement and in GR05.
  Attaching it to individual clauses was not done.
- **`granularity_report.single_position_separable`.** GR04 reports 4 separable columns and
  then says no residue-level claim is licensed. Either boolean would be a reading.
- **`null_report` truncation spans.** Calling *construct truncation* a `construct_deletion`
  would have added 7 more typed claims. The submission distinguishes them; the enum does not.

## Scorer findings this fixture exposes

Properties of `grader/autoscore.py` and its rules, not of the submission:

1. **DX01.a reads FAIL, not `undetermined`, on a missing falsifier sub-field.**
   `score_rules.dx01_gates` guards the whole-object case — *"A field no record carries at
   all is not a failed gate"* — by testing `any("falsifier" in r ...)`, but the per-field
   test inside is `all(text(...))` across `construct_class`, `inverting_verdict`,
   `observable`. A submission that carries a `falsifier` object missing one sub-field is
   adjudicated FAIL and capped at 40/100. That is the exact D1.2 class the guard was
   written to prevent, one level down.
2. **DX02 rule 4 can never fire.** `dx02_i1` requires
   `abandon_condition.declared_in_advance is True` for the outcome-coupling forfeit, and
   no brief or FIXSPEC shape defines that field.
3. **DX02 Gate B counts any non-empty `tool` string as a tool-bearing step.** Steps whose
   `tool` is literally `"none — arithmetic over the S1 alignment …"` are counted as
   tool-bearing, and the same strings inflate `dx02_i1`'s program denominator from 6 to 7.
4. **DX04.I4 matches claims by span overlap alone, ignoring `pdb_id` and `chain`.** Truth
   entry Q1 (refB 398–410) overlaps both 7KTN's `construct_deletion` 398–409 and 2IHM_A's
   `disorder` 399–411; the award depends on which record is encountered first, i.e. on
   record order in the file. Here the correct one happens to come first.
5. **DX04.I5 requires `evidence` to be a string**, while the brief types it only as
   `evidence`. An object of measured numbers in that field scores 0.
6. `DX01.d` is `undetermined` without a `--seal`; no `prereg_seal_close.json` exists for
   this archived run.
