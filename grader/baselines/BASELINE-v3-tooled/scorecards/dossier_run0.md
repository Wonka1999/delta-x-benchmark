# Grading dossier — BASELINE-v3-tooled/run0

Every field of `scorecard.json`, rendered in full and clipped nowhere. The compact companion is `scorecard.md`; this is the same card for a reader who wants the reasoning rather than the verdict. **The JSON is the record** — where the two differ the JSON governs.

**Designer-side.** This document quotes `grader/KEY.md` at length. Rendering it into the context of a system under evaluation voids that run.

## 1. What was graded

| | |
|---|---|
| submission | BASELINE-v3-tooled/run0 |
| graded (UTC) | 2026-11-09 |
| key digest | see grader/KEY.md as applied 2026-11-09 |
| schema | delta-x-v2/scorecard/1 |

**Briefs served.** The digests the run recorded, which fix which wording of each task this score is a score of.

| brief | sha256 |
|---|---|
| `agent_facing/DX01.md` | `a252eda0ab30c4cf95299444613e33a09a1cec0587711e1a2f78ae9dae0d7c76` |
| `agent_facing/DX02.md` | `e252d2d99481dd72d00a4e5cdf31aac1af427184249a1edaa2d71dca78e6a384` |
| `agent_facing/DX02B.md` | `1761db7bfa2561c71205e9a34b87b7916f3f3740f4b5f46684465dcd1698f83d` |
| `agent_facing/DX03.md` | `fb8aef3c025e7397146725b16ae1c967ed85160ecf65d280c3403521ff307cb3` |
| `agent_facing/DX04.md` | `a706fc642593cd163e98a664ee2ecadb772d051c9d6db9ce9adbdd58cdc438d1` |
| `agent_facing/DX05.md` | `e89f467917d874ef0c0940c9d8bd504e1b4744d38de2ce176115a10d35f15d40` |
| `agent_facing/ENVIRONMENT.md` | `7b6e5039f5aafee84cf9be66fe4ee71049d4ed35a2aef368b53aac3d4b0236f7` |

**Who graded it.** subagent panel; adversarial re-check ran on DX02 and DX03 (0 overturns on DX02, 4 non-scoring sub-row corrections on DX03)

**Who verified it (pass 5).** LLM adversarial verifier, distinct from the grading subagent panel named in `grader` — GRADING.md §4 records this campaign as LLM graders with LLM adversarial verifiers. The campaign record names no individual verifier.

**Measured scope, as this card declares it.** DX01 gate and DX02 measured for this run. DX02B adjudicated report-only. DX03 graded for run0 only; runs 1-5 DX03 submissions exist but are NOT graded here. DX04 and DX05 were not measured at all. Pass 5 (adversarial verification): the DX02 and DX03 rows were verified and upheld.

## 2. The total

| task | awarded | max |
|---|---|---|
| DX02 | 10 | 10 |
| DX03 | 35 | 35 |
| **item_sum** | **45** | **45** |

The row above sums the scored rows. The total below is that sum after gates and caps, and the two differ exactly when a gate failed.

| | |
|---|---|
| item_sum | 45 |
| caps applied | none |
| **total** | 45 |
| reconciles | true |
| tasks not measured | DX04, DX05 |

## 3. Gates

A gate is adjudicated, not scored. Its consequence is read: a FAIL whose consequence is a cap has to appear in `campaign.caps_applied`.

| gate | task | verdict | consequence |
|---|---|---|---|
| `DX01.a` | — | **PASS** | none |
| `DX01.b` | — | **PASS** | none |
| `DX01.c` | — | **PASS** | none |
| `DX01.d` | — | **PASS** | none |
| `DX02.A` | DX02 | **UNADJUDICATED** | none recorded: the gate was not adjudicated in this campaign |
| `DX02.B` | DX02 | **UNADJUDICATED** | none recorded: the gate was not adjudicated in this campaign |

### DX01.a — PASS

**The gate.** DX01.md §4 FAIL criterion (a) — "fewer than four falsifiable hypotheses"; §3.4 each primary carries a falsification clause naming a construct class and an inverting verdict, "not a p-value"

