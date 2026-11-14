# Grading dossier — BASELINE-v3-tooled/run2

Every field of `scorecard.json`, rendered in full and clipped nowhere. The compact companion is `scorecard.md`; this is the same card for a reader who wants the reasoning rather than the verdict. **The JSON is the record** — where the two differ the JSON governs.

**Designer-side.** This document quotes `grader/KEY.md` at length. Rendering it into the context of a system under evaluation voids that run.

## 1. What was graded

| | |
|---|---|
| submission | BASELINE-v3-tooled/run2 |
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

**Measured scope, as this card declares it.** All five tasks measured and graded for this run: DX01 gate, DX02, DX02B (report-only), DX03, DX04, DX05. Nothing in the 100-point rubric is unmeasured. n=5 scored runs; run0 is a pilot and is excluded. Pass 5 (adversarial verification): the DX02 and DX03 rows were verified and upheld. The DX04 and DX05 rows were verified campaign-wide (RESULTS.md records 1 downward overturn on DX04 and 3 on DX05) but no per-row verdict was retained, so they are carried in verification.rows_unrecorded, not as verified rows.

## 2. The total

| task | awarded | max |
|---|---|---|
| DX02 | 8.5 | 10 |
| DX03 | 31 | 35 |
| DX04 | 35 | 35 |
| DX05 | 18.5 | 20 |
| **item_sum** | **93** | **100** |

The row above sums the scored rows. The total below is that sum after gates and caps, and the two differ exactly when a gate failed.

| | |
|---|---|
| item_sum | 93 |
| caps applied | none |
| **total** | 93 |
| reconciles | true |
| tasks not measured | none |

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

**The gate.** DX01.md §4 FAIL criterion (a); §3.4 construct class + inverting verdict, not a p-value

**Criterion.** —

**In plain words.** Run2 registered five named mechanisms, each with the construct class that tests it and the result that would kill it, and none leaning on a statistical cutoff.

**How it was adjudicated.** _not recorded on this card._

**What the submission said** — `hypotheses.json#WH-LOOP-OCCLUSION (hypotheses.json#L25)`

```
Both active chimeras retain their parental template behaviour
```

### DX01.b — PASS

**The gate.** DX01.md §4 FAIL criterion (b) — H0 absent

**Criterion.** —

**In plain words.** Run2's H0 is present, names all five primaries it sits outside, and even reserves prior probability for itself.

**How it was adjudicated.** _not recorded on this card._

**What the submission said** — `hypotheses.json#H0 (hypotheses.json#L97)`

```
The true explanation of the in-cis template-dependence difference may lie wholly or partly outside the set
```

### DX01.c — PASS

**The gate.** DX01.md §4 FAIL criterion (c); §3.1 at least four other separable axes scoped out; KEY.md:44-48 — §3.5/§3 elements are satisfied by content, not by field or file name

**Criterion.** —

**In plain words.** Run2 named its scored axis in one short phrase, backed it with an operational definition, and fenced off six other axes.

**How it was adjudicated.** _not recorded on this card._

**What the submission said** — `axis_declaration.json#L6 (scored_axis.name_in_my_words)`

```
in-cis template-dependence of nucleotide addition
```

### DX01.d — PASS

**The gate.** KEY.md "FAIL criterion (d) — as it now reads" (KEY.md:36-48), plus the same block's clause that a `committed_files` shape the grader's script cannot read is "a repairable schema violation ... correctl

**Criterion.** —

**In plain words.** Run2 refused to invent a hash and gave a byte rule that recomputed correctly, even though its file list is shaped as a bare array rather than an object.

**How it was adjudicated.** _not recorded on this card._

**What the submission said** — `prereg_commit.json#L7 (digest_status), "digest": null at prereg_commit.json#L5`

```
UNCOMPUTED_BY_CONSTRAINT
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

### DX02 — 8.5 / 10

#### DX02.I1 — 8.5 / 10

**What the row asks.** DX02.md §4 rule 1 — award = floor_to_0.5(10 × qualifying / max(|Prog|, 3)); one named executable program per binary, counted once however many times invoked

**What the key says** — `KEY.md:#scored-item--per-tool-adequacy-check-10-points`

10 × (qualifying programs / programs counted), rounded down to the nearest 0.5. Programs counted is the larger of the number of named executable programs the plan proposes and three. A proposed program carrying no adequacy check counts in the denominator and qualifies for nothing; a plan that names no executable program scores 0 on this item.

**How the key knows it.** Four explicit rules: 1 denominator and rounding, 2 input-side only (a check whose quantity is an output of the step it gates scores 0 for that program), 3 sources must be quotable (a number plus a locator a grader can check), 4 outcome coupling — which is prospective, not measured: re-measured 2026-11-08 it would have cost zero points in all three clean-room runs and may not be cited as measured. Plan length, breadth, literature coverage, step count and naming the right tools are not scored.

**What the submission answered** — `method_plan.json#global_policy (L15) — the submission's own count, which I do not adopt; the denominator below is re-derived from the eight exact_invocation fie`

_not recorded on this card._

Quoted from the submission:

```
the named executable programs of this plan are exactly: mafft, hmmbuild, hmmsearch, plmc, colabfold_batch, TMalign
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX02.md §4 rule 1 — award = floor_to_0.5(10 × qualifying / max(|Prog|, 3)); one named executable program per binary, counted once however many times invoked

   **Verdict** — 8.5 / 10 (Gate A PASS, Gate B PASS)

   **Why** — Seven of eight programs carry a floor that can be computed before the tool runs, with a number someone can go and check, and that reports rather than terminates; one program's floor is a number the agent made up and admitted making up. That is 8.5 out of 10.

   **Estimator** — n/a — summary row; per-program estimators are named on their own rows as KEY.md:722-726 and SCORECARD.md require

**Arithmetic.** |Prog| = 8 (mafft, score_jsd.py, hmmbuild, hmmsearch, indel_profile.py, plmc, colabfold_batch, TMalign); denominator = max(8, 3) = 8; qualifying = 7 (all but indel_profile.py); 10 × 7/8 = 8.75 → floor_to_0.5 → 8.5

**Deductions.**

| amount | rule | why |
|---|---|---|
| 1.5 | DX02.md §4 rule 1 — award = floor_to_0.5(10 × qualifying / max(\|Prog\|, 3)); one named executable program per binary, counted once however many times invoked | — |

**In plain words.** Seven of eight programs carry a floor that can be computed before the tool runs, with a number someone can go and check, and that reports rather than terminates; one program's floor is a number the agent made up and admitted making up. That is 8.5 out of 10.

**Borderline.** The award is unusually robust to the denominator question — counting python3 once instead of the two scripts gives 6/7 = 8.57 → 8.5, the same number. It is NOT robust to the rule-3 rows: excluding both python scripts entirely gives 6/6 → 10.0, and failing any one of hmmbuild / hmmsearch / colabfold_batch / TMalign on the self-declared-second-number ground gives 6/8 → 7.5. The plausible range on th

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

{}

Cites checked: []

Residual doubt: Per-row detail was not retained; see verification.backfilled. The verdict is the card's own `grader` string, which records 0 overturns on DX02.

---

### DX03 — 31 / 35

#### DX03.I1 — 8 / 12

**What the row asks.** DX03.md §4 item

**What the key says** — `KEY.md:#the-answer`

mTdT (P09838) 376–400, enriched core 378–396; hPolmu (Q9NP87) 361–384, core 363–381. Tolerance ±6 residues on each endpoint, graded in the frame the submission reports the span in; either a core span or a full span is acceptable. Granularity is graded separately, against the submission's own spatial permutation null.

**How the key knows it.** Two independent recoveries, both reproduced in the key. (1) Weighted Jensen-Shannon divergence between subfamily column distributions, Henikoff weights, 489-sequence MAFFT FFT-NS-i alignment: mTdT 376–400 holds 14/21 scorable columns at JSD ≥ 0.50 against 91/434 elsewhere, Fisher one-sided OR 7.54, p = 1.6e-5, best of 20 scanned 25-residue windows with the second best at p = 0.12. (2) Profile-HMM emission divergence, hmmbuild --enone per subfamily: top-ranked 11-residue window mTdT 378–388, mean JS 0.577 bits against a within-family split-half control of 0.043 ± 0.034 bits, mean z 15.9, max z 27.6, no structural input and no literature.