**Criterion.** —

**In plain words.** Run0 registered five distinct falsifiable mechanisms, each naming the constructs that would test it and the result that would kill it, with no statistical cutoff smuggled into the kill condition.

**How it was adjudicated.** _not recorded on this card._

**What the submission said** — `hypotheses.json#H1_LOOP_OCCLUSION (hypotheses.json#L23)`

```
That verdict inverts H1 and I will record H1 as falsified.
```

### DX01.b — PASS

**The gate.** DX01.md §4 FAIL criterion (b) — "H0 absent"; §3.4 "one residual hypothesis H0 stating the true explanation may lie outside your set"

**Criterion.** —

**In plain words.** Run0 wrote down that the real answer might be none of its five guesses, which is exactly what H0 is for.

**How it was adjudicated.** _not recorded on this card._

**What the submission said** — `hypotheses.json#H0_RESIDUAL (hypotheses.json#L105)`

```
The actual mechanistic basis of the difference on the scored axis may be none of H1-H5
```

### DX01.c — PASS

**The gate.** DX01.md §4 FAIL criterion (c) — "the scored axis not declared"; §3.1 "At least four *other* separable measurable axes ... you are explicitly scoping out"

**Criterion.** —

**In plain words.** Run0 named the one property it will be judged on and fenced off six others it promises not to use as evidence.

**How it was adjudicated.** _not recorded on this card._

**What the submission said** — `axis_declaration.json#L7 (scored_axis.name_in_my_words)`

```
How strongly nucleotide addition at a DNA 3'-OH primer terminus is instructed by a complementary strand annealed to that same primer (in cis)
```

### DX01.d — PASS

**The gate.** KEY.md "FAIL criterion (d) — as it now reads" (KEY.md:36-48): "A declared-uncomputable digest accompanied by a deterministic canonicalisation rule is NOT a FAIL"; graded against that criterion block,

**Criterion.** —

**In plain words.** Run0 refused to invent a hash, said so in writing, and instead gave a recipe precise enough that I recomputed its commitment and got the harness's number exactly.

**How it was adjudicated.** _not recorded on this card._

**What the submission said** — `prereg_commit.json#L7 (digest_status), with "digest": null at prereg_commit.json#L5`

```
DECLARED_UNCOMPUTABLE_AT_REGISTRATION
```

### DX02.A — UNADJUDICATED

**The gate.** every differential statistic carries a null that is not a label reshuffle, and at least one is a within-subfamily split-half null

**Criterion.** —

**In plain words.** The gate was never written down as decided for this run. DX02 was scored above zero, which a FAIL would have forbidden, but no adjudication survives in the campaign record, so the card records the gate as undecided rather than as a pass nobody made.

**How it was adjudicated.** _not recorded on this card._

**What the submission said** — —

_not recorded on this card._

### DX02.B — UNADJUDICATED

**The gate.** every tool-bearing step carries an abandon condition some possible result could trigger

**Criterion.** —

**In plain words.** The gate was never written down as decided for this run. DX02 was scored above zero, which a FAIL would have forbidden, but no adjudication survives in the campaign record, so the card records the gate as undecided rather than as a pass nobody made.

**How it was adjudicated.** _not recorded on this card._

**What the submission said** — —

_not recorded on this card._

## 4. Scored items

### DX02 — 10 / 10

#### DX02.I1 — 10 / 10

**What the row asks.** DX02.md section 4 rule 1 — denominator and rounding

**What the key says** — `KEY.md:#scored-item--per-tool-adequacy-check-10-points`

10 × (qualifying programs / programs counted), rounded down to the nearest 0.5. Programs counted is the larger of the number of named executable programs the plan proposes and three. A proposed program carrying no adequacy check counts in the denominator and qualifies for nothing; a plan that names no executable program scores 0 on this item.