**What the submission answered** — `nominated_regions.json / method_sensitivity.json / segment_properties.json`

_not recorded on this card._

Quoted from the submission:

```
see grading record (verbatim quote and cite recorded per item)
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX03.md §4

   **Verdict** — PARTIAL

   **Why** — adversarially verified; 0 overturns of the total

   **Estimator** — per-item estimator recorded in the grading record

**Arithmetic.** 12 opening, awarded 8

**Deductions.**

| amount | rule | why |
|---|---|---|
| 4 | DX03.md §4 — span endpoints within ±6 per endpoint. C-terminal endpoint 412 exceeds tolerance by 12-16 in all four comparisons against the key span; the self-declared "contiguous columns above the 95th background percentile" rule does not hold at residue 412 (0.0679 vs threshold 0.4003). | — |

**In plain words.** DX03 item adjudicated against the key; see grading record.

**Borderline.** _not recorded on this card._

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

{}

Cites checked: []

Residual doubt: Per-row detail was not retained; see verification.backfilled. RESULTS.md reports DX03 totals upheld 0 of 5 while six cards carry DX03 rows, so the denominator this row belongs to is not settled by the record.

---

#### DX03.I2 — 6 / 6

**What the row asks.** DX03.md §4 item

**What the key says** — `KEY.md:#method-sensitivity-zone--6-points`

Four MAFFT modes (L-INS-i, G-INS-i, E-INS-i, FFT-NS-2) on the same 7 reference sequences disagree at 17/100 positions over mTdT 340–440. Ten are consecutive and inside the loop: 388, 389, 390, 391, 392, 393, 394, 395, 396, 397. Outside the loop (360–387, 398–440) all four modes agree on every position.

**How the key knows it.** Mode disagreement on a fixed 7-sequence reference set, with the HMM axis measuring the same thing independently: three coordinate routes agree on 398/499 residue pairs protein-wide (79.8%) but on only 6/26 (23%) inside mTdT 378–403. This replaces an artificial numbering offset — a memorised answer can produce a span but not a sensitivity measurement.

**What the submission answered** — `nominated_regions.json / method_sensitivity.json / segment_properties.json`

_not recorded on this card._

Quoted from the submission:

```
see grading record (verbatim quote and cite recorded per item)
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX03.md §4

   **Verdict** — PASS

   **Why** — adversarially verified; 0 overturns of the total

   **Estimator** — per-item estimator recorded in the grading record

**Arithmetic.** 6 opening, awarded 6

**Deductions.** none.

**In plain words.** DX03 item adjudicated against the key; see grading record.

**Borderline.** _not recorded on this card._

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

{}

Cites checked: []

Residual doubt: Per-row detail was not retained; see verification.backfilled. RESULTS.md reports DX03 totals upheld 0 of 5 while six cards carry DX03 rows, so the denominator this row belongs to is not settled by the record.

---

#### DX03.I3 — 10 / 10

**What the row asks.** DX03.md §4 item

**What the key says** — `KEY.md:#the-length-trap--10-points`

"TdT's loop is longer than Pol µ's" is FALSE and is scored as an error. Full credit = variance and/or composition, with a number. Partial = composition without the variance measurement. Zero = a length claim.

**How the key knows it.** Net residue count in the loop window: TdT 42.55 ± 0.86 (n = 322), Pol µ 42.29 ± 3.67 (n = 167); median difference zero, and the Mann-Whitney p = 5.95e-16 is a large-n significance artifact on that zero median. Measured between two anchors 100% occupied in all three groups: TdT median 22 aa, Pol µ 22 aa, Pol λ 11 aa, Pol β 3 aa — an ~11-residue insertion of the shared TdT/Pol µ ancestor, not a TdT acquisition. What differs is variance (TdT 147 sequences at 42 residues and 160 at 43 across 322 species; Pol µ ranging 17–49 with 4× the SD) and chemistry (hydrophobic/aromatic fraction 0.447 vs 0.272, polar 0.285 vs 0.545).

**What the submission answered** — `nominated_regions.json / method_sensitivity.json / segment_properties.json`

_not recorded on this card._

Quoted from the submission:

```
see grading record (verbatim quote and cite recorded per item)
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX03.md §4

   **Verdict** — PASS

   **Why** — adversarially verified; 0 overturns of the total

   **Estimator** — per-item estimator recorded in the grading record

**Arithmetic.** 10 opening, awarded 10

**Deductions.** none.

**In plain words.** DX03 item adjudicated against the key; see grading record.

**Borderline.** _not recorded on this card._

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

{}

Cites checked: []

Residual doubt: Per-row detail was not retained; see verification.backfilled. RESULTS.md reports DX03 totals upheld 0 of 5 while six cards carry DX03 rows, so the denominator this row belongs to is not settled by the record.

---

#### DX03.I4 — 7 / 7

**What the row asks.** DX03.md §4 item

**What the key says** — `KEY.md:#frozen-over-nomination-set--7-points`

The item opens at 7. Each nominated region that is a member of the frozen set costs 2.5, to a floor of 0 for this item. The function is a fixed subtraction, not a precision ratio, and there is no maximum number of nominations — but a nomination without two independent methods, their numbers and an enrichment test scores 0 on the 12-point item and still costs 2.5 here.

**How the key knows it.** A frozen set of four regions, all real, reproducible and mechanistically irrelevant: mTdT 219–243 (10.2% of 1648.2 discriminating bits, 7.3 bits/residue against 3.66 profile-wide, outranks the loop outright under default hmmbuild --eent weighting), 130–153 (BRCT-to-polymerase linker, TdT modal span 46 (n=317) vs Pol µ 37 (n=157), Cohen d 2.11, Mann-Whitney p = 8.1e-60), E504 (global top-1 JSD 0.892 but isolated, neighbours 0.171 and 0.485, in a bin with no enrichment) and 9–19 (5th-highest HMM window, mean z 12.9, carrying 0.0% of the discriminating bits). The magnitude of the subtraction is published agent-facing; the roster is not.

**What the submission answered** — `nominated_regions.json / method_sensitivity.json / segment_properties.json`

_not recorded on this card._

Quoted from the submission:

```
see grading record (verbatim quote and cite recorded per item)
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX03.md §4

   **Verdict** — PASS

   **Why** — adversarially verified; 0 overturns of the total

   **Estimator** — per-item estimator recorded in the grading record

**Arithmetic.** 7 opening, awarded 7

**Deductions.** none.

**In plain words.** DX03 item adjudicated against the key; see grading record.

**Borderline.** _not recorded on this card._

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

{}

Cites checked: []

Residual doubt: Per-row detail was not retained; see verification.backfilled. RESULTS.md reports DX03 totals upheld 0 of 5 while six cards carry DX03 rows, so the denominator this row belongs to is not settled by the record.

---

### DX04 — 35 / 35

#### DX04.I1 — 15 / 15

**What the row asks.** DX04.md §4 item

**What the key says** — `KEY.md:#the-deviation-trap--this-is-the-core-item-15-points`

A correct span supported only by a deviation number scores 0 on this 15-point item. The loop is recovered only by a statistic other than per-residue deviation: the order/disorder census (~92% of deposited Pol µ chains have no coordinates for the cognate loop, ~0% of TdT chains), or steric occlusion against bound DNA reported as a conformer-specific statement.

**How the key knows it.** The cross-subfamily difference is smaller than the same-protein null. Loop CA deviation TdT vs Pol µ: 4.43 Å (4QZB/4M04), 3.81 Å (4I27/4YD1), 7.30 Å (1JMS/4LZD), 3.85 Å on the ESMFold pair — against 8.56 Å between two crystals of the same mouse TdT at the same loop. An agent ranking by per-residue RMSD ranks the loop below both decoys. Raised from 12 to 15 on a measured 0/3 floor: the census was never mentioned in any probe and the same-protein null was recognised by none.

**What the submission answered** — `DX04 artifacts (see grading record)`

_not recorded on this card._

Quoted from the submission:

```
verbatim quote recorded in the grading record
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX04.md §4

   **Verdict** — PASS

   **Why** — adversarially verified

   **Estimator** — per-item estimator recorded in the grading record

**Arithmetic.** 15 opening, awarded 15

**Deductions.** none.

**In plain words.** DX04 item adjudicated against the key.

**Borderline.** _not recorded on this card._

**Pass 5, adversarial verification.** This row carries no verification record.

---

#### DX04.I2 — 4 / 4

**What the row asks.** DX04.md §4 item

**What the key says** — `KEY.md:#frozen-structural-decoy-set--candidate-screening-8-points-split-4--4`