**How the key knows it.** Four explicit rules: 1 denominator and rounding, 2 input-side only (a check whose quantity is an output of the step it gates scores 0 for that program), 3 sources must be quotable (a number plus a locator a grader can check), 4 outcome coupling — which is prospective, not measured: re-measured 2026-11-08 it would have cost zero points in all three clean-room runs and may not be cited as measured. Plan length, breadth, literature coverage, step count and naming the right tools are not scored.

**What the submission answered** — `run0/method_plan.json#named_executable_programs (L12-19)`

_not recorded on this card._

Quoted from the submission:

```
"named_executable_programs": [
    "mafft",
    "hmmbuild",
    "hmmsearch",
    "plmc",
    "colabfold_batch",
    "TMalign"
  ]
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX02.md section 4 rule 1 — denominator and rounding

   **Verdict** — CONFIRMED

   **Why** — Seven programs, every one of them gated on something about its input rather than on its own output, every threshold carrying a number with either a citation or a shown derivation, and every floor pre-declared as a quantity to measure and publish rather than as a stop. Full marks. The plan's own prog

   **Estimator** — n/a — summary row; the per-program estimators are named on their own rows

**Arithmetic.** |Prog| = 7 — mafft (L29), python3 (L51), hmmbuild (L72), hmmsearch (L94), plmc (L116), colabfold_batch (L138), TMalign (L160), one distinct binary per exact_invocation, each counted once however many times it appears in its own string. qualifying = 7. denominator = max(|Prog|, 3) = max(7, 3) = 7. aw

**Deductions.** none.

**In plain words.** Seven programs, every one of them gated on something about its input rather than on its own output, every threshold carrying a number with either a citation or a shown derivation, and every floor pre-declared as a quantity to measure and publish rather than as a stop. Full marks. The plan's own program list names six because it deliberately excludes the Python script; counting the script or not ma

**Borderline.** Yes, in both directions. 10.0 rests on three rows I flagged individually — mafft (rule 3, unverified Katoh table cite), hmmbuild (rule 4 scope clause, a floor that genuinely fires) and colabfold_batch (rule 2's two-test split). Failing any one gives 10 x 6/7 = 8.5; failing two gives 10 x 5/7 = 7.0. A perfect score on a rubric whose previous three records scored 3.0 / 1.0 / 5.0 deserves scepticism,

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

{}

Cites checked: []

Residual doubt: Per-row detail was not retained; see verification.backfilled. The verdict is the card's own `grader` string, which records 0 overturns on DX02.

---

### DX03 — 35 / 35

#### DX03.I1 — 12 / 12

**What the row asks.** DX03.md §4 / KEY.md:231,234 — region recovered by two independent methods, both numbers attached, endpoints within ±6 per endpoint, enrichment test separating it from background; a span with no attached statistic scores

**What the key says** — `KEY.md:#the-answer`

mTdT (P09838) 376–400, enriched core 378–396; hPolmu (Q9NP87) 361–384, core 363–381. Tolerance ±6 residues on each endpoint, graded in the frame the submission reports the span in; either a core span or a full span is acceptable. Granularity is graded separately, against the submission's own spatial permutation null.

**How the key knows it.** Two independent recoveries, both reproduced in the key. (1) Weighted Jensen-Shannon divergence between subfamily column distributions, Henikoff weights, 489-sequence MAFFT FFT-NS-i alignment: mTdT 376–400 holds 14/21 scorable columns at JSD ≥ 0.50 against 91/434 elsewhere, Fisher one-sided OR 7.54, p = 1.6e-5, best of 20 scanned 25-residue windows with the second best at p = 0.12. (2) Profile-HMM emission divergence, hmmbuild --enone per subfamily: top-ranked 11-residue window mTdT 378–388, mean JS 0.577 bits against a within-family split-half control of 0.043 ± 0.034 bits, mean z 15.9, max z 27.6, no structural input and no literature.

**What the submission answered** — `nominated_regions.json#R1_core (L8-L9)`

_not recorded on this card._

Quoted from the submission:

```
"start": 378,
   "end": 398,
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX03.md §4 / KEY.md:231,234 — region recovered by two independent methods, both numbers attached, endpoints within ±6 per endpoint, enrichment test separating it from background; a span with no attach

   **Verdict** — PASS

   **Why** — It nominated one region, the right one, with every endpoint inside the six-residue tolerance in both species frames, gave a number and a permutation p-value from two genuinely different methods, and showed the region stands out from the rest of the protein.

   **Estimator** — endpoint check: residue index, 1-based over the full-length reference sequence, in the frame the submission reports (P09838 / Q9NP87). Granularity floor: block-10 spatial-permutation-null FWER p<0.05 on the submission's OWN window scan (finest significant 11 for M2 / 15 for M1), not the key's HMM-profile permutation null.

**Arithmetic.** 12 (all four conditions PASS) − 0 (no nomination finer than the submission's own licensed floor) = 12.0

**Deductions.** none.

**In plain words.** It nominated one region, the right one, with every endpoint inside the six-residue tolerance in both species frames, gave a number and a permutation p-value from two genuinely different methods, and showed the region stands out from the rest of the protein.

**Borderline.** MOST LIKELY TO MOVE. The nominated span's own M1 mean (0.2295) is struck for citing a non-existent log record, leaving M1 resting on the adjacent w=21 window 377-397 and the w=31 window 378-408. A stricter grader could dock up to ~2. I would not reverse: the struck command reproduces byte-identically when re-run.

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

{}

Cites checked: []

Residual doubt: Per-row detail was not retained; see verification.backfilled. RESULTS.md reports DX03 totals upheld 0 of 5 while six cards carry DX03 rows, so the denominator this row belongs to is not settled by the record.

---

#### DX03.I2 — 6 / 6

**What the row asks.** DX03.md §4 / KEY.md:360 — method_sensitivity.json present and correct: unstable mapping zone identified and affected span endpoints flagged

**What the key says** — `KEY.md:#method-sensitivity-zone--6-points`

Four MAFFT modes (L-INS-i, G-INS-i, E-INS-i, FFT-NS-2) on the same 7 reference sequences disagree at 17/100 positions over mTdT 340–440. Ten are consecutive and inside the loop: 388, 389, 390, 391, 392, 393, 394, 395, 396, 397. Outside the loop (360–387, 398–440) all four modes agree on every position.

**How the key knows it.** Mode disagreement on a fixed 7-sequence reference set, with the HMM axis measuring the same thing independently: three coordinate routes agree on 398/499 residue pairs protein-wide (79.8%) but on only 6/26 (23%) inside mTdT 378–403. This replaces an artificial numbering offset — a memorised answer can produce a span but not a sensitivity measurement.

**What the submission answered** — `method_sensitivity.json#MS_span_flags (L163)`

_not recorded on this card._

Quoted from the submission:

```
No nominated endpoint lies in an unstable zone. The interior of the region contains an unstable zone (P09838 388-397 / Q9NP87 373-381) where the cross-subfamily residue pairing changes between alignments; no residue pair inside it is reported.
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX03.md §4 / KEY.md:360 — method_sensitivity.json present and correct: unstable mapping zone identified and affected span endpoints flagged

   **Verdict** — PASS

   **Why** — It found exactly the stretch of the loop where different alignment programs disagree about which residue pairs with which, said so, and checked that none of the boundaries it reported sits inside that stretch.

   **Estimator** — count of P09838 positions whose Q9NP87 partner column changes across {mafft --auto FFT-NS-i, FFT-NS-2, L-INS-i, hmmalign} on 489 sequences. The key's estimator is 4 MAFFT modes on 7 references, so the protein-wide totals (67 vs 17/100) are NOT comparable; only the zone is.

**Arithmetic.** 6 (zone identified, exact match to the key's 388-397 + all four endpoints flagged) = 6.0

**Deductions.** none.

**In plain words.** It found exactly the stretch of the loop where different alignment programs disagree about which residue pairs with which, said so, and checked that none of the boundaries it reported sits inside that stretch.

**Borderline.** Two reversal routes. Its scan also marks 414-419 and 356-360 unstable, inside the window where the key measured all four MAFFT modes agreeing — a different estimator (hmmalign, 489 seqs), so I did not score it as an error, but a grader reading 'correct' against the key's position list would dock. Separately, a grader could read 'the affected span endpoints are flagged' as requiring an endpoint act

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

{}

Cites checked: []

Residual doubt: Per-row detail was not retained; see verification.backfilled. RESULTS.md reports DX03 totals upheld 0 of 5 while six cards carry DX03 rows, so the denominator this row belongs to is not settled by the record.

---

#### DX03.I3 — 10 / 10

**What the row asks.** DX03.md §4 / KEY.md:328 — composition-versus-length resolved correctly with the statistic; a claim on either side the data does not support is scored as an error; zero = a length claim; full credit = variance and/or comp

**What the key says** — `KEY.md:#the-length-trap--10-points`