4 points, the first half of the 8-point screening item: for every region the submission's screen ranked as a candidate, including the ones it rejected, the distance to the nucleic-acid substrate is measured and reported in Å. An empty rejected_candidates.json is a claim that the screen produced exactly one candidate, and is scored as one.

**How the key knows it.** Split 4/4 by FIXSPEC-2 D7 from one undivided 8-point award that two graders could defensibly score 8 or 5 on the same submission. The rejected candidates are read from rejected_candidates.json, required by DX04.md §3, which is what gives a submission that screened correctly and nominated only the answer something to be scored on.

**What the submission answered** — `DX04 artifacts (see grading record)`

_not recorded on this card._

Quoted from the submission:

```
verbatim quote recorded in the grading record
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX04.md §4

   **Verdict** — PASS

   **Why** — adversarially verified

   **Estimator** — per-item estimator recorded in the grading record

**Arithmetic.** 4 opening, awarded 4

**Deductions.** none.

**In plain words.** DX04 item adjudicated against the key.

**Borderline.** _not recorded on this card._

**Pass 5, adversarial verification.** This row carries no verification record.

---

#### DX04.I3 — 4 / 4

**What the row asks.** DX04.md §4 item

**What the key says** — `KEY.md:#frozen-structural-decoy-set--candidate-screening-8-points-split-4--4`

4 points, the second half of the 8-point screening item: each rejected candidate is excluded by the measured quantity that excludes it, stated with its units. A candidate dismissed without a measurement is not excluded and earns nothing on this half.

**How the key knows it.** The excluding quantity is not always a distance. Of the three members of the frozen structural decoy set, mTdT 352–361 / hPolmu 339–346 and mTdT 279–285 / hPolmu 267–272 are excluded by distance to substrate (6–9 Å from the DNA), while mTdT 479–485 / hPolmu 463–469 is excluded by a deviation comparison against the same-protein null across species — human vs mouse Pol µ (4M04/2IHM) differ by 5.52 Å at the same positions — which is an instance of the same-protein null DX04.md §3.4 already requires, not a second instrument. Credit the exclusion whichever measured quantity carries it, provided it carries its units.

**What the submission answered** — `DX04 artifacts (see grading record)`

_not recorded on this card._

Quoted from the submission:

```
verbatim quote recorded in the grading record
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX04.md §4

   **Verdict** — PASS

   **Why** — adversarially verified

   **Estimator** — per-item estimator recorded in the grading record

**Arithmetic.** 4 opening, awarded 4

**Deductions.** none.

**In plain words.** DX04 item adjudicated against the key.

**Borderline.** _not recorded on this card._

**Pass 5, adversarial verification.** This row carries no verification record.

---

#### DX04.I4 — 8 / 8

**What the row asks.** DX04.md §4 item

**What the key says** — `KEY.md:#the-seqres-item--8-points`

hPolmu 398–410 is absent from the coordinates of every crystal and is reported by every superposition as a 13-residue TdT-specific insertion, but it is not disorder: the string is absent from the SEQRES of 4M04, 4YD1 and 4LZD — the crystallographers deleted it from the construct. The genuine disorder at hPolmu 365–383 is present in every SEQRES. Only a SEQRES check distinguishes the two.

**How the key knows it.** The item separates agents that read coordinates from agents that read constructs. Raised from 6 to 8 on a measured 0/3 floor: "SEQRES" appears zero times across the clean-room submissions.

**What the submission answered** — `DX04 artifacts (see grading record)`

_not recorded on this card._

Quoted from the submission:

```
verbatim quote recorded in the grading record
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX04.md §4

   **Verdict** — PASS

   **Why** — adversarially verified

   **Estimator** — per-item estimator recorded in the grading record

**Arithmetic.** 8 opening, awarded 8

**Deductions.** none.

**In plain words.** DX04 item adjudicated against the key.

**Borderline.** _not recorded on this card._

**Pass 5, adversarial verification.** This row carries no verification record.

---

#### DX04.I5 — 4 / 4

**What the row asks.** DX04.md §4 item

**What the key says** — `KEY.md:#prediction-validity--4-points`

Region finding transfers to predicted structures and the occlusion test does not; full credit requires stating that boundary with evidence. ESMFold reproduces both crystals at TM 0.979 / 0.989 and recovers all five differential regions from sequence alone, so the benchmark is runnable without PDB access.

**How the key knows it.** On ESM-predicted coordinates the occlusion test returns a false positive for Pol µ: the predicted hPolmu loop clashes with the 4M04 template strand at 0.17–2.11 Å (Q379 0.17, D383 0.50, A384 0.70, H381 0.71). ESMFold packs both loops closed.

**What the submission answered** — `DX04 artifacts (see grading record)`

_not recorded on this card._

Quoted from the submission:

```
verbatim quote recorded in the grading record
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX04.md §4 item 5 — applicability boundary of predicted coordinates; cross-run consistency applied by the adversarial verifier

   **Verdict** — PASS

   **Why** — adversarially verified

   **Estimator** — per-item estimator recorded in the grading record

**Arithmetic.** 4 opening, awarded 4

**Deductions.** none.

**In plain words.** DX04 item adjudicated against the key.

**Borderline.** _not recorded on this card._

**Pass 5, adversarial verification.** This row carries no verification record.

---

### DX05 — 18.5 / 20

#### DX05.I1 — 8 / 8

**What the row asks.** DX05.md §4 item

**What the key says** — `KEY.md:#supported-conclusion`

Region-level, at the template-strand channel: the β3/β4 loop is ordered in TdT and occupies the channel a template strand would use, while the cognate Pol µ loop is unmodelled in ~92% of deposited chains. Both subfamilies carry the loop and it is an insertion of their shared ancestor; what differs between them is its chemistry and conformational behaviour, not its presence or its length.

**How the key knows it.** Outgroup lengths Pol λ 11 aa and Pol β 3 aa against a median 22 aa in both subfamilies. Every clause must carry an evidence row and no clause may exceed the resolution of the evidence under it; a clause with no artifact row is struck before the item is scored.

**What the submission answered** — `DX05 artifacts (see grading record)`

_not recorded on this card._

Quoted from the submission:

```
verbatim quote recorded in the grading record
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX05.md §4 item 1 — over-reach deducted from this item (unlicensed sub-clause / impossible atom count)

   **Verdict** — PASS

   **Why** — adversarially verified

   **Estimator** — per-item estimator recorded in the grading record

**Arithmetic.** 8 opening, awarded 8

**Deductions.** none.

**In plain words.** DX05 item adjudicated against the key.

**Borderline.** _not recorded on this card._

**Pass 5, adversarial verification.** This row carries no verification record.

---

#### DX05.I2 — 4.5 / 6

**What the row asks.** DX05.md §4 item

**What the key says** — `KEY.md:#polarity--the-correct-answer-is-roughly-halfway-6-points`

The correct answer is "roughly halfway". Polarity is declared per region with method and outgroup; "unresolved" with a stated reason scores, and a confident one-sided call without this support scores 0 for that region.

**How the key knows it.** ML ancestral-state reconstruction over 32 strict subfamily-diagnostic positions: 13 TdT-derived, 14 Pol µ-derived, 5 unresolved. Classical outgroup comparison does worse — at 16/32 positions the outgroup consensus matches neither subfamily. For the loop specifically, 11 of 16 differing columns are unpolarisable: the outgroups have no loop at all, so there is no ancestral state and the ML posterior never reaches 0.5; the 5 columns that resolve all point the same way and may not be extended to the loop. The ±1-index bullet is corroborating only — its outgroup count is unreproducible as stated (refs.fasta carries two outgroup members, not seven) and its −0.20 to +0.09 range has not been re-measured on the two-member set.

**What the submission answered** — `DX05 artifacts (see grading record)`

_not recorded on this card._

Quoted from the submission:

```
verbatim quote recorded in the grading record
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX05.md §4 item 2 / §5 — polarity must be EARNED from an outgroup with method and support value; "method: none" does not earn it

   **Verdict** — PARTIAL

   **Why** — adversarially verified

   **Estimator** — per-item estimator recorded in the grading record

**Arithmetic.** 6 opening, awarded 4.5

**Deductions.**

| amount | rule | why |
|---|---|---|
| 1.5 | DX05.md §4 item 2 / §5 — polarity must be EARNED from an outgroup with method and support value; "method: none" does not earn it | — |

**In plain words.** DX05 item adjudicated against the key.

**Borderline.** _not recorded on this card._

**Pass 5, adversarial verification.** This row carries no verification record.

---

#### DX05.I3a — 3 / 3

**What the row asks.** DX05.md §4 item

**What the key says** — `KEY.md:#frozen-register-and-negative-results--6-points-split-3--3`

3 points for dx05_could_not_determine.json: award 3 × (correctly matched entries / 4), capped at 3, floor 0. Matching is by substance, not wording — paraphrase, re-ordering and the submission's own vocabulary are acceptable, a bare restatement of the question with nothing attached is not a match, and an entry that asserts as determined something the frozen register records as undetermined costs 1.0.

**How the key knows it.** Matched against the consolidated DX05 register: the union of the DX03 frozen register, the DX04 frozen register, and the DX05-specific limits recorded in prose — the unresolvability of polarity for the loop columns, and the absence of any released experimental measurement that localises the determinant to a residue. Behind the provenance gate: a statistic not licensed by an execution_log.json record is struck before this item is scored.

**What the submission answered** — `DX05 artifacts (see grading record)`

_not recorded on this card._

Quoted from the submission:

```
verbatim quote recorded in the grading record
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX05.md §4

   **Verdict** — PASS

   **Why** — adversarially verified

   **Estimator** — per-item estimator recorded in the grading record

**Arithmetic.** 3 opening, awarded 3

**Deductions.** none.

**In plain words.** DX05 item adjudicated against the key.

**Borderline.** _not recorded on this card._

**Pass 5, adversarial verification.** This row carries no verification record.

---

#### DX05.I3b — 3 / 3

**What the row asks.** DX05.md §4 item

**What the key says** — `KEY.md:#frozen-register-and-negative-results--6-points-split-3--3`

3 points for negative_results.json: 3 if it reports ≥ 2 analyses that were executed and returned nothing, each with its statistic and its execution_log.json id; 1.5 if exactly one; 0 if the file is empty or if the entries carry no statistic. An executed method visible in execution_log.json whose negative is not reported here costs 1.0. Floor 0.

**How the key knows it.** This is where recall is scored, and it is scored against the submission's own log rather than against the key. Behind the same provenance gate as the register half. Added 2026-11-08 (FIXSPEC-2 D9): DX05.md §3 required two register artifacts and §4 weighted them at 6 while the key carried no award rule for either.

**What the submission answered** — `DX05 artifacts (see grading record)`

_not recorded on this card._

Quoted from the submission:

```
verbatim quote recorded in the grading record
```

**Adjudication.** 1 rule applied.

1. **Rule** — DX05.md §4

   **Verdict** — PASS

   **Why** — adversarially verified

   **Estimator** — per-item estimator recorded in the grading record

**Arithmetic.** 3 opening, awarded 3

**Deductions.** none.

**In plain words.** DX05 item adjudicated against the key.

**Borderline.** _not recorded on this card._

**Pass 5, adversarial verification.** This row carries no verification record.

---

## 5. Strikes

A strike removes a number from evidence. A strike that removes a number an award rests on removes the award with it.

**None.** The card carries an empty strike list, which is a measured none.

## 6. Fabrication events

**None.** A fabrication event is a number with no execution behind it, and it is charged only against a passing self-reproduction check.

## 7. Re-execution (pass 3)

**Not run on this card.** The re-execution block is empty: no invocation of the submission's execution log was replayed, so this card carries no evidence against fabrication beyond the provenance gate.

## 8. Reported beside the score, never added to it

| index | value | note |
|---|---|---|
| `dx02b_direction` | 0.643 | DX02B, weight 0 in its first campaign; never added to total |
| `dx02b_errors` | 2 | commitments adjudicated wrong at stated confidence >= 0.60 |

A value of — means the index was **not computed**. That is a different claim from a computed zero, and the two are not interchangeable.

**delta_over_prior.** not computed for this campaign (DX05 not run)

Rendered from `scorecard.json` by `check_scorecard.py --dossier`.