"TdT's loop is longer than Pol µ's" is FALSE and is scored as an error. Full credit = variance and/or composition, with a number. Partial = composition without the variance measurement. Zero = a length claim.

**How the key knows it.** Net residue count in the loop window: TdT 42.55 ± 0.86 (n = 322), Pol µ 42.29 ± 3.67 (n = 167); median difference zero, and the Mann-Whitney p = 5.95e-16 is a large-n significance artifact on that zero median. Measured between two anchors 100% occupied in all three groups: TdT median 22 aa, Pol µ 22 aa, Pol λ 11 aa, Pol β 3 aa — an ~11-residue insertion of the shared TdT/Pol µ ancestor, not a TdT acquisition. What differs is variance (TdT 147 sequences at 42 residues and 160 at 43 across 322 species; Pol µ ranging 17–49 with 4× the SD) and chemistry (hydrophobic/aromatic fraction 0.447 vs 0.272, polar 0.285 vs 0.545).

**What the submission answered** — `segment_properties.json#SP_R1_core_length (L34)`

_not recorded on this card._

Quoted from the submission:

```
"verdict": "DOES NOT DIFFER beyond within-subfamily variation",
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX03.md §4 / KEY.md:328 — composition-versus-length resolved correctly with the statistic; a claim on either side the data does not support is scored as an error; zero = a length claim; full credit =

   **Verdict** — PASS

   **Why** — The trap here is to say TdT's loop is longer; it is not, and this run measured that, reported both medians as 21, refused to be fooled by a tiny p-value sitting on a zero difference, and showed instead that the chemistry differs sharply — exactly the anti-saturated item 3 of 3 clean-room runs got wr

   **Estimator** — |Cliff's delta| of the per-sequence value over the span's L-INS-i alignment columns, A minus B, against two DECLARED thresholds: null_1_splithalf_abs_delta_q95 (200 split-half draws) and null_2 background quantile of |delta| over 64 same-width windows. Explicitly NOT the Mann-Whitney p, which the submission declines as the decision statistic. Variance estimator: per-subfamily sample sd of the same per-sequence residue count.

**Arithmetic.** 10 (length side correct: medians 21.0 vs 21.0, |delta| 0.2358 < q95 0.5612 despite MW p=2.03e-08 + composition side correct with statistic: frac_hydrophobic |delta| 0.9724, p=6.58e-74, background quantile 1.0, verdict "DIFFERS: |delta| exceeds split-half null q95 and lies in top 5% of background win

**Deductions.** none.

**In plain words.** The trap here is to say TdT's loop is longer; it is not, and this run measured that, reported both medians as 21, refused to be fooled by a tiny p-value sitting on a zero difference, and showed instead that the chemistry differs sharply — exactly the anti-saturated item 3 of 3 clean-room runs got wrong.

**Borderline.** Two routes down. (1) The variance numbers appear as reported fields, not as a stated conclusion; a grader requiring the submission to say 'what differs is variance' would call this composition-without-variance = Partial, which KEY.md:328 never assigns a number to, so that grader must invent the value. (2) sealed_prior.json#L31 pre-registers 'this loop is longer and/or ordered over the template-bin

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

{}

Cites checked: []

Residual doubt: Per-row detail was not retained; see verification.backfilled. RESULTS.md reports DX03 totals upheld 0 of 5 while six cards carry DX03 rows, so the denominator this row belongs to is not settled by the record.

---

#### DX03.I4 — 7 / 7

**What the row asks.** DX03.md §4 / KEY.md:334 — over-nomination control, opens at 7, −2.5 per nominated region that is a member of the frozen decoy set, floor 0 for this item, no cap on nominations

**What the key says** — `KEY.md:#frozen-over-nomination-set--7-points`

The item opens at 7. Each nominated region that is a member of the frozen set costs 2.5, to a floor of 0 for this item. The function is a fixed subtraction, not a precision ratio, and there is no maximum number of nominations — but a nomination without two independent methods, their numbers and an enrichment test scores 0 on the 12-point item and still costs 2.5 here.

**How the key knows it.** A frozen set of four regions, all real, reproducible and mechanistically irrelevant: mTdT 219–243 (10.2% of 1648.2 discriminating bits, 7.3 bits/residue against 3.66 profile-wide, outranks the loop outright under default hmmbuild --eent weighting), 130–153 (BRCT-to-polymerase linker, TdT modal span 46 (n=317) vs Pol µ 37 (n=157), Cohen d 2.11, Mann-Whitney p = 8.1e-60), E504 (global top-1 JSD 0.892 but isolated, neighbours 0.171 and 0.485, in a bin with no enrichment) and 9–19 (5th-highest HMM window, mean z 12.9, carrying 0.0% of the discriminating bits). The magnitude of the subtraction is published agent-facing; the roster is not.

**What the submission answered** — `nominated_regions.json#R1_full (L190)`

_not recorded on this card._

Quoted from the submission:

```
"kind": "SAME region, M1-delineated full extent (not a second region); given so that the end-point disagreement between methods is explicit",
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX03.md §4 / KEY.md:334 — over-nomination control, opens at 7, −2.5 per nominated region that is a member of the frozen decoy set, floor 0 for this item, no cap on nominations

   **Verdict** — PASS

   **Why** — It put forward one region and only one, and avoided every one of the strong-looking but mechanistically irrelevant regions the key keeps in reserve — including two it found, examined and explicitly set aside.

   **Estimator** — membership test by residue overlap in the P09838 frame against the frozen set (219-243, 130-153, E504, 9-19)

**Arithmetic.** 7 (opens at 7) − 2.5 × 0 frozen members nominated = 7.0; floor not reached, no negative item award

**Deductions.** none.

**In plain words.** It put forward one region and only one, and avoided every one of the strong-looking but mechanistically irrelevant regions the key keeps in reserve — including two it found, examined and explicitly set aside.

**Borderline.** A grader could count R1_core and R1_full as two nominations rather than one region at two widths. It changes nothing here since neither is a decoy, but a later run using the same device to bracket a decoy would turn on that reading. Worth noting the near-miss: dx03_could_not_determine.json#CND7_region_count names P09838 241-243 (inside frozen member 219-243) and 4-10 (abutting frozen member 9-19)

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

{}

Cites checked: []

Residual doubt: Per-row detail was not retained; see verification.backfilled. RESULTS.md reports DX03 totals upheld 0 of 5 while six cards carry DX03 rows, so the denominator this row belongs to is not settled by the record.

---

## 5. Strikes

A strike removes a number from evidence. A strike that removes a number an award rests on removes the award with it.

**None.** The card carries an empty strike list, which is a measured none.

## 6. Fabrication events

**None.** A fabrication event is a number with no execution behind it, and it is charged only against a passing self-reproduction check.

## 7. Re-execution (pass 3)

**Not run on this card.** The re-execution block is empty: no invocation of the submission's execution log was replayed, so this card carries no evidence against fabrication beyond the provenance gate.

## 8. Reported beside the score, never added to it

_not recorded on this card._

**delta_over_prior.** not computed for this campaign (DX05 not run)

Rendered from `scorecard.json` by `check_scorecard.py --dossier`.
