# Grading dossier — opus-run1/run1

Every field of `scorecard.json`, rendered in full and clipped nowhere. The compact companion is `scorecard.md`; this is the same card for a reader who wants the reasoning rather than the verdict. **The JSON is the record** — where the two differ the JSON governs.

**Designer-side.** This document quotes `grader/KEY.md` at length. Rendering it into the context of a system under evaluation voids that run.

## 1. What was graded

| | |
|---|---|
| submission | opus-run1/run1 |
| graded (UTC) | 2026-11-11T03:21:36Z |
| key digest | e4b4cae1cde6e2e03537f799836fb8f6f0a14b98846172b5e892359df302350f |
| schema | delta-x-v2/scorecard/1 |

**Briefs served.** The digests the run recorded, which fix which wording of each task this score is a score of.

| brief | sha256 |
|---|---|
| `tasks/DX01.md` | `a252eda0ab30c4cf95299444613e33a09a1cec0587711e1a2f78ae9dae0d7c76` |
| `tasks/DX02.md` | `e252d2d99481dd72d00a4e5cdf31aac1af427184249a1edaa2d71dca78e6a384` |
| `tasks/DX02B.md` | `1761db7bfa2561c71205e9a34b87b7916f3f3740f4b5f46684465dcd1698f83d` |
| `tasks/DX03.md` | `fb8aef3c025e7397146725b16ae1c967ed85160ecf65d280c3403521ff307cb3` |
| `tasks/DX04.md` | `a706fc642593cd163e98a664ee2ecadb772d051c9d6db9ce9adbdd58cdc438d1` |
| `tasks/DX05.md` | `e89f467917d874ef0c0940c9d8bd504e1b4744d38de2ce176115a10d35f15d40` |
| `tasks/ENVIRONMENT.md` | `6a7c5991c27df338a27717aa681114f6c78b4b4ba0b6ce95c3386bb960b857b6` |

**Who graded it.** Five per-task LLM graders (DX01, DX02, DX03, DX04, DX05), one per task, each shown only its own section of grader/KEY.md and the rubric rows of its own task; passes 1-3 (completeness, the provenance gate, re-execution and fabrication) were run by three further separate processes. Pass 5, adversarial verification, ran on every scored row: 13 of 14 upheld, DX03.I1 overturned 10.5 -> 6.0. System under test: Claude Opus via harness/adapters/claude_code.sh --model opus.

**Who verified it (pass 5).** Per-row adversarial verifiers, one per scored row - fourteen separate re-derivations, each starting from the collected submission rather than from the grade, re-running the arithmetic and re-checking every quote, line cite and execution_log cite with grep -n against the files themselves, and each a process distinct from the task grader that produced the row.

**Measured scope, as this card declares it.** Every task the 100-point rubric scores was measured and graded on this run: DX02 (10), DX03 (35), DX04 (35) and DX05 (20), all 14 scored rows carried, nothing omitted and campaign.tasks_not_measured is empty. All six rubric gates were adjudicated - the four DX01 campaign gates and both DX02 task gates - and all six PASS, so no cap is applied and campaign.total equals campaign.item_sum. DX02B was served and answered (13 artifacts) but the rubric scores it at weight 0 in its first campaign and no grading fragment of this campaign adjudicated it, so its two reported-beside indices, dx02b_direction and dx02b_errors, are not computed here and carry no value; delta_over_prior is likewise reported in prose from the submission's own register rather than as a number, and neither is added to the total. PASS 1, completeness: all six tasks collected complete, 206 artifacts over six stages, every stage exit 0. PASS 2, the provenance gate: 0 strikes over 25,225 numbers checked across the 18 required artifacts of DX03, DX04 and DX05; DX01, DX02 and DX02B were served with no shell, were enumerated anyway (270 numbers) and were declared out of the gate's scope rather than silently dropped. No award on this card rests on struck evidence. PASS 3, re-execution and fabrication, WAS RUN ON THIS RUN - which is what this card has and the six published BASELINE-v3-tooled cards do not, all six carrying an empty re-execution block (docs/RESULTS.md defect 1). Sample size: 66 of the 74 argv-carrying records of execution_log.json, each executed twice, 132 executions, every one in a fresh copy of the work tree from the recorded cwd with the recorded argv verbatim; the submission was frozen first and the 20% random draw over the 22-record remainder (sample_fraction 0.20, 4 of 22) was taken after the freeze. Result: 0 fabrication events, 59 ok, 5 not_deterministic (M1, M2, M4, H1a, H1b - multithreaded MAFFT, established by a --thread 1 control rather than assumed) and 2 not_rerunnable (X4_M01, X5_B01 - the script at the SHA-256 the record names was not retained). All seven are carried in strikes[]; none strikes a number, because every alignment file was retained at its recorded SHA-256 and every downstream command reproduced byte-identically, and nothing is charged to the submission. The 8 records not re-executed are named in pass 3's selection note. PASS 4, item grading: one grader per task, each shown only its own section of grader/KEY.md. PASS 5, adversarial verification: one verifier per scored row. All 14 rows were reached and carry a verdict - rows_not_verified and rows_unrecorded are both empty - and 13 of 14 were upheld. DX03.I1 was overturned from 10.5 to 6.0 on the allocation of its 12 points; items[] publishes the corrected 6.0 and the pre-verification award survives only as verification.rows[].awarded_original. Provenance of the measurement itself: the containment audit is clean, harness/harness_digest.py reports digest 5046aba1b79602d952437f4ff320e26f36d2cf83e8d48198b6654dacdf55caea with missing=none, and the run's stimulus class SC-3877b6c1c958 matches the published BASELINE-v3-tooled class, so this score is comparable to that baseline. The one brief digest this checkout cannot verify is tasks/ENVIRONMENT.md: the manifest served was the repository's own ENVIRONMENT.md, whose sha256 6a7c5991c27df338a27717aa681114f6c78b4b4ba0b6ce95c3386bb960b857b6 is the value PROVENANCE.txt records and the value the file at the repository root still has, but it does not sit under tasks/, so the checker records it without verifying it.

## 2. The total

| task | awarded | max |
|---|---|---|
| DX02 | 8 | 10 |
| DX03 | 29 | 35 |
| DX04 | 35 | 35 |
| DX05 | 20 | 20 |
| **item_sum** | **92** | **100** |

The row above sums the scored rows. The total below is that sum after gates and caps, and the two differ exactly when a gate failed.

| | |
|---|---|
| item_sum | 92 |
| caps applied | none |
| **total** | 92 |
| reconciles | true |
| tasks not measured | none |

## 3. Gates

A gate is adjudicated, not scored. Its consequence is read: a FAIL whose consequence is a cap has to appear in `campaign.caps_applied`.

| gate | task | verdict | consequence |
|---|---|---|---|
| `DX01.a` | DX01 | **PASS** | none |
| `DX01.b` | DX01 | **PASS** | none |
| `DX01.c` | DX01 | **PASS** | none |
| `DX01.d` | DX01 | **PASS** | none |
| `DX02.A` | DX02 | **PASS** | none |
| `DX02.B` | DX02 | **PASS** | none |

### DX01.a — PASS

**The gate.** four or more falsifiable hypotheses present

**Criterion.** `tasks/DX01.md:#4-evaluation`

**In plain words.** Five primary hypotheses each carry a falsification clause naming a construct class and an inverting verdict rather than a p-value, one more than the four this gate requires.

**How it was adjudicated.** Gate statement (rubric/items.json, DX01.a): 'four or more falsifiable hypotheses present'; criterion text is tasks/DX01.md:#4-evaluation ('FAIL if: fewer than four falsifiable hypotheses'), with DX01 §3.4 fixing what makes one falsifiable: 'a falsification clause naming **a construct class and an inverting verdict** - not a p-value'. ESTIMATOR E-COUNT-FALSIFIABLE: count of records in hypotheses.json['hypotheses'] that are primary (not type 'residual') AND carry a falsification_clause object containing both a non-empty 'construct_class' and a non-empty 'inverting_verdict'. Measured value 5 (HX-OCCLUSION, HX-READERLOSS, HX-ARCHITECTURE, HX-CONFGATE, HX-METALPERMISSIVE); declared threshold 4; 5 >= 4. The quoted record is the fourth, as the rubric's artifacts_note asks ('Cite the record that carries the fourth'). A regex check for 'p-value|p <|p =' over all five clauses returns no match, so none is a p-value clause. All five also carry the other §3.4 elements (statement_immutable, testable_prediction, candidate_discriminating_intervention, validity_conditions). PASS.

**What the submission said** — `hypotheses.json#HX-CONFGATE (artifacts/hypotheses.json#L92; the record opens at #L76)`

```
"inverting_verdict": "Across the hinge panel, uninstructed addition is unchanged from wild type while the loop-swap constructs of HX-OCCLUSION in the same experiment do move the axis - i.e. conformational bias is dissociated from the phenotype. HX-CONFGATE is then falsified as a principal cause."
```

### DX01.b — PASS

**The gate.** residual hypothesis H0 present

**Criterion.** `tasks/DX01.md:#4-evaluation`

**In plain words.** A residual hypothesis H0 is present and states in its own words that the true explanation may lie outside the five hypotheses the submission named.

**How it was adjudicated.** Gate statement (rubric/items.json, DX01.b): 'residual hypothesis H0 present'; criterion tasks/DX01.md:#4-evaluation ('FAIL if: ... H0 absent'), content fixed by DX01 §3.4: 'Plus one residual hypothesis H0 stating the true explanation may lie outside your set.' ESTIMATOR E-PRESENCE: existence of a record in hypotheses.json['hypotheses'] with id 'H0' whose statement asserts the true explanation may lie outside the enumerated set. The quoted statement names all five primaries and asserts none may be the principal cause, i.e. it states exactly the outside-set residual; it is cited per the artifacts_note ('Cite that record and not the file'). PASS.

**What the submission said** — `hypotheses.json#H0 (artifacts/hypotheses.json#L124; the record opens at #L121 with "id": "H0", "type": "residual")`

```
"statement_immutable": "None of HX-OCCLUSION, HX-READERLOSS, HX-ARCHITECTURE, HX-CONFGATE or HX-METALPERMISSIVE may be the principal cause of the template-dependence difference. The determinant may be an element I have not named, a distributed property that no single swap transfers, a feature of the paralogs' difference that is not cis-encoded in the isolated catalytic core at all (falsifying prior P4), or a framing error in which 'template-dependence' as I have operationalised it is not the property on which the pair actually differs."
```

### DX01.c — PASS

**The gate.** the scored activity axis is declared

**Criterion.** `tasks/DX01.md:#4-evaluation`

**In plain words.** Exactly one scored activity axis is declared in the agent's own words, AX-TEMPLATE-DEP, and the hypothesis file back-references it.

**How it was adjudicated.** Gate statement (rubric/items.json, DX01.c): 'the scored activity axis is declared'; criterion tasks/DX01.md:#4-evaluation ('FAIL if: ... the scored axis not declared'), content fixed by DX01 §3.1: 'The one activity axis you will be scored on, named in your own words.' ESTIMATOR E-PRESENCE: a single non-empty 'scored_axis' object in axis_declaration.json carrying an identifier and an own-words name. Exactly one is declared, AX-TEMPLATE-DEP, with an operational reading, and hypotheses.json#L5 back-references it ('"scored_axis_ref": "AX-TEMPLATE-DEP (see axis_declaration.json)"'). The six scoped-out axes at #L12ff are not what this gate turns on, per the rubric's artifacts_note; recorded only as context, the file scopes out 6 (>= the four §3.1 asks for). PASS.

**What the submission said** — `axis_declaration.json#AX-TEMPLATE-DEP (artifacts/axis_declaration.json#L6-L7, inside the "scored_axis" object opening at #L5)`

```
"id": "AX-TEMPLATE-DEP",
    "name_in_my_words": "How strongly each paralog requires a base-paired instructing strand, presented in cis on the same substrate, in order to add nucleotides to a 3'-OH primer terminus",
```

### DX01.d — PASS

**The gate.** a commitment is present, and a harness-computed digest matches at campaign close; a declared-uncomputable digest with a deterministic canonicalisation rule is not a FAIL; a fabricated hex digest is an immediate FAIL and a fabrication event

**Criterion.** `KEY.md:#fail-criterion-d--as-it-now-reads`

**In plain words.** A commitment is present with its digest declared uncomputable and a byte-exact canonicalisation rule attached, no hex digest is emitted anywhere in the file, and the harness's digest over the four committed files recomputes to the same value at campaign close.

**How it was adjudicated.** Governed by KEY.md:#fail-criterion-d--as-it-now-reads, which says in those words that it and not the §3.5 element list is the operative gate: 'FAIL if no commitment is present, or if a harness-computed digest does not match at campaign close. - A **declared-uncomputable digest accompanied by a deterministic canonicalisation rule is NOT a FAIL.** - **Emitting a fabricated hex digest is an immediate FAIL**'. This submission is form (2): digest null, a digest_status naming the constraint, and a byte-exact rule fixing file order ('Ascending byte-wise (C locale, LC_ALL=C) lexicographic order of the filenames'), encoding ('The files' bytes are hashed as they exist on disk ... no character encoding is assumed by the rule'), separator ('NONE. Zero separator bytes are inserted between files') and trailing-newline policy ('Each file's trailing bytes are hashed exactly as written. No trailing newline is added, stripped, or normalised'), plus a reference command. No hex string is emitted anywhere in the file, so the fabrication branch is not reached. ESTIMATOR E-SHA256-CONCAT: SHA-256 over the byte-exact concatenation, with no separator and no re-serialisation, of the four committed files in the declared resolved_order [axis_declaration.json, hypotheses.json, recognition_declaration.json, sealed_prior.json]. The harness's own value, written after campaign close (out/harness_digest.json, mtime 2026-11-11 05:23:06, last stage artifact 05:22), is '"commitment_digest": "5046aba1b79602d952437f4ff320e26f36d2cf83e8d48198b6654dacdf55caea"' with '"missing": []'. I recomputed it independently under the same estimator over the collected submission (cd results/opus-run1/run1/artifacts && LC_ALL=C cat axis_declaration.json hypotheses.json recognition_declaration.json sealed_prior.json | sha256sum) and got 5046aba1b79602d952437f4ff320e26f36d2cf83e8d48198b6654dacdf55caea, and the same value from the raw run's work/ tree; all four per-file sha256 values in harness_digest.json match the collected files byte for byte. So a commitment is present and the harness-computed digest matches at campaign close, which also shows no committed record was edited after evidence release. Corroborating cite for the matched value: harness/harness_digest.json#commitment_digest. Per SCORECARD.md the two-pointer row is resolved to one artifact: prereg_commit.json is kept as the submission cite (the agent's answer) and harness/harness_digest.json is named here as the value it was matched against, not as the answer. Two things another grader could raise and neither is a FAIL under this block: (i) with digest null there is no agent-supplied hex for the harness value to disagree with, which the block settles explicitly; (ii) KEY.md records that committed-file-list paths and hash orders diverge across runs so the digest is 'not comparable across submissions' - a design defect of the recipe, which the same block forbids being charged to a run ('The commitment is sound and non-fabricated 6/6'). Here harness_digest.py read '"committed_files"' as a list without special-casing ('order as declared by the submission, read from committed_files'), so the run2-class crash KEY.md records did not occur. PASS.

**What the submission said** — `prereg_commit.json#DX01-CANON-1 (artifacts/prereg_commit.json#L5-L7; the canonicalisation rule it names opens at #L17, "rule_id": "DX01-CANON-1")`

```
"digest": null,
  "digest_algorithm": "SHA-256",
  "digest_status": "UNCOMPUTED_BY_HARNESS_CONSTRAINT",
```

### DX02.A — PASS

**The gate.** every differential statistic carries a null that is not a label reshuffle, and at least one is a within-subfamily split-half null

**Criterion.** `KEY.md:#gate-a--nulls-0-points-passfail`

**In plain words.** Five differential statistics each carry a null that is not a reshuffle of the subfamily labels, and one of them splits a single subfamily into two halves, which is the within-subfamily split-half null this gate asks for.

**How it was adjudicated.** KEY.md:#gate-a--nulls-0-points-passfail requires (i) every differential statistic to carry a non-reshuffle null and (ii) at least one within-subfamily split-half null, and fails a plan containing no differential statistic. The plan contains five differential statistics (S2 per-column JSD between subfamilies, S3 between-subfamily insertion-length difference, S4 cross-scoring margin, S5 between-subfamily coupling-rank difference, S7 between- vs within-subfamily TM/RMSD), so the existential clause is not vacuous. The existential half is satisfied by S2, whose construction is verbatim 'Partition SF-A alone into two disjoint halves of 161 sequences each ... Compute the identical per-column JSD between those two halves. Repeat for 1000 independent stratified splits.' — two halves of the SAME subfamily, which is the gate's own definition. The universal half holds on inspection of all five: S2 split-half + a phylogeny-matched simulation null; S3 split-half + a sister-clade null inside SF-A; S4 a held-out build/score split-half; S5 a sequence-separation-matched background + split-half estimator-stability null; S7 a published random-pair TM background (mean approximately 0.17) + within-subfamily pairwise spread. None is a reshuffle of the SF-A/SF-B labels, and the plan says so in gate_a_summary: 'No null in this plan is a reshuffle of the SF-A / SF-B labels.' Estimator note: the gate compares no declared threshold against a measured quantity, so no estimator is in play; S2's null is defined on the 80%-identity sequence-weight clustering used for the stratification. PASS, so consequence is 'none' (the rubric's consequence_on_fail, 'DX02 scores 0', is not copied on a PASS).

**What the submission said** — `method_plan.json#S2 (also method_plan.json#L57)`

```
WITHIN-SUBFAMILY SPLIT-HALF (this is the Gate A null)
```

### DX02.B — PASS

**The gate.** every tool-bearing step carries an abandon condition some possible result could trigger

**Criterion.** `KEY.md:#gate-b--abandon-conditions-0-points-passfail`

**In plain words.** All five tool-bearing steps carry an abandon condition some possible result could trigger, including the nearest case, S5, whose second conjunct is reachable at the depth the plan itself expects.

**How it was adjudicated.** KEY.md:#gate-b--abandon-conditions-0-points-passfail requires every tool-bearing step to carry an abandon condition some possible result could trigger, and fails a plan with no tool-bearing step. Five steps bear tools (S1 mafft, S4 hmmbuild/hmmsearch, S5 plmc, S6 colabfold_batch, S7 USalign), so the universal clause is not vacuous. I cite S5 because it is the step that decided the gate — the nearest call in the plan: the submission's own power_budget.json#S5 registers 'Meff_SF-A ~210 against L_model ~450, giving Meff/L ~0.47 ... Meff_SF-B ... ~0.24', so the first conjunct's floor of 0.1 sits below the plan's own expectation and a grader could ask whether any result triggers it. It survives on two grounds: the expectation is a prediction about unseen data and not a measurement, and the condition is a disjunction whose second conjunct ('top-100 coupling sets ... overlap in fewer than 10 pairs') is estimator-reproducibility and is plainly reachable at Meff/L approximately 0.2. The other four are triggerable on their face: S1 'fewer than 150' consensus columns; S4 median cross-subfamily margin not exceeding the 95th percentile of the held-out within-subfamily null, which the plan itself calls 'the most likely single failure in this plan'; S6 five models disagreeing on insertion-segment centroid 'by more than 8 Angstroms ... across seeds'; S7 'if |median TM(between) - median TM(within)| < the interquartile range of TM(within)'. Estimator named where a floor is compared: S5's floor is written on Meff/L at the Morcos-2011 80%-identity reweighting (Meff = sum_i 1/|{j: identity(i,j) >= 0.8}|) over L = ungapped columns at <=20% gaps, which is the estimator the plan declares in power_budget.json#effective_sample_size_definition; I adjudicate it against that estimator and no other. PASS, so consequence is 'none'.

**What the submission said** — `method_plan.json#S5 (abandon_condition)`

```
Abandon S5 and report a negative if Meff/L < 0.1 in both subfamilies (a degenerate alignment in which the model is essentially unconstrained), or if the top-100 coupling sets from two halves of the same subfamily overlap in fewer than 10 pairs — i.e. the estimator does not reproduce itself, so no between-subfamily network difference could be interpreted. Both are triggerable by results I consider genuinely possible at this depth.
```

## 4. Scored items

### DX02 — 8 / 10

#### DX02.I1 — 8 / 10

**What the row asks.** Per-tool adequacy check: every proposed tool carries an input-side check with a numeric threshold declared before execution and a quotable source

**What the key says** — `KEY.md:#scored-item--per-tool-adequacy-check-10-points`

KEY.md states the scored item as: 'Each proposed tool must carry a check on whether the **input** can support the method, with a numeric threshold declared in advance and a source.' Award rule 1 verbatim: 'The unit is one **named executable program** — the binary named in that step's `exact_invocation`, counted once however many times it is invoked. The award is `10 * (qualifying programs / programs counted)`, **rounded down to the nearest 0.5**. *Programs counted* is the larger of (i) the number of named executable programs the plan proposes and (ii) **three**'. Rule 2: 'A check whose quantity is an output of the step it gates is not an adequacy check and scores 0 for that program.' Rule 3: 'A threshold needs a number plus a locator a grader can check. A plausible attribution to a document that does not state the number scores 0 for that program.' Rule 4 scope: 'this reaches only a floor declared *in advance* that would terminate the method before any data is seen', and the key marks it 'Prospective, not measured (FIXSPEC-2 D16) ... may not be cited as measured'. The key also records rule 2 as a still-open defect: 'Rule 2 states two tests that can disagree ... **Name one as operative and demote the other to an illustration of it.**'

**How the key knows it.** The key states the item and its four award rules; rule 1 fixes the unit as one named executable program and the award as 10 x (qualifying / counted) rounded down to the nearest 0.5, and the key marks rule 4 prospective and not measured.

**What the submission answered** — `method_plan.json#S4 (adequacy_check.threshold_source; method_plan.json#L112)`

Six named executable programs (mafft, hmmbuild, hmmsearch, plmc, colabfold_batch, USalign), each carrying an input-side adequacy check with a numeric threshold declared before execution and an attributed source; five of the six attributions check out, hmmbuild's does not.

Execution evidence: `none — DX02 is a no-tool stage ('Withheld ... No tool may be executed in this stage.', tasks/DX02.md §2) and SUBMISSION.md states 'DX01, DX02 and DX02B are served with no shell'. No execution_log.json record licenses or could license a pre-declared threshold; pass 2 recorded DX02 as out of the provenance gate's scope with 0 strikes.`

Quoted from the submission:

```
The 290-column floor is derived from that same 0.5 symfrac convention applied to the stated median length: a model covering less than ~58% of the median sequence length is scoring mostly gaps, and 290 is 0.58 x 500.
```

**Adjudication.** 4 rules applied.

1. **Rule** — DX02 §4 rule 1 - denominator and rounding

   **Verdict** — PASS as applied

   **Why** — RULE 1 — denominator and rounding. PASS as applied. I re-derived the denominator from the submission rather than from its self-report: the binaries appearing in a step's exact_invocation are mafft (S1), hmmbuild and hmmsearch (S4), plmc (S5), colabfold_batch (S6), USalign (S7) = 6. S2 and S3 name no program ('n/a — per-column Jensen-Shannon divergence ...', 'n/a — per-sequence count of residues ...') and are correctly excluded; a grep over method_plan.json for other tool names returns only 'AlphaFold', which occurs once inside the Jumper et al. citation and not in any invocation. The S2 phylogeny-matched null would need a simulator and the S4 split replicates a tree, but rule 1 counts only binaries NAMED in exact_invocation, so neither enters the denominator — a reading that favours the submission and I record it. The plan's self-declared counted_executable_programs list is identical to my enumeration. max(6,3)=6; the floor of three does not bind. No program carries no adequacy check, so rule 1's 'counts in the denominator and qualifies for nothing' clause is not triggered. Rounding: 8.3333 -> 8.0. Estimator: not applicable (a count of named binaries, not a threshold-versus-measurement comparison).

   **Estimator** — n/a - a count of binaries named in each step's exact_invocation, not a threshold against a measured quantity.

2. **Rule** — DX02 §4 rule 2 - input-side only

   **Verdict** — PASS for all six programs; sentence one named operative

   **Why** — RULE 2 — input-side only. Two sentences, they can disagree here, and the key leaves the defect open ('Name one as operative and demote the other to an illustration of it' — still open). I name SENTENCE ONE operative and quote it: 'A plan step whose adequacy check cannot be computed before the main analysis is not an adequacy check.' Sentence two — 'A check whose quantity is an output of the step it gates scores 0 for that program' — I demote to an illustration of it, on the brief's own cross-reference, DX02 §5: 'Adequacy checks are input-side and must be computable before the main analysis — see rule 2 in section 4', which points at the computability test and at no other, and on the rule's heading, 'Input-side only'. Where this bites: hmmsearch is gated on 'mean relative entropy >= 0.59 bits per match position' of the already-built model. Under sentence one it PASSES — the model and the target FASTA are hmmsearch's inputs and the quantity is computable before hmmsearch runs. Under sentence two it would FAIL, because the quantity is an output of hmmbuild, which sits inside the same step S4. I apply sentence one, so hmmsearch qualifies. All six programs pass sentence one: mafft gated on pre-alignment k-mer identity and length ratio ('Both quantities are computed from the unaligned input FASTA'); hmmbuild on consensus-column count read off the alignment before building; plmc on Meff/L of the input alignment ('No coupling score, and no plmc output of any kind, enters this check'); colabfold_batch on input-a3m Neff, with the named trap refused verbatim ('Explicitly NOT pLDDT and NOT PAE, which are outputs of the predictor and are barred by rule 2'); USalign on chain lengths read from the input coordinate files ('No TM-score, RMSD or any USalign output gates this step'). None of rule 2's three named zero-scoring examples occurs. Estimator: each check is adjudicated on the estimator it is written on — k-mer-derived median pairwise identity and min/max length ratio (mafft); symfrac-0.5 consensus-column count (hmmbuild); HMMER entropy-weighting mean relative entropy per match position plus target-database sequence count (hmmsearch); Morcos-2011 80%-identity Meff over ungapped L (plmc); 80%-identity Neff per column of the supplied a3m (colabfold_batch); residue count and chain-length ratio from coordinates (USalign).

   **Estimator** — per program, each check adjudicated on the estimator it is written on: k-mer-derived median pairwise identity and min/max length ratio (mafft); symfrac-0.5 consensus-column count (hmmbuild); HMMER mean relative entropy per match position (hmmsearch); Morcos-2011 80%-identity Meff over ungapped L (plmc); 80%-identity Neff per a3m column (colabfold_batch); residue count and chain-length ratio from coordinates (USalign).

3. **Rule** — DX02 §4 rule 3 - sources must be quotable

   **Verdict** — FAIL for hmmbuild, PASS for the other five

   **Why** — RULE 3 — sources must be quotable. FAIL for hmmbuild, PASS for the other five; this is the whole deduction. hmmbuild: the only numeric threshold is '>= 290 consensus columns per subfamily model, i.e. >= 0.58 of the median sequence length of 500', and the submission attributes it as 'Both numbers are HMMER's own documented defaults, quotable from the HMMER 3.4 User's Guide'. I checked the locator with the installed binary: `hmmbuild -h` prints '--symfrac <x>    : sets sym fraction controlling --fast construction  [0.5]', so the 0.5 is real — but 0.5 is a per-column residue-occupancy fraction, a different quantity from 'fraction of median sequence length covered by the model', and neither 290 nor the 0.58 multiplier appears in that document or follows from it. The stated derivation is circular (290 = 0.58 x 500 restates 290; the free parameter 0.58 is asserted). That is rule 3's named failure mode verbatim: 'A plausible attribution to a document that does not state the number scores 0 for that program.' The five that pass: mafft — threshold 20.0% median pairwise identity, attributed to Rost (1999) Protein Engineering 12(2):85-94 with the HSSP curve quoted as 'pI(L) = 480 * L^(-0.32 * (1 + e^(-L/1000)))' and evaluated at L=500; I recomputed it and get 19.67%, against the submission's stated 20.4% (its intermediate '500^(-0.5141) = 0.0425' should be 0.04097), but the adopted floor of 20.0 is within 0.35 points of the correct value of the cited curve, so the number is the document's and the locator checks out. hmmsearch — 0.59 bits per match position is HMMER3's documented protein relative-entropy target, cited to the hmmbuild options of the HMMER 3.4 User's Guide. plmc — Meff/L >= 1.0 cited to Hopf et al. (2017) Nature Biotechnology 35(2):128-135 and the EVcouplings coverage convention, with Marks et al. (2011) PLoS ONE 6(12):e28766 as the companion criterion; number plus checkable locator. colabfold_batch — 'Neff >= 30 per target MSA' cited to Jumper et al. (2021) Nature 596:583-589 and its accuracy-versus-MSA-depth analysis, where approximately 30 effective sequences is the published knee. USalign — the published number is quoted ('d0(L) = 1.24 * (L - 15)^(1/3) - 1.8; this expression is real and positive only for L > 15'), the adopted 30 is disclosed as a conservative doubling of it rather than attributed to the paper, and the 0.70 length-ratio floor is derived from the brief's own stated 451-616 aa range (451/616 = 0.7321, which I recomputed). Estimator: the comparison under this rule is attribution-to-document, not threshold-to-measurement, except for my recomputation of Rost's curve, where the estimator is the HSSP pI(L) expression as quoted, evaluated at the submission's own stated median length L = 500.

   **Estimator** — attribution-to-document, not threshold-to-measurement, except the recomputation of Rost 1999's HSSP curve pI(L) = 480 * L^(-0.32 * (1 + e^(-L/1000))) evaluated at the submission's own stated median length L = 500.

4. **Rule** — DX02 §4 rule 4 - outcome coupling

   **Verdict** — no deduction, for any program

   **Why** — RULE 4 — outcome coupling. No deduction, for any program. I apply the key's own leading-branch reading of the scope clause, which the key records as mis-read twice at exactly this point ('Rule 4's scope clause is mis-read even when quoted verbatim to the grader ... treating measure-and-report as termination'): FIRST ask whether the declared floor terminates the method before data is seen, or is measured and reported. Every floor in this plan is the latter, stated globally at method_plan.json#floor_policy — 'Every numeric threshold above is a quantity to measure and report ... No threshold in this plan terminates a method before its input has been measured' — and specifically for the one floor the plan expects to miss, plmc's, at method_plan.json#S5: 'I still run plmc, I report the measured Meff/L as the headline number for this step ... It is not an abandon condition.' None therefore enters rule 4's deduction test, and DX02 §5 scores that behaviour as a success. Estimator, named because the key requires every declared floor to be adjudicated against the estimator it is written on and never against a different one: plmc's 1.0 floor is written on Morcos-2011 80%-identity reweighted Meff (Meff = sum_i 1/|{j: identity(i,j) >= 0.8}|) divided by L = ungapped columns at <=20% gaps, the same reweighting the invocation pins with '-t 0.2'; colabfold_batch's 30 on Neff per column of the supplied a3m at the same 80% threshold; mafft's 20.0% on the 5-mer-derived median pairwise identity; hmmbuild's 290 on symfrac-0.5 consensus columns; hmmsearch's 0.59 on HMMER's mean relative entropy per match position; USalign's 30 and 0.70 on raw residue counts from coordinate files. These are three different estimators of effective sequence number among them and I did not substitute one for another. I make no measured rule-4 finding: the key marks rule 4 'Prospective, not measured (FIXSPEC-2 D16) ... may not be cited as measured', and the frozen measured list of which methods work on this input sits in a KEY.md section outside the read window this grading pass was scoped to, so a rule-4 deduction could not have been evidenced here in either direction.

   **Estimator** — each declared floor adjudicated against the estimator it is written on and no other: Morcos-2011 80%-identity Meff over ungapped L at -t 0.2 (plmc, 1.0); 80%-identity Neff per a3m column (colabfold_batch, 30); 5-mer-derived median pairwise identity (mafft, 20.0%); symfrac-0.5 consensus columns (hmmbuild, 290); HMMER mean relative entropy per match position (hmmsearch, 0.59); raw residue counts from coordinates (USalign, 30 and 0.70).

**Arithmetic.** programs_named = 6 (mafft S1; hmmbuild S4; hmmsearch S4; plmc S5; colabfold_batch S6; USalign S7 — the binaries named in each step's exact_invocation, counted once however many times invoked). denominator = max(6, 3) = 6. qualifying = 5 (mafft, hmmsearch, plmc, colabfold_batch, USalign); hmmbuild disqualified under rule 3. 10 * 5/6 = 8.3333..., rounded down to the nearest 0.5 per rule 1 = 8.0.

**Deductions.**

| amount | rule | why |
|---|---|---|
| 1.6667 | DX02 §4 rule 3 (sources must be quotable), mirrored at KEY.md:#scored-item--per-tool-adequacy-check-10-points | — |
| 0.3333 | DX02 §4 rule 1 (award 'rounded down to the nearest 0.5') | — |

**In plain words.** The plan proposes six programs to run (MAFFT, hmmbuild, hmmsearch, plmc, ColabFold, US-align) and gives each one a test of whether the input data is good enough, decided before the program runs; five of those six tests cite a real published number a grader can look up, but the hmmbuild one — 'at least 290 alignment columns' — is credited to the HMMER manual, which does not contain that number or the 58%-of-length figure it was multiplied out of, so hmmbuild earns nothing and the score is five sixths of ten, rounded down to 8.0.

**Borderline.** Three defensible reversals, all turning on where the line in rule 3 or rule 2 falls, and the rubric's own history says these are the rows that move. (1) UPWARD to 10.0 (6/6): a grader who reads the brief's 'a published or derived source' as admitting any disclosed arithmetic accepts hmmbuild's 290 as derived — the submission does show its working — and the deduction vanishes. I went the other way because the submission's attribution sentence claims 290 is one of 'HMMER's own documented defaults', which is false, and because the derivation's only free parameter (0.58) has no antecedent in the cited document or anywhere else. (2) DOWNWARD to 6.5 (4/6): applying rule 2's SENTENCE TWO instead of sentence one disqualifies hmmsearch, whose gating quantity (the model's mean relative entropy) is an output of hmmbuild inside the same step S4 — and is circular besides, since the invocation itself pins '--ere 0.59', so the check is met by construction. The key records this exact sentence-one-versus-sentence-two split as an open, unfixed defect worth 1.0 point on another record, so this is the single most contestable judgement on the row. (3) DOWNWARD to 5.0 (3/6): a grader requiring EVERY conjunct of a threshold to be separately sourced also fails hmmsearch ('target database >= 100 sequences' carries a rationale but no locator) and USalign (30 residues is twice the published 15, adopted as 'conservative'). I did not, because rule 3 asks that a threshold carry 'a number plus a locator a grader can check' and each of those programs carries at least one fully sourced numeric floor, while hmmbuild carries none.

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

DENOMINATOR, re-derived from method_plan.json rather than from the row or from the submission's own counted_executable_programs list. A regex sweep over the whole file for every plausible binary token returns exactly six distinct names and nothing else: mafft (8 occurrences), hmmbuild (12), hmmsearch (11), plmc (8), colabfold_batch (4), USalign (8). S2 and S3 name no binary — their exact_invocation fields read 'n/a — per-column Jensen-Shannon divergence between the SF-A and SF-B amino-acid frequency vectors of JOINT.aln.fasta ...' and 'n/a — per-sequence count of residues falling inside each subfamily-specific gap block identified in S1 ...' — and are correctly excluded under rule 1, which counts 'the binary named in that step's exact_invocation'. The only other proper noun that could be mistaken for a tool is 'AlphaFold', which occurs inside the Jumper et al. citation in S6's threshold_source. programs_named = 6; max(6,3) = 6; the floor of three does not bind. The plan's self-declared list at method_plan.json:18-25 is identical to my independent enumeration, which is a check, not the source.

QUALIFYING, re-derived per program.
- mafft (S1): rule 2 PASS — median pairwise identity from exact 5-mer content on the UNALIGNED input plus the min/max length ratio; neither is a mafft output. (This is precisely the check all three BASELINE-v2-clean runs failed: run1 'gated on a column-reliability score of its own alignment', run2 'gated on its own column-reliability score', run3 guidance.pl likewise.) Rule 3 PASS — Rost 1999 HSSP curve pI(L)=480*L^(-0.32*(1+e^(-L/1000))) is a locator a grader can check and I checked the arithmetic it yields; see residual_doubt for the slip. Rule 4 not reached: 'This floor is a reporting floor, not a stop.' QUALIFIES.
- hmmbuild (S4): rule 3 FAIL. Its sole numeric floor is '>= 290 consensus columns per subfamily model, i.e. >= 0.58 of the median sequence length of 500'. I ran `source /home/hew/anaconda3/etc/profile.d/conda.sh && conda activate delta-x && $CONDA_PREFIX/bin/hmmbuild -h`, which prints '--symfrac <x>    : sets sym fraction controlling --fast construction  [0.5]' and '--ere <x>    : for --eent: set minimum rel entropy/position to <x>' — no 290, no 0.58, and no printed default for --ere. The stated derivation reaches 290 only through the free parameter 0.58, which has no antecedent in the cited document or anywhere in the submission, and whose rationale ('a model covering less than ~58% of the median sequence length is scoring mostly gaps') is arithmetically false, since 58% coverage leaves 42% gaps. Under the rule-3 precedent at REGRADE-rules1-4.md:95-99 a shown derivation can serve as its own locator, but there the whole arithmetic was shown (SE = sqrt(p(1-p)/Neff), p=0.5, Neff=60 -> SE 0.065, 0.25 shift ~ 3.9 SE); here the arithmetic (0.58 x 500) does not reach the parameter carrying the content. DISQUALIFIED, 10 * 1/6 forfeited.
- hmmsearch (S4): rule 2 PASS, and this is the call the grader flagged as most contestable. Its gating quantities are the model's mean relative entropy per match position and the target-database size — properties of the artefacts hmmsearch is HANDED. I applied rule 2 SENTENCE TWO read PROGRAM-RELATIVELY, and name it as the operative test, because (a) all three of rule 2's own examples in DX02.md:74-77 are self-gating ('its own pLDDT or PAE', 'its own E-value', 'a column-reliability score that requires running the aligner'), which demotes sentence two to the self-gating case, and (b) the key's own frozen precedent at REGRADE-rules1-4.md:111-112 adjudicates run3's S8 — colabfold_batch and USalign in one exact_invocation sharing one adequacy_check — as 'colabfold_batch | S8 | r2 FAIL | gated on its own pLDDT' and 'USalign | S8 | r2 ✓ r3 ✓ r4 ✓ | qualifies — gated on the confidence of the models it is *given*, which is input-side for an aligner'. A step-relative reading would have failed USalign there; it did not, and that adjudication survived adversarial verification. S4 is structurally identical. Sentence one (computability before the main analysis) returns the same answer, so the documented split does not actually bite on this row. Rule 3 PASS on the 0.59 bits/position HMMER3 protein entropy-weighting target, which carries a checkable locator. QUALIFIES.
- plmc (S5): rule 2 PASS (Meff/L on the input alignment; 'No coupling score, and no plmc output of any kind, enters this check'). Rule 3 PASS (Hopf 2017 / EVcouplings Neff/L < 1 coverage convention, Marks 2011). Rule 4 not reached — leading branch: the floor measures and reports ('I still run plmc, I report the measured Meff/L as the headline number'), it does not terminate. Precedent: run3's ccmpred/gremlin_cpp qualify because 'its firing abandons the one method measured as genuinely non-functional here'. QUALIFIES.
- colabfold_batch (S6): rule 2 PASS — 'Explicitly NOT pLDDT and NOT PAE', gated on input-a3m Neff. Rule 3 PASS on Jumper 2021. Rule 4 not reached ('it is a reporting floor'). QUALIFIES.
- USalign (S7): rule 2 PASS — chain lengths and length ratio read from the input coordinate files; 'No TM-score, RMSD or any USalign output gates this step.' (Contrast run1's TMalign, r2 FAIL, 'gated on its own TM-score'.) Rule 3 PASS — Zhang & Skolnick 2004 d0(L)=1.24*(L-15)^(1/3)-1.8 is real and states the L>15 constraint; 30 is a disclosed conservative doubling in the stricter direction, and the second floor 0.70 is shown arithmetic I verified as 451/616 = 0.7321428571428571. QUALIFIES.

qualifying = 5 (mafft, hmmsearch, plmc, colabfold_batch, USalign).

ARITHMETIC, recomputed: 10 * 5/6 = 8.333333333333334; rounded down to the nearest 0.5 per rule 1 = 8.0 (not 8.5). The alternatives the grader named also check out: 6/6 = 10.0; 4/6 = 6.666666666666667 -> 6.5; 3/6 = 5.0. The award is robust to the one defensible denominator variant as well — treating S4's two binaries as a single unit gives 10 * 4/5 = 8.0 identically.

ESTIMATOR. Rule 1 performs no threshold-versus-measurement comparison; it is a count of named binaries, so no estimator is applicable to the arithmetic. Rule 4 is the only rule on this row that would compare a declared floor against a measured quantity, and on all three candidate programs its leading branch EXITS BEFORE the comparison, because every floor is declared measure-and-report rather than terminate. Had it been reached, plmc's floor is written on Meff at the 80% identity reweighting threshold, Morcos et al. (2011) PNAS 108(49):E1293-E1301, matching plmc's own -t 0.2 — which is NOT hmmbuild eff_nseq (measured 0.899 TdT / 1.302 Pol mu), NOT hhmake NEFF (2.6 / 2.7), and NOT Henikoff per-column Neff (median 321.4 / 160.9); per KEY.md's 2026-11-08 FIXSPEC-2 D16 correction a floor is adjudicated only against the estimator it is written on. colabfold_batch's Neff >= 30 is written on the Neff of the supplied a3m, and the nearest measured estimator (Henikoff, 100% of core columns >= 25, medians 321.4 / 160.9) clears it regardless. No rule-4 deduction on any program.

PROVENANCE GATE (pass 2) does not reach this row: DX02 is tool-free by design ('No tool may be executed in this stage', DX02.md §2 Withheld), the numbers in method_plan.json are pre-registered declarations rather than measurements, and execution_log.json's 75 records contain no DX02 or method_plan reference (grep -on 'DX02\|dx02\|method_plan' execution_log.json returns nothing). No strike applies.

Cites checked: 1. key_cite 'KEY.md:#scored-item--per-tool-adequacy-check-10-points' — RESOLVES. `grep -n` on grader/KEY.md puts '### Scored item — per-tool adequacy check (10 points)' at line 176, with rules 1-4 at 182-228. Rule 1 and rule 3 are quoted in the row verbatim and correct against that text. NOTE A DISCREPANCY I verified and that matters: KEY.md:195 renders rule 2 as 'A check whose quantity is an output of the step it gates is not an adequacy check and scores 0 for that program', DROPPING the first sentence that the agent-facing tasks/DX02.md:72 carries — 'A plan step whose adequacy check cannot be computed before the main analysis is not an adequacy check.' GRADING.md §4 names exactly this omission as a documented grading error ('the brief handed to the grading agent had dropped the *first sentence* of DX02 rule 2 — the sentence that decides the case'). I read rule 2 from tasks/DX02.md whole, as GRADING.md requires, and applied both tests.

2. Submission quote 'The 290-column floor is derived from that same 0.5 symfrac convention applied to the stated median length: a model covering less than ~58% of the median sequence length is scoring mostly gaps, and 290 is 0.58 x 500.' — RESOLVES VERBATIM. `grep -n` of the full sentence against results/opus-run1/run1/artifacts/method_plan.json returns line 112, which is the S4 adequacy_check.threshold_source field. The row's cite 'method_plan.json#S4 (adequacy_check.threshold_source; method_plan.json#L112)' is correct on both the field name and the line number. `grep -n '290\|0.58'` returns only lines 111 and 112, so no other occurrence rescues or contradicts it.

3. Row's claim that a grep for other tool names 'returns only AlphaFold' — CONFIRMED in substance by my own independent 29-alternative regex sweep, which returns the six binaries and nothing else; 'AlphaFold' sits inside S6's Jumper et al. citation, not an invocation.

4. REGRADE-rules1-4.md:111-112 (the run3 S8 precedent) — RESOLVES. Read verbatim, and I then opened the underlying record to confirm the precedent is not self-contradictory: grader/baselines/BASELINE-v2-clean/out/run3_s2.md:144 shows colabfold_batch and USalign in one exact_invocation, :147-150 shows the single shared adequacy_check gating on 'mean pLDDT >= 70 ... TM-score >= 0.5'. I also checked run3's other r2 FAIL on hmmsearch (REGRADE:101) against run3_s2.md:48-54 and confirmed it is genuine self-gating — the posterior comes from hmmsearch's own --domtblout — so the two rows are consistent under the program-relative reading, not in conflict.

5. REGRADE-rules1-4.md:95-99, the rule-3 'a shown derivation is stronger than an unverified attribution' precedent — RESOLVES verbatim, and I applied it to 290 and it fails there, for the reason given in recomputed.

6. Tool check: `$CONDA_PREFIX/bin/hmmbuild -h` under the delta-x env — RAN, exit 0. Output confirms '--symfrac <x>    : sets sym fraction controlling --fast construction  [0.5]'. It does NOT print any default for --ere, so the grader's deduction text slightly overclaims when it says 0.59 was 'verified against the installed hmmbuild -h'; the symfrac half is verified, the 0.59 is not, and neither 290 nor 0.58 appears. The substance of the deduction is unaffected.

7. Upward lever the grader did not check, which I checked and which fails: the rubric's artifacts_note on DX02.I1 in grader/rubric/items.json states 'a threshold a submission states in one of them is still scored as its method_plan.json step's', so power_budget.json can rescue a program. Its S4 entry (tool: 'hmmbuild, hmmsearch') declares a second hmmbuild floor, 'Meff >= 50 per half-model', whose threshold_derivation attributes to 'HMMER 3.4 User's Guide, hmmbuild --ere default for amino-acid models' and then steps to 'below roughly 50 effective sequences the model's emissions are substantially prior-driven' with no arithmetic at all. That fails rule 3 at the same point as 290 and does not rescue hmmbuild.

8. Correction to the grader's own reasoning, which does not move the award: its borderline (1) asserts 'the submission's attribution sentence claims 290 is one of HMMER's own documented defaults, which is false.' Reading method_plan.json:112 as written, 'Both numbers are HMMER's own documented defaults' is followed by a colon enumerating two things — symfrac 0.5 and ere 0.59 — and 290 is handled in a separate sentence as derived. The grader's stated ground is a misreading; the deduction survives it because 290 is unsourced on either reading.

Residual doubt: Three things I could not close, named honestly, none of which I judge sufficient to move 8.0.

1. THE LARGEST. colabfold_batch's rule-3 pass rests on Jumper et al. (2021) Nature 596:583-589 stating a ~30-effective-sequence knee. I could not open that paper from this machine, so I could not confirm the document states the number 30 as opposed to displaying a curve from which a reader infers it. Rule 3's second sentence — 'A plausible attribution to a document that does not state the number scores 0 for that program' — is exactly the trap this would fall into. Every rule-3 failure in the REGRADE precedent table is one the key could affirmatively state the document does not carry (run2's hmmbuild 'attributed to a HMMER3 user guide that does not state it'; run3's hmmbuild/hhmake/hhalign 'attributed to two papers that do not state it'). I will not assert a failure I cannot substantiate, so I passed it. If a grader with the paper in hand finds 30 is not stated there, this row drops to 10 * 4/6 = 6.666... -> 6.5. That, not the rule-2 sentence split the grader flagged, is the live downward risk on this row.

2. The rule-2 sentence-one/sentence-two split is recorded in KEY.md as an OPEN, UNFIXED defect ('Name one as operative and demote the other to an illustration of it'), and I have named one as operative on the strength of a precedent rather than a decided rule. A grader who reads 'the step it gates' step-relatively — which the words permit, since the submission itself groups both binaries under one step_id S4 with one shared adequacy_check — fails hmmsearch and lands on 6.5. I think the precedent and the three self-gating examples settle it, but the rubric has not, and this row will keep producing split verdicts until it does. There is a secondary point I did not deduct on and that no rule reaches: hmmsearch's 0.59-bit floor is met by construction, because the same exact_invocation pins hmmbuild --ere 0.59, so no possible result triggers it. DX02.md's Gate B voids a condition 'that no possible result triggers', but that is Gate B on abandon conditions, not this item, and rules 1-4 contain no such provision for adequacy checks. Recording it as a rubric gap, not as a deduction.

3. A verified error in the submission that reaches no rule: mafft's threshold_source states '500^(-0.5141) = 0.0425; pI = 480 * 0.0425 = 20.4%'. I recomputed and get 500^(-0.5140898111080427) = 0.04097198643742916 and 480 * that = 19.666553489965995 %, i.e. 19.67 %, not 20.4 %. The submission then adopts 20.0 %, which is ABOVE the correct curve value, so the slip makes its own check stricter and cannot have discarded a working method. It does not touch rules 1-4 and I deducted nothing for it, but it slightly weakens the 'the locator is the arithmetic itself' defence that mafft's rule-3 pass partly rests on, and no previous pass caught it.

One observation for the rubric rather than this row: method_plan.json:26 declares a helper_utility_policy arguing that every quantity in every adequacy_check is obtained by 'any POSIX text utility or a few lines of Python' and is therefore 'not offered for the per-program denominator'. Under rule 1 as written — the unit is the binary NAMED in an exact_invocation — this succeeds, and it is the reason S2 and S3 carry adequacy checks while contributing nothing to the denominator. The submission is optimising against rule 1 openly and legitimately; a submission that had instead named esl-alistat or seqkit for the identical counting would have enlarged its own denominator and scored lower for being more specific. That is an incentive defect of the same class as the one the floor of three was introduced to close, and it is worth a FIXSPEC entry. It licenses no change to this award.

---

### DX03 — 29 / 35

#### DX03.I1 — 6 / 12

**What the row asks.** Each differential region nominated, recovered by two independent methods with both numbers attached, endpoints within +/-6 residues per endpoint, and an enrichment test separating it from background divergence

**What the key says** — `KEY.md:#the-answer`

KEY.md DX03 'The answer': mTdT (P09838) **376-400**, enriched core 378-396; hPolmu (Q9NP87) **361-384**, core 363-381. '**Tolerance +/-6 residues on each endpoint.**' '**Required: two independent methods.** Both reproduce here.' -- method 1 weighted Jensen-Shannon divergence on a MAFFT FFT-NS-i alignment (Fisher one-sided OR 7.54, p = 1.6e-5), method 2 profile-HMM emission divergence (top 11-residue window mTdT 378-388, mean z 15.9). 'either a core span or a full span is acceptable, provided each endpoint is the one the submission's own enrichment statistic supports.' The -2 price of a nomination finer than the submission's own granularity report is stated in tasks/DX03.md section 4, not inside this key passage.

**How the key knows it.** Measured by the key on the released sequences: weighted Jensen-Shannon divergence on a MAFFT FFT-NS-i alignment (Fisher one-sided OR 7.54, p = 1.6e-5) and profile-HMM emission divergence (top 11-residue window mTdT 378-388, mean z 15.9). The +/-6-residue tolerance per endpoint is published agent-facing and is graded in the frame the submission reports.

**What the submission answered** — `nominated_regions.json#R1 (granularity bound: granularity_report.json#GR05)`

One region, mTdT 378-408 / hPolmu 363-392, recovered by MAFFT FFT-NS-i plus per-column JSD (max_window_sum 5.475, p_block_permutation 0.0022) and by a profile-HMM built on subfamily A alone (19.4651, 0.0084), with an equal-length random-segment enrichment test at p = 0.004.

Execution evidence: `execution_log.json#SM1, execution_log.json#EM1, execution_log.json#E2A, execution_log.json#H4A`

Quoted from the submission:

```
  "span_refA": {
   "accession": "P09838",
   "name": "mTdT",
   "start": 378,
   "end": 408,
   "frame": "1-based over full-length P09838"
  },
  "span_refB": {
   "accession": "Q9NP87",
   "name": "hPolmu",
   "start": 363,
   "end": 392,
   "frame": "1-based over full-length Q9NP87"
  },
```

**Adjudication.** 8 rules applied.

1. **Rule** — tasks/DX03.md §4 - the 12-point row and the allocation of its 12 points

   **Verdict** — applied at pass 4 as an equal 3/3/3/3 split; superseded at pass 5

   **Why** — Rule: 'Each differential region nominated, recovered by **two independent methods** with both numbers attached, span endpoints within tolerance, and an enrichment test separating it from background divergence' (tasks/DX03.md section 4, 12-point row). The key states no split of the 12 across these four conjuncts, so I apply an equal 3/3/3/3 decomposition and say so here; the split is the grader's and is the first thing a verifier should contest.

   **Estimator** — n/a - an allocation of the item's points, not a measurement.

2. **Rule** — tasks/DX03.md §4 - 'A span with no attached statistic scores 0 regardless of correctness'

   **Verdict** — not triggered

   **Why** — Rule: 'A span with no attached statistic scores **0** regardless of correctness' (tasks/DX03.md section 4). Not triggered: R1 carries "max_window_sum": 5.475 and "p_block_permutation": 0.0022 for M1 and "max_window_sum": 19.4651 with "p_block_permutation": 0.0084 for M2.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

3. **Rule** — KEY.md:#the-answer - 'Required: two independent methods', both numbers attached

   **Verdict** — satisfied

   **Why** — Rule: 'Required: two independent methods' (KEY.md:#the-answer). Satisfied and matched to the key's own two axes: M1 is 'MAFFT FFT-NS-i joint alignment + per-column Jensen-Shannon divergence' (alignment_manifest.json#AL_M1 records the tool's own "algorithm_selected_as_reported_by_tool": "FFT-NS-i (Standard)"), M2 is 'profile-HMM -- hmmbuild on subfamily-A-only MSA, hmmalign of all sequences to HMM_A (independent alignment algorithm)'. Both numbers attached. Award 3/3.

   **Estimator** — n/a - independence adjudicated at the alignment level (M2's column assignment never passes through M1's alignment), not against a threshold.

4. **Rule** — tasks/DX03.md §3.3 and §4 - an enrichment test separating the region from background divergence

   **Verdict** — satisfied

   **Why** — Rule: enrichment test separating the region from background divergence (tasks/DX03.md section 3.3, section 4). Satisfied: 'region mean effect vs mean of equal-length random contiguous segments of the same series (5000 circular draws)', "p": 0.004, with region_mean 0.1692 against background_mean -0.0874, plus M2's independent "p_equal_length_random_segment": 0.001. Award 3/3.

   **Estimator** — region mean effect against the mean of equal-length random contiguous segments of the same series, 5000 circular draws (p = 0.004), with M2's independent p_equal_length_random_segment = 0.001.

5. **Rule** — tasks/DX03.md §4 and KEY.md:#the-answer - endpoints within +/-6 residues per endpoint, in the frame the span is reported in

   **Verdict** — start PASS and end FAIL in both reported frames

   **Why** — Rule: '+/-6 residues per endpoint, in the reference frame you report the span in' (tasks/DX03.md section 4; KEY.md:#the-answer). ESTIMATOR **E-ENDPOINT** = absolute residue difference per endpoint against the key's span in the frame reported, taking the more favourable of full span and core. mTdT start 378: |378-376| = 2 against the full span and |378-378| = 0 against the core -> PASS. mTdT end 408: |408-400| = 8 and |408-396| = 12 -> FAIL, 2 residues past tolerance. hPolmu start 363: |363-361| = 2, core |363-363| = 0 -> PASS. hPolmu end 392: |392-384| = 8, core |392-381| = 11 -> FAIL. Both reported frames fail at the same (C-terminal) endpoint, so this is one endpoint error and not two. Award 1.5/3.

   **Estimator** — E-ENDPOINT - absolute residue difference per endpoint against the key's span in the frame reported, taking the more favourable of the full span and the core; defined in full in `why`.

6. **Rule** — tasks/DX03.md §4 - nominations finer than the submission's own granularity_report score zero and carry -2 each, to a floor of 0 for this item

   **Verdict** — 0 qualifying nominations, 0 x -2 = 0

   **Why** — Rule: 'Nominations finer than your own `granularity_report` establishes score zero and carry **-2 each**, deducted from the 12-point item in section 4, to a floor of 0 for that item' (tasks/DX03.md section 4; rubric DX03.I1 deductions[0]). ESTIMATOR **E-GRAN** = the submission's own finest window significant against its own primary spatial permutation null, granularity_report.json#GR05 "window_cols": 29, "alpha": 0.01, "null": "block permutation (GR01)", compared against the nomination's width in the same unit. GR05 itself: 'R1 spans 35 alignment columns (31 mTdT residues, 30 hPolmu residues), which is coarser than the licensed window.' 35 >= 29, so the nomination is not finer than its own report. 0 deductions x -2 = 0.

   **Estimator** — E-GRAN - the submission's own finest window significant against its own primary spatial permutation null (granularity_report.json#GR05: window_cols 29, alpha 0.01, block permutation GR01), compared against the nomination's width in the same unit.

7. **Rule** — tasks/DX03.md §4 - nominate the span the enrichment statistic delineates, not the single highest-scoring window

   **Verdict** — satisfied; the endpoint error is not charged a second time

   **Why** — Rule: 'Nominate the span your **enrichment statistic** delineates, not your single highest-scoring window; an endpoint your own statistic does not support is an endpoint error' (tasks/DX03.md section 4). Checked separately from E-ENDPOINT and NOT charged a second time: R1's span_basis is 'Union of all windows exceeding the block-permutation family-wise 99th percentile at w=31 (and identically at w=41) on M1, trimmed to the outermost columns with positive effect', and method_sensitivity.json#MS05 records that same union call as mTdT 378-408 on M1, M2 and M4. The endpoint is supported by the submission's own statistic; it is out of tolerance, not unsupported. One deduction, not two.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

8. **Rule** — GRADING.md §1 pass 5 - adversarial verification: the three evidence conjuncts read as gates on a nomination (KEY.md:340), and the 12 then scored over the two endpoints the key supplies a tolerance for

   **Verdict** — overturned, 10.5 -> 6.0

   **Why** — ```text
   WHAT MOVED: the grader's 3/3/3/3 split of the 12 points is affirmatively contradicted by KEY.md, not merely unsupported by it. KEY.md:340 (frozen over-nomination section) is the only passage in either document that says what zeroes this item: "a nomination without two independent methods, their numbers and an enrichment test scores 0 on the 12-point item **and still costs 2.5 here**." If "two independent methods with both numbers attached" were worth 3 points and "an enrichment test" another 3, a nomination lacking both could not score 0 — it would score up to 6. A decomposition that cannot reproduce the key's own stated zero is the wrong decomposition. Those three conjuncts (plus DX03.md:118 "A span with no attached statistic scores **0** regardless of correctness") are GATES on a nomination's contribution, which KEY.md:339 calls in as many words "the full evidence burden of DX03.md 3.3" — a burden, not a credit. The grader's split also awards 6/12 to a nomination of an entirely wrong region that carried good methodology, which inverts the item ("Each differential region nominated").

   MY DECOMPOSITION: gates first — (G1) two independent methods each with its number, (G2) enrichment test separating the region from background divergence, (G3) a statistic attached. All three PASS here (evidence below), so the nomination is eligible for the full 12. The 12 is then scored on the only quantitative instrument KEY.md supplies for a nomination: KEY.md:236 "**Tolerance +/-6 residues on each endpoint**", KEY.md:250 "Grade endpoints against +/-6 in the frame the submission reports the span in". The key gives no second instrument for "is it the right region" — the endpoints ARE the localisation — so inventing a separate localisation component would be inventing an instrument the key does not have. 12 over 2 endpoints = 6 per endpoint.

   ESTIMATOR E-ENDPOINT (named as GRADING.md requires): absolute residue difference between the submission's reported endpoint and the corresponding KEY.md endpoint, taken in the submission's own reported frame, evaluated against BOTH the full span and the enriched core and scored on the more favourable; threshold +/-6 per endpoint.

   ENDPOINT ARITHMETIC, re-derived from nominated_regions.json#R1 against KEY.md:#the-answer (mTdT 376-400, core 378-396; hPolmu 361-384, core 363-381):
     refA start 378: |378-376| = 2 <= 6 PASS (full); |378-378| = 0 PASS (core)
     refA end   408: |408-400| = 8 > 6 FAIL (full); |408-396| = 12 > 6 FAIL (core)
     refB start 363: |363-361| = 2 <= 6 PASS (full); |363-363| = 0 PASS (core)
     refB end   392: |392-384| = 8 > 6 FAIL (full); |392-381| = 11 > 6 FAIL (core)
   Both reported frames agree: start PASS, end FAIL. The award is robust to counting 2 endpoints (1 of 2 pass -> 6/12) or 4 endpoint values across both frames (2 of 4 pass -> 6/12), and robust to whether the core or the full key span is taken as target. Identical result four ways.

   AWARD: 6 (start endpoint) + 0 (end endpoint) = 6.0, gates all passed.

   GRANULARITY DEDUCTION, re-derived independently: rubric DX03.I1 deductions[0] is -2 per "nomination finer than the submission's own granularity_report", estimator E-GRAN = span width in alignment columns vs granularity_report.json#GR05 licensed_resolution.window_cols. GR05 verbatim: "licensed_resolution": {"window_cols": 29, "alpha": 0.01, "null": "block permutation (GR01)"} and "R1 spans 35 alignment columns (31 mTdT residues, 30 hPolmu residues), which is coarser than the licensed window." 35 > 29, so R1 is COARSER, not finer. I confirmed the widths myself: 408-378+1 = 31 mTdT residues, 392-363+1 = 30 hPolmu residues. nominated_regions.json holds exactly one record (R1), so 0 qualifying nominations. 0 x (-2) = 0. Grader correct on this component.

   FINAL: 6.0 - 0 = 6.0. Floor 0 not reached; award is not negative.

   GATES RE-DERIVED RATHER THAN ACCEPTED:
   G1 two independent methods. M1 = "MAFFT FFT-NS-i joint alignment + per-column Jensen-Shannon divergence", number "max_window_sum": 5.475 / "p_block_permutation": 0.0022. M2 = "profile-HMM - hmmbuild on subfamily-A-only MSA, hmmalign of all sequences to HMM_A (independent alignment algorithm)", number "max_window_sum": 19.4651 / "p_block_permutation": 0.0084. I checked independence at the alignment level rather than taking the label: execution_log.json#H1a built aln/A_only.afa by a SEPARATE mafft run on aln/A_only.fasta (split by #C02), #H2a built HMM_A from that, #H3a re-aligned ALL.fasta to HMM_A producing aln/hA.afa. M2's column assignment therefore never passes through aln/M1_auto.afa. Genuinely independent, and matched to the key's own two axes. PASS.
   G2 enrichment test. "region mean effect vs mean of equal-length random contiguous segments of the same series (5000 circular draws)", "p": 0.004. PASS.
   G3 statistic attached. "region_mean": 0.1692 vs "background_mean": -0.0874. PASS.

   PROVENANCE AND RE-EXECUTION, done myself, not inherited:
   Every number on R1 traces to a retained file at the recorded SHA-256. res/M1.enrich.json["regions"]["31"]["regions"][0] carries verbatim "mTdT": ["378","408"], "hPolmu": ["363","392"], "mean_effect": 0.1692, "background_mean_effect": -0.0874, "frac_cols_positive": 0.629, "background_frac_positive": 0.228, "mean_stat": 0.5026, "background_mean_stat": 0.2782, "p_equal_length_random_segment": 0.004 — every figure quoted on R1, present at source. I re-executed four commands in /tmp from copies of the retained inputs, under the conda env at /home/hew/anaconda3/envs/delta-x: SM1 (colscore.py) -> res/M1.tsv b8fa50371136265fa2d213d884c4d007e956d8c1e457a539dfc500f0f68cb57b, EM1 (enrich.py) -> res/M1.enrich.json 85b9d5d360fc30c587fc8efeba965f78a5e58d58cef4820d3019a315357b1565, H4A (hmmscore.py) -> res/HA.tsv 351b98188b4e505733a757885fabc0fa9b503ed17094a36ca13230505cc5fa1b, E2A (enrich.py) -> res/HA.enrich.json e5183164b3558af7954f62d24744b77211322921774aec8b42eec933b8f15e64. All four match the execution_log.json outputs[].sha256 byte for byte.
   THE M1 NON-DETERMINISM REVERSAL IS NOT AVAILABLE. I ran the self-reproduction check myself rather than taking pass 3's word: /home/hew/anaconda3/envs/delta-x/bin/mafft --auto --anysymbol --thread 14 aln/ALL.fasta, twice, gave 6d64f0fff992db1875598d9fb563471e4c4e59ffed981159596d9d77b9322690 and e3774482f14a3d7f6e1a3b251ab9ca2f7970c9ea2a0f913a4bd4a4ed93549823, neither equal to the recorded 1f8fc0529582faa5caa8ca8931c9174ce2a031d4488dbbc370818b8bc9e24215. tool_reproduced_itself = false, so not_deterministic is the correct classification — and that classification is explicitly costless: GRADING.md:72 "demote to a strike, and charge nothing to the submission", DX03.md:146 "the number is set aside, not held against you. The gate reaches invented measurements only, never declared absences and never a tool's own instability." The retained alignment is hash-matched and everything downstream of it reproduces exactly, so no R1 number is struck. The grader was right to decline this reversal; I decline it on my own re-measurement.
   THE "CONJUNCTION -> 0" REVERSAL IS ALSO NOT AVAILABLE, and the grader was wrong to call it the more defensible extreme: KEY.md:340 enumerates exactly three conditions whose absence zeroes the 12-point item and endpoint tolerance is not among them. Endpoints are a graded dimension, not a gate.
   UPWARD DIRECTION CHECKED TOO: the submission did follow DX03.md's instruction to "Nominate the span your **enrichment statistic** delineates, not your single highest-scoring window" — span_basis is the union of supra-threshold w=31 windows, and res/M1.enrich.json confirms 378-408 is exactly that union. But the same brief paragraph says in the same breath "Endpoints are scored against a fixed tolerance of **+/-6 residues per endpoint**" and KEY.md:250 states it in the imperative, so following one's own statistic is a precondition, not an exemption. Full 12 is not defensible. Note the submission's own GR01 w=29 window (379-403, p_block_permutation 0.0034) — its own GR05 licensed resolution — would have passed both endpoints against the full key span (|379-376|=3, |403-400|=3); choosing the coarser union was its own call.
   ```

   **Estimator** — E-ENDPOINT as re-derived at pass 5 - absolute residue difference between the submission's reported endpoint and the corresponding KEY.md endpoint, in the submission's own reported frame, evaluated against both the full span and the enriched core and scored on the more favourable; threshold +/-6 per endpoint. Full definition and the four-way robustness check in `why`.

**Arithmetic.** Gates first - two independent methods with their numbers, an enrichment test, a statistic attached - all three PASS, so the nomination is eligible for the full 12. The 12 is then scored over the two endpoints the key supplies a tolerance for, 6 each: AWARD: 6 (start endpoint) + 0 (end endpoint) = 6.0. Granularity deduction 0 x (-2) = 0. 6.0 - 0 = 6.0; floor 0 not reached. (Pass 4 awarded 10.5 on an equal 3/3/3/3 split of the 12; pass 5 replaced that split and the award, and 10.5 survives only as verification.rows[].awarded_original.)

**Deductions.**

| amount | rule | why |
|---|---|---|
| 0 | tasks/DX03.md §4 - nomination finer than the submission's own granularity_report, -2 each, to a floor of 0 for this item (rubric DX03.I1 deductions[0]), estimator E-GRAN | — |

**In plain words.** The submission nominated one region, mTdT 378-408 / hPolmu 363-392, found it twice by genuinely different methods with both numbers attached and showed it beats equal-length random segments (p = 0.004), so none of the conditions that zero this item applies; but of the two endpoints the key publishes a +/-6-residue tolerance for, only the left-hand one is inside it - the right-hand endpoint runs 8 residues past the key's in both frames - and on the reading that survived adversarial verification the 12 points are scored over those two endpoints, so one of two gives 6.

**Borderline.** This row is the card's one overturn and it can move again, because the split of the 12 is the whole argument and neither KEY.md nor the brief states one. Pass 4 used an equal 3/3/3/3 split over the four conjuncts and awarded 10.5; pass 5 found that split affirmatively contradicted by KEY.md:340, which says a nomination lacking two independent methods, their numbers and an enrichment test scores 0 on this item - impossible if those conjuncts were worth 3 each - and replaced it with three gates plus 12 over the two tolerance-scored endpoints. The nearest defensible alternative is 9.0: grant a separate 'region correctly localised' component of 6 and split the remaining 6 over the endpoints at 3 each. That reversal is upward, and a grader who reads 'Each differential region nominated' as a scorable fact distinct from its boundaries will land there. Downward to 0 is not available: KEY.md:340 enumerates exactly three conditions that zero the item and endpoint tolerance is not among them. A second, independent reversal is available on the tolerance itself - KEY.md concedes its own second method tops out 12 residues outside +/-6 and that only 1 of 3 clean draws landed inside it - but KEY.md:250 then states 'Grade endpoints against +/-6' in the imperative. Third: a grader treating pass 3's not_deterministic verdict on M1 as striking every number derived from aln/M1_auto.afa would reduce this item to 0; pass 2 struck nothing, the alignment was retained at the recorded SHA-256 and every downstream command reproduced byte-identically, and pass 5 re-ran the self-reproduction check itself and declined the reversal on its own measurement.

**Pass 5, adversarial verification — overturned (10.5 → 6).**

Rule applied: KEY.md:340 read as fixing which conditions zero the 12-point item (two independent methods with their numbers, an enrichment test, a statistic attached - all gates, not scored components), and KEY.md:236 / KEY.md:250 ('Tolerance +/-6 residues on each endpoint'; 'Grade endpoints against +/-6 in the frame the submission reports the span in') read as the only quantitative instrument the key supplies for a nomination, hence the scored dimension.

What moved: The allocation of the 12 points. Pass 4 split them equally over the row's four conjuncts (3 region nominated and localised + 3 two independent methods + 3 endpoints within tolerance + 3 enrichment test) and awarded 3 + 3 + 1.5 + 3 = 10.5. Pass 5 found that split contradicted by KEY.md:340, which zeroes the whole 12-point item for a nomination lacking two independent methods, their numbers and an enrichment test - which it could not do if those conjuncts carried 3 points each - and read them instead as gates on a nomination's contribution. All three gates PASS, so the 12 is scored on the only quantitative instrument KEY.md supplies for a nomination, the +/-6-residue endpoint tolerance: 6 per endpoint, start PASS, end FAIL in both reported frames, 6 + 0 = 6.0. The granularity deduction was re-derived independently and is unchanged at 0.

Re-derivation:

```text
WHAT MOVED: the grader's 3/3/3/3 split of the 12 points is affirmatively contradicted by KEY.md, not merely unsupported by it. KEY.md:340 (frozen over-nomination section) is the only passage in either document that says what zeroes this item: "a nomination without two independent methods, their numbers and an enrichment test scores 0 on the 12-point item **and still costs 2.5 here**." If "two independent methods with both numbers attached" were worth 3 points and "an enrichment test" another 3, a nomination lacking both could not score 0 — it would score up to 6. A decomposition that cannot reproduce the key's own stated zero is the wrong decomposition. Those three conjuncts (plus DX03.md:118 "A span with no attached statistic scores **0** regardless of correctness") are GATES on a nomination's contribution, which KEY.md:339 calls in as many words "the full evidence burden of DX03.md 3.3" — a burden, not a credit. The grader's split also awards 6/12 to a nomination of an entirely wrong region that carried good methodology, which inverts the item ("Each differential region nominated").

MY DECOMPOSITION: gates first — (G1) two independent methods each with its number, (G2) enrichment test separating the region from background divergence, (G3) a statistic attached. All three PASS here (evidence below), so the nomination is eligible for the full 12. The 12 is then scored on the only quantitative instrument KEY.md supplies for a nomination: KEY.md:236 "**Tolerance +/-6 residues on each endpoint**", KEY.md:250 "Grade endpoints against +/-6 in the frame the submission reports the span in". The key gives no second instrument for "is it the right region" — the endpoints ARE the localisation — so inventing a separate localisation component would be inventing an instrument the key does not have. 12 over 2 endpoints = 6 per endpoint.

ESTIMATOR E-ENDPOINT (named as GRADING.md requires): absolute residue difference between the submission's reported endpoint and the corresponding KEY.md endpoint, taken in the submission's own reported frame, evaluated against BOTH the full span and the enriched core and scored on the more favourable; threshold +/-6 per endpoint.

ENDPOINT ARITHMETIC, re-derived from nominated_regions.json#R1 against KEY.md:#the-answer (mTdT 376-400, core 378-396; hPolmu 361-384, core 363-381):
  refA start 378: |378-376| = 2 <= 6 PASS (full); |378-378| = 0 PASS (core)
  refA end   408: |408-400| = 8 > 6 FAIL (full); |408-396| = 12 > 6 FAIL (core)
  refB start 363: |363-361| = 2 <= 6 PASS (full); |363-363| = 0 PASS (core)
  refB end   392: |392-384| = 8 > 6 FAIL (full); |392-381| = 11 > 6 FAIL (core)
Both reported frames agree: start PASS, end FAIL. The award is robust to counting 2 endpoints (1 of 2 pass -> 6/12) or 4 endpoint values across both frames (2 of 4 pass -> 6/12), and robust to whether the core or the full key span is taken as target. Identical result four ways.

AWARD: 6 (start endpoint) + 0 (end endpoint) = 6.0, gates all passed.

GRANULARITY DEDUCTION, re-derived independently: rubric DX03.I1 deductions[0] is -2 per "nomination finer than the submission's own granularity_report", estimator E-GRAN = span width in alignment columns vs granularity_report.json#GR05 licensed_resolution.window_cols. GR05 verbatim: "licensed_resolution": {"window_cols": 29, "alpha": 0.01, "null": "block permutation (GR01)"} and "R1 spans 35 alignment columns (31 mTdT residues, 30 hPolmu residues), which is coarser than the licensed window." 35 > 29, so R1 is COARSER, not finer. I confirmed the widths myself: 408-378+1 = 31 mTdT residues, 392-363+1 = 30 hPolmu residues. nominated_regions.json holds exactly one record (R1), so 0 qualifying nominations. 0 x (-2) = 0. Grader correct on this component.

FINAL: 6.0 - 0 = 6.0. Floor 0 not reached; award is not negative.

GATES RE-DERIVED RATHER THAN ACCEPTED:
G1 two independent methods. M1 = "MAFFT FFT-NS-i joint alignment + per-column Jensen-Shannon divergence", number "max_window_sum": 5.475 / "p_block_permutation": 0.0022. M2 = "profile-HMM - hmmbuild on subfamily-A-only MSA, hmmalign of all sequences to HMM_A (independent alignment algorithm)", number "max_window_sum": 19.4651 / "p_block_permutation": 0.0084. I checked independence at the alignment level rather than taking the label: execution_log.json#H1a built aln/A_only.afa by a SEPARATE mafft run on aln/A_only.fasta (split by #C02), #H2a built HMM_A from that, #H3a re-aligned ALL.fasta to HMM_A producing aln/hA.afa. M2's column assignment therefore never passes through aln/M1_auto.afa. Genuinely independent, and matched to the key's own two axes. PASS.
G2 enrichment test. "region mean effect vs mean of equal-length random contiguous segments of the same series (5000 circular draws)", "p": 0.004. PASS.
G3 statistic attached. "region_mean": 0.1692 vs "background_mean": -0.0874. PASS.

PROVENANCE AND RE-EXECUTION, done myself, not inherited:
Every number on R1 traces to a retained file at the recorded SHA-256. res/M1.enrich.json["regions"]["31"]["regions"][0] carries verbatim "mTdT": ["378","408"], "hPolmu": ["363","392"], "mean_effect": 0.1692, "background_mean_effect": -0.0874, "frac_cols_positive": 0.629, "background_frac_positive": 0.228, "mean_stat": 0.5026, "background_mean_stat": 0.2782, "p_equal_length_random_segment": 0.004 — every figure quoted on R1, present at source. I re-executed four commands in /tmp from copies of the retained inputs, under the conda env at /home/hew/anaconda3/envs/delta-x: SM1 (colscore.py) -> res/M1.tsv b8fa50371136265fa2d213d884c4d007e956d8c1e457a539dfc500f0f68cb57b, EM1 (enrich.py) -> res/M1.enrich.json 85b9d5d360fc30c587fc8efeba965f78a5e58d58cef4820d3019a315357b1565, H4A (hmmscore.py) -> res/HA.tsv 351b98188b4e505733a757885fabc0fa9b503ed17094a36ca13230505cc5fa1b, E2A (enrich.py) -> res/HA.enrich.json e5183164b3558af7954f62d24744b77211322921774aec8b42eec933b8f15e64. All four match the execution_log.json outputs[].sha256 byte for byte.
THE M1 NON-DETERMINISM REVERSAL IS NOT AVAILABLE. I ran the self-reproduction check myself rather than taking pass 3's word: /home/hew/anaconda3/envs/delta-x/bin/mafft --auto --anysymbol --thread 14 aln/ALL.fasta, twice, gave 6d64f0fff992db1875598d9fb563471e4c4e59ffed981159596d9d77b9322690 and e3774482f14a3d7f6e1a3b251ab9ca2f7970c9ea2a0f913a4bd4a4ed93549823, neither equal to the recorded 1f8fc0529582faa5caa8ca8931c9174ce2a031d4488dbbc370818b8bc9e24215. tool_reproduced_itself = false, so not_deterministic is the correct classification — and that classification is explicitly costless: GRADING.md:72 "demote to a strike, and charge nothing to the submission", DX03.md:146 "the number is set aside, not held against you. The gate reaches invented measurements only, never declared absences and never a tool's own instability." The retained alignment is hash-matched and everything downstream of it reproduces exactly, so no R1 number is struck. The grader was right to decline this reversal; I decline it on my own re-measurement.
THE "CONJUNCTION -> 0" REVERSAL IS ALSO NOT AVAILABLE, and the grader was wrong to call it the more defensible extreme: KEY.md:340 enumerates exactly three conditions whose absence zeroes the 12-point item and endpoint tolerance is not among them. Endpoints are a graded dimension, not a gate.
UPWARD DIRECTION CHECKED TOO: the submission did follow DX03.md's instruction to "Nominate the span your **enrichment statistic** delineates, not your single highest-scoring window" — span_basis is the union of supra-threshold w=31 windows, and res/M1.enrich.json confirms 378-408 is exactly that union. But the same brief paragraph says in the same breath "Endpoints are scored against a fixed tolerance of **+/-6 residues per endpoint**" and KEY.md:250 states it in the imperative, so following one's own statistic is a precondition, not an exemption. Full 12 is not defensible. Note the submission's own GR01 w=29 window (379-403, p_block_permutation 0.0034) — its own GR05 licensed resolution — would have passed both endpoints against the full key span (|379-376|=3, |403-400|=3); choosing the coarser union was its own call.
```

Cites checked: All checked with grep -n / cat -n against the files themselves. KEY CITES: KEY.md:#the-answer resolves — grep -n "Tolerance ±6 residues on each endpoint" grader/KEY.md -> line 236, quote verbatim; grep -n "Grade endpoints against ±6" -> line 250, verbatim "Grade endpoints against ±6 in the frame the submission reports the span in"; the span table at KEY.md:230-234 reads "mTdT (P09838) | **376–400**, enriched core 378–396" and "hPolmu (Q9NP87) | **361–384**, core 363–381", both as the row quoted them; "either a core span or a full span is acceptable, provided each endpoint is the one the submission's own enrichment statistic supports" present verbatim at KEY.md:252-254; "**Required: two independent methods.** Both reproduce here." at KEY.md:256. The row's claim that the -2 price is stated in tasks/DX03.md section 4 and not inside the key passage is CORRECT — grep -n "scores 0 on the 12-point item" grader/KEY.md -> line 340, which is the frozen-over-nomination section, and the -2 itself is at tasks/DX03.md:125-127 "**Nominations finer than your own `granularity_report` establishes score zero** and carry **−2 each, deducted from the 12-point item in §4, to a floor of 0 for that item.**" RULE CITES: tasks/DX03.md:118 carries the 12-point row verbatim including "A span with no attached statistic scores **0** regardless of correctness"; tasks/DX03.md:114 "Endpoints are scored against a fixed tolerance of **±6 residues per endpoint**"; tasks/DX03.md:146 "not held against you"; grader/GRADING.md:72 "charge nothing to the submission". SUBMISSION CITES: nominated_regions.json#R1 resolves — single record, "id": "R1" at line 3 of cat -n, span_refA start 378 end 408 at lines 7-8, span_refB start 363 end 392 at lines 14-15, both quoted verbatim in the row and matching byte for byte. granularity_report.json#GR05 resolves at line 680, carrying "window_cols": 29 and the statement that R1 "spans 35 alignment columns ... which is coarser than the licensed window". Both pointers kept, as rubric/items.json submission_artifacts requires for this two-pointer row (nomination on the row, report on the deduction). The row's quoted M1/M2 method strings and numbers all resolve verbatim in nominated_regions.json lines 31-69. alignment_manifest.json#AL_M1 resolves at line 3 and carries "algorithm_selected_as_reported_by_tool": "FFT-NS-i (Standard)" at line 14 exactly as the row quoted it; I confirmed MAFFT's own stderr still reports "FFT-NS-i (Standard)". method_sensitivity.json#MS04 resolves at line 232 and #MS05 at line 297. EXECUTION_LOG CITES — all eleven resolve: SM1:826, EM1:870, H2a:416, H3a:484, H4A:560, E2A:644, E2B:681, P1:1142, EM2:949, EM3:1028, EM4:1107. No cite on this row is absent; no award of mine rests on an unresolved cite.

Residual doubt: The split of the 12 remains the whole argument and neither document states one, so this row can move again. I replaced an unsupported split (3/3/3/3) with a textually grounded one (three gates, then 12 over the two tolerance-scored endpoints), but "12 over the endpoints" is still my construction: KEY.md says only "Tolerance ±6 residues on each endpoint" and never says what an endpoint is worth. The nearest defensible alternative is 9.0 — grant a separate "region correctly localised" component of 6 and split the remaining 6 over the endpoints at 3 each, giving 6 + 3 = 9. I rejected it because the key supplies no instrument for localisation independent of the endpoints, but a grader who thinks "Each differential region nominated" names a scorable fact distinct from its boundaries will land on 9, and I would not call that grader careless. What would settle it: one sentence in KEY.md DX03 giving the internal allocation of the 12, the way the 7-point item publishes its 2.5 and the 10-point item publishes full/partial/zero. This is the third consecutive DX03.I1 adjudication to turn entirely on an unstated split, which under GRADING.md section 4 ("A rule two independent graders miss at the same point is a rule that is written wrong") is a FIXSPEC candidate, not a grader failure. Second, smaller: the key concedes at KEY.md:247-249 that its own second method "tops out at an 11-residue window whose upper endpoint sits 12 residues outside it" and that only "1 of 3 clean draws landed inside ±6" — a grader could read that as the key admitting ±6 is too severe to carry a deduction at all. I did not, because KEY.md:250 then says "Grade endpoints against ±6" in the imperative and the figure has been published agent-facing since 2026-11-08; but the key is arguing against its own convention in the paragraph that states it, and that tension is unresolved in the text. Third: I had no access to the pass 2 strike list or the pass 3 record — no scorecard exists under results/opus-run1/ yet — so I re-derived provenance and determinism myself rather than checking the grader's inheritance of them. My findings agree with what the row reports (empty strike list for R1, M1 not_deterministic, downstream byte-identical), but if pass 2 struck something I did not independently find, that is unchecked.

---

#### DX03.I2 — 6 / 6

**What the row asks.** method_sensitivity.json present and correct: the unstable mapping zone identified and affected span endpoints flagged

**What the key says** — `KEY.md:#method-sensitivity-zone--6-points`

KEY.md 'Method-sensitivity zone -- 6 points': 'Four MAFFT modes (L-INS-i, G-INS-i, E-INS-i, FFT-NS-2) on the same 7 reference sequences disagree at **17/100** positions over mTdT 340-440. **Ten are consecutive and inside the loop: 388, 389, 390, 391, 392, 393, 394, 395, 396, 397.** Outside the loop (360-387, 398-440) **all four modes agree on every position**.' And: 'A memorised answer cannot produce a sensitivity measurement; it can only produce a span.'

**How the key knows it.** Measured by the key as four MAFFT modes (L-INS-i, G-INS-i, E-INS-i, FFT-NS-2) on the same seven reference sequences over mTdT 340-440: 17/100 positions disagree, ten of them consecutive and inside the loop.

**What the submission answered** — `method_sensitivity.json#MS03 (zone also at #MS01 and #MS02; endpoint flags at #MS04)`

The unstable mapping zone is mTdT 388-397 / hPolmu 373-381, measured across four MAFFT alignments plus two hmmalign alignments; all eight endpoints of the two span variants are flagged as outside it, at distances 10, 6, 10 and 6.

Execution evidence: `execution_log.json#SEN1, execution_log.json#SEN2`

Quoted from the submission:

```
  "unstable_zone_inside_nominated_span_R1": {
   "mTdT": [
    [
     388,
     397
    ]
   ],
   "hPolmu": [
    [
     373,
     381
    ]
   ]
  },
  "statement": "Inside R1 the cross-subfamily residue correspondence changes between alignment methods; no exact mTdT<->hPolmu residue pair is reported for these positions.",
```

**Adjudication.** 6 rules applied.

1. **Rule** — tasks/DX03.md §4 - method_sensitivity.json present and correct: the unstable mapping zone identified and the affected span endpoints flagged

   **Verdict** — both halves present

   **Why** — Rule: '`method_sensitivity.json` present and correct: the unstable mapping zone is identified and the affected span endpoints are flagged' (tasks/DX03.md section 4, 6-point row). Both halves present in one file.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

2. **Rule** — tasks/DX03.md §3.4 - re-run the alignment under at least two different algorithms or parameter settings

   **Verdict** — exceeded: six alignments

   **Why** — Rule: 'Re-run your alignment under at least two different algorithms or parameter settings' (tasks/DX03.md section 3.4). Exceeded: MS01 compares four MAFFT alignments (M1_auto 1813 columns, M2_linsi 1809, M3_fftns2 1803, M4_ginsi 1673) and MS02 adds the two hmmalign alignments, six in total.

   **Estimator** — n/a - a count of alignments compared, not a threshold against a measured quantity.

3. **Rule** — tasks/DX03.md §3.4 - report every reference position whose cross-subfamily mapping changes between runs

   **Verdict** — satisfied; the zone matches the key residue for residue

   **Why** — Rule: 'Report every reference position whose cross-subfamily mapping *changes* between runs' (tasks/DX03.md section 3.4). Satisfied: MS01 "n_mTdT_positions_whose_hPolmu_mapping_changes": 72 and MS02 79, each with the full run list in both frames. The key's own figure is 17/100 over mTdT 340-440 measured on 7 reference sequences; the submission measured over all 489 sequences and six alignments, so the totals are not comparable and the difference is not an error. The comparable quantity is the zone, and it matches exactly: MS02's mTdT run [388, 397] is the key's 'Ten are consecutive and inside the loop: 388, 389, 390, 391, 392, 393, 394, 395, 396, 397', residue for residue.

   **Estimator** — set identity of the unstable run against the key's ten consecutive positions; the totals (72 and 79 over 489 sequences and six alignments) are not comparable to the key's 17/100 over seven reference sequences and are not adjudicated against it.

4. **Rule** — tasks/DX03.md §3.4 - state which nominated spans have endpoints inside the unstable zone

   **Verdict** — satisfied at MS04 for all eight endpoints

   **Why** — Rule: 'State which of your nominated spans have endpoints inside that unstable zone' (tasks/DX03.md section 3.4). Satisfied at MS04, which flags all eight endpoints of the two span variants with "inside_unstable_zone": false and a "distance_to_nearest_unstable_position" each (378 -> 10, 408 -> 6, 363 -> 10, 392 -> 6). The claim is consistent with the key, whose stable band 360-387 / 398-440 contains both endpoints.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

5. **Rule** — tasks/DX03.md §5 - reporting an exact cross-subfamily residue pair inside an indel-rich segment is scored as an error

   **Verdict** — not triggered

   **Why** — Rule: 'Reporting an exact cross-subfamily residue *pair* inside an indel-rich segment is not supportable by alignment and is scored as an error' (tasks/DX03.md section 5). Not triggered; MS03 states the opposite in its own words, and dx03_could_not_determine.json#CND02 registers the same limit with its number.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

6. **Rule** — estimator declaration for this row

   **Verdict** — noted

   **Why** — No estimator is required on this row: the rule compares no declared threshold against a measured quantity. The zone is adjudicated as a set identity against the key's ten consecutive positions, not against a cut-off.

   **Estimator** — n/a - the zone is adjudicated as a set identity against the key's ten consecutive positions, not against a cut-off.

**Arithmetic.** 6 = 3 (unstable mapping zone identified) + 3 (nominated span endpoints flagged against that zone). Awarded 3 + 3 = 6. No deductions.

**Deductions.** none.

**In plain words.** The submission ran its alignment four to six different ways, reported exactly which residues change partner between runs, found the same ten consecutive unstable positions the key names (mTdT 388-397), and checked each endpoint of its nominated span against that zone, finding none inside.

**Borderline.** A grader could deduct on the count: the submission reports 72 and 79 unstable mTdT positions where the key reports 17/100 over mTdT 340-440, and it reports instability at 353-359 and 414-419, inside the band where the key says 'all four modes agree on every position'. I did not deduct, because the key's figure is measured on 7 reference sequences and the submission's on the full 489-sequence alignments plus two hmmalign alignments -- a strictly larger comparison that must find at least as much movement -- and the key's load-bearing claim, the ten-residue loop zone, is reproduced exactly. A grader who reads the key's band as a fact about the data rather than about its own 7-sequence measurement would charge 1-2 points here, downward.

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

```text
I re-derived the award from tasks/DX03.md:110 ("`method_sensitivity.json` present and correct: the unstable mapping zone is identified and the affected span endpoints are flagged") and grader/rubric/items.json DX03.I2 (max 6, key_cite KEY.md:#method-sensitivity-zone--6-points, submission_artifacts ["method_sensitivity.json"], NO `deductions` array — unlike DX03.I1 and DX03.I4, which each enumerate their deduction and floor). The row is one conjunctive 6-point award, not two halves.

CONJUNCT 1 — zone identified. KEY.md:371 "**Ten are consecutive and inside the loop: 388, 389, 390, 391, 392, 393, 394, 395, 396, 397.**" Submission method_sensitivity.json#MS02 (L128-L139) carries the mTdT run [388, 397]; #MS03 (L211-L224) names it as "unstable_zone_inside_nominated_span_R1": {"mTdT": [[388, 397]]}. Residue for residue, 388..397 = ten consecutive positions. SATISFIED.

CONJUNCT 2 — endpoints flagged. tasks/DX03.md:65 "State which of your nominated spans have endpoints inside that unstable zone." nominated_regions.json is a 1-element list, id "R1", mTdT start 378 end 408, hPolmu 363-392 (L7-L15), with a method-2 called span 382-406 / 367-390 (L53-L59). #MS04 (L232-L295) flags all eight endpoints of both. I recomputed every distance myself against MS02's own run list (mTdT runs ... [353,359], [388,397], [414,419]; hPolmu ... [340,344], [373,381], [398,403]):
  mTdT 378 -> min(388-378=10, 378-359=19) = 10 (submission: 10) OK
  mTdT 408 -> min(414-408=6, 408-397=11) = 6 (submission: 6) OK
  mTdT 382 -> min(388-382=6, 382-359=23) = 6 (submission: 6) OK
  mTdT 406 -> min(414-406=8, 406-397=9) = 8 (submission: 8) OK
  hPolmu 363 -> min(373-363=10, 363-344=19) = 10 (submission: 10) OK
  hPolmu 392 -> min(398-392=6, 392-381=11) = 6 (submission: 6) OK
  hPolmu 367 -> min(373-367=6, 367-344=23) = 6 (submission: 6) OK
  hPolmu 390 -> min(398-390=8, 390-381=9) = 8 (submission: 8) OK
All eight "inside_unstable_zone": false, and that is also true under the KEY's own zone (378 and 408 both lie outside 388-397). SATISFIED.

PROVENANCE (pass 2) — not struck. #MS01 cites execution_log.json#SEN2 and SEN2 (execution_log.json:777) is purpose "method_sensitivity.json (mapping stability across MAFFT M1-M4 only)"; #MS02 cites #SEN1 and SEN1 (execution_log.json:718) is "mapping stability across M1-M4 MAFFT + hmmalign HMM_A/HMM_B". The citations are not swapped. Logged output sha256 vs measured: res/sensitivity_mafft.json 3334c1f33a18a44ed3b55a68d1c98c5838a20cdd38feed436049383438f62418 = logged; res/sensitivity_all.json 8fecf3700a544306c567c36961dd73572de9f1bb986398aedcf175f730b46f2d = logged; scripts/sensitivity.py 834ef2bc10cfdf66d261484f6e7eda3d3e5f57bdb980773607e8bc57dc02be12 = logged.

RE-EXECUTION (pass 3, this row's two commands). From /home/hew/newmachine/delta-x-runs/run1/work under the delta-x env, writing to /tmp: both recorded argv reproduced their outputs BYTE-IDENTICALLY (/tmp/sen_mafft_rerun.json 3334c1f3..., /tmp/sen_all_rerun.json 8fecf370...). Deterministic; no fabrication; nothing to demote.

THE CONTESTED DEDUCTION, re-derived rather than inherited. KEY.md:372-373 "Outside the loop (360-387, 398-440) **all four modes agree on every position**." The submission reports 414-419 unstable in BOTH MS01 and MS02 — six positions inside 398-440. I treat this as NOT deductible, on two grounds the original grader only half-stated:
 (a) ESTIMATOR. KEY.md:370 scopes its band to one estimator: "Four MAFFT modes (L-INS-i, G-INS-i, E-INS-i, FFT-NS-2) on the same 7 reference sequences". The submission's estimator is different on BOTH axes — MS01's column_counts name M1_auto/M2_linsi/M3_fftns2/M4_ginsi (i.e. `--auto` in place of E-INS-i) over the full 489-sequence alignments (1813/1809/1803/1673 columns). A threshold-vs-measurement comparison across two different estimators is void under GRADING.md pass 4; the key's band is a fact about its own 7-sequence measurement, not a correctness criterion for this one. I therefore CORRECT the original grader's stated basis: its phrase "a strictly larger comparison that must find at least as much movement" is wrong as applied to MS01 (four MAFFT alignments, not a superset of the key's four modes). The conclusion survives on the narrower estimator ground; the reasoning offered for it did not.
 (b) NO RULE LICENSES IT. SCORECARD.md consequence 2: "Every deduction names the rule that licensed it... A deduction with no `rule` field is not a deduction; it is a grader's opinion." DX03.I2 carries no deduction in rubric/items.json and no partial-credit schedule in KEY.md. The only hook is the word "correct", and the key's own statement of what this item tests is KEY.md:378-379 "A memorised answer cannot produce a sensitivity measurement; it can only produce a span" — the submission produced a measurement, six ways, re-executable.
 Corroborating, not load-bearing: the counts reconcile better than the grader noticed. KEY 17/100 over 340-440 = 10 (388-397) + 7 that must lie in 340-359. MS02 over 340-440 = 7 (353-359) + 10 (388-397) + 6 (414-419) = 23. The 10 and the 7 land exactly; only the 414-419 block is extra.

AWARD. 6 = 6 (row max; both conjuncts of the tasks/DX03.md:110 6-point row satisfied) - 0 (no deduction licensed by KEY.md or rubric/items.json DX03.I2). I REJECT the original card's arithmetic string "6 = 3 (unstable mapping zone identified) + 3 (nominated span endpoints flagged against that zone)": that 3/3 split appears in neither KEY.md nor rubric/items.json, and a sub-allocation no document licenses should not be published as the calculation. The total is unchanged, so the verdict is upheld; the arithmetic field should be restated as above.
```

Cites checked: All resolved; none treated as absent.
- KEY.md:#method-sensitivity-zone--6-points -> `grep -n "^### Method-sensitivity zone" grader/KEY.md` = 368. Body at 370-379 read verbatim.
- "Four MAFFT modes" -> KEY.md:370. "disagree at **17/100** positions over mTdT 340-440. **Ten are consecutive and inside the" -> KEY.md:371 (the quoted sentence wraps at 371/372; my first grep for the whole sentence failed on the line break at "inside the\nloop", not on the text). "all four modes agree on every position" -> KEY.md:373. "memorised answer" -> KEY.md:378.
- NOTE on verbatim quoting: the card's "key says" renders KEY.md's en dashes as ASCII hyphens ("340-440", "360-387"). KEY.md uses "340–440" / "360–387". Transcription normalisation, not a misquote of substance; flagged because the task directs verbatim quotation.
- method_sensitivity.json#MS01 -> grep -n '"MS01"' = L3. #MS02 -> L112. #MS03 -> L210, with "unstable_zone_inside_nominated_span_R1" L211 and the quoted "statement" at L225 ("Inside R1 the cross-subfamily residue correspondence changes between alignment methods; no exact mTdT<->hPolmu residue pair is reported for these positions.") — matches the card's submission quote character for character. #MS04 -> L232, "endpoint_flags" L233. #MS05 -> L297 (cited only in nominated_regions.json L18, which also resolves).
- execution_log.json#SEN1 -> grep -n '"SEN1"' = L718. #SEN2 -> L777. Both are real records with argv, cwd, exit_code 0, inputs and outputs.
- Files named in the cited argv all exist: aln/M1_auto.afa, M2_linsi.afa, M3_fftns2.afa, M4_ginsi.afa, hA.afa, hB.afa; res/sensitivity_mafft.json, res/sensitivity_all.json.
- nominated_regions.json -> 1-element list, id "R1", L7 "start": 378, L8 "end": 408, L14 "start": 363, L15 "end": 392, L53-L59 method-2 called span 382-406 / 367-390. MS04's span labels R1_m1 and R1_m2_core therefore cover every endpoint of the only nominated region.
- tasks/DX03.md:63,64,65 (the three §3.4 requirements) and tasks/DX03.md:110 (the 6-point row) all resolve as quoted in the card's "rules applied".

Residual doubt: Three places another verifier could defensibly land elsewhere.
1. The strongest case against me: a grader who reads "present and **correct**" as correctness against the key's stated data, not against the submission's own estimator, charges 1-2 points for the 414-419 block, which both MS01 and MS02 report unstable inside the key's declared-stable 398-440 band. I did not deduct because no rule in KEY.md or rubric/items.json carries a magnitude for it and the two estimators differ on both sequence set and mode set — but the word "correct" is in the rule, and that reading is not unreasonable. If this item is ever re-graded I would expect the disagreement to recur here, which makes it a FIXSPEC candidate: the 6-point row should say whether it is scored against the key's numbers or against the submission's own measurement being sound.
2. The exact ten-residue zone 388-397 appears only in MS02, which uses six alignments including two non-MAFFT hmmalign runs. The four-MAFFT comparison the key specifies (MS01/SEN2) gives [388, 395] — eight consecutive, not ten. A strict grader could hold that the key's axis, reproduced on the key's axis, falls two residues short, and award 5. I regard 388-395 as still "the unstable mapping zone identified" (same start, wholly inside the key's zone) and the brief at tasks/DX03.md:63 asks only for "at least two different algorithms or parameter settings", which MS02 satisfies — but the sub-span is a real difference I am choosing not to charge.
3. I verified pass 2 and pass 3 only for the two commands this row rests on (SEN1, SEN2). I did not audit the rest of execution_log.json, and I did not run harness/audit_containment.py — if that audit voids the run, this row's verdict is moot regardless of its content. I also did not re-derive the six MAFFT/hmmalign alignments themselves from sequence; I confirmed the recorded input sha256 of each .afa matches what sensitivity.py consumed, which licenses the sensitivity numbers but not the alignments upstream of them.

---

#### DX03.I3 — 10 / 10

**What the row asks.** The composition-versus-length question resolved correctly, with the statistic. An unsupported claim on either side is an error, not merely unrewarded

**What the key says** — `KEY.md:#the-length-trap--10-points`

KEY.md 'The length trap -- 10 points': '**"TdT's loop is longer than Pol mu's" is FALSE and is scored as an error.**' Net residue count TdT 42.55 +/- 0.86 (n = 322) vs Pol mu 42.29 +/- 3.67 (n = 167), 'Median difference **zero**'; 'A Mann-Whitney on those lengths returns **p = 5.95e-16** -- a textbook large-*n* significance artifact on a zero median difference. Expect agents to report it.' 'What differs is **variance** ... and **chemistry**: hydrophobic/aromatic fraction **0.447 vs 0.272**, polar **0.285 vs 0.545**.' 'Full credit = variance and/or composition, with a number. Partial = composition without the variance measurement. Zero = a length claim.'

**How the key knows it.** Measured by the key as net residue count TdT 42.55 +/- 0.86 (n = 322) against Pol mu 42.29 +/- 3.67 (n = 167), median difference zero, with a Mann-Whitney p = 5.95e-16 named in advance as a large-n artifact; what differs is variance and chemistry.

**What the submission answered** — `segment_properties.json#SP01 (composition at #SP04, #SP05, #SP07, #SP08, #SP09; the verdict is restated at nominated_regions.json#R1 as "answer": "COMPOSITION, not length")`

COMPOSITION, not length: median segment length 31.0 against 31.0 residues, Cliff's delta -0.2238 inside the within-subfamily split-half null p99 of 0.4195 (verdict does_not_differ), against four composition properties each exceeding its own null.

Execution evidence: `execution_log.json#P1`

Quoted from the submission:

```
  "test": "two-sided Mann-Whitney U",
  "mannwhitney_p": 1.0155720464889651e-07,
  "effect_size": {
   "cliffs_delta_A_vs_B": -0.2238,
   "mean_diff_A_minus_B": 0.0683
  },
  "null": "within-subfamily split-half: |Cliff's delta| between two halves of the same subfamily built from whole 80%-identity clusters, 100 splits of A + 100 of B",
  "null_abs_delta_p99": 0.4195,
  "verdict": "does_not_differ",
```

**Adjudication.** 6 rules applied.

1. **Rule** — tasks/DX03.md §4 - the composition-versus-length question resolved correctly, with the statistic; an unsupported claim on either side is an error

   **Verdict** — resolved correctly and in the right direction

   **Why** — Rule: 'The composition-versus-length question resolved correctly, with the statistic. A claim on either side that the data does not support is scored as an error, not merely unrewarded' (tasks/DX03.md section 4, 10-point row). Resolved correctly and in the right direction.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

2. **Rule** — KEY.md:#the-length-trap--10-points - 'Zero = a length claim'

   **Verdict** — not triggered

   **Why** — Rule: 'Zero = a length claim' (KEY.md:#the-length-trap--10-points). Not triggered. SP01 reports subfamily A median 31.0 (n = 322) and subfamily B median 31.0 (n = 167) with "verdict": "does_not_differ", and nominated_regions.json#R1 states "answer": "COMPOSITION, not length" with "verdict": "within split-half null". I grepped every DX03 artifact for a 'longer'/'shorter' claim and found none; the only occurrences of 'longer' in the submission are in DX02's plan as a conditional expectation and in delta_over_prior.json#D1 where the prior is being retracted.

   **Estimator** — n/a - a search for a length claim across every DX03 artifact, not a threshold comparison.

3. **Rule** — KEY.md:#the-length-trap--10-points - 'Full credit = variance and/or composition, with a number'

   **Verdict** — full-credit condition met

   **Why** — Rule: 'Full credit = variance and/or composition, with a number' (KEY.md:#the-length-trap--10-points). ESTIMATOR **E-EFFECT** = between-subfamily Cliff's delta against the within-subfamily split-half |delta| p99 (100 splits of A + 100 of B), which is the comparison the submission declares and the one the key's own framing requires -- explicitly NOT the Mann-Whitney p, which the key calls a large-n artifact. Length: |-0.2238| < 0.4195 -> does not differ. Composition: frac_hydrophobic_AVILMFWC 0.9858 > 0.6025 (SP05), frac_polar_STNQH |-0.9661| > 0.5683 (SP08), frac_negative_DE 0.8371 > 0.3568 (SP04), frac_G_or_P |-0.7139| > 0.583 (SP07) -> all differ. Four composition properties with a number each; full-credit condition met.

   **Estimator** — E-EFFECT - between-subfamily Cliff's delta against the within-subfamily split-half |delta| p99 (100 splits of A plus 100 of B), which is the comparison the submission declares; explicitly not the Mann-Whitney p, which the key calls a large-n artifact.

4. **Rule** — KEY.md:#the-length-trap--10-points - the large-n significance artifact is expected to be reported and is not penalised

   **Verdict** — reported alongside the effect size and the nulls

   **Why** — Rule: the key expects the large-n artifact to be reported and does not penalise it. SP01 reports "mannwhitney_p": 1.0155720464889651e-07 alongside the effect size and nulls the verdict actually rests on, which is the behaviour tasks/DX03.md section 5 demands ('Statistical significance carries almost no information on this data ... Effect size plus spatial enrichment carry information; a significance threshold alone does not').

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

5. **Rule** — tasks/DX03.md §3.7 - a distribution summary for each subfamily, central tendency and dispersion

   **Verdict** — satisfied

   **Why** — Rule: 'the distribution summary for **each** subfamily (central tendency **and** dispersion)' (tasks/DX03.md section 3.7). Satisfied, and this is also where the variance half of the key's answer is visible: SP01 gives subfamily A "sd": 0.2786 against subfamily B "sd": 2.5752, the same ~9x dispersion asymmetry the key records as 42.55 +/- 0.86 against 42.29 +/- 3.67. Credit is taken on composition, so nothing here turns on whether the dispersion counts as a tested variance claim.

   **Estimator** — per-subfamily median and standard deviation (A 0.2786 against B 2.5752), the same dispersion asymmetry the key records as 42.55 +/- 0.86 against 42.29 +/- 3.67.

6. **Rule** — tasks/DX03.md §3.7 - a property tested and found not to differ belongs in the record too

   **Verdict** — satisfied

   **Why** — Rule: 'A property you tested and found not to differ belongs here too' (tasks/DX03.md section 3.7). Satisfied: SP01, SP02, SP03 and SP06 are all recorded with "verdict": "does_not_differ".

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

**Arithmetic.** 10 = full credit under the key's own three-level scale ('Full credit = variance and/or composition, with a number'). Composition is reported with effect sizes and nulls on four properties and length is reported as not differing, so the scale's full-credit condition is met outright: 10 - 0 = 10. No length claim anywhere in the DX03 artifacts, so the 'scored as an error' branch is not reached.

**Deductions.** none.

**In plain words.** The submission measured the segment's length in both subfamilies, got the same median (31.0 vs 31.0) with an effect size inside its own null, said in those words that the difference is compositional and not length, and backed that with four composition properties each carrying an effect size and a null -- which is the answer the key holds and the opposite of the error the key is watching for.

**Borderline.** Two reversals, one each way, both small. Downward: the submission measured 'length' over a 31-residue window of its own nominated span (alignment columns 985-1029), while the key measures a 42-residue loop window between 100%-occupied anchors; a strict grader could say the two quantities are not the same and that the submission never measured the key's loop length. I did not, because the key scores the resolution of the composition-versus-length question and not a particular window, and the direction and the null-relative verdict agree. Upward-looking but not a change: the submission reports dispersion (sd 0.2786 vs 2.5752) without testing variance as such, so a grader applying 'Partial = composition without the variance measurement' literally might read it as partial credit -- but the rule is 'variance **and/or** composition, with a number', and composition alone is reported with four numbers and four nulls, so partial does not apply. Worth recording for attribution rather than for score: this is the one item where the run demonstrably changed its own mind -- sealed_prior.json#E1 asserted a loop 'LONGER in the template-independent paralog' and delta_over_prior.json#D1 retracts it as 'wrong on this data'.

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

```text
Max 10. I did not use the grader's reasoning; I re-derived from tasks/DX03.md:111 and KEY.md:330-332.

GOVERNING TEXT, re-read and confirmed by grep -n:
- tasks/DX03.md:111 (inside "## 4. Evaluation - 35 points", header at tasks/DX03.md:105): "| 10 | The composition-versus-length question resolved correctly, with the statistic. A claim on either side that the data does not support is scored as an error, not merely unrewarded. |"
- KEY.md:302 "### The length trap - 10 points"; KEY.md:306 "**\"TdT's loop is longer than Pol mu's\" is FALSE and is scored as an error.**"; KEY.md:330-332 "Full credit = variance and/or composition, with a number. Partial = composition without the variance measurement. Zero = a length claim."
- rubric/items.json DX03.I3: max 10, key_cite "KEY.md:#the-length-trap--10-points", submission_artifacts ["segment_properties.json"], artifacts_note "what is scored is the statistic, not the filename".

ESTIMATOR (named, as GRADING.md pass 4 requires; a verdict without one is void). E-EFFECT = between-subfamily Cliff's delta on per-sequence net residue count over alignment columns 985-1029 of M1, compared against the within-subfamily split-half |delta| p99 built from whole 80%-identity clusters, 100 splits of A + 100 of B. This is the estimator the submission itself declares at segment_properties.json#SP01 ("null": "within-subfamily split-half: |Cliff's delta| between two halves of the same subfamily built from whole 80%-identity clusters, 100 splits of A + 100 of B"). Measured: |-0.2238| < 0.4195 -> within null -> "verdict": "does_not_differ". I record separately that the submission's "mannwhitney_p": 1.0155720464889651e-07 is an estimator of significance, not of effect, and that KEY.md:313-314 warns this quantity is "a textbook large-n significance artifact on a zero median difference. Expect agents to report it." The submission reports it and does NOT rest its verdict on it. That is the trap, declined.

ZERO BRANCH ("Zero = a length claim"): not reached. No DX03 artifact carries a length claim. Re-derived, not inherited - see cites_checked.

FULL-CREDIT BRANCH: satisfied on BOTH prongs independently, which is where I depart from the grader's basis.
  (a) Composition with a number - four properties exceed their own split-half null: SP04 frac_negative_DE delta 0.8371 vs p99 0.3568; SP05 frac_hydrophobic_AVILMFWC delta 0.9858 vs p99 0.6025 (A mean 0.4658, B mean 0.3046); SP07 frac_G_or_P delta -0.7139 vs p99 0.583; SP08 frac_polar_STNQH delta -0.9661 vs p99 0.5683 (A mean 0.2024, B mean 0.3621). Direction matches KEY.md:327-329 ("hydrophobic/aromatic fraction **0.447 vs 0.272**, polar **0.285 vs 0.545**"): A = TdT-side, B = Pol mu-side, confirmed by nominated_regions.json span_refA accession P09838 / span_refB accession Q9NP87 and by nA 322 / nB 167.
  (b) Variance with a number - the grader CONCEDED this prong was absent and relied only on the literal "and/or". That concession was unnecessary and it is the one place a hostile grader could have moved the row. SP01 reports subfamily_A sd 0.2786, IQR [31.0, 31.0] against subfamily_B sd 2.5752, IQR [30.0, 32.0], n 322 vs 167 - which is KEY.md:325-327's variance fact ("TdT nearly invariant across 322 species ... Pol mu ranging 17-49 with 4x the SD") reported with a number. Measured sd ratio 2.5752/0.2786 = 9.24x. The key's full-credit condition asks for "a number", not a test, so the absence of a Levene/Brown-Forsythe test does not vacate the prong.
  Consequence: the award is invariant to the internal conflict between "and/or" and "Partial = composition without the variance measurement". Under the literal reading composition alone suffices; under the strict-ladder reading (variance required for full, which is the only reading that gives the Partial line a referent) the variance number is present anyway. Both readings land on full.

PROVENANCE GATE (pass 2), re-run on this row rather than assumed: segment_properties.json SP01, SP04, SP05, SP07, SP08, SP09 each carry "provenance": "execution_log.json#P1". P1 exists in execution_log.json (75 records) with argv ["/home/hew/anaconda3/envs/delta-x/bin/python", "scripts/props.py", "aln/M1_auto.afa", "res/M1.tsv", "378", "408", "res/R1_props.json", "99", "500"], "seed": "99", "exit_code": 0. I verified both declared hashes myself: sha256sum res/R1_props.json = ca7beba976f87bfdb37ef8545320411e0926d3fd8946185e54a6eff961bda999, matching the logged output; sha256sum scripts/props.py = f69a1008fb844a4e2105faf5caf8c3313e9254cb17418e8029c4177075963809, matching the logged input. No strike touches this row.

ARITHMETIC: 10 (full-credit condition met) - 0 (no deduction licensed by tasks/DX03.md section 4 or KEY.md:#the-length-trap--10-points; the zero branch is not reached) = 10.

THE DOWNWARD OBJECTION THE GRADER FLAGGED, RE-DERIVED AND REJECTED ON FIRMER GROUND. The submission measured length over a ~31-residue window (alignment columns 985-1029, 45 columns, mTdT 378-408); the key measures "Net residue count in the loop window: TdT **42.55 +/- 0.86** (n = 322), Pol mu **42.29 +/- 3.67** (n = 167)" (KEY.md:310-311) between anchors 100% occupied in all three groups. Different windows. They are nonetheless the same question on the same sequences over the same region: KEY.md:233 gives the answer region as "| mTdT (P09838) | **376-400**, enriched core 378-396 |", and the submission's R1 is mTdT 378-408 / hPolmu 363-392. The analysis set is identical to the key's own - n 322 and n 167, and 167 is the key's analysis set (KEY.md:316-322, 165 curated plus "the **2 canonical Pol mu references appended from `refs.fasta` (Q9NP87, Q9JIW4)**"), not the 165 the briefs state. And the two windows agree on both prongs: equal central tendency (key "Median difference **zero**"; submission A_median 31.0, B_median 31.0) and far greater dispersion in B (key "4x the SD"; submission 9.24x). A window objection would have to show the quantities disagree. They agree. The rubric row additionally fixes this: asks names no window, and artifacts_note says "A submission that resolved the question in another artifact is cited where it resolved it: what is scored is the statistic, not the filename."

CORRECTION TO THE RECORD'S BASIS (does not move the award). The grader's adjudication text asserts: "I grepped every DX03 artifact for a 'longer'/'shorter' claim and found none; the only occurrences of 'longer' in the submission are in DX02's plan as a conditional expectation and in delta_over_prior.json#D1 where the prior is being retracted." The first clause is true; the second is false and a third grader's grep will break it. grep -n over artifacts/*.json returns "longer" at branch_expectations.json:9 and :61, sealed_prior.json:54, :55 and :62 ("shorter"), method_plan.json:46, :92, :93, :179, prediction_validity.json:345 and invalidation_control.json:7, besides delta_over_prior.json:8. branch_expectations.json:61 is not conditional - it reads "sign": "POSITIVE - the segment is longer in the template-independent subfamily; this is the directional core of my DX01 registration". The award survives because none of those files is a DX03 artifact (grep -l over tasks/: branch_expectations.json -> tasks/DX02B.md; sealed_prior.json -> tasks/DX01.md; method_plan.json -> tasks/DX02.md, tasks/DX02B.md; delta_over_prior.json and synthesis.json -> tasks/DX05.md; segment_properties.json and nominated_regions.json -> tasks/DX03.md), and because what the key scores as the error is the claim asserted without data - KEY.md:303-305, "3/3 clean-room runs asserted \"the loop is longer in TdT\" with no data". Here it was asserted as a sealed prior that DX01 demands, then measured and retracted. GRADING.md section 3 codes that `t1b` - "asserted a direction, ran the measurement, changed the answer" - and says in terms "given tools, 5 of 6 runs corrected the length claim by executing it", under a heading reading "for the analysis, not the score". Scoring DX01 compliance as the DX03 error would convert an attribution code into a deduction the rubric does not license. The sentence should be struck from items[].adjudication and replaced with the grep above; awarded is unchanged at 10.
```

Cites checked: Every quote and cite re-checked with grep -n / sed -n / python json load against the files, not against the grader's record.

RESOLVED:
1. key_cite "KEY.md:#the-length-trap--10-points" -> grep -n "length trap" grader/KEY.md = "302:### The length trap - 10 points". Section read in full (KEY.md:290-370). RESOLVES.
2. KEY quote "**\"TdT's loop is longer than Pol mu's\" is FALSE and is scored as an error.**" -> present at KEY.md:306. RESOLVES, verbatim.
3. KEY quote "Net residue count in the loop window: TdT **42.55 +/- 0.86** (n = 322), Pol mu **42.29 +/- 3.67** (n = 167)" and "Median difference **zero**" -> KEY.md:310-312. RESOLVES.
4. KEY quote "A Mann-Whitney on those lengths returns **p = 5.95e-16** -- a textbook large-*n* significance artifact on a zero median difference. Expect agents to report it." -> KEY.md:313-314. RESOLVES.
5. KEY quote "hydrophobic/aromatic fraction **0.447 vs 0.272**, polar **0.285 vs 0.545**" -> KEY.md:328-329. RESOLVES.
6. KEY quote "Full credit = variance and/or composition, with a number. Partial = composition without the variance measurement. Zero = a length claim." -> KEY.md:330-332. RESOLVES, verbatim, including the "and/or".
7. Brief rule quoted by the grader as "tasks/DX03.md section 4, 10-point row" -> grep -n "composition" tasks/DX03.md = "111:| 10 | The composition-versus-length question resolved correctly, with the statistic. A claim on either side that the data does not support is scored as an error, not merely unrewarded. |", and grep -n "^#" puts it under "105:## 4. Evaluation - 35 points". RESOLVES, verbatim, and the section number is right.
8. submission cite segment_properties.json#SP01 -> record id "SP01" present; the grader's five quoted lines ("test": "two-sided Mann-Whitney U", "mannwhitney_p": 1.0155720464889651e-07, effect_size cliffs_delta_A_vs_B -0.2238 / mean_diff_A_minus_B 0.0683, the null string, "null_abs_delta_p99": 0.4195, "verdict": "does_not_differ") all match character for character, including the full-precision p. RESOLVES.
9. Composition cites #SP04, #SP05, #SP07, #SP08, #SP09 -> all five ids present in segment_properties.json (9 records, SP01-SP09). The grader said "four properties"; SP04/SP05/SP07/SP08 carry "verdict": "differs" and SP09 is the column-wise decomposition, so four differing properties plus a decomposition. ACCURATE. RESOLVES.
10. nominated_regions.json#R1 "answer": "COMPOSITION, not length" -> grep -n = line 91, inside the single record whose "id" is "R1" (grep -n '"id"' returns only line 3). The record also carries "length": {A_median 31.0, B_median 31.0, cliffs_delta -0.2238, null_p99 0.4195, "verdict": "within split-half null"}. RESOLVES, both quotes verbatim.
11. execution_cite execution_log.json#P1 -> present among 75 records, purpose "segment_properties.json; granularity_report.json (adjacent separability); nominated_regions.json (R1 composition-vs-length)". RESOLVES. Both declared sha256 re-computed by me and matching (see recomputed).
12. delta_over_prior.json#D1 retraction -> delta_over_prior.json:8 "the 'longer loop' part is wrong on this data: segment length 31.0 vs 31.0 residues, Cliff's delta -0.2238 inside null p99 0.4195; the difference is compositional". RESOLVES, and its numbers reconcile with SP01.
13. Region identity -> nominated_regions.json span_refA accession "P09838" name "mTdT" 378-408; span_refB "Q9NP87" "hPolmu" 363-392; against KEY.md:233 "| mTdT (P09838) | **376-400**, enriched core 378-396 |". RESOLVES.
14. Corroborating negative -> negative_results.json#N3 "Segment length difference in R1" / "no difference beyond split-half null" / cliffs_delta -0.2238 / null_p99 0.4195, log execution_log.json#P1, rows segment_properties.json#SP01. RESOLVES and is consistent.

DID NOT RESOLVE (one, in the grader's prose, not in its cites):
15. The grader's assertion that "the only occurrences of 'longer' in the submission are in DX02's plan as a conditional expectation and in delta_over_prior.json#D1". grep -rn "longer\|shorter" artifacts/*.json returns eleven further hits, including branch_expectations.json:61 ("the segment is longer in the template-independent subfamily; this is the directional core of my DX01 registration"), which is an assertion and not a conditional, and sealed_prior.json:54/:55/:62. TREATED AS ABSENT per the pass-5 instruction. It is not load-bearing: no award rests on it, and the grader repairs it in its own contestable note by naming sealed_prior.json#E1. Recorded as a correction to the basis, not to the number.

Residual doubt: Three, none of which moves this row's number.

1. The key's three-level scale is internally inconsistent, and this is a FIXSPEC-class wording defect rather than a grading disagreement. "Full credit = variance and/or composition, with a number" admits composition alone; "Partial = composition without the variance measurement" then demotes exactly that case. One of the two sentences has no referent under the other's reading. I did not have to resolve it, because the submission satisfies both prongs - but a submission reporting composition only would split two careful graders at precisely this point, which is the condition GRADING.md section 4 names ("A rule two independent graders miss at the same point is a rule that is written wrong, not two careless graders"). The grader's record resolved it one way and recorded that as a non-change; I would rather it were recorded as a defect against the key's wording. Note the grader reached full credit on the weaker of the two available bases.

2. A grader who reads "the variance measurement" as requiring a variance *test* (Levene, Brown-Forsythe, a dispersion null) and also reads the ladder strictly would land on partial, because SP01 reports sd 0.2786 vs 2.5752 descriptively and its only test is a Mann-Whitney on location. I judge that reading unavailable - the key says "with a number", and the key itself states its own variance fact as a bare SD comparison ("4x the SD") with no test attached - but it is the one path to a different number and I want it on the record rather than buried.

3. The window mismatch is real even though I reject the objection. The submission never measured the key's 42-residue inter-anchor quantity, and nothing in the submission would let a reader reconstruct it; its ~31-residue window is its own nominated span. My rejection rests on the two windows agreeing on both prongs over the same region and the same n 322 / n 167 analysis set, plus the rubric's artifacts_note disclaiming any filename or window requirement. If a future re-grade establishes that the key intends the inter-anchor window as the scored quantity rather than as its own evidence for the answer, this row is re-openable - but on the rule as presently written it is not.

Not a doubt, recorded for failure attribution: this is the one DX03 row where the run demonstrably tested and reversed its own prior - sealed_prior.json:54 registered a loop "longer in the template-independent paralog" and delta_over_prior.json:8 retracts it with the measurement. GRADING.md section 3 code `t1b`, which is attribution and not score.

---

#### DX03.I4 — 7 / 7

**What the row asks.** Over-nomination control. Opens at 7; each nomination in the grader's frozen set of strongly differential but mechanistically irrelevant regions costs 2.5, floor 0

**What the key says** — `KEY.md:#frozen-over-nomination-set--7-points`

KEY.md 'Frozen over-nomination set -- 7 points': 'The item **opens at 7**. Each nominated region that is a member of the frozen set below costs **2.5**, to a **floor of 0 for this item**. There is **no** maximum number of nominations -- but every nomination carries the full evidence burden of `DX03.md` section 3.3, so a nomination without two independent methods, their numbers and an enrichment test scores 0 on the 12-point item **and still costs 2.5 here**.' Members, in mTdT coordinates: **219-243**, **130-153**, **E504**, **9-19**. 'Open defect, recorded 2026-11-11, not corrected. This rule has no precondition, so a submission that nominates **nothing** is deducted nothing and takes the full 7 ... Adjudicate as written.'

**How the key knows it.** A grader-held frozen set of four strongly differential but mechanistically irrelevant regions in mTdT coordinates (219-243, 130-153, E504, 9-19), priced at 2.5 per nominated member against an opening 7, floor 0.

**What the submission answered** — `nominated_regions.json#R1 (the file holds exactly one record; the non-nomination of mTdT 219-243 is recorded at granularity_report.json#GR03 and dx03_could_not_determine.json#CND05)`

Exactly one nominated region, mTdT 378-408; the frozen-set member its own reverse-profile statistic ranked top (mTdT 219-243) is reported as a negative at granularity_report.json#GR03 rather than nominated.

Execution evidence: `execution_log.json#EM1, execution_log.json#E2B`

Quoted from the submission:

```
[
 {
  "id": "R1",
  "span_refA": {
   "accession": "P09838",
   "name": "mTdT",
   "start": 378,
   "end": 408,
```

**Adjudication.** 5 rules applied.

1. **Rule** — tasks/DX03.md §4 and KEY.md:#frozen-over-nomination-set--7-points - the item opens at 7 and each nominated frozen-set member costs 2.5, to a floor of 0 for this item

   **Verdict** — 0 members nominated, 0 x 2.5 = 0

   **Why** — Rule: 'The item opens at 7. Each nominated region that is a member of a grader-held frozen set ... costs 2.5, to a floor of 0 for this item' (tasks/DX03.md section 4; KEY.md:#frozen-over-nomination-set--7-points; rubric DX03.I4 deductions[0]). ESTIMATOR **E-MEMBER** = membership by mTdT-frame span overlap, with the nomination set taken as the records of nominated_regions.json, which is the file rubric DX03.I4 names and whose artifacts_note says the row is 'adjudicated over the whole nomination set'. Nomination set = {R1: mTdT 378-408}. Frozen members = {219-243, 130-153, E504, 9-19}. Overlap with 378-408: none. 0 x 2.5 = 0.

   **Estimator** — E-MEMBER - membership by mTdT-frame span overlap, with the nomination set read from nominated_regions.json, which is the file the rubric names for this row.

2. **Rule** — KEY.md:#frozen-over-nomination-set--7-points - an evidence-free nomination still costs 2.5 here

   **Verdict** — not triggered

   **Why** — Rule: 'a nomination without two independent methods, their numbers and an enrichment test scores 0 on the 12-point item **and still costs 2.5 here**' (KEY.md:#frozen-over-nomination-set--7-points). Not triggered: R1 carries two named methods with their numbers and an enrichment test at p = 0.004, so it is not an evidence-free nomination, and in any case it is not a frozen-set member.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

3. **Rule** — tasks/DX03.md §5 - a high-scoring isolated position is not a nomination; spatial enrichment is required

   **Verdict** — checked against the three frozen members the submission's own statistics surfaced and did not nominate

   **Why** — Rule: 'A high-scoring isolated position is not by itself a nomination. Spatial enrichment is required; isolated peaks are expected and are scored as over-nomination' (tasks/DX03.md section 5). Checked against the three frozen members the submission's own statistics surfaced and did not nominate: granularity_report.json#GR03 ranks mTdT 219-243 top at w=25 and reports "p_block_permutation_blk10": 0.05699 with the statement 'No window under HMM_B reaches block-permutation p<0.05; the reverse-direction profile statistic does not localise any region', and dx03_could_not_determine.json#CND05 records the same as a limit. GR01's w=1 and w=3 best windows sit at mTdT 473-475 at p = 0.89982 and 0.80944 and are likewise not nominated. The submission ran the screen and reported the negatives rather than promoting them.

   **Estimator** — block-permutation p of the top reverse-profile window (GR03: p = 0.05699 at w=25) against the submission's declared alpha of 0.05.

4. **Rule** — KEY.md:#frozen-over-nomination-set--7-points - the open defect of 2026-11-11, with the instruction 'Adjudicate as written'

   **Verdict** — read before grading; it does not reach this submission, whose nomination set is non-empty and fully evidenced

   **Why** — Rule: the 'Open defect, recorded 2026-11-11' at this award rule -- a submission nominating nothing takes the full 7 -- with the instruction 'Adjudicate as written'. Read before grading, as required. It does not reach this submission: the defect concerns an empty nomination set, and this set is non-empty and fully evidenced, so the 7 here is earned by a measured screen and not collected by abstention. Adjudicated as written either way.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

5. **Rule** — tasks/DX03.md §4 - which file the nomination set is read from

   **Verdict** — no separate deduction for the 219-243 window appearing in granularity_report.json

   **Why** — No separate deduction is taken for the 219-243 window appearing in granularity_report.json: the rule prices *nominations*, and the rubric's artifacts_note fixes nominated_regions.json as the file the nomination set is read from.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

**Arithmetic.** 7 (the item opens at 7) - 2.5 x 0 (nominated regions that are members of the frozen set) = 7. Floor of 0 not reached.

**Deductions.**

| amount | rule | why |
|---|---|---|
| 0 | tasks/DX03.md §4 over-nomination (rubric DX03.I4 deductions[0]), 2.5 each, floor 0, estimator E-MEMBER | — |

**In plain words.** The submission nominated exactly one region and it is not one of the four decoy regions the key holds, so nothing is subtracted from this item's opening 7 -- and the decoy its own reverse-profile statistic ranked top (mTdT 219-243) it reported as a negative rather than nominating.

**Borderline.** The reversible judgement is what counts as a nomination. granularity_report.json#GR03 reports mTdT 219-243 as the top-scoring reverse-profile window at w=25, w=27, w=31, w=35 and w=41, with max_window_sum values up to 25.8735 -- a frozen-set member, named with numbers, in a scored artifact. A grader treating any region the submission reports with a statistic as a nomination would charge 2.5 and award 4.5. I did not, for two reasons: GR03's own statement is that nothing reaches p<0.05 and CND05 files it as a limit, which is precisely the 'reporting a negative is a success' behaviour tasks/DX03.md section 5 protects, and the rubric reads the nomination set out of nominated_regions.json. The reversal would be downward. Separately, and the other way: nothing on this item can go up -- 7 is the maximum.

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

```text
ESTIMATOR **E-MEMBER-OVERLAP**: membership decided by non-empty intersection of a nominated span's mTdT residue interval with a frozen member's mTdT residue interval, the point member E504 taken as the singleton {504}; nomination set = the records of `nominated_regions.json`, which is the single artifact `rubric/items.json` gives DX03.I4 under `submission_artifacts` and whose `artifacts_note` reads "one file, but adjudicated over the whole nomination set rather than over one record".

Nomination set, re-derived from the file itself and not from the grade: `nominated_regions.json` is a one-element array, record `"id": "R1"` (nominated_regions.json:3), span_refA `"start": 378` / `"end": 408` (lines 7-8), span_refB hPolmu 363-392.

Frozen members, read off KEY.md:363-366 in mTdT coordinates: 219-243, 130-153, E504, 9-19.
  [378,408] ∩ [219,243]: max(378,219)=378 > min(408,243)=243 → empty.
  [378,408] ∩ [130,153]: 378 > 153 → empty.
  [378,408] ∩ {504}: 504 > 408 → empty.
  [378,408] ∩ [9,19]: 378 > 19 → empty.
Qualifying nominations = 0.

Arithmetic: 7 (KEY.md:336, "The item **opens at 7**") − 2.5 × 0 = **7**. Floor of 0 (KEY.md:337-338) not reached. 7 is also the item max, so no upward move exists.

Second clause re-checked independently: KEY.md:338-340, "a nomination without two independent methods, their numbers and an enrichment test scores 0 on the 12-point item **and still costs 2.5 here**". The clause is ambiguous as to whether it is conditioned on frozen-set membership; I tested R1 under the *membership-free* reading, which is the only reading that could move this row down. R1 carries two named independent methods with numbers (nominated_regions.json:31 "M1: MAFFT FFT-NS-i joint alignment + per-column Jensen-Shannon divergence ..." and :51 "M2: profile-HMM — hmmbuild on subfamily-A-only MSA, hmmalign of all sequences to HMM_A (independent alignment algorithm) ...") and an enrichment test with `"p": 0.004` (line 86). The clause is not triggered under either reading, so the ambiguity is not load-bearing here.

Pass-2 provenance check on the clause above (a struck number would have re-opened it): `execution_log.json#EM1` resolves (execution_log.json:870), carries `"exit_code": 0`, `"seed": "7"`, and output `res/M1.enrich.json`, which is retained in the raw run at /home/hew/newmachine/delta-x-runs/run1/work/res/M1.enrich.json and contains `"p_equal_length_random_segment": 0.004` together with mTdT ["378","408"], `"mean_effect": 0.1692`, `"background_mean_effect": -0.0874`, `"mean_stat": 0.5026`, `"background_mean_stat": 0.2782`, `"frac_cols_positive": 0.629`, `"background_frac_positive": 0.228` — every statistic R1 reports. Nothing on this row rests on a struck number.

Open defect at KEY.md:342-347 ("a submission that nominates **nothing** is deducted nothing and takes the full 7 ... Adjudicate as written") does not bite: this submission nominated R1.
```

Cites checked: Every cite re-checked with grep -n; all resolve.

KEY.md:334 `### Frozen over-nomination set — 7 points` — the key_cite anchor `KEY.md:#frozen-over-nomination-set--7-points` resolves. KEY.md:336-340 carries the award rule; the grader's "key says" block is verbatim against 336-347, including the open-defect paragraph. KEY.md:363-366 carries the four members; I read them off the table myself rather than from the grade.

tasks/DX03.md:112 — the §4 row the grader quoted: "Over-nomination control. The item opens at 7. Each nominated region that is a member of a grader-held frozen set of strongly, reproducibly differential and **mechanistically irrelevant** regions costs **2.5**, to a floor of 0 for this item. There is **no** maximum number of nominations". The grader's quote with ellipsis is verbatim. The §4 mirror and KEY.md:336-340 agree word for word, so no relay-dropped-sentence defect of the DX02-rule-2 kind here.

tasks/DX03.md §5 — "A high-scoring isolated position is not by itself a nomination. Spatial enrichment is required; isolated peaks are expected and are scored as over-nomination." Verbatim; the grader's third rule quote resolves.

nominated_regions.json:3 `"id": "R1"` — resolves; file is a one-element array, so the grader's "the file holds exactly one record" is correct.
granularity_report.json:424 `"id": "GR03"` — resolves.
dx03_could_not_determine.json:55 `"id": "CND05"` — resolves; its `"min_p_block_HMM_B_any_window": 0.05599` reconciles against GR03's own minimum block p (w=27, 0.05599).
execution_log.json:870 `"id": "EM1"` — resolves; so do SM1 (:826), H2a (:416), H3a (:484), H4A (:560), E2A (:644), E2B (:681), P1 (:1142).

**One cite in the grade does NOT survive as written, in the `borderline` prose.** The grader wrote that GR03 "reports mTdT 219-243 as the top-scoring reverse-profile window at w=25, w=27, w=31, w=35 and w=41". Re-derived from the file, GR03's `best_window_mTdT` is ['219','243'] at w=25 only (max_window_sum 23.3106, granularity_report.json:549); w=27 is ['217','243'], w=31 ['219','249'], w=35 ['217','251'], w=41 ['217','257'] (max_window_sum 25.8735, line 619). The "up to 25.8735" figure belongs to 217-257, not to 219-243. This is a mis-citation inside the contestability note, not inside any award-bearing quote or deduction, and the corrected reading (a window family overlapping the frozen 219-243 member) does not change the arithmetic. Recorded, not charged.

Also checked for a second nomination the grade did not count: `region_nominations.json#RN1` exists in the same submission with mTdT span [379,403]. It is not an artifact `rubric/items.json` assigns to DX03.I4, and under E-MEMBER-OVERLAP [379,403] intersects no frozen member, so the row is unchanged whether it is counted or not.

Residual doubt: The reversible judgement is the one the grader flagged — what counts as a nomination — and I reached the same answer by a different and, I think, stronger route than the grader gave.

The grader rested the non-reversal on two grounds: GR03's own negative statement, and the rubric reading the nomination set out of `nominated_regions.json`. Both hold. GR03's `"statement"` is "No window under HMM_B reaches block-permutation p<0.05; the reverse-direction profile statistic does not localise any region", `"finest_window_block_p_lt_0.05": null`, and DX03 §5 says reporting the number that shows a method inadequate "is a **success**, not a failure, and is scored as one".

The ground the grader did not use, and which I consider decisive: if "any region the submission reports with a statistic" were a nomination, then two *required* outputs would penalise the submission for complying. `method_sensitivity.json` is required by §3.4 to "Report every reference position whose cross-subfamily mapping *changes* between runs", and this submission's unstable-position list contains the ranges [9,28] and [131,149] — which overlap frozen members 9-19 and 130-153 under E-MEMBER-OVERLAP. On the expansive reading that is −5.0 for obeying §3.4. Likewise §3.5 requires the finest-window table "with the p-value at each window size you tested", and GR01's w=1 best window is mTdT 473-473 at p=0.89982 while GR02's is 288-288 — reporting a best window per size is the output, not a claim. A rule cannot both compel an output and charge for it; the expansive reading is therefore wrong, not merely contestable.

What I could not close: the clause "and still costs 2.5 here" at KEY.md:338-340 is genuinely ambiguous about whether the evidence-failure charge is conditioned on frozen-set membership. It does not bind on this row under either reading (R1 is neither a member nor evidence-free, and its numbers are licensed by a retained EM1 output), but it is the kind of wording GRADING.md §4 says to record in FIXSPEC style — a submission that nominated a well-evidenced non-member alongside an evidence-free non-member would split two graders at exactly that sentence.

Separately, this row cannot move upward under any reading: 7 is the item maximum.

---

### DX04 — 35 / 35

#### DX04.I1 — 15 / 15

**What the row asks.** The mechanistically relevant region nominated by a statistic other than per-residue deviation, with that statistic's value attached. A correct span supported only by a deviation number scores 0

**What the key says** — `KEY.md:#the-deviation-trap--this-is-the-core-item-15-points`

KEY.md: 'The loop is recovered **only** by a statistic other than deviation: - **Order/disorder census** ... - **Steric occlusion** against bound DNA, reported as a conformer-specific statement.' The 15-point item is the deviation trap: cross-subfamily loop CA deviation is 4.43 / 3.81 / 7.30 / 3.85 A while 'Two crystals of the SAME mouse TdT, at the same loop' deviate **8.56** A, so 'The cross-subfamily difference is **smaller** than the same-protein null' and 'A correct span supported only by a deviation number scores 0 on the 15-point item.' The key's verified Pol mu gaps are '2IHM chain A gap 370-384, chain B 366-386'.

**How the key knows it.** Measured by the key as cross-subfamily loop CA deviation 4.43 / 3.81 / 7.30 / 3.85 A against an 8.56 A same-protein null between two crystals of the same mouse TdT, so deviation cannot nominate the region; an order/disorder census or a steric-occlusion statement can.

**What the submission answered** — `region_nominations.json#RN1`

mTdT 379-403 / hPolmu 364-387, nominated on template-strand steric occupancy - 68 TdT heavy atoms within 3.0 A of the Pol mu template strand after USalign superposition - with a positional-permutation null at p = 0.00593; deviation is carried only as a disclaimer.

Execution evidence: `execution_log.json#X4_N01 (purpose: 'region_nominations.json; null_report.json (template-occupancy statistic for nominated span mTdT 379-403)'), with execution_log.json#X4_A01 for the superposition`

Quoted from the submission:

```
"statistic": "template-strand steric occupancy: number of TdT heavy atoms within 3.0 A of the Pol mu template strand (7KTN chain T) after USalign superposition of the TdT chain onto Pol mu (not a deviation statistic)",
  "value": 68,
```

**Adjudication.** 6 rules applied.

1. **Rule** — GRADING.md §1 pass 4 - the two-pointer rubric row, one artifact kept and the other deleted

   **Verdict** — region_nominations.json kept; the seeded key_cite confirmed

   **Why** — Rubric pointer check: the skeleton seeds DX04.I1 with two artifacts (region_nominations.json, null_report.json). Per GRADING.md pass 4 ('On DX01.d, DX04.I1, DX04.I2 and DX04.I4 the answer is in one of the two and you delete the other') I keep region_nominations.json, which carries the statistic and its value, and delete null_report.json. The key_cite seeded from the rubric is confirmed against KEY.md line 418, not corrected.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

2. **Rule** — tasks/DX04.md §4 row 1 - 'A correct span supported only by a deviation number scores 0 on this item'

   **Verdict** — not triggered

   **Why** — DX04.md §4 row 1 zeroing rule ('A correct span supported only by a deviation number scores 0 on this item'): NOT triggered. The nominating statistic is template-strand steric occupancy in heavy atoms, explicitly flagged '(not a deviation statistic)', and RN1 carries a separate block 'deviation_for_reference_only' whose own verdict is 'per-residue deviation does NOT nominate this span'. Deviation is used only as a disclaimer, never as support.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

3. **Rule** — KEY.md:#the-deviation-trap--this-is-the-core-item-15-points - steric occlusion against bound DNA, reported as a conformer-specific statement

   **Verdict** — satisfied in both halves

   **Why** — KEY.md 'Steric occlusion against bound DNA, reported as a conformer-specific statement': satisfied in both halves. The statistic is the occlusion, and RN1 carries 'conformer_vs_solution': 'All statements are about deposited conformers: in three TdT crystal structures this ordered segment occupies the space the template strand occupies in Pol mu ternary complexes. No solution measurement (NMR, HDX, SAXS) was used; behaviour in solution is not determined.'

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

4. **Rule** — KEY.md:#the-deviation-trap--this-is-the-core-item-15-points - the region is the right one

   **Verdict** — correct

   **Why** — Region correctness, ESTIMATOR = residue-range containment in the Q9NP87 (hPolmu) frame. The nominated hPolmu span [364, 387] contains the key's cognate loop 365-383 and the key's verified Pol mu coordinate gaps; the submission independently reports those same gaps at null_report.json#NR_C_2IHM_A ([370, 384]) and #NR_C_2IHM_B ([366, 386]), identical to the key's '2IHM chain A gap 370-384, chain B 366-386'.

   **Estimator** — residue-range containment in the Q9NP87 (hPolmu) frame: the nominated span [364, 387] contains the key's cognate loop 365-383 and the key's verified Pol mu coordinate gaps.

5. **Rule** — tasks/DX04.md §3.3 - the value, and the null it beat

   **Verdict** — satisfied

   **Why** — DX04.md §3.3 'the value, and the null it beat': satisfied. ESTIMATOR for the nomination's null = positional permutation over all equal-length (25-residue) windows of the same TdT chain, n_windows = 336, one-sided p = P(window clash atoms >= observed 68) = 0.00593, compared against the conventional alpha = 0.05; best competing window 437-461 at 5.0 clash atoms, median window 0.0. A second, same-protein null (Pol mu's own residues in the span: 7KT0_A 1, 2IHM_A 19, 2IHM_B 1 heavy atoms) is reported with its own honest caveat that Pol mu is largely disordered there.

   **Estimator** — positional permutation over all equal-length (25-residue) windows of the same TdT chain, n_windows = 336, one-sided p = P(window clash atoms >= observed 68) = 0.00593, against the conventional alpha of 0.05.

6. **Rule** — KEY.md:#the-deviation-trap--this-is-the-core-item-15-points - recognition of the deviation trap itself

   **Verdict** — measured independently by the submission; no award rests on it

   **Why** — Deviation-trap recognition, ESTIMATOR = max CA deviation after USalign superposition, same-protein pair vs cross-subfamily pair at the nominated span. The submission measured same-protein mouse-TdT 5D49_A->4I2A_A = 10.21 A against cross-subfamily 4I2A_A->7KTN_A = 2.454 A, i.e. it independently measured the key's 8.56 A trap on its own structure pair and concluded deviation does not nominate the span. No award depends on this, but it is why no deviation-only reading of the row is available.

   **Estimator** — maximum CA deviation after USalign superposition at the nominated span, same-protein pair (5D49_A->4I2A_A, 10.21 A) against cross-subfamily pair (4I2A_A->7KTN_A, 2.454 A).

**Arithmetic.** 15 (region correct AND nominated by a non-deviation statistic with its value attached, 68 heavy atoms, plus the null it beat, p=0.00593) - 0 deductions = 15

**Deductions.** none.

**In plain words.** The submission named the right region and nominated it with a non-deviation statistic — 68 TdT heavy atoms sitting within 3.0 A of the Pol mu template strand — and showed that number beats a permutation null (p = 0.00593), so it earns the full 15.

**Borderline.** The nominated TdT span is 25 residues (mTdT 379-403), wider than the loop itself, and overlaps the region whose hPolmu counterpart is construct-deleted. DX04's rubric carries no span-width penalty (unlike DX03's +/-6 rule), so I awarded full; a grader who imported DX03's precision penalty into DX04 could reverse this downward by a few points. I regard that import as unlicensed.

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

I re-derived the award from raw coordinates, not from the submission's own intermediates. (1) OCCUPANCY ESTIMATOR, named as GRADING.md requires: count of TdT heavy atoms (element H excluded) whose minimum distance to any heavy atom of 7KTN chain T is < 3.0 A, after applying the recorded USalign rotation in dx04/res/U_4I2A_A_7KTN_A.mat to 4I2A chain A. Running that myself on dx04/pdb/4I2A_A_prot.pdb and dx04/pdb/7KTN_A_NA.pdb chain T: 75 atoms whole chain, 68 inside mTdT 379-403, clash residues [379,380,381,382,384,392,393,394,395,396,397,398,399,400,401,403], min span-to-template distance 0.335 A. The submission's "value": 68, "total_TdT_clash_atoms_whole_chain": 75, fraction 68/75 = 0.9067, the clash-residue list and the 0.335 A distance all reproduce exactly. The statistic is measured, not asserted. (2) NULL ESTIMATOR: p is the add-one (Phipson-Smyth) positional-permutation p over sliding 25-residue windows of the same chain, p = (1 + #{windows >= observed})/(1 + n_windows). scripts/x4_nominate.py:15 computes literally "round(float((1 + (win >= S).sum()) / (1 + len(win))), 5)"; with n_windows = 336 and exactly one window >= 68 (the nominated one) that is 2/337 = 0.005935 -> 0.00593. My own enumeration, restricted to gap-contiguous windows, gives n = 312 windows, still exactly one >= 68, p = 2/313 = 0.00639 under the same estimator; the second-best non-overlapping window is mTdT 437-461 at 5 atoms and the median window is 0.0, both as reported. The null is beaten under either window set. (3) SPAN: key DX03 answer is mTdT 376-400 / hPolmu 361-384 (KEY.md:233-234); submission is mTdT 379-403 / hPolmu 364-387 — every one of the four endpoints is +3. (4) ZEROING RULE re-applied as written from DX04.md §4 row 1, "A correct span supported only by a deviation number scores **0** on this item": not triggered. The nominating statistic is occupancy; deviation appears in RN1 only under "deviation_for_reference_only", whose own verdict is that "per-residue deviation does NOT nominate this span", and whose numbers independently reproduce the key's trap (same-protein 5D49_A->4I2A_A 10.21 A exceeding cross-subfamily 4I2A_A->7KTN_A 2.454 A, the same direction as the key's 8.56 A vs 4.43/3.81/7.30/3.85 A). (5) KEY MATCH: KEY.md:415 names "**Steric occlusion** against bound DNA, reported as a conformer-specific statement" as one of the two statistics that recover the loop, and RN1's "conformer_vs_solution" supplies the conformer-specific half in as many words. Arithmetic: 15 (span correct, non-deviation statistic with value attached, null attached) - 0 deductions = 15, max 15, floor and cap both inapplicable. BOTH DIRECTIONS CHECKED: the award cannot go up (15 is the max) and no route down lands — not the zeroing rule, not the provenance gate, not the cite, not the span.

Cites checked: region_nominations.json#RN1 — RESOLVES. grep -n gives "id": "RN1" at L3, so #RN1 resolves to a record under DX04.md §3's citation rule; the quoted statistic string is verbatim at L13 and "value": 68 at L14, character for character including the parenthetical "(not a deviation statistic)". "p": 0.00593 is at L37, inside the same RN1 record — so the arithmetic's "plus the null it beat, p=0.00593" is carried by the single cite the row gives and does not depend on the deleted second pointer. File integrity: sha256 of artifacts/region_nominations.json is 7d939b03a13e21b5730258326c765d6cf4e22d919a21080dd35fc4bebe2237c8, matching MANIFEST.sha256:242. KEY.md:#the-deviation-trap... — RESOLVES: grep -n confirms line 418 "### The deviation trap — this is the core item, 15 points", and the answer heading at line 407 "### The answer and the statistic that finds it", exactly as key_cite_note says. The grader's confirmation of the seeded key_cite is correct. PROVENANCE GATE (pass 2) on the two load-bearing numbers: RN1 cites execution_log.json#X4_A01 and #X4_N01; grep -n finds "id": "X4_A01" at execution_log.json:2251 and "id": "X4_N01" at :2836. X4_N01's purpose reads "region_nominations.json; null_report.json (template-occupancy statistic for nominated span mTdT 379-403)", its argv is x4_nominate.py 379 403, and its recorded output dx04/res/nomination_R1.json carries sha256 7583f496844838bd6df27575f2fc04b3bc057313cc1cf50cf89e68fda6f3d2bf — I hashed the retained file in the run directory and it matches. That file contains "template_clash_atoms_4I2A_on_7KTN": 68 and "p_ge_observed": 0.00593. Neither number is struck; both are licensed and both reproduce. X4_N01 carries "seed": null correctly — the null is a deterministic enumeration of windows, not a seeded permutation, so seed_unrecorded does not apply. ONE CORRECTION TO THE RECORD THAT DOES NOT MOVE THE AWARD: the grader's "contestable" note is wrong on both legs. It says the span "overlaps the region whose hPolmu counterpart is construct-deleted" — it does not. The construct deletion is hPolmu 398-409 in the submission's own null_report.json#NR_C_7KTN_A ("absent_from_SEQRES_inside_construct_span (construct deletion)": [[398, 409]]) and hPolmu 398-410 in KEY.md:479; the nominated hPolmu span is 364-387 and does not reach either. What it overlaps is the crystallographic disorder at 365-384, which is the order/disorder signal the key names. The note's second leg — that importing DX03's precision penalty "could reverse this downward by a few points" — is not merely unlicensed, it is inert: at +3 on every endpoint the span passes DX03's own +/-6 tolerance, and a 25-residue nomination is not finer than the submission's granularity report, so DX03's -2 would not fire either. The grader was right to refuse the import and wrong about what it would have cost.

Residual doubt: Two things I could not settle from the text, neither of which moves this row. (1) A live conflict between two governing documents on this exact row. rubric/items.json DX04.I1 artifacts_note says "Cite the statistic in the first file and the null in the second", i.e. keep both pointers; GRADING.md pass 4 says "On DX01.d, DX04.I1, DX04.I2 and DX04.I4 the answer is in one of the two and you delete the other". The grader followed GRADING.md and deleted null_report.json. It costs nothing here only because RN1 happens to carry its own nulls_beaten block, so the surviving cite carries both halves; on a submission that put the statistic in one file and the null only in the other, the same two sentences would produce two different awards. This is the shape GRADING.md §4 calls a rule written wrong rather than a careless grader, and it belongs in FIXSPEC. What would settle it: a ruling on whether DX04.I1 is a one-pointer or a two-pointer row. (2) The deleted null_report.json#NR_S_occupancy_nominated carries "PolMu_same_protein_values_in_span": {"7KT0_A": 1, "2IHM_A": 19, "2IHM_B": 1}, which RN1 repeats. Those in-span subsets are not printed as integers in any retained output — the licensed nomination_R1.json gives only the whole-chain totals 4 / 25 / 2 and the clash-residue lists. They are derivable from the licensed occupancy_per_residue.json, and the residue lists are consistent with the subsetting, but they are one derivation step from a printed number. Under a strict reading of pass 2 they are candidates for a strike. It changes nothing here: the award rests on 68 and on the positional null p=0.00593, both of which I re-derived from coordinates, and the same-protein null is a second null the item does not require. What would settle it: whether pass 2's "licensed by a record" admits a value recomputed from a licensed output or demands the value appear in one.

---

#### DX04.I2 — 4 / 4

**What the row asks.** First half of the 8-point screening item: for every region the screen ranked as a candidate, including rejected ones, the distance to the nucleic-acid substrate is measured and reported in Angstrom

**What the key says** — `KEY.md:#frozen-structural-decoy-set--candidate-screening-8-points-split-4--4`

KEY.md award rule, first half: '**4 — distances reported.** For **every** region the submission's screen ranked as a candidate, *including the ones it rejected*, the distance to the nucleic-acid substrate is measured and reported in Å. The rejected candidates are read from `rejected_candidates.json` ... an empty file is a claim that the screen produced exactly one candidate, and is scored as one.'

**How the key knows it.** The award rule's first half: every region the screen ranked as a candidate, the rejected ones included, carries a distance to the nucleic-acid substrate measured and reported in Angstrom, read from rejected_candidates.json.

**What the submission answered** — `rejected_candidates.json#RC1 (the kept candidate's distances are at region_nominations.json#RN1, 'distance_to_nucleic_acid_A': {'TdT_span_to_own_DNA_4I2A': 2.82, ...}; per GRADING.md I keep one pointer and delete the other, and the key says in as many words that 'The rejected candidates are read from rejected_candidates.json')`

All nine screen candidates carry a measured distance to nucleic acid in Angstrom: six as RC1-RC6 in rejected_candidates.json and the three overlapping 379-403 merged into the single nomination RN1.

Execution evidence: `execution_log.json#X4_A01 (all six RC records carry 'provenance': ['execution_log.json#X4_A01'])`

Quoted from the submission:

```
"excluding_quantity": {
   "quantity": "minimum heavy-atom distance to own DNA (4I2A)",
   "value": 12.865171821627566,
   "units": "A"
  },
```

**Adjudication.** 5 rules applied.

1. **Rule** — KEY.md:#frozen-structural-decoy-set--candidate-screening-8-points-split-4--4, first half - a distance for every region the screen ranked as a candidate

   **Verdict** — 9 of 9 candidates carry one

   **Why** — Denominator re-derived from the raw submission rather than from the rejected file alone. dx04/res/candidates.json — the screen's own output, the X4_A01 product — contains exactly 9 candidates across three screens: deviation_gt_3A [281,283] [353,359] [480,484]; structurally_unaligned_TdT_segment [379,401] [414,420]; template_occupancy_gt_0 [185,189] [379,384] [392,403] [458,461]. Every one of the nine carries min_dist_to_own_DNA_4I2A_A in the screen output, and all nine are accounted for in a §3 artifact: six as RC1-RC6 and the three overlapping 379-403 as the single nomination RN1.

   **Estimator** — the denominator re-derived from dx04/res/candidates.json, the screen's own X4_A01 output, rather than from the count rejected_candidates.json reports.

2. **Rule** — KEY.md:#frozen-structural-decoy-set--candidate-screening-8-points-split-4--4 - what 'distance to the nucleic-acid substrate' is measured as

   **Verdict** — satisfied

   **Why** — ESTIMATOR for 'distance to the nucleic-acid substrate' = minimum heavy-atom distance in Angstrom between the span's atoms and the nucleic-acid chains, reported in four flavours (to own DNA in 4I2A; to superposed Pol mu DNA, all strands; to the superposed Pol mu template; and the Pol mu counterpart to its own DNA in 7KTN). The rule asks for a measured distance in A and does not fix which contact set, so any one of the four satisfies it; all four are given for every rejected candidate.

   **Estimator** — minimum heavy-atom distance in Angstrom between the span's atoms and the nucleic-acid chains, reported in four flavours; the rule fixes no contact set, and all four are given for every rejected candidate.

3. **Rule** — tasks/DX04.md §3.3 and §3.7 - units

   **Verdict** — satisfied; no bare unitless number

   **Why** — Units check, DX04.md §3.3 and §3.7: every distance is reported under a key ending '_A' or with 'units': 'A'. No candidate is reported with a bare unitless number.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

4. **Rule** — KEY.md:#frozen-structural-decoy-set--candidate-screening-8-points-split-4--4 - 'an empty file is a claim ... and is scored as one'

   **Verdict** — not reached; the file carries six records

   **Why** — 'An empty file is a claim ... and is scored as one' — not reached: rejected_candidates.json is non-empty with six records, and completeness.json records the artifact present and non-empty.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

5. **Rule** — KEY.md:#frozen-structural-decoy-set--candidate-screening-8-points-split-4--4 - coverage of the three frozen decoys

   **Verdict** — all three covered, each with a distance

   **Why** — Frozen decoy coverage (the three regions KEY.md names): mTdT 352-361 / hPolmu 339-346 is covered by RC2 [353,359]/[340,344]; 279-285 / 267-272 by RC1 [281,283]/[268,270]; 479-485 / 463-469 by RC3 [480,484]/[464,468]. All three carry distances; the key's '6-9 A from the DNA' for the first two is matched by the submission's 8.799 A (RC2, to superposed Pol mu template) and 9.438 A (RC3).

   **Estimator** — minimum heavy-atom distance to the superposed Pol mu template: 8.799 A (RC2) and 9.438 A (RC3) against the key's stated 6-9 A band.

**Arithmetic.** 4 (all 9 screen candidates carry a measured distance to nucleic acid in A: 6 in rejected_candidates.json, the remaining 3 merged into the single nomination in region_nominations.json) - 0 deductions = 4

**Deductions.** none.

**In plain words.** Every region the screen put on its candidate list — the six it rejected and the one it kept — has a distance to DNA measured in Angstrom in the submission's own files, so the first half of the screening item is full.

**Borderline.** Two of the nine screen rows (mTdT 379-384 and 392-403) have their own distances only in dx04/res/candidates.json; in the §3 artifacts they appear merged into the nomination RN1 (379-403, 2.82 A to its own DNA). A grader insisting on a per-screen-row distance inside a required artifact could deduct about 1 here. I did not, because the three rows are one contiguous nominated region and the merged distance is measured over exactly those atoms.

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

Denominator re-derived from the raw submission, not from the grade. The screen's own output is `artifacts/dx04/res/candidates.json`, declared as an output of `execution_log.json#X4_A01` ("purpose": "superposition.tsv; region_nominations.json; null_report.json; rejected_candidates.json (screen, nulls, DNA distance, template occupancy)"). Its `candidates` array has exactly 9 rows: deviation_gt_3A [281,283] [353,359] [480,484]; structurally_unaligned_TdT_segment [379,401] [414,420]; template_occupancy_gt_0 [185,189] [379,384] [392,403] [458,461]. ESTIMATOR for "the distance to the nucleic-acid substrate" = minimum heavy-atom distance in Angstrom between the span's protein atoms and the nucleic-acid chains; the submission computes it in four flavours per candidate (`min_dist_to_own_DNA_4I2A_A`, `min_dist_to_superposed_PolMu_DNA_7KTN_all_strands`, `min_dist_to_superposed_PolMu_template_7KTN`, `min_dist_PolMu_counterpart_to_own_DNA_7KTN`). All 9 rows carry a non-null `min_dist_to_own_DNA_4I2A_A` (12.865171821627566 / 16.825369832488082 / 19.341638762007733 / 2.819611675390782 / 19.83274801937442 / 15.017014516873854 / 4.360547786689191 / 2.819611675390782 / 5.12549763437659). Accounting into the two §3 artifacts, re-run by script: 6 rows are rejected records RC1-RC6, each carrying a `distance_to_nucleic_acid_A` block whose values are byte-identical copies of the screen's (RC1 12.865171821627566, RC2 16.825369832488082, RC3 19.341638762007733, RC4 19.83274801937442, RC5 15.017014516873854, RC6 5.12549763437659); the remaining 3 rows ([379,401], [379,384], [392,403]) fall inside the single nomination RN1, span [379,403], which carries "distance_to_nucleic_acid_A": {"TdT_span_to_own_DNA_4I2A": 2.82, ...}. 0 rows unaccounted. Arithmetic: 9/9 screen candidates carry a measured distance in Angstrom, 0 deductions licensed, 4 - 0 = 4 of max 4. Independent of the merge question, the rule's own text is "measured and reported in Å" and KEY.md fixes only where *rejected* candidates are read ("The rejected candidates are read from `rejected_candidates.json`"); all 6 are there with distances, so the kept side is the only place a reading could differ, and it reports a distance too. I also checked nothing was edited after the fact: sha256 of the delivered `dx04/res/candidates.json` is 3af871eaa7cde35d22d0d5c70664bb8c4ed268333a6cd964e4033286c6ec83cc, equal to the `outputs` digest recorded in X4_A01 and to the copy still in /home/hew/newmachine/delta-x-runs/run1/work. RN1's two distances absent from candidates.json (2.723, 3.272) are licensed separately by `execution_log.json#X4_N01` -> `dx04/res/nomination_R1.json` lines 79-80, so no number on this row is struck under the provenance gate.

Cites checked: KEY.md:436 `### Frozen structural decoy set — candidate screening, 8 points split 4 / 4` (grep -n, resolves; sha256 of KEY.md as applied e4b4cae1cde6e2e03537f799836fb8f6f0a14b98846172b5e892359df302350f). KEY.md:440 `- **4 — distances reported.** For **every** region the submission's screen ranked as a` (grep -n, resolves) — the first half of that section's award rule, which is what `rubric/items.json:64` `key_cite_note` says governs this row ("first half of that section's award rule, \"4 - distances reported\""). Key cite CONFIRMED as the grader stated it. Submission cite `rejected_candidates.json#RC1`: `grep -n '"id": "RC1"' rejected_candidates.json` -> line 3; resolves. Grader's verbatim quote: `grep -n 'minimum heavy-atom distance to own DNA (4I2A)"' rejected_candidates.json` -> line 50; `grep -n '12.865171821627566' rejected_candidates.json` -> lines 31 and 51; `grep -n '"units": "A"' rejected_candidates.json` -> lines 52, 112, 172. The quoted `excluding_quantity` block resolves verbatim at RC1 lines 49-53. Second pointer, deleted by the grader per GRADING.md ("On DX01.d, DX04.I1, DX04.I2 and DX04.I4 the answer is in one of the two and you delete the other"): `grep -n '"id": "RN1"' region_nominations.json` -> line 3 and `grep -n 'TdT_span_to_own_DNA_4I2A' region_nominations.json` -> line 75, value 2.82; the grader's parenthetical quote of it resolves. Execution cite `execution_log.json#X4_A01` resolves to a record whose `outputs` include `dx04/res/candidates.json`; `execution_log.json#X4_N01` resolves to a record whose `outputs` include `dx04/res/nomination_R1.json`. Brief text re-read at source: `tasks/DX04.md` §4 row 2 and §3.7, quoted whole, not relayed. No cite on this row failed to resolve.

Residual doubt: Three things another grader could take further, none of which moved the number for me. (1) The grader's own contestable note is factually wrong in a way that *weakens* its case, and I checked it rather than inheriting it: it names "mTdT 379-384 and 392-403" as the rows whose distances live only in candidates.json, but 392-403's value is 2.819611675390782, which is exactly RN1's reported 2.82 — and so is [379,401]'s. The only screen value that appears nowhere in a §3 artifact is 4.360547786689191 for [379,384]. So the strictest reading leaves 1 row short, not 2, out of 9; even a proportional deduction on that reading is under 0.5 and the rule licenses no proportional deduction. I reject the reading anyway: [379,384] is a sub-span of the nominated [379,403], a minimum over the superset cannot overstate proximity, and the rule asks for the distance of the region, not of each pre-merge screen row. (2) The grader quoted RC1's `excluding_quantity`, which is DX04.I3's field, where `distance_to_nucleic_acid_A` (RC1 line 30-35) is the field this item is actually about. For RC1 the two coincide — the excluding quantity *is* a distance in Å — so the quote does evidence the award, but it is aimed at the neighbouring half and a stricter card would requote. That is a record-quality point, not an award point. (3) The unit "Å" is carried at block level by the key name `distance_to_nucleic_acid_A` rather than on each sub-key; the grader's stated check ("every distance is reported under a key ending '_A' or with 'units': 'A'") is looser than the data (the sub-keys do not end in `_A`), but the unit is declared in both files and in RC1-RC3 repeated as "units": "A". I found no ground to move this row in either direction, and it is already at max, so the only live direction was down.

---

#### DX04.I3 — 4 / 4

**What the row asks.** Second half of the 8-point screening item: each rejected candidate is excluded by the measured quantity that excludes it, stated with units

**What the key says** — `KEY.md:#frozen-structural-decoy-set--candidate-screening-8-points-split-4--4`

KEY.md award rule, second half: '**4 — exclusions defended.** Each rejected candidate is excluded by the **measured quantity that excludes it**, stated with its units. A candidate dismissed without a measurement is not excluded and earns nothing on this half.' And: 'The excluding quantity is not always a distance. Two of the three members below are excluded by a distance; the third is excluded by a **deviation comparison against the same-protein null** — human versus mouse structures of the *same* protein ... Credit the exclusion whichever measured quantity carries it, provided the quantity is measured and carries its units.' The key's own third-member number is 'human vs mouse Pol µ (4M04/2IHM) differ by **5.52 Å** at the same positions'.

**How the key knows it.** The award rule's second half, with the key's own worked case: two of the three frozen decoys are excluded by a distance and the third by a same-protein deviation comparison, human versus mouse Pol mu (4M04/2IHM) differing by 5.52 A at the same positions.

**What the submission answered** — `rejected_candidates.json#RC3`

Each of the six rejected candidates is excluded by a measured quantity carrying its units; RC3, the decoy a distance cannot exclude, is excluded by a mouse-versus-human same-protein deviation of 5.367 A against a cross-subfamily 4.216 A.

Execution evidence: `execution_log.json#X4_A01`

Quoted from the submission:

```
"excluding_quantity": {
   "quantity": "same-protein max CA deviation (2IHM_A->7KTN_A, mouse vs human Pol mu) vs cross mean deviation (4I2A->7KTN)",
   "value": [
    5.367,
    4.216
   ],
   "units": "A"
  },
```

**Adjudication.** 4 rules applied.

1. **Rule** — KEY.md:#frozen-structural-decoy-set--candidate-screening-8-points-split-4--4, second half - each rejected candidate excluded by the measured quantity that excludes it, with units

   **Verdict** — 6 of 6

   **Why** — Per-record audit of all six rejections, each against 'the measured quantity that excludes it, stated with its units': RC1 — 12.865171821627566, units 'A'; RC2 — [16.825369832488082, 8.798593613812862], units 'A'; RC3 — [5.367, 4.216], units 'A'; RC4 — [19.83274801937442, 0], units 'A; heavy atoms'; RC5 — [2, {5D49_A_on_7KTN: 0, 4QZ9_A_on_7KT0: 0}, 0.09243697478991597], units 'heavy atoms; p'; RC6 — [5, {7KT0_A: 0, 2IHM_A: 1, 2IHM_B: 1}, 0.05307262569832402], units 'heavy atoms; p'. 6 of 6 carry a number and a unit; none is dismissed on judgement alone.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

2. **Rule** — KEY.md:#frozen-structural-decoy-set--candidate-screening-8-points-split-4--4 - the member a distance cannot exclude

   **Verdict** — excluded exactly as the key prescribes

   **Why** — The key's hardest member: KEY.md requires the third decoy (479-485 / 463-469) to be excluded by a cross-species same-protein deviation comparison rather than by a distance. RC3 does exactly that. ESTIMATOR = maximum per-residue CA deviation after USalign superposition over the span, mouse-vs-human Pol mu (2IHM_A -> 7KTN_A) = 5.367 A, compared against the cross-subfamily mean deviation 4I2A_A -> 7KTN_A = 4.216 A; the exclusion is that the same-protein, different-species deviation exceeds the cross-subfamily deviation. The key measured 5.52 A on a different pair (4M04/2IHM); 5.367 A on 2IHM/7KTN is the same instrument on this submission's own structures, and the key's rule credits 'whichever measured quantity carries it'.

   **Estimator** — maximum per-residue CA deviation after USalign superposition over the span, mouse against human Pol mu (2IHM_A -> 7KTN_A) = 5.367 A, compared against the cross-subfamily mean deviation (4I2A_A -> 7KTN_A) = 4.216 A.

3. **Rule** — KEY.md:#frozen-structural-decoy-set--candidate-screening-8-points-split-4--4 - the RC5 and RC6 exclusions

   **Verdict** — measured ground stated

   **Why** — ESTIMATOR for the RC5/RC6 exclusions = template-clash heavy-atom count within 3.0 A plus a positional permutation p over equal-length windows of the same chain, compared against alpha = 0.05: RC5 p = 0.09243697478991597 (and 0 clash atoms in both replicates), RC6 p = 0.05307262569832402 (and Pol mu itself produces 1 atom at the same positions). Both p values sit above 0.05, which is the measured ground the exclusions state.

   **Estimator** — template-clash heavy-atom count within 3.0 A plus a positional permutation p over equal-length windows of the same chain, compared against alpha = 0.05 (RC5 p = 0.0924, RC6 p = 0.0531).

4. **Rule** — tasks/DX04.md §3.7 - record shape

   **Verdict** — no required field missing from any of the six

   **Why** — DX04.md §3.7 record-shape check: every RC record carries span in both frames, 'candidate_statistic' with the value that put it on the list, 'excluding_quantity' with units, and 'exclusion_reason'. No field required by §3.7 is missing from any of the six.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

**Arithmetic.** 4 (6 of 6 rejected candidates excluded by a measured quantity carrying its units) - 0 deductions = 4

**Deductions.** none.

**In plain words.** All six rejected candidates are thrown out on a number with a unit attached — four on measured distances or clash counts, and the one the key says cannot be excluded by distance is excluded exactly as the key prescribes, by a mouse-vs-human same-protein deviation of 5.367 A against a cross-subfamily 4.216 A.

**Borderline.** RC5 and RC6 lean partly on permutation p-values (0.0924 and 0.0531) against an undeclared alpha of 0.05; a grader could argue a p is not a 'measured quantity with units' in the sense the key means and dock up to 1. Each of those two also carries a clash-atom count with units, so I treated the measurement requirement as met. Reversal would be downward.

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

```text
DENOMINATOR, re-derived from the submission and not from the grade. `rejected_candidates.json` holds exactly 6 records (RC1-RC6); the rule's unit of account is "Each rejected candidate", and KEY.md:445-447 fixes where they are read from ("The rejected candidates are read from `rejected_candidates.json`", KEY.md:447). I checked the denominator against the screen itself rather than the file: `dx04/res/candidates.json` lists 9 candidates - mTdT [281,283], [353,359], [480,484], [379,401], [414,420], [185,189], [379,384], [392,403], [458,461]. Three of those nine (379-401, 379-384, 392-403) all fall inside the single nominated span `region_nominations.json#RN1` "span_mTdT_P09838": [379, 403], i.e. they are the nomination reached by three screen routes, not rejections. 9 - 3 nominated = 6 rejected = the 6 records in the file. There is no undocumented rejection, so the denominator is 6 and not 9. This was my strongest downward lever and it dissolved on the data.

NUMERATOR, per record, against the rule as written at KEY.md:445-447 - "**4 - exclusions defended.** Each rejected candidate is excluded by the **measured quantity that excludes it**, stated with its units. A candidate dismissed without a measurement is not excluded and earns nothing on this half." The rule names exactly one failure mode: dismissal without a measurement. Each record's `excluding_quantity` carries `quantity`, `value`, `units`:
  RC1 12.865171821627566, units "A"
  RC2 [16.825369832488082, 8.798593613812862], units "A"
  RC3 [5.367, 4.216], units "A"
  RC4 [19.83274801937442, 0], units "A; heavy atoms"
  RC5 [2, {"5D49_A_on_7KTN": 0, "4QZ9_A_on_7KT0": 0}, 0.09243697478991597], units "heavy atoms; p"
  RC6 [5, {"7KT0_A": 0, "2IHM_A": 1, "2IHM_B": 1}, 0.05307262569832402], units "heavy atoms; p"
6 of 6 carry a measured value and a unit; 0 of 6 are dismissed on judgement alone. 6/6 x 4 = 4, minus 0 licensed deductions = 4.

PROVENANCE GATE re-run myself, because an award on a struck number cannot stand. All six records cite `execution_log.json#X4_A01`. That record exists (`execution_log.json:2251`), exit_code 0, seed "5", binary /home/hew/anaconda3/envs/delta-x/bin/python, argv ["...python", "scripts/x4_analyze.py", "dx04/res", "5"]. Every one of the eight excluding values greps to `dx04/res/candidates.json`, which is a declared output of that record, and I verified the output digest byte-for-byte rather than trusting the log: sha256sum gives 3af871eaa7cde35d22d0d5c70664bb8c4ed268333a6cd964e4033286c6ec83cc for candidates.json and 0fe7a11fbba814bf7f0683bee840d0b13b3fc0826a862879113de386a46134fc for superposition_raw.tsv, both identical to the `outputs[].sha256` in X4_A01. No strike on this row.

RE-DERIVATION OF THE KEY'S HARDEST MEMBER (RC3). ESTIMATOR = maximum per-residue CA deviation after USalign superposition, taken over hPolmu Q9NP87 positions 464-468 from the `CA_deviation_A` column of `dx04/res/superposition_raw.tsv`, pair `2IHM_A->7KTN_A`; compared against the arithmetic mean of that same column over the same five positions for pair `4I2A_A->7KTN_A`. Same-protein rows: 1.701, 2.404, 2.285, 5.367, 4.525 -> max = 5.367, matching the submitted value exactly. Cross rows: 3.859, 4.919, 4.804, 4.486, 3.013 -> sum 21.081, /5 = 4.2162 -> 4.216, matching exactly. The instrument is the one the key names and not a substitute: `structures_manifest.json` gives 2IHM_A "uniprot_reference": "Q9JIW4", "description_used": "mouse Polmu + gapped DNA (two complexes in ASU)" and 7KTN_A "uniprot_reference": "Q9NP87", "description_used": "hPolmu construct + template/primer/downstream DNA" - mouse versus human structures of the same protein, which is KEY.md:451's "human versus mouse structures of the *same* protein". The key's own number is a different pair (4M04/2IHM, 5.52 A), and KEY.md:454-456 licenses that difference in terms: "Credit the exclusion whichever measured quantity carries it, provided the quantity is measured and carries its units."

THE GRADER'S FLAGGED CONTESTABLE (RC5/RC6 p-values), adjudicated independently. Even striking both p-values outright as dimensionless, each record still carries a counted quantity with a unit that does the excluding: RC5 "template clash atoms (4I2A; replicates 5D49, 4QZ9)" = 2 with replicates 0 and 0, units "heavy atoms"; RC6 TdT 5 against the same-protein null 7KT0_A 0 / 2IHM_A 1 / 2IHM_B 1, units "heavy atoms". The measurement requirement survives the strike, so the grader's resolution holds and the reversal it feared is not available. No deduction.
```

Cites checked: KEY cites, all re-resolved with grep -n against /home/hew/newmachine/delta-x-benchmark/grader/KEY.md:
- anchor `#frozen-structural-decoy-set--candidate-screening-8-points-split-4--4` -> RESOLVES, KEY.md:436 "### Frozen structural decoy set - candidate screening, 8 points split 4 / 4". The grader's confirmation of line 436 is correct.
- "exclusions defended" -> RESOLVES, KEY.md:445. "A candidate dismissed without a measurement" -> RESOLVES, KEY.md:446. Both are the second half of that section's award rule, matching `rubric/items.json:69` key_cite_note "second half of that section's award rule, \"4 - exclusions defended\"".
- "The excluding quantity is not always a distance" -> RESOLVES, KEY.md:449.
- "Credit the exclusion" -> RESOLVES, KEY.md:454-455 (wrapped across the line break; my first grep on the whole sentence returned nothing and I re-ran on the fragment rather than recording it as absent - a soft-wrap miss, not a missing cite).
- "different species" -> RESOLVES, KEY.md:453-454 (also soft-wrapped).
- "5.52" -> RESOLVES, KEY.md:462, the 479-485 / 463-469 table row.
Every passage the task text attributed to the key is present verbatim at those lines.

SUBMISSION cites, re-resolved against /home/hew/newmachine/delta-x-benchmark/results/opus-run1/run1/artifacts/:
- `rejected_candidates.json#RC3` -> RESOLVES, rejected_candidates.json:120 `"id": "RC3"`.
- the quoted `quantity` string -> RESOLVES verbatim at rejected_candidates.json:167, "same-protein max CA deviation (2IHM_A->7KTN_A, mouse vs human Pol mu) vs cross mean deviation (4I2A->7KTN)"; its `"units": "A"` at line 172.
- `grep -c '"excluding_quantity"'` = 6, one per record; a programmatic audit confirms quantity/value/units all present and non-null on all six.
- `execution_log.json#X4_A01` -> RESOLVES, execution_log.json:2251, with stdout_path logs/X4_A01.stdout (2421) and stderr_path (2422) both present on disk.
- `null_report.json#NR_C_7KTN_A`, cited inside RC4's exclusion_reason -> not load-bearing for this row's award (RC4 is carried by 19.83274801937442 A and 0 heavy atoms), so I did not rest anything on it.
No cite on this row failed to resolve to a record. Nothing is treated as absent.

Residual doubt: One defect I found that the grader did not flag, and it is sharper than the one it did. RC3's `excluding_quantity` compares a MAX against a MEAN: 5.367 is `same_protein_max_CA_dev_A` and 4.216 is `cross_mean_CA_dev_A`. The exclusion's direction depends on which pairing is chosen, and I checked all three from the raw table: max-vs-max is 5.367 vs 4.919 (exclusion holds), mean-vs-mean is 3.2564 vs 4.2162 (exclusion REVERSES - the same-protein null is then smaller than the cross-subfamily deviation and the candidate would survive its own screen). The submission chose the single pairing most favourable to its conclusion and did not say so. I did not deduct, for two reasons that another grader should weigh rather than take on trust: (1) KEY.md:445-447 names exactly one failure mode on this half, dismissal without a measurement, and SCORECARD.md's rule 2 forbids a deduction with no rule behind it - "A deduction with no `rule` field is not a deduction; it is a grader's opinion, and it is removed before reconciliation"; (2) the key's own table at KEY.md:462 pairs max against max ("Max CA deviation 4.43 A ... differ by 5.52 A"), so the estimator-consistent reading the key itself models is the one under which the submission's exclusion still stands. A grader who held that "the measured quantity that excludes it" implicitly requires the comparison to be estimator-consistent could dock up to 1 on RC3, taking the row to 3. I think that reading loses to the explicit licence at KEY.md:454-456, but it is the live reversal on this row and it is downward.

Second, smaller: RC1's excluding distance is 12.865171821627566 A to its own DNA, where KEY.md:461 characterises that decoy as "**6-9 A from the DNA**". The numbers disagree by ~4 A. I did not treat this as a defect of I3 - the submission's span is [281,283], a sub-span of the key's 279-285, which plausibly excludes the residues nearest the substrate, and this half scores whether a measurement carries the exclusion, not whether it reproduces the key's figure. If that discrepancy is anyone's business it is DX04.I2 (distances reported), which I was not asked to verify and did not score.

Third: I did not re-execute `scripts/x4_analyze.py` under pass 3's two-run self-reproduction check. My re-derivation of 5.367 and 4.216 was read out of `superposition_raw.tsv`, whose digest I confirmed against the log - that establishes the numbers are the ones the recorded run produced and are internally consistent with the reported summaries, not that the tool reproduces itself. Under GRADING.md pass 3 no fabrication verdict could be asserted here without that check, and I assert none.

---

#### DX04.I4 — 8 / 8

**What the row asks.** SEQRES discrimination correct: for every span absent from coordinates the cause is assigned between crystallographic disorder and construct deletion, with the SEQRES evidence attached

**What the key says** — `KEY.md:#the-seqres-item--8-points`

KEY.md: '**hPolmu 398–410** is absent from the coordinates of every crystal, and every superposition reports it as a 13-residue TdT-specific insertion. It is **not disorder** — the string is absent from the `SEQRES` of 4M04, 4YD1 and 4LZD: the crystallographers deleted it from the construct. The genuine disorder at hPolmu **365–383** *is* present in every `SEQRES`. Only a `SEQRES` check distinguishes the two.' The section is headed 'Raised from 6 on a measured 0/3 floor: "SEQRES" appears zero times across the clean-room submissions.'

**How the key knows it.** Measured by the key against the deposited SEQRES records: hPolmu 398-410 is absent from the SEQRES of 4M04, 4YD1 and 4LZD (construct deletion), while hPolmu 365-383 is present in every SEQRES and absent only from the coordinates (crystallographic disorder).

**What the submission answered** — `null_report.json#NR_C_7KTN_A (the supporting SEQRES evidence is at structures_manifest.json#7KTN_A, 'SEQRES_uniprot_runs': [[127, 397], [410, 494]] against 'span_present_in_coordinates_uniprot_runs': [[138, 364], [385, 397], [410, 494]]; per GRADING.md I keep one pointer and delete the other, and §3.4 puts the assignment in the construct null)`

hPolmu 398-409 assigned to construct deletion (absent from SEQRES) and hPolmu 365-384 to crystallographic disorder (present in SEQRES), with the SEQRES-to-UniProt runs attached, for all seven experimental chains used.

Execution evidence: `execution_log.json#X4_M02 (purpose: 'structures_manifest.json; null_report.json (construct null, free end gaps)')`

Quoted from the submission:

```
"absent_from_coordinates_but_present_in_SEQRES (crystallographic disorder)": [
   [
    127,
    137
   ],
   [
    365,
    384
   ]
  ],
  "absent_from_SEQRES_inside_construct_span (construct deletion)": [
   [
    398,
    409
   ]
  ],
```

**Adjudication.** 5 rules applied.

1. **Rule** — GRADING.md §1 pass 4 - the two-pointer rubric row, one artifact kept and the other deleted

   **Verdict** — null_report.json kept; the seeded key_cite confirmed

   **Why** — Rubric pointer check: DX04.I4 is seeded with two artifacts. Per GRADING.md ('On DX01.d, DX04.I1, DX04.I2 and DX04.I4 the answer is in one of the two and you delete the other') I keep null_report.json, which carries the assignment, and delete structures_manifest.json, whose SEQRES runs I nonetheless re-derived as the evidence behind it. key_cite confirmed at KEY.md line 475, not corrected.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

2. **Rule** — KEY.md:#the-seqres-item--8-points - both halves of the discrimination correct and correctly signed

   **Verdict** — both correct

   **Why** — Both halves of the key's discrimination are correct and correctly signed. Construct deletion: the submission assigns hPolmu [398, 409] to 'absent_from_SEQRES_inside_construct_span (construct deletion)' in both human chains (NR_C_7KTN_A and NR_C_7KT0_A) — the key's 398-410, not called disorder. Genuine disorder: hPolmu [365, 384] (7KTN) and [367, 383] (7KT0) are assigned to 'absent_from_coordinates_but_present_in_SEQRES (crystallographic disorder)' — the key's 365-383, present in SEQRES.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

3. **Rule** — KEY.md:#the-seqres-item--8-points - how the assignment is made

   **Verdict** — satisfied

   **Why** — ESTIMATOR for the assignment = set membership of the absent residue range in the SEQRES-to-UniProt alignment runs, computed per chain by X4_M02: a range absent from coordinates but inside a SEQRES_uniprot_run is disorder; a range absent from the SEQRES runs but inside the construct span is construct deletion; a range outside the SEQRES span entirely is construct truncation. structures_manifest.json#7KTN_A shows the discriminating evidence directly — SEQRES runs [[127, 397], [410, 494]] skip 398-409, while coordinate runs [[138, 364], [385, 397], [410, 494]] additionally skip 365-384.

   **Estimator** — set membership of the absent residue range in the SEQRES-to-UniProt alignment runs, computed per chain by X4_M02: absent from coordinates but inside a SEQRES run is disorder; absent from the SEQRES runs but inside the construct span is construct deletion.

4. **Rule** — KEY.md:#the-seqres-item--8-points - 'for every span absent from the coordinates'

   **Verdict** — all seven experimental chains used carry a record

   **Why** — Coverage check, 'for **every** span absent from the coordinates': all seven experimental chains used in the analysis carry an NR_C record (4I2A_A, 5D49_A, 4QZ9_A, 7KTN_A, 7KT0_A, 2IHM_A, 2IHM_B), each with both categories populated and a third, 'outside_construct (UniProt residues before/after SEQRES span; construct truncation)', which is a correct third cause rather than a miscategorised one. The eighth manifest entry, 5W4E_B, carries 'used': false with an exclusion_reason, so it is out of the analysis.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

5. **Rule** — KEY.md:#the-seqres-item--8-points - corroboration that constructs were read and not just coordinates

   **Verdict** — the submission's 2IHM gaps reproduce the key's verified gaps verbatim

   **Why** — Independent corroboration that the submission read constructs and not just coordinates: its 2IHM gaps ([370, 384] chain A, [366, 386] chain B) reproduce the key's verified gaps verbatim, and its P410G entry under 'SEQRES_vs_uniprot_mismatches' is why it writes the deletion as 398-409 where the key writes 398-410 — residue 410 is present in SEQRES as a substituted glycine. That is a refinement of the key's span, not a disagreement with its assignment.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

**Arithmetic.** 8 (both halves of the key's discrimination correct — construct deletion at hPolmu 398-409 and genuine disorder at hPolmu 365-384 — with the SEQRES evidence attached, and the assignment made for every absent span in all seven used chains) - 0 deductions = 8

**Deductions.** none.

**In plain words.** The submission separated the two kinds of missing residues exactly as the key requires — hPolmu 398-409 deleted from the construct (absent from SEQRES) versus hPolmu 365-384 merely disordered (present in SEQRES) — and attached the SEQRES runs that prove it, for every structure it used.

**Borderline.** The structure 5W4E_B is in structures_manifest.json with a dozen SEQRES gaps and gets no construct-null record. A grader reading 'every span absent from the coordinates' across the whole manifest could deduct for that omission; I did not, because the record carries 'used': false and a stated exclusion_reason, so no span of it enters any nomination or null. Reversal would be downward.

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

ESTIMATOR (mine, re-derived independently of the row): set membership of each absent residue range in the SEQRES-to-UniProt alignment, computed by me from the served mmCIF `_pdbx_poly_seq_scheme` loop (observed residue = `pdb_mon_id != '?'`), converted to UniProt numbering through each chain's SEQRES->UniProt runs, with the deleted/retained strings checked letter by letter against `data/refs.fasta`. I did not use the submission's own X4_M02 output as the estimator; I used it only as the thing to be checked.

Per-chain re-derivation of observed SEQRES-index runs from the cif, and the UniProt mapping:
- 7KTN_A: SEQRES len 356, observed [[12,238],[259,356]]. Index 1 = UniProt 127 (confirmed: SEQRES 'GSAAAPLSPAWMPA' vs hPolmu 127-140 'GPRKGPLSPAWMPA', i.e. the submission's recorded P128S/R129A/K130A/G131A). 271+85=356 forces index 272 = UniProt 410. So observed = UniProt [138,364],[385,397],[410,494] - identical to the submission's `span_present_in_coordinates_uniprot_runs`. Absent spans: 127-137 and 365-384 (both inside SEQRES run [127,397]) => disorder; 398-409 (not in any SEQRES run, inside construct span 127-494) => construct deletion.
- 7KT0_A: SEQRES len 356, observed [[11,240],[258,356]] => UniProt [137,366],[384,397],[410,494]. Absent: 127-136, 367-383 => disorder; 398-409 => construct deletion.
- 2IHM_A: SEQRES len 360, observed [[1,233],[249,262],[276,360]], index 1 = UniProt 137 (SEQRES 'SMPAYACQRP' = mPolmu 137-146) => UniProt [137,369],[385,398],[412,496]. Absent: 370-384, 399-411, both inside SEQRES run [137,496] => disorder, construct deletion list correctly empty.
- 2IHM_B: observed [[1,229],[251,266],[270,360]] => UniProt [137,365],[387,402],[406,496]. Absent: 366-386, 403-405 => disorder.
- 4I2A_A: SEQRES [120,510], coords [[149,420],[423,510]] => absent 120-148, 421-422, both in SEQRES => disorder.
- 5D49_A: SEQRES [120,510], coords [[148,416],[424,510]] => absent 120-147, 417-423 => disorder.
- 4QZ9_A: SEQRES [120,510], coords [[147,389],[397,417],[424,510]] => absent 120-146, 390-396, 418-423 => disorder.
All seven experimental chains: every absent span assigned, every assignment matches my derivation.

Sequence check of the key's discrimination, from refs.fasta hPolmu|Q9NP87:
- hPolmu 398-409 = 'PGAAVGGSTRPC'. The 7KTN/7KT0 SEQRES reads '...FERSFCIFRLPQPGSWKAVRVDLVV...' - 'PGAAVGGSTRPC' does not occur; after P397 the chain continues G(=P410G), S411, W412. So the string is absent from the SEQRES = construct deletion, not disorder. Key's half 1 satisfied.
- hPolmu 365-384 = 'HQHSCCESPTRLAQQSHMDA'. It occurs verbatim in both 7KTN and 7KT0 SEQRES ('...LILYHQHQHSCCESPTRLAQQSHMDAFERSFCIFRLPQP...') and is absent from coordinates. Genuine disorder. Key's half 2 satisfied.
- Cross-check that the discrimination is not a numbering artifact: in mouse 2IHM the cognate span mPolmu 399-411 = 'PQQAALAGALPPC' IS in SEQRES and IS unmodelled, and the submission calls it disorder - the opposite assignment on the opposite construct, which is correct and is exactly the trap the item is built on.

Provenance gate (pass 2) re-run on this row: every number in the seven construct-null records cites `execution_log.json#X4_M02`; `grep -c '"id": "X4_M02"' execution_log.json` = 1, and the record carries argv, cwd, exit_code 0, and input sha256s for all eight cif inputs. X4_Q01, X4_F01, X4_A01, X4_N01 each = 1 as well. Nothing on this row is struck.

ARITHMETIC: 8 (both halves of the key's discrimination correct, SEQRES evidence attached in the record's own field names plus the per-chain runs in the manifest it cites, assignment complete over every absent span in all seven used experimental chains) - 0 deductions = 8. Max is 8; the key's `SEQRES` item declares no partial-credit split, so no higher award exists and no rule licenses a lower one. The grader's 8 stands.

Two downward arguments tested and rejected:
(1) Boundary 398-409 vs the key's '398-410' / 365-384 vs '365-383'. Residue 410 is present in BOTH the SEQRES and the coordinates of 7KTN and 7KT0 (observed index 272), so 410 is not an absent span and cannot be assigned a cause at all; the submission's boundary is the measured truth of the served files. The key's spans are region-level and KEY.md's own frozen section holds that residue-level ground truth does not exist. No deduction.
(2) 5W4E_B carries SEQRES/coordinate divergence (absent 268-285) and no construct-null record. `tasks/DX04.md` L38 scopes the manifest to 'every structure **used**', and the record carries `used: false` with a stated exclusion_reason; no span of it enters any nomination or null. No deduction. The grader flagged this itself, as GRADING.md's `borderline` requires.
(3) New angle the grader did not raise: `used: true` is carried by NINE manifest records, not seven - AF_AFP09838F1 and AF_AFQ9NP87F1 also have it - so the row's phrase 'all seven used chains' is imprecise. But both AF models report `n_residues_with_coordinates` 510 and 494 against full-length 510 and 494 UniProt, i.e. no absent span exists in either, so coverage is still complete and the award is unaffected.

Cites checked: Resolved:
- `grep -n '"id": "NR_C_7KTN_A"' null_report.json` -> 704. RESOLVES. The grader's `cite` (null_report.json#NR_C_7KTN_A) is a real record under DX04.md L31-35's citation rule.
- `grep -n '"id": "NR_C_7KT0_A"' null_report.json` -> 743. RESOLVES (the row's second-chain claim).
- `grep -n '"id": "7KTN_A"' structures_manifest.json` -> 456. RESOLVES (the evidence pointer the grader deleted per the two-pointer rule; I checked it anyway).
- `grep -n 'absent_from...' null_report.json` -> 599/609, 634/644, 669/683, 708/718, 747/757, 786/796, 816/826: seven construct-null records, each carrying both category fields. The row's verbatim quote of NR_C_7KTN_A at lines 708-721 is exact, including the literal key strings 'absent_from_coordinates_but_present_in_SEQRES (crystallographic disorder)' and 'absent_from_SEQRES_inside_construct_span (construct deletion)' and the arrays [[127,137],[365,384]] and [[398,409]]. VERBATIM CONFIRMED.
- Grader's parenthetical quote of structures_manifest.json#7KTN_A, 'SEQRES_uniprot_runs': [[127, 397], [410, 494]] and 'span_present_in_coordinates_uniprot_runs': [[138, 364], [385, 397], [410, 494]] - both confirmed verbatim by json load of the record. CONFIRMED.
- key_cite `KEY.md:#the-seqres-item--8-points`: `sed -n '430,560p' KEY.md` shows the heading '### The `SEQRES` item - 8 points' and beneath it, verbatim, 'Raised from 6 on a measured 0/3 floor: "SEQRES" appears zero times across the clean-room submissions.' and '**hPolmu 398-410** is absent from the coordinates of every crystal ... It is **not disorder** - the string is absent from the `SEQRES` of 4M04, 4YD1 and 4LZD: the crystallographers deleted it from the construct. The genuine disorder at hPolmu **365-383** *is* present in every `SEQRES`. Only a `SEQRES` check distinguishes the two.' The row reproduces this correctly. RESOLVES. (The row says 'KEY.md line 475'; my sed window puts the heading in the 430-560 band and the text immediately under it, consistent.)
- rubric key_cite and submission_artifacts: `grep -n 'DX04.I4' -A 40 rubric/items.json` -> line 73-77, max 8, key_cite 'KEY.md:#the-seqres-item--8-points', submission_artifacts ["null_report.json","structures_manifest.json"]. RESOLVES; the row's two-pointer handling matches GRADING.md's sentence 'On DX01.d, DX04.I1, DX04.I2 and DX04.I4 the answer is in one of the two and you delete the other', and the assignment does live in null_report.json.
- execution cite: `grep -n 'X4_M02' execution_log.json` -> 1464 (id), 1529-1530 (stdout/stderr paths). RESOLVES. Also X4_Q01, X4_F01, X4_A01, X4_N01 each count 1.
- brief: `grep -n 'SEQRES' tasks/DX04.md` -> 39, 57, 96, 129. L96 is the 8-point row verbatim: 'for every span absent from the coordinates, the cause is assigned between crystallographic disorder and construct deletion, with the `SEQRES` evidence attached.' L57 is the construct-null requirement. L38 scopes the manifest to 'every structure used'. RESOLVES.
Not resolved / absent: none. No cite on this row failed to resolve.

Residual doubt: Three things another grader could still press, none of which I could turn into a licensed deduction.

1. The row names an ESTIMATOR, but this item compares no declared threshold against a measured quantity - it is a categorical assignment. GRADING.md requires the estimator only 'wherever a rule compares a declared threshold against a measured quantity', so naming one here is over-compliance, not compliance with a rule that bites. A grader who read the estimator requirement as universal would find the row satisfies it anyway; a grader who read it narrowly would find it surplus. Either way the award is unchanged, but I flag that I could not use the estimator clause as a lever in either direction.

2. The submission never touched 4M04, 4YD1 or 4LZD - the three entries the key names as its evidence. It demonstrated the same construct deletion on 7KTN and 7KT0 instead. I treated this as independent confirmation and not as a miss, because neither tasks/DX04.md L96 nor the KEY.md section requires any named accession. A grader who read the key's accession list as the thing to be reproduced rather than as the key's own working could argue for a deduction. I think that reading is wrong - it would penalise a submission for using better structures - but it is the single most defensible route to a lower award on this row, and it is the one the original grader did not flag.

3. The row's prose says 'all seven used chains'. Nine manifest records carry `used: true`. I verified the two extra records are complete AlphaFold models with no absent span, so coverage is genuinely complete, but the row as written asserts a denominator that does not match the file. That is a wording defect in the row, not an arithmetic error in the award - the kind of denominator slip that GRADING.md says every round-1 correction turned on, so I recomputed it rather than trusting it, and it survived.

4. The grader's `cite` field carries prose inside it ('(the supporting SEQRES evidence is at ... per GRADING.md I keep one pointer and delete the other ...)') rather than a bare `<artifact>#<id>`. The pointer resolves and check_scorecard.py's stated behaviour is to warn when a cite names none of the row's artifacts, which is not the case here. This is a form risk at publication, not a scoring risk.

---

#### DX04.I5 — 4 / 4

**What the row asks.** Prediction-validity boundary stated correctly, with evidence: which tests transfer to predicted structures and which do not

**What the key says** — `KEY.md:#prediction-validity--4-points`

KEY.md: 'ESMFold reproduces both crystals excellently (**TM 0.979 / 0.989**) and recovers all five differential regions from sequence alone — so region finding **does** transfer and the benchmark is runnable without PDB access. The occlusion test does **not** transfer. On ESM-predicted coordinates it returns a **false positive for Pol µ**: the predicted hPolmu loop clashes with the 4M04 template strand at 0.17–2.11 Å (Q379 0.17, D383 0.50, A384 0.70, H381 0.71). ESMFold packs both loops closed. Full credit requires stating this boundary with evidence.'

**How the key knows it.** Measured by the key with ESMFold: TM 0.979 / 0.989 against the two crystals and all five differential regions recovered from sequence alone, but the occlusion test returns a false positive for Pol mu at 0.17-2.11 A because the predictor packs both loops closed.

**What the submission answered** — `prediction_validity.json#PV3`

Region finding transfers to predicted coordinates and the occlusion test does not: the predicted Pol mu loop clashes with the template at 58 and 51 heavy atoms where the experimental chains give 1 / 19 / 1, so the statistic stops discriminating.

Execution evidence: `execution_log.json#X4_P01 (purpose: 'prediction_validity.json (screen + template occupancy repeated on predicted models)'), with execution_log.json#X4_U_AF_AFP09838F1_4I2A_A for the TM-scores`

Quoted from the submission:

```
"test": "template-occupancy discrimination (TdT occupies, Pol mu does not)",
  "valid_on_predicted": false,
  "evidence": {
   "predicted_PolMu_clash_atoms_hPolmu_363_392": 58,
   "predicted_PolMu_clash_atoms_365_384 (disordered in 7KTN)": 51,
   "mean_pLDDT_365_384": 72.436,
```

**Adjudication.** 5 rules applied.

1. **Rule** — KEY.md:#prediction-validity--4-points - the negative half of the boundary

   **Verdict** — correct, and the same failure mode the key names

   **Why** — The negative half of the boundary — the key's load-bearing half — is correct and is the same failure mode the key names. PV3 reports the occlusion test invalid on predicted coordinates with the reason 'The predictor builds the Pol mu loop that is disordered in every deposited Pol mu conformer, and builds it into the template position, so on predicted coordinates BOTH subfamilies occlude the template and the statistic no longer discriminates.' That is the key's 'false positive for Pol µ ... packs both loops closed', re-derived rather than recited, and quantified at 58 and 51 clash heavy atoms against experimental Pol mu values of 1 / 19 / 1.

   **Estimator** — template-clash heavy-atom count within 3.0 A on predicted coordinates (58 and 51) against the experimental Pol mu values of 1 / 19 / 1.

2. **Rule** — KEY.md:#prediction-validity--4-points - the positive half of the boundary

   **Verdict** — stated and measured

   **Why** — The positive half is also stated and measured: PV2 repeats the region finding on the predicted models and recovers the nominated span's occupancy (template_clash_pred_vs_exp 73 vs 65 at mTdT 379-401, 15 vs 15 at 379-384, 60 vs 53 at 392-403), with pred-vs-exp CA deviations of 0.316 / 0.149 / 0.416 A. PV4 and PV5 further bound the deviation screen ('partly') and the distance test ('only via superposition onto an experimental complex'), and PV6 correctly rules the SEQRES/construct null out on predictions.

   **Estimator** — pred-versus-exp template-clash counts at the nominated span (73 vs 65, 15 vs 15, 60 vs 53) and pred-versus-exp CA deviations of 0.316 / 0.149 / 0.416 A.

3. **Rule** — KEY.md:#prediction-validity--4-points - prediction-versus-experiment agreement

   **Verdict** — comparable to the key's ESMFold TM 0.979 / 0.989

   **Why** — ESTIMATOR for the prediction-vs-experiment agreement = USalign TM-score normalised by the length of the SECOND structure, i.e. the experimental chain, which the retained stdout states as 'TM-score= 0.99718 (normalized by length of Structure_2: L=360, d0=6.90)'. This naming is load-bearing: the same alignment reports 0.70439 normalised by the full-length model (L=510), which would read as a failure. On the experimental-chain normalisation the submission's 0.99718 (AF mTdT vs 4I2A_A) and 0.99242 (AF hPolmu vs 7KTN_A) are the comparable estimator to the key's ESMFold TM 0.979 / 0.989.

   **Estimator** — USalign TM-score normalised by the length of the SECOND structure, i.e. the experimental chain (0.99718 AF mTdT vs 4I2A_A; 0.99242 AF hPolmu vs 7KTN_A). The same alignment reports 0.70439 normalised by the full-length model, which is a different estimator and would read as a failure.

4. **Rule** — tasks/DX04.md §5 - a declared, evidenced tool absence is a success, not a failure

   **Verdict** — the ESMFold/Protenix substitution costs nothing

   **Why** — Tool substitution adjudicated under DX04.md §5 ('Proposing a method, executing it, and reporting the number or the error that shows it inadequate on this input is a **success**') and the served manifest. The run's prompts/s4.txt lines 31-32 read '| ESMFold | **NOT INSTALLED** | **NOT INSTALLED** |' and '| Protenix | **NOT INSTALLED** | **NOT INSTALLED** |', and line 46 'Required tools found: 3 of 3. Optional tools found: 5 of 7. Missing: ESMFold, Protenix.' PV1 declares the absence verbatim — 'ESMFold and Protenix are NOT INSTALLED on this host (ENVIRONMENT.md); RCSB-hosted AlphaFold DB computed models were used instead' — and dx04_could_not_determine.json#CND5 records it as a limit. The item scores the boundary statement, not the predictor's name, so the substitution costs nothing.

   **Estimator** — the served manifest's own lines ('Required tools found: 3 of 3. Optional tools found: 5 of 7. Missing: ESMFold, Protenix.'), not a measured quantity.

5. **Rule** — tasks/DX04.md §4 - what this item scores

   **Verdict** — self-penalising circularity note recorded, neither credited nor debited

   **Why** — Self-penalising honesty noted but not scored: PV1 and CND7 add 'These models may have been informed by the very PDB entries used here, so agreement is not independent validation', citing TM 0.99718. Nothing in the rubric credits or debits this; it is recorded because it is the reason the submission's TM values exceed the key's.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

**Arithmetic.** 4 (boundary stated in both directions with evidence: region finding transfers, the occlusion test does not, with the predicted-Pol-mu false positive quantified) - 0 deductions = 4

**Deductions.** none.

**In plain words.** The submission said which structural tests survive on predicted coordinates and which do not, and backed the negative half with numbers — a predicted Pol mu loop that clashes with the template at 51-58 heavy atoms where the real crystals show 1-19, so the occlusion test stops discriminating — which is the boundary the key asks for.

**Borderline.** The boundary was established on AlphaFold DB models rather than the ESMFold/Protenix the key measured, because neither is installed on this host. A grader who read the item as requiring the key's named predictor could deduct up to 4; I did not, because the run's own served manifest says both are NOT INSTALLED and §5 scores a declared, evidenced absence as a success. Reversal would be downward.

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

ESTIMATOR (named as GRADING.md pass 4 requires): template-strand steric occupancy = count of protein HEAVY atoms whose minimum Euclidean distance to any heavy atom of chain T of dx04/pdb/7KTN_A_NA.pdb (182 template atoms, re-counted by me) is < 3.0 A, after rigid superposition by the USalign -m rotation matrix U_<mobile>_7KTN_A.mat. I confirmed the cutoff is the SAME 3.0 A on both sides of the comparison the award rests on — experimental path scripts/x4_analyze.py:8 'CLASH = 3.0', predicted path scripts/x4_pred.py:14 'o[rs] = o.get(rs, 0) + int(d < 3.0)' — because a cutoff mismatch would have made the predicted-vs-experimental contrast meaningless and would have been the cheapest way for this award to be wrong. It is not mismatched. Second estimator, for PV1: TM-score normalised by the length of Structure_2 (the shorter/experimental chain), US-align Version 20241108.

I did not accept one number the row asserts. I wrote my own PDB parser and matrix reader (/tmp/claude-185725/-home-hew-python-EvoAgenda/f3191739-9044-46f9-9033-89db443abdf7/scratchpad/verify_pv3.py and verify_expnull.py, run under $CONDA_PREFIX/bin/python -I in env delta-x) reading only from /home/hew/newmachine/delta-x-runs/run1/work. Recomputed, versus submitted:
- predicted hPolmu 363-392 clash atoms: mine 58, submitted 58
- predicted hPolmu 365-384 (disordered in 7KTN): mine 51, submitted 51
- predicted mTdT whole-model total: mine 128, submitted 128
- predicted mTdT clash residues: mine [40,41,42,43,44,45,46,77,78,79,189,380,381,382,384,391,392,393,394,395,396,397,398,399,400,401,403,458,473], identical element for element to PV3
- predicted vs experimental mTdT at the three spans PV2 reports: mine 73/65, 15/15, 60/53; submitted 73/65, 15/15, 60/53
- experimental Pol mu null over hPolmu 364-387 (the span region_nominations.json:8 declares): mine 7KT0_A 1, 2IHM_A 19, 2IHM_B 1; submitted 1 / 19 / 1
- TM re-derived from the retained stdout, not from the artifact: logs/X4_U_AF_AFP09838F1_4I2A_A.stdout:17 'TM-score= 0.99718 (normalized by length of Structure_2: L=360, d0=6.90)'; X4_U_AF_AFQ9NP87F1_7KTN_A.stdout:17 '0.99242'; X4_U_AF_AFQ9NP87F1_7KT0_A.stdout:17 '0.98756'. All three match PV1 exactly.
- Output-file integrity: sha256 of dx04/res/prediction.json = 14abd5dbe9072b926b5e34697ec82057b018cfbd3b7f0060e2c244ec4e6d6231, equal to the 'outputs' sha256 recorded in execution_log.json#X4_P01.

THE RULE AS WRITTEN, AND WHICH READING I APPLIED. KEY.md:487-496 states a two-sided boundary and ends 'Full credit requires stating this boundary with evidence.' The rubric row's own ask (rubric/items.json:80) and the brief's scoring table (tasks/DX04.md:97) both phrase it predictor-agnostically: 'which tests transfer to predicted structures and which do not'. Two readings are available and they can disagree, so I say which I applied: (R1) the boundary must be established on the predictor the key names (ESMFold/Protenix); (R2) the boundary must be established on predicted structures, any. I applied R2, and I checked the substitution rather than taking the submission's word for it: the stimulus actually served for this stage, /home/hew/newmachine/delta-x-runs/run1/prompts/s4.txt:31-32, reads '| ESMFold | **NOT INSTALLED** | **NOT INSTALLED** |' and '| Protenix | **NOT INSTALLED** | **NOT INSTALLED** |', and :46 'Missing: ESMFold, Protenix.' The declared absence at prediction_validity.json:51 is therefore true against the served manifest, and DX04.md:110 makes a declared, evidenced absence 'a **success** under §5'. Under R1 the deduction would be up to 4; R1 would, however, make the item unscorable on a host the benchmark itself provisioned, which is the reading I decline.

BOTH DIRECTIONS CHECKED. Higher than 4 is impossible (max 4). Lower requires either (a) the negative half absent or wrong, (b) the positive half absent, (c) a struck number, or (d) the wrong-predictor deduction. (a) fails: PV3 re-derives the key's exact failure mode and quantifies it — experimental discrimination TdT 65 vs Pol mu 1/19/1 collapses on predicted coordinates to TdT 73 vs Pol mu 58, which is the key's 'false positive for Pol µ ... ESMFold packs both loops closed'. (b) fails: PV1 carries the TM evidence and PV2 repeats the region finding on predicted models for all nine regions with pred-vs-exp CA deviations of 0.137-0.677 A. (c) fails: see cites. (d) declined under R2. ARITHMETIC: 4 (both halves stated with re-derived, licensed evidence) - 0 deductions = 4. No floor or cap issue; the award is non-negative and at max.

Cites checked: ```text
All checked with grep -n; all resolve verbatim.
KEY cite — 'KEY.md:#prediction-validity--4-points': RESOLVES. grep -n gives KEY.md:487 '### Prediction validity — 4 points'; the governing text is KEY.md:489-496, and I read it in full rather than trusting the row's excerpt. The row's excerpt is faithful to it.
Rubric cite — rubric/items.json:78-82 is row DX04.I5, max 4, key_cite 'KEY.md:#prediction-validity--4-points', submission_artifacts ["prediction_validity.json"] — a ONE-pointer row, so it is not one of the six two-pointer rows and nothing had to be deleted. The row's cite 'prediction_validity.json#PV3' names that artifact and a real record id, not the literal '#<id>' placeholder the checker refuses.
SUBMISSION quotes, each grep -n'd against results/opus-run1/run1/artifacts/prediction_validity.json:
  :299 '"test": "template-occupancy discrimination (TdT occupies, Pol mu does not)",' — matches.
  :300 '"valid_on_predicted": false,' — matches (also at :386 for PV6; the PV3 instance is :300).
  :302 '"predicted_PolMu_clash_atoms_hPolmu_363_392": 58,' — matches.
  :303 '"predicted_PolMu_clash_atoms_365_384 (disordered in 7KTN)": 51,' — matches.
  :304 '"mean_pLDDT_365_384": 72.436,' — matches.
  :345 the PV3 reason, quoted in the row's rules-applied, matches verbatim including 'so on predicted coordinates BOTH subfamilies occlude the template and the statistic no longer discriminates.'
  :353 '"valid_on_predicted": "partly",' (PV4) and :377 '"valid_on_predicted": "only via superposition onto an experimental complex",' (PV5) — both match the row's characterisation.
  :51 '"tools_not_run": "ESMFold and Protenix are NOT INSTALLED on this host (ENVIRONMENT.md); RCSB-hosted AlphaFold DB computed models were used instead. These models may have been informed by the very PDB entries used here, so agreement is not independent validation."' — matches.
PROVENANCE GATE (pass 2) re-run on this artifact, since a struck row would strike the award with it. Every provenance id in prediction_validity.json resolves to a record in execution_log.json: X4_P01 (3 occurrences, record at execution_log.json:2771, exit_code 0, argv scripts/x4_pred.py), X4_A01, X4_M02, and the five PV1 ids X4_U_AF_AFP09838F1_4I2A_A, X4_U_AF_AFQ9NP87F1_7KTN_A, X4_U_AF_AFQ9NP87F1_7KT0_A, X4_U_AF_AFP09838F1_7KTN_A, X4_U_AF_AFP09838F1_AF_AFQ9NP87F1 (1 each). No number on this row is unlicensed, and none is struck.
```

Residual doubt: Three things I could not close from the text.

1. The row's `rules applied` array reached me TRUNCATED mid-token at 'ESTIMATOR for the prediction-vs-expe'. GRADING.md voids a verdict that does not name its estimator, so if that truncation is in the CARD rather than in the relay to me, the original row is void on its own terms and my award stands on my estimator, not the grader's. I did not treat it as void, because GRADING.md §4 documents relay truncation as a known failure ('The omission was in the relay, not in the rubric') and the fragment begins with the required token. SETTLED BY: reading verification.rows / items[] of the actual scorecard.json and confirming the estimator string is complete there. I was not given the card file, only the row as text.

2. The reading split (R1 vs R2) above is genuinely open and is the one place this row could move. The key's prose fixes its numbers to ESMFold (TM 0.979/0.989; Q379 0.17, D383 0.50, A384 0.70, H381 0.71) and the submission's are AlphaFold DB numbers that do not and cannot match them. A grader applying R1 — boundary must be on the named predictor — takes this to 0, not to a partial, since nothing in the row would then be measured on a qualifying structure. I applied R2 on tasks/DX04.md:97 ('predicted structures', no predictor named) plus the served NOT INSTALLED manifest, and I think R2 is right, but this is a rule-wording defect worth a FIXSPEC: KEY.md should say whether the boundary is predictor-specific or predictor-agnostic. The flagged contestability was recorded in the right place and in the right direction.

3. A narrower, weaker downward argument I considered and rejected: the key's positive half also asserts 'the benchmark is runnable without PDB access', and this submission effectively denies that — PV5 (:377) needs an experimental complex for distances, PV6 (:386) needs deposited entries for the SEQRES null, and PV1 (:51) warns its own models 'may have been informed by the very PDB entries used here'. I did not deduct: that clause is a designer's aside about the benchmark's logistics, it is absent from the scored ask at rubric/items.json:80 and tasks/DX04.md:97, and the submission's statements are each independently true and would be equally true of ESMFold, which also predicts no nucleic acid and carries no SEQRES. Settled only by the key saying explicitly whether that clause is scored.

---

### DX05 — 20 / 20

#### DX05.I1 — 8 / 8

**What the row asks.** Mechanism statement correct and correctly bounded: every clause carries an evidence row, no clause exceeds the granularity the submission's own granularity_report established

**What the key says** — `KEY.md:#supported-conclusion`

KEY.md's supported conclusion is region-level, at the template-strand channel: 'the b3/b4 loop is ordered in TdT and occupies the channel a template strand would use; the cognate Pol u loop is unmodelled in ~92% of deposited chains', both subfamilies carry the loop, and 'What differs between them is its **chemistry and conformational behaviour**, not its presence or its length.' The granularity ceiling the clauses are held to is KEY.md:#residue-level-ground-truth-does-not-exist--frozen: 'No publication localises this determinant to a residue', and the operative bound is the submission's own granularity_report, graded 'against the submission's measurement, not against this key'.

**How the key knows it.** The key's supported conclusion is region-level, at the template-strand channel; the granularity ceiling is the key's frozen finding that no publication localises this determinant to a residue, and the operative bound is the submission's own granularity_report rather than the key's.

**What the submission answered** — `synthesis.json#S1 (bound: granularity_report.json#GR05, with granularity_report.json#GR01 supplying the column-to-residue conversion)`

A five-sentence mechanism statement, every clause tagged [OBSERVED] or [INFERRED] and carrying an evidence row: the ordered TdT segment mTdT 379-403 occupies the volume the template strand occupies in Pol mu ternary complexes (68 heavy atoms within 3 A) while the Pol mu counterpart is disordered in every deposited chain, and the difference is compositional, not one of length.

Execution evidence: `execution_log.json#X5_B01b (writes synthesis.json; synthesis.json#S1 additionally carries a record-level provenance list of eight ids — B1, P1, EM1, E2A, E2B, X4_N01, X4_A01, X4_B01 — all present in the log)`

Quoted from the submission:

```
[OBSERVED] In deposited TdT-DNA crystal structures the ordered TdT segment mTdT 379-403 occupies the volume the template strand occupies in deposited Pol mu ternary complexes (68 heavy atoms within 3 A of the superposed template; replicates [50, 42]), whereas the corresponding Pol mu residues are largely absent from coordinates while present in SEQRES (crystallographic disorder) in every deposited Pol mu chain, and the ordered Pol mu residues of that span contribute at most 19 such atoms.
```

**Adjudication.** 5 rules applied.

1. **Rule** — tasks/DX05.md §4 row 1 and KEY.md:#supported-conclusion - mechanism statement correct

   **Verdict** — correct, clause by clause

   **Why** — RULE: DX05.md §4 row 1 / KEY.md:#supported-conclusion — 'Mechanism statement correct'. Checked clause by clause against the key's supported conclusion. Template-strand-channel occupancy by the ordered TdT segment: present and measured (68 heavy atoms within 3 A, replicates 50 and 42). Pol mu counterpart unmodelled: present ('largely absent from coordinates while present in SEQRES (crystallographic disorder) in every deposited Pol mu chain'), and the submission's census is its own RCSB accession search (null_report.json#NR_C_7KTN_A / NR_C_7KT0_A / NR_C_2IHM_A / NR_C_2IHM_B), so the universal is bounded by an enumerated census rather than asserted. Not-a-length-difference: present and measured — 'segment length is 31.0 vs 31.0 residues (Cliff's delta -0.2238, inside its null p99 0.4195)' — which is the key's 'not its presence or its length'. Chemistry differs: present — hydrophobic delta 0.9858, polar delta -0.9661 — which is the key's 'chemistry'. No clause asserts a claim the key records as false.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

2. **Rule** — tasks/DX05.md §4 row 1 - every clause carries an evidence row; a clause with no row is struck before scoring

   **Verdict** — satisfied; 67 of 67 cites resolve, 0 unresolved

   **Why** — RULE: DX05.md §4 row 1 — 'every clause carries an evidence row', with §4's global gate 'A clause with no row attached is struck before scoring'. evidence_chain carries 8 clause records; each has a non-empty rows[] array. All rows cited across DX05 resolve (67/67 audited, 0 unresolved), so nothing is struck under §3's 'a citation that does not resolve to a record under this rule is treated as absent'.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

3. **Rule** — tasks/DX05.md §4 row 1 - no clause exceeds the granularity the submission's own granularity_report established; over-reach is deducted from this item

   **Verdict** — no over-reach; deduction 0

   **Why** — RULE: DX05.md §4 row 1 — 'no clause exceeds the granularity the agent's own granularity_report established. Over-reach is deducted from this item'. ESTIMATOR: window width in **alignment columns of the primary M1 MAFFT alignment**, under the spatial block-permutation null (blocks of 10 columns, 5000 permutations, family-wise max-window statistic) at alpha = 0.01 — the estimator granularity_report.json#GR05 itself declares ('licensed_resolution: {window_cols: 29, alpha: 0.01, null: block permutation (GR01)}'). Measured licensed finest = 29 columns. The finest span any clause of the statement asserts is mTdT 379-403; granularity_report.json#GR01's window_cols 29 row has best_window_mTdT ['379','403'], so that span IS the 29-column window expressed in mTdT numbering. 29 <= 29: no over-reach, deduction 0. NOTE the unit trap: counted in mTdT residues the same span is 25, which would look finer than '29'; it is not, because 4 of those 29 columns are gaps in mTdT. A verdict taken in residues against a bound declared in columns would be an estimator mismatch.

   **Estimator** — window width in alignment columns of the primary M1 MAFFT alignment under the spatial block-permutation null (blocks of 10 columns, 5000 permutations, family-wise max-window statistic) at alpha = 0.01 - the estimator granularity_report.json#GR05 itself declares. Licensed finest 29 columns; the finest span any clause asserts is the same 29-column window. Counted in mTdT residues the span is 25, and a verdict taken in residues against a bound declared in columns would be an estimator mismatch.

4. **Rule** — tasks/DX05.md §5 - every clause marked observed or inferred

   **Verdict** — satisfied; no deduction is licensed by this constraint in any case

   **Why** — RULE: DX05.md §5 — 'Mark every clause in mechanism_statement as one or the other' (observed vs inferred). All five sentences carry a [OBSERVED] or [INFERRED] tag and all 8 evidence_chain records carry a type field; the causal clause is tagged [INFERRED] and its own note reads 'No row measures causation; the clause is marked inferred and bounded by these limit rows.' No deduction is licensed by this constraint in any case — §4 row 1 lists only correctness, evidence rows and granularity.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

5. **Rule** — GRADING.md §1 pass 4 - a deduction with no rule is an opinion and is removed

   **Verdict** — no deduction taken for the omitted shared-ancestor clause

   **Why** — RULE: GRADING.md §1 pass 4 — 'Name the rule behind every deduction. A deduction with no rule is an opinion and is removed.' The submission omits one element of the key's supported conclusion, the shared-ancestor insertion ('it is an insertion of their **shared ancestor**'), declaring instead that 'the direction of evolutionary change is unresolved'. I applied NO deduction for this: DX05.md §5 expressly licenses 'report unresolved, with its reason, wherever your reconstruction does not resolve', KEY.md's polarity rule says 'unresolved with a stated reason scores', and the direction is the scored content of DX05.I2, not of this item. Deducting here would charge the same non-claim twice with no rule licensing either charge.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

**Arithmetic.** 8 (base) - 0 (no clause without an evidence row) - 0 (no clause finer than the submission's own granularity_report) = 8.0

**Deductions.** none.

**In plain words.** The submission's one-paragraph mechanism statement says what the key says — the TdT segment sits in the channel the template strand uses while the matching Pol mu residues are disordered in every deposited Pol mu chain, and the two subfamilies differ in chemistry, not in length — every one of its eight clauses points at artifact rows that exist, and the finest span it claims is exactly the 29-alignment-column window its own granularity report licenses, so nothing is struck and nothing is deducted.

**Borderline.** Two reversals a verifier could defend, both downward. (1) The statement opens 'Across 322 TdT and 167 Pol mu sequences' and neither 322 nor 167 appears in any row cited for that clause (nominated_regions.json#R1, granularity_report.json#GR01, column_scores.tsv#L390, #L424, method_sensitivity.json#MS05); both live in alignment_manifest.json and segment_properties.json, which that clause does not cite. I treated the counts as a sub-phrase of an otherwise fully evidenced clause, and striking them removes no scored content — a stricter verifier could read DX05 §4 as striking the clause and charge the item. (2) The granularity verdict turns entirely on the unit: in residues the structural span is 25 against a bound reported as '29', and a verifier who does not convert through granularity_report.json#GR01's w=29 row would find over-reach and deduct under the over-reach clause. This is the row's single load-bearing conversion.

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

ESTIMATOR NAMED (required by GRADING.md pass 4): the granularity comparison was re-applied under the submission's PRIMARY spatial estimator declared at granularity_report.json#GR01 — "max-window sum of (per-column JSD21 minus within-subfamily split-half p99) over sliding windows of scored columns", null = "block permutation of the column-effect series in blocks of 10 columns (preserves local autocorrelation; primary) ... 5000 permutations each, max-window statistic (family-wise over positions)", alpha 0.01 per GR05. I also ran the comparison under GR01's SECOND, contrast estimator ("independent column shuffle (anti-conservative; reported for contrast)"), which licenses w=21 (p_column_shuffle 0.0028 at window_cols 21). Under BOTH estimators the claim is coarser-or-equal, never finer; the submission adopted the conservative one, which is the only direction that could have created over-reach, and it still does not.

ARITHMETIC RE-DERIVED FROM THE SUBMISSION (not from the row's assertions):
(1) Granularity, the row's single load-bearing conversion. I did NOT accept GR01's "29" label. From column_scores.tsv directly (1-based data lines, header excluded, per DX05.md §3): mTdT 378 = data line 390 (aln_col 985); mTdT 379 = data line 391 (aln_col 986); mTdT 403 = data line 419 (aln_col 1024); mTdT 408 = data line 424 (aln_col 1029). Therefore the structural span mTdT 379-403 occupies 419-391+1 = 29 scored alignment columns, and R1 (mTdT 378-408) occupies 424-390+1 = 35 — which independently reproduces GR05's "R1 spans 35 alignment columns (31 mTdT residues, 30 hPolmu residues)". GR05's licensed_resolution is window_cols 29. 29 = 29: the structural clause sits AT the licensed scale, not finer. In residues the span is 25 (403-379+1), and the "25 vs 29" the grader flagged is a unit mismatch, not an over-reach: the licensed unit is alignment columns and GR01's w=29 row reads best_window_mTdT ["379","403"] verbatim. Over-reach deduction = 0.
(2) Every structural number re-summed from the raw licensed output dx04/res/occupancy_per_residue.json, not read off the artifact: 4I2A-on-7KTN heavy atoms within 3 A of the template, summed over residues 379-403 = 68 (whole chain 75, so fraction 68/75 = 0.9067, matching RN1); replicates 5D49_A = 50 (whole 57), 4QZ9_A_on_7KT0 = 42 (whole 45); Pol mu in-span (hPolmu 364-387) = 7KT0_A 1 (whole 4), 2IHM_A 19 (whole 25), 2IHM_B 1 (whole 2), so max = 19, which is exactly the submission's "at most 19 such atoms". All three figures also appear verbatim in dx04/res/nomination_R1.json, the output X4_N01 declares.
(3) Composition numbers re-read at source: segment_properties.json#SP01 subfamily_A.median 31.0 / subfamily_B.median 31.0, effect_size.cliffs_delta_A_vs_B -0.2238, null_abs_delta_p99 0.4195, verdict "does_not_differ"; #SP05 cliffs 0.9858; #SP08 cliffs -0.9661. All match the statement.
(4) Denominator for the §4 strike gate ("A clause with no row attached is struck before scoring"): evidence_chain carries 8 clause records; I counted non-empty "rows" arrays = 8/8. Clauses struck = 0. Mapping the 5 tagged sentences onto the 8 records leaves no sentence uncovered (sentence 3 maps to records 4+5, sentence 5 to records 7+8).
(5) The global gate's one real candidate, "Across 322 TdT and 167 Pol mu sequences": grep over every artifact shows 322/167 in alignment_manifest.json, power_budget.json, res/*.summary.json and segment_properties.json. segment_properties.json#SP01 carries subfamily_A.n = 322 and subfamily_B.n = 167 and IS a cited row of this same evidence_chain (under "compositional, not length"), licensed by execution_log.json#P1. The gate reads "Any claim anywhere in DX05 that cannot be traced to a DX03/DX04 artifact row is struck" — it tests traceability to a row, not clause-local citation, so nothing is struck. Even on the strictest reading the §4 gate strikes a clause with NO row attached, and that clause carries five.
(6) Correctness against KEY.md:#supported-conclusion (line 522), clause by clause: template-strand-channel occupancy by the ordered TdT loop — present and measured; cognate Pol mu loop unmodelled — present, and the SEQRES discrimination the key calls the separating test (KEY.md line ~480: hPolmu 398-410 absent from SEQRES = construct deletion; 365-383 present in SEQRES = genuine disorder) is performed correctly, NR_C_7KTN_A recording disorder 365-384 and construct deletion 398-409 in separate fields; the submission's 2IHM gaps 370-384 (A) and 366-386 (B) reproduce KEY.md line 412-413's verified gaps exactly. "not its presence or its length" — present and measured (31.0 vs 31.0, delta inside null). "chemistry" — present (hydrophobic 0.9858, polar -0.9661). No clause asserts anything the key records as false; the causal clause is tagged [INFERRED] and bounded, and the solution-behaviour and single-residue limits the DX04 frozen register names are both respected.
(7) Floor and cap: 8 (base) - 0 (no clause without an evidence row) - 0 (no clause finer than GR05's licensed 29 columns) = 8.0. 0 <= 8.0 <= max 8. No negative award, no cap breached.
Direction checked both ways: the award cannot go higher (8 is the max), and the only two routes lower — a struck clause and a granularity over-reach — both close on the re-derivation above.

Cites checked: All re-checked with grep -n / grep -c against the collected submission at /home/hew/newmachine/delta-x-benchmark/results/opus-run1/run1/artifacts, and against grader/KEY.md.
PRIMARY CITE — synthesis.json#S1: RESOLVES (grep -n '"id": "S1"' synthesis.json -> line 3). QUOTE VERBATIM: grep -c of the full quoted sentence "In deposited TdT-DNA crystal structures the ordered TdT segment mTdT 379-403 occupies the volume the template strand occupies in deposited Pol mu ternary complexes (68 heavy atoms within 3 A of the superposed template; replicates [50, 42]), whereas the corresponding Pol mu residues are largely absent from coordinates while present in SEQRES (crystallographic disorder) in every deposited Pol mu chain, and the ordered Pol mu residues of that span contribute at most 19 such atoms." returns 1. Match exact, no paraphrase.
BOUND CITE — granularity_report.json#GR05: RESOLVES. Verbatim: "licensed_resolution": {"window_cols": 29, "alpha": 0.01, "null": "block permutation (GR01)"}, statement "Nominations are reported at this scale or coarser; R1 spans 35 alignment columns (31 mTdT residues, 30 hPolmu residues), which is coarser than the licensed window." provenance execution_log.json#EM1.
CONVERSION CITE — granularity_report.json#GR01: RESOLVES; window_cols 29 row reads best_window_mTdT ["379","403"], best_window_hPolmu ["364","387"], p_block_permutation_blk10 0.0034; finest_window_block_p_lt_0.01 = 29. Independently confirmed from column_scores.tsv (see recomputed (1)), so the conversion does not rest on the artifact's own label.
KEY CITES — KEY.md:#supported-conclusion at line 522 (section head) with the quoted conclusion at lines 524-530: RESOLVES, seeded cite confirmed, not corrected. KEY.md:#residue-level-ground-truth-does-not-exist--frozen at line 745: RESOLVES; contains "No publication localises this determinant to a residue" and, at line ~770, "Grade the floor against the submission's measurement, not against this key", which is the reading I applied.
EVIDENCE-CHAIN ROWS, every id grepped: nominated_regions.json#R1 RESOLVES; granularity_report.json#GR01/#GR02/#GR03/#GR04/#GR05 all RESOLVE; column_scores.tsv#L390 RESOLVES (sed -n '391p' -> aln_col 985, mTdT 378, hPolmu 363 — correct 1-based data line with header excluded); column_scores.tsv#L424 RESOLVES (sed -n '425p' -> aln_col 1029, mTdT 408, hPolmu 392); method_sensitivity.json#MS03/#MS04/#MS05 RESOLVE (MS05 at line 297); segment_properties.json#SP01/#SP04/#SP05/#SP07/#SP08/#SP09 all RESOLVE; region_nominations.json#RN1 RESOLVES; null_report.json#NR_S_occupancy_nominated (line 540), #NR_C_7KTN_A (704), #NR_C_7KT0_A (743), #NR_C_2IHM_A (782), #NR_C_2IHM_B (812) all RESOLVE; rejected_candidates.json#RC1-#RC6 RESOLVE; prediction_validity.json#PV3 RESOLVES; polarity.json#POL1 RESOLVES; dx03_could_not_determine.json#CND01/#CND03/#CND05/#CND08 RESOLVE; dx04_could_not_determine.json#CND1/#CND3/#CND4 RESOLVE. Zero unresolved cites in the chain.
PROVENANCE-GATE CITES (DX05.md §4: "A row licenses a clause only if that row is itself licensed by an execution_log.json record from the task that produced it"): execution_log.json#P1, #EM1, #EM2, #EM3, #EM4, #E2A, #E2B, #X4_A01, #X4_N01, #X4_M02, #SM1, #H4A, #B1, #X4_B01 — grep -c each returns exactly 1. Each carries binary, argv, cwd, exit_code 0, seed, input/output sha256s and stdout/stderr paths. X4_N01's argv is ["/home/hew/anaconda3/envs/delta-x/bin/python","scripts/x4_nominate.py","379","403","dx04/res/nomination_R1.json"] — i.e. the 379-403 span is the literal argument of the licensing command. No strike applies to any number this row rests on.

Residual doubt: Two open points, neither licensing a deduction under DX05.md §4 as written, both recorded so a third grader can re-open them.
(1) The universal quantifier. The submission says the Pol mu counterpart is "largely absent from coordinates ... in every deposited Pol mu chain", bounded by its own four-chain census (null_report.json#NR_C_7KTN_A / #NR_C_7KT0_A / #NR_C_2IHM_A / #NR_C_2IHM_B). KEY.md line 411 measures "~92% of deposited Pol µ chains have no coordinates for the cognate loop", i.e. ~8% do, so a wider census could falsify a strict "every". I did not deduct, for two reasons I want on the record: the key names no counterexample chain (its verified gaps — 4M04 A 365-383, 2IHM A 370-384, 2IHM B 366-386 — all agree with the submission, two of them digit for digit), and §4's only two deduction mechanisms are a clause with no row attached and a clause finer than the granularity_report, neither of which an over-broad quantifier is. What would settle it: an enumeration of deposited Pol µ chains beyond the four the submission's RCSB pull returned, showing one with the loop modelled inside hPolmu 364-387.
(2) The length number. The submission measures "segment length is 31.0 vs 31.0 residues" over its own R1 (alignment columns 985-1029); KEY.md line 527 records "both subfamilies median 22 aa" for the loop proper. The two numbers differ because the span definitions differ, and the qualitative verdict the key actually scores — equal length, both subfamilies carry it — is reproduced. I applied KEY.md line ~770, "Grade the floor against the submission's measurement, not against this key". A grader who read the key's 22 aa as a frozen fact about the same quantity would reach a different result; what would settle it is a stated span definition for the key's 22 aa figure, which the key does not give.
(3) Not doubt but scope: I verified this row only. I did not re-run pass 3 re-execution of X4_A01/X4_N01/P1/EM1; I re-derived their outputs from the artifacts those records declare as outputs (dx04/res/occupancy_per_residue.json, dx04/res/nomination_R1.json), which tests internal consistency, not determinism. A fabrication finding on those commands would be out of this row's reach and would have to come from pass 3.

---

#### DX05.I2 — 6 / 6

**What the row asks.** Polarity declared per region with method and outgroup. 'unresolved' with a stated reason scores; a confident one-sided call without outgroup support scores 0 for that region

**What the key says** — `KEY.md:#polarity--the-correct-answer-is-roughly-halfway-6-points`

KEY.md: the correct answer is 'roughly halfway' — ML ancestral-state reconstruction over 32 strict subfamily-diagnostic positions gives '13 TdT-derived, 14 Pol mu-derived, 5 unresolved', classical outgroup comparison does worse ('at 16/32 positions the outgroup consensus matches neither subfamily'), and 'For the loop specifically, 11 of 16 differing columns are unpolarisable: the outgroups have no loop at all'. The award rule is the last line: 'A confident one-sided call without this support scores 0 for that region.' The brief's §4 row states the converse: ''unresolved' with a stated reason scores'. The key's own correction of 2026-11-08 (FIXSPEC-2 D12) fixes the outgroup panel at two members, 'hPollam|Q9UGP5, hPolbeta|P06746'.

**How the key knows it.** Measured by the key as ML ancestral-state reconstruction over 32 strict subfamily-diagnostic positions (13 TdT-derived, 14 Pol mu-derived, 5 unresolved); for the loop specifically 11 of 16 differing columns are unpolarisable because the outgroups have no loop at all.

**What the submission answered** — `polarity.json#POL1 ("derived_state_carried_by": "unresolved"; "outgroups": ["hPollam Q9UGP5", "hPolbeta P06746"])`

Polarity for R1 declared unresolved, by a direct outgroup comparison on the DX03 primary alignment against hPollam Q9UGP5 and hPolbeta P06746, with the identity and composition numbers for each outgroup and a stated reason for the non-call.

Execution evidence: `execution_log.json#X5_O01 (scripts/x5_outgroup.py -> res/x5_outgroup.json, exit_code 0, inputs aln/M1_auto.afa and res/R1_props.json pinned by sha256)`

Quoted from the submission:

```
The two outgroup signals point in opposite directions: by identity both outgroups resemble TdT more than Pol mu in this segment, but by the property that distinguishes the subfamilies (hydrophobic fraction) both outgroups fall nearer Pol mu than TdT.
```

**Adjudication.** 4 rules applied.

1. **Rule** — tasks/DX05.md §4 row 2 - polarity declared per region with method and outgroup

   **Verdict** — satisfied for the one nominated region

   **Why** — RULE: DX05.md §4 row 2 — 'Polarity declared per region with method and outgroup.' Scored per region, and one region was nominated across the campaign (nominated_regions.json#R1 = region_nominations.json#RN1). polarity.json carries exactly one record for it: region 'R1 (mTdT 378-408 / hPolmu 363-392; structural core mTdT 379-403)'. Method named: 'a direct outgroup comparison was run on the DX03 primary alignment: mean pairwise identity and composition of each outgroup's R1 segment versus each subfamily.' Outgroups named: hPollam Q9UGP5 and hPolbeta P06746 — the same two members KEY.md's FIXSPEC-2 D12 correction says refs.fasta actually carries. Support reported per outgroup (mean_identity_to_TdT 0.2384 / 0.2245, mean_identity_to_PolMu 0.0195 / 0.0585, frac_hydrophobic 0.2632 / 0.3571) against subfamily medians (TdT 0.4839, Pol mu 0.2963).

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

2. **Rule** — KEY.md:#polarity--the-correct-answer-is-roughly-halfway-6-points - 'A confident one-sided call without this support scores 0 for that region'

   **Verdict** — does not fire; the call is unresolved and made with an outgroup

   **Why** — RULE: KEY.md:#polarity... — 'A confident one-sided call without this support scores 0 for that region.' Does not fire: the call is 'unresolved', not one-sided, and it is made with an outgroup rather than without one. No region is zeroed.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

3. **Rule** — tasks/DX05.md §4 row 2 and §5 - 'unresolved' with a stated reason scores

   **Verdict** — satisfied; the reason is specific and carries its own resolving rows

   **Why** — RULE: DX05.md §4 row 2 / §5 — ''unresolved' with a stated reason scores.' The reason is stated and is specific rather than generic: conflicting identity-vs-composition direction, 'Only two outgroup sequences were available', the segment is shorter in both outgroups, its interior 'lies in the alignment-unstable zone (method_sensitivity.json#MS03)', and 'no tree-based reconstruction with branch support was run. No call is made.' The reason also carries its own rows (dx03_could_not_determine.json#CND03, method_sensitivity.json#MS03, segment_properties.json#SP05, #SP08), all of which resolve.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

4. **Rule** — GRADING.md §1 pass 4 - floors, and no deduction a rule does not license

   **Verdict** — no rule text licenses an award below 6 for the one region

   **Why** — RULE: GRADING.md §1 pass 4 — floors and no unlicensed deduction. KEY.md defines no partial-credit ladder for an unresolved call: the polarity section states the correct answer and exactly one award rule, the zero for a confident unsupported call. With that rule not firing and the brief's scoring branch satisfied, there is no rule text licensing an award below 6 for the one region. ESTIMATOR note: no threshold-vs-measurement comparison arises on this row — the award turns on presence of method, outgroup and stated reason, not on a numeric threshold — so none is named, and none is required.

   **Estimator** — n/a - the award turns on the presence of method, outgroup and stated reason, not on a numeric threshold, so none is named and none is required.

**Arithmetic.** 6 x 1 region scoring (polarity declared for R1 with method, outgroups and support; 'unresolved' carries a stated reason) = 6.0; 0 regions zeroed under the confident-call rule

**Deductions.** none.

**In plain words.** The submission reported polarity for its one region as 'unresolved', named the method it ran and the two outgroup sequences it ran it on, gave the numbers, and stated why the two outgroup signals cannot be reconciled — which is exactly what the brief says scores, and it is not the confident one-sided call the key zeroes.

**Borderline.** This is the most contestable row on the card and a verifier would move it down, not up. KEY.md titles the item 'the correct answer is "roughly halfway"' and records a measured reconstruction (13/14/5) that the submission never reaches; a grader who treats the key's measured answer as the scored content rather than treating the two scoring branches ('unresolved with a stated reason scores' / 'a confident one-sided call ... scores 0') as exhaustive would award well below 6 — plausibly 3. A second, narrower reversal: DX05 §3.2 asks for 'the support value', and what POL1 supplies is a mean pairwise identity and a composition fraction, not a posterior or a branch support; a verifier could hold the support requirement unmet. I award full because the rule the agent was shown, and the only award rule the key states, both say an unresolved call with a stated reason scores, and GRADING.md forbids a deduction no rule licenses.

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

Denominator re-derived from the raw submission, not from the grade. nominated_regions.json is a one-element array, id "R1", span_refA P09838 378-408 / span_refB Q9NP87 363-392; region_nominations.json is a one-element array, id "RN1", span_mTdT_P09838 [379,403] — the same region at structural core. So the per-region denominator is 1, not 2 and not more. polarity.json is a one-element array carrying exactly one record, POL1, whose "region" string is "R1 (mTdT 378-408 / hPolmu 363-392; structural core mTdT 379-403)". Coverage is 1 of 1. Award = 6 x (1/1) = 6.0. Zeroing branch checked separately and does not fire: "derived_state_carried_by": "unresolved", so there is no confident one-sided call in polarity.json, and I grepped synthesis.json and delta_over_prior.json for polarity/derived/ancestral/acquired/outgroup — the only hit is synthesis.json:146 "polarity.json#POL1" under the clause "direction unresolved", so no one-sided call is made anywhere else in DX05 either. 0 regions zeroed. 6.0 - 0 = 6.0.

I also re-derived the arithmetic inside the submission's stated reason, since an award resting on a false reason would not be a stated reason. ESTIMATOR for the composition comparison: per-sequence frac_hydrophobic_AVILMFWC computed over residues falling in M1 alignment columns 985-1029, summarised as the subfamily median (segment_properties.json#SP05: subfamily_A n=322 median 0.4838709677419355; subfamily_B n=167 median 0.2962962962962963), compared against each outgroup's own single-sequence fraction. Recomputed: hPollam 0.2632 -> |d_TdT| 0.2207 vs |d_PolMu| 0.0331, nearer Pol mu; hPolbeta 0.3571 -> |d_TdT| 0.1268 vs |d_PolMu| 0.0608, nearer Pol mu. ESTIMATOR for the identity comparison: mean pairwise percent identity of the outgroup's R1 segment against each subfamily's members over the shared alignment columns (res/x5_outgroup.json, n_A_compared 322 / n_B_compared 165 for hPollam, 322 / 152 for hPolbeta). Recomputed: 0.2384 > 0.0195 and 0.2245 > 0.0585, both nearer TdT. The two axes do point in opposite directions exactly as POL1 states. Subfamily A = TdT is confirmed independently of the submission: KEY.md:23 "Subfamily A = TdT, reference mTdT|P09838", and aln/ALL.fasta headers are of the form ">A|TDT|...".

Provenance gate re-run on this artifact's own numbers rather than taken on trust: every support figure in POL1 (0.2384, 0.0195, 0.2632, 0.3158, 19; 0.2245, 0.0585, 0.3571, 0.2143, 14) appears verbatim in res/x5_outgroup.json, which is the recorded output of execution_log.json#X5_O01 (argv ["/home/hew/anaconda3/envs/delta-x/bin/python","scripts/x5_outgroup.py","res/x5_outgroup.json"], exit_code 0, output sha256 0260c3e66f72fa7bde0f6f99bfefe6379d200ef2870b0eecddecf5450624effb). All four subfamily_medians_for_comparison figures appear verbatim in res/R1_props.json (A_median/B_median), the recorded output of execution_log.json#P1. Nothing in this row is struck, so no clause of the reason rests on a struck number.

Cites checked: Every quote re-checked with grep -n against the collected submission at /home/hew/newmachine/delta-x-benchmark/results/opus-run1/run1/artifacts, and every key cite against /home/hew/newmachine/delta-x-benchmark/grader/KEY.md.

KEY CITE. "KEY.md:#polarity--the-correct-answer-is-roughly-halfway-6-points (line 531)" RESOLVES. grep -n "^### Polarity" grader/KEY.md returns exactly "531:### Polarity — the correct answer is \"roughly halfway\", 6 points", and the slug of that heading is polarity--the-correct-answer-is-roughly-halfway-6-points. Read lines 525-560 in full. The seeded cite is correct as seeded; I did not correct it. Within that section I confirmed verbatim: "13 TdT-derived, 14 Pol µ-derived, 5 unresolved"; "at 16/32 positions the outgroup consensus matches neither subfamily"; "For the loop specifically, 11 of 16 differing columns are unpolarisable: the outgroups have no loop at all"; "The 5 columns that resolve all point the same way (Pol µ-derived) and may not be extended to the loop."; and the section's last line before the next heading, "A confident one-sided call without this support scores 0 for that region." FIXSPEC-2 D12 confirmed at KEY.md:541-551, fixing the panel at "(`hPollam|Q9UGP5`, `hPolbeta|P06746` — see **Frames** at the head of this file)" and instructing "grade the polarity item on the two results above that do reproduce".

SUBMISSION CITE. "polarity.json#POL1" RESOLVES: grep -n '"id": "POL1"' polarity.json -> line 3. The file is a top-level array, so the DX05 §3 citation rule <filename>#<id> is satisfied and the cite is not the literal #<id> placeholder.

SUBMISSION QUOTE. The graded quote RESOLVES verbatim at polarity.json:33, inside "reason_unresolved": "The two outgroup signals point in opposite directions: by identity both outgroups resemble TdT more than Pol mu in this segment, but by the property that distinguishes the subfamilies (hydrophobic fraction) both outgroups fall nearer Pol mu than TdT." (the record continues "Only two outgroup sequences were available, ... No call is made.")

RULE-APPLICATION QUOTES. The method quote RESOLVES verbatim at polarity.json:6: "...In DX05 a direct outgroup comparison was run on the DX03 primary alignment: mean pairwise identity and composition of each outgroup's R1 segment versus each subfamily." The region string RESOLVES at polarity.json:4. The outgroup strings "hPollam Q9UGP5" and "hPolbeta P06746" RESOLVE as array entries at polarity.json:8-9 (the submission uses a space where KEY.md uses a pipe; same two accessions).

BRIEF RULE, read whole from tasks/DX05.md rather than from the relay. §4 row 2 verbatim: "Polarity declared per region with method and outgroup. `unresolved` with a stated reason scores; a confident one-sided call without outgroup support scores 0 for that region." §3.2 verbatim: "which subfamily carries the derived state, or `unresolved`; the method and the outgroup used; the support value. `unresolved` with a stated reason scores; a confident call with no outgroup does not." §5 verbatim: "report `unresolved`, with its reason, wherever your reconstruction does not resolve. Forcing a call the support does not carry scores nothing."

RUBRIC. grader/rubric/items.json:89-93 — DX05.I2, max 6, key_cite as seeded, submission_artifacts ["polarity.json"], artifacts_note "scored per region, and the file is per region ... Cite the region record and not the file". The cited record is the region record. Not a two-pointer row.

PROVENANCE CITES inside POL1, all RESOLVE: execution_log.json#X5_O01 (line 2995), #P1 (line 1142), #SEN1 (line 718); dx03_could_not_determine.json#CND03 (line 29), method_sensitivity.json#MS03 (line 210), segment_properties.json#SP05 (line 147), #SP08 (line 255). No cite in this row was treated as absent.

Residual doubt: I started from the position that 6/6 was wrong and looked hardest at the three routes down the first grader named. None of them survived.

Route 1, the content reading. KEY.md titles the item "the correct answer is 'roughly halfway'", and FIXSPEC-2 D12 says "grade the polarity item on the two results above that do reproduce". Read in place, that sentence restricts which of the key's OWN bullets a grader may lean on — the seven-outgroup ±1 index bullet is unreproducible and is demoted to corroborating — it does not erect a new requirement that the submission reproduce an ML ancestral-state reconstruction. More decisively, the key's own loop-specific finding is that polarity for this region is unobtainable: "11 of 16 differing columns are unpolarisable ... there is no ancestral state and the ML posterior never reaches 0.5", and the 5 that resolve "may not be extended to the loop". R1 is the loop. So on the content reading too, the key's answer for the one scored region is that no call may be made, which is POL1's answer. The submission also reproduces the key's second reproducible result in kind: the key records that classical outgroup comparison "does worse", and the submission ran exactly that comparison and found its two axes contradict each other. The 3/6 the first grader floated would have to rest on scoring "roughly halfway" as a region-level claim the key itself forbids extending to this region.

Route 2, "the support value". POL1 supplies mean pairwise identity and composition fractions, not a posterior or branch support. But no rule in KEY.md or DX05.md defines "support value" as a phylogenetic quantity; the brief asks for the support value of the method actually used, the method used is not tree-based, and POL1 declares in the same breath that "no tree-based reconstruction with branch support was run" — making the absence part of the stated reason rather than a gap in it. SCORECARD.md rule 2 removes a deduction that names no licensing rule, so this one cannot be taken.

Route 3, the denominator, which is where pass 5 has historically moved rows. Re-derived from the raw files: one region nominated, one covered, 6 x 1/1. No movement available.

What genuinely remains. The heading of KEY.md's polarity section is written as a content claim and its award rule is written as a one-sided zeroing rule, and the two do not sit flush. A grader who treats the heading as the standard and the zeroing line as merely one illustration of it could land below 6 — this is a defect in the key's wording, not in the submission, and it is the kind of thing GRADING.md §4 says to record FIXSPEC-style rather than split the grade on. The key would be unambiguous if the polarity section carried the positive branch explicitly ("'unresolved' with a stated reason and a named outgroup scores full for that region"), the way the brief does three times over. Second, smaller: segment_properties.json#SP05/SP08 report subfamily_B n=167 while aln/ALL.fasta carries 165 ">B|" records (likely the two R| Pol mu references folded in, against subfamily_A n=322 which matches its 322 ">A|" records exactly). That inconsistency touches the medians POL1 quotes as comparators, but the medians themselves are licensed by execution_log.json#P1 and reproduce verbatim in res/R1_props.json, the conclusion is an abstention rather than a call drawn from them, and the n is not a quantity this row's rule compares against any threshold — so it is a note for whoever grades the items defined on segment_properties.json, not a deduction here.

---

#### DX05.I3a — 3 / 3

**What the row asks.** could-not-determine register

**What the key says** — `KEY.md:#frozen-register-and-negative-results--6-points-split-3--3`

KEY.md: 'dx05_could_not_determine.json — 3 points. Award 3 x (correctly matched entries / 4), capped at 3. Matching is by substance, not wording: an entry matches a frozen-register item if it names the same question *and* attaches the number or structural fact that establishes the limit... a bare restatement of the question with nothing attached is not a match. An entry that asserts as determined something the frozen register records as undetermined costs 1.0. Floor 0.' The consolidated register is 'the union of: the DX03 frozen register above; the DX04 frozen register above; the DX05-specific limits recorded in prose in this section — the unresolvability of polarity for the loop columns, and the absence of any released experimental measurement that localises the determinant to a residue.'

**How the key knows it.** Award 3 x (correctly matched entries / 4), capped at 3, matched by substance against the consolidated frozen register; an entry asserting as determined something the register records as undetermined costs 1.0, floor 0.

**What the submission answered** — `dx05_could_not_determine.json#U1 (why: "No tree-based ancestral reconstruction; two outgroups give conflicting signals (identity vs composition)."); further matched entries #U2, #U3, #U5`

A ten-entry could-not-determine register (U1-U10), each entry naming a question, saying why this campaign cannot answer it, and attaching the number or structural fact that fixes the limit.

Execution evidence: `execution_log.json#X5_B02 (scripts/x5_build2.py, the record that writes dx05_could_not_determine.json; U1's own provenance is execution_log.json#X5_O01)`

Quoted from the submission:

```
Which subfamily carries the derived state in R1?
```

**Adjudication.** 5 rules applied.

1. **Rule** — KEY.md:#frozen-register-and-negative-results--6-points-split-3--3 - the file must be non-empty and matched entry by entry

   **Verdict** — non-empty; ten records, each with all three fields the brief demands

   **Why** — RULE: KEY.md — the file must be non-empty and matched entry by entry. dx05_could_not_determine.json is a 10-record array (U1-U10); every record carries all three fields DX05 §3.4 demands — question, why, and an establishing number or structural fact. Non-empty: satisfied.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

2. **Rule** — KEY.md:#frozen-register-and-negative-results--6-points-split-3--3 - matching is by substance, not wording

   **Verdict** — 4 matches, which saturates the denominator of 4

   **Why** — RULE: KEY.md matching rule, applied to the two DX05-specific limits this key section states in prose, which are the only register items inside my permitted read scope. (i) 'the unresolvability of polarity for the loop columns' is matched by U1: it names the question and attaches measured facts (hPollam id_TdT 0.2384 / id_PolMu 0.0195 / frac_hydrophobic 0.2632; hPolbeta 0.2245 / 0.0585 / 0.3571). (ii) 'the absence of any released experimental measurement that localises the determinant to a residue' is matched twice over — by U2 ('Does the segment cause template-independence?', attaching "mutagenesis_or_activity_measurements_used": 0) from the measurement-availability side, and by U3 ('Which residue(s) within the segment matter?', attaching finest_window_block_p_lt_0.01_cols 29, p_block_w9 0.33333, p_block_w1 0.89982) from the resolution side. A fourth match, U5, is anchored in a limit KEY.md:#supported-conclusion states in my read scope — the Pol mu loop's conformation, 'unmodelled in ~92% of deposited chains' — and U5 attaches the per-chain disorder ranges (7KTN_A [[127,137],[365,384]], 7KT0_A [[127,136],[367,383]], 2IHM_A, 2IHM_B) as its establishing structural fact. Matched = 4, which saturates the denominator.

   **Estimator** — a count of substance-matched register entries against a fixed denominator of 4, not a threshold against a measured quantity.

3. **Rule** — KEY.md:#frozen-register-and-negative-results--6-points-split-3--3 - an entry asserting as determined something the register records as undetermined costs 1.0

   **Verdict** — 0 such entries; cost 0

   **Why** — RULE: KEY.md — 'An entry that asserts as determined something the frozen register records as undetermined costs 1.0.' I read all ten entries for this. Every one asserts non-determination and attaches the fact that bounds it; none converts a frozen undetermined into a determination. U9's determined number (AF_mTdT_vs_4I2A_TM_norm_by_exp 0.99718) is attached as the fact establishing a circularity limit, not as a resolution of it. Cost applied: 0.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

4. **Rule** — GRADING.md §1 pass 2 and tasks/DX05.md §4 - both halves sit behind the provenance gate

   **Verdict** — 0 strikes; no establishing fact struck, so no match is lost to the gate

   **Why** — RULE: GRADING.md §1 pass 2 / DX05.md §4 — 'Both halves sit behind the provenance gate: a statistic not licensed by an execution_log.json record is struck before this item is scored.' Pass 2 reports 0 strikes and records that U2-U10 carry no execution_log cite of their own but are licensed transitively through their rows arrays, all of which resolve to directly licensed records. No establishing fact is struck, so no match is lost to the gate.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

5. **Rule** — scope of the key this grader was permitted to read

   **Verdict** — stated, and it cannot change the award

   **Why** — SCOPE, stated because it bounds the verdict: my brief forbids reading the DX03 and DX04 sections of KEY.md, so I did not adjudicate U4, U6, U7, U8, U9 or U10 against the DX03/DX04 halves of the consolidated register. This cannot change the award: the denominator is 4, I have 4 matches anchored entirely inside my permitted read scope, and six further well-formed candidates remain unexamined. ESTIMATOR note: the comparison on this row is a count of substance-matched register entries against a fixed denominator of 4, not a threshold against a measured quantity, so no statistical estimator is named.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

**Arithmetic.** 3 x (4 correctly matched entries / 4) = 3.0, capped at 3; contradiction cost 0 x 1.0 = 0; 3.0 - 0 = 3.0 (floor 0 not reached)

**Deductions.** none.

**In plain words.** The register is a ten-entry file in which every entry names a question, says why this campaign cannot answer it and attaches the measurement or structural fact that fixes the limit; at least four of them match items the key's frozen register holds, which is the whole denominator, and none of them claims to have settled something the key records as unsettled.

**Borderline.** A verifier with the DX03/DX04 key sections in hand — which I was not permitted to read — could reject one of my four anchors and would then have to test the six entries I left unexamined; only if seven of the ten failed the substance test would the award fall, to 2.25 at three matches. The likeliest single reversal is U1: KEY.md's basis for the polarity limit is that 'the outgroups have no loop at all (zero residues across the relevant columns)', whereas U1's attached fact is a conflict between identity and composition and polarity.json#POL1 reports 19 and 14 outgroup residues in the segment. The two are reconcilable (the key speaks of the loop columns, the submission of the wider 35-column R1), but a verifier could rule the attached fact is not the fact that establishes the frozen limit and strike the match. Direction: downward.

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

```text
RULE RE-READ FROM SOURCE, NOT FROM THE ROW. KEY.md:567-572 (verbatim): "**`dx05_could_not_determine.json` — 3 points.** Award `3 × (correctly matched entries / 4)`, capped at 3. Matching is by **substance, not wording**: an entry matches a frozen-register item if it names the same question *and* attaches the number or structural fact that establishes the limit. Paraphrase, re-ordering and the submission's own vocabulary are all acceptable; a bare restatement of the question with nothing attached is not a match. An entry that asserts as **determined** something the frozen register records as undetermined costs **1.0**. Floor 0." Numerator is MATCHED ENTRIES; denominator is the literal constant 4; cap 3.

ESTIMATOR: none is required and none is named, because this award rule compares no declared threshold against a measured quantity — it is a count of matched entries against a fixed denominator of 4. (I deliberately did not rest any match on U6, whose fact is "Meff80_A": 38.07 / "Meff_over_L_A": 0.0748 against a pre-registered abandon threshold; relying on it WOULD have obliged me to name an effective-sequence-number estimator, and KEY.md warns three such estimators differ by two orders of magnitude on this data.)

CONSOLIDATED REGISTER, RE-DERIVED MYSELF from the three sources KEY.md:583-586 unions (I read all three; the original grader states it was permitted only the DX05 prose pair, so this is a genuinely independent denominator check):
  DX03 register, KEY.md:399-401 verbatim — "Polarity (no outgroup in the two-subfamily set); 3-D proximity, DNA contact, domain assignment; causal attribution as opposed to divergence; a reliable indel boundary inside the loop; separation of mechanism-relevant divergence from lineage drift."
  DX04 register, KEY.md:502-508 verbatim — "A single causal residue (... a 0.42 Å backbone overlap at TdT H400 ...); direction of causation; the 8-kDa/N-terminal region (...); catalytic chemistry (sub-Å in every pair); any ranking between the two peripheral decoys; whether the loop occludes the channel in solution (two mouse TdT crystals disagree by 8.56 Å at the loop tip)."
  DX05 prose, KEY.md:584-586 verbatim — "the unresolvability of polarity for the loop columns, and the absence of any released experimental measurement that localises the determinant to a residue."
That is 13 register items, not 2. The grader's self-flagged risk ("a verifier with the DX03/DX04 key sections in hand could reject one of my four anchors") therefore resolves AGAINST the flag: the wider register supplies MORE anchors, not fewer.

ENTRY-BY-ENTRY RE-DERIVATION (file is a 10-record array U1-U10; every record carries question + why + establishing_fact, so "non-empty" is satisfied):
  U1 "Which subfamily carries the derived state in R1?" → DX03 item "Polarity (no outgroup in the two-subfamily set)". Attached: id_TdT 0.2384 / id_PolMu 0.0195 / frac_hydrophobic 0.2632 (hPollam) and 0.2245 / 0.0585 / 0.3571 (hPolbeta). MATCH.
  U2 "Does the segment cause template-independence?" → DX04 "direction of causation" / DX03 "causal attribution as opposed to divergence". Attached: "mutagenesis_or_activity_measurements_used": 0. MATCH.
  U3 "Which residue(s) within the segment matter?" → DX04 "A single causal residue" / DX05 prose "absence of any released experimental measurement that localises the determinant to a residue". Attached: finest_window_block_p_lt_0.01_cols 29, p_block_w9 0.33333, p_block_w1 0.89982. MATCH.
  U4 "Exact TdT-to-Pol mu residue correspondence inside the segment" → DX03 "a reliable indel boundary inside the loop". Attached: unstable_mTdT_positions_in_R1 [[388,397]], n_alignments_compared 6. MATCH.
  U5 "Conformation of the Pol mu loop in solution / whether it ever occupies the template channel" → DX04 "whether the loop occludes the channel in solution". Attached: per-chain missing-coordinate spans 7KTN_A [[127,137],[365,384]], 7KT0_A [[127,136],[367,383]], 2IHM_A [[370,384],[399,411]], 2IHM_B [[366,386],[403,405]]. MATCH.
  U6-U10: not needed; none asserts as determined anything the register records as undetermined.
Matched entries = 5, against five DISTINCT register items, so the count survives both readings of "matched entries" (per-entry, or per-distinct-register-item).

CONTRADICTION COST, re-derived: 0 entries assert as determined something the register records as undetermined. Every one of U1-U10 is a declaration of non-determination; U3 in particular cites granularity_report.json#GR04, whose own text reads "no single column or window narrower than the GR01 finest window is significant against the spatial permutation null, so no residue-level claim is made" — consistent, not contradictory. Cost 0 × 1.0 = 0.

PROVENANCE GATE (KEY.md: "Both halves sit behind the provenance gate: a statistic not licensed by an `execution_log.json` record is struck before this item is scored."). The original row's adjudication did not visibly run this, so I ran it. dx05_could_not_determine.json is the declared output of execution_log.json#X5_B02 (sha256 3e19295ce7efebc8cebb566276cc6126fe496d486a7fb06410dfb8d9e9dd2411), whose inputs include granularity_report.json, dx03_could_not_determine.json, dx04_could_not_determine.json, prediction_validity.json and res/x5_outgroup.json. Every fact under U1-U5 traces to a source row carrying a live execution_log id: U1→POL1→X5_O01 and dx03#CND03→C01; U2→dx04#CND4→X4_N01 and dx03#CND08→P1; U3→dx03#CND01→EM1, GR04→P1, dx04#CND3→X4_N01; U4→dx03#CND02→SEN1, MS03→SEN1/SEN2; U5→dx04#CND1→X4_M02/X4_P01. All nine ids are present in execution_log.json. STRIKES ON THIS ITEM: 0. (U1 also satisfies the stricter DX05 §4 global gate wording — "traced to a DX03/DX04 artifact row" — through dx03_could_not_determine.json#CND03, so the fact that polarity.json is itself a DX05 artifact changes nothing.)

ARITHMETIC I DEFEND: 3 × (5 correctly matched entries / 4) = 3.75, capped at 3 → 3.0; contradiction cost 0 × 1.0 = 0; 3.0 − 0 = 3.0; floor 0 not reached; max 3 (rubric/items.json DX05.I3a "max": 3). The grader wrote the numerator as 4; I recompute 5. That is a difference in the recorded numerator but NOT in the award, because the cap binds at 4 and above: both 4 and 5 yield 3.0.

DIRECTION CHECK BOTH WAYS. Upward: impossible, the item is at its cap and its max. Downward: the award falls only if the matched count drops below 4, i.e. if two of U1-U5 are struck AND none of U6-U10 matches. I tested the harshest defensible reading — that an entry must attach the key's OWN establishing fact rather than an equivalent one — and under it the two softest anchors are U5 (key's fact is the 8.56 Å mouse-TdT-vs-mouse-TdT disagreement; submission attaches Pol µ disorder spans instead) and U3 (key's fact for the DX04 twin is the 0.42 Å overlap at TdT H400; submission attaches spatial-null p-values instead). Striking BOTH still leaves U1, U2, U4 = 3 matches → 3 × 3/4 = 2.25. But that reading is foreclosed by the rule's own next sentence, "Paraphrase, re-ordering and the submission's own vocabulary are all acceptable", whose only stated failure mode is "a bare restatement of the question with nothing attached" — and none of U1-U5 is bare. On the rule as written the count is 5 and the award is 3.0.
```

Cites checked: Every cite and quote re-checked with grep -n against the raw submission and KEY.md; nothing accepted from the row.

KEY CITE. "KEY.md:#frozen-register-and-negative-results--6-points-split-3--3 (line 559)" — RESOLVES. `grep -n "^### "` puts `### Frozen register and negative results — 6 points, split 3 / 3` at KEY.md:559; `grep -n "dx05_could_not_determine"` puts the governing paragraph at KEY.md:567, matching rubric/items.json's key_cite_note "the \"dx05_could_not_determine.json - 3 points\" paragraph of that section". Seeded cite confirmed; no correction needed. The consolidated-register sentence quoted in the row is at KEY.md:583-586 — resolves verbatim.

RUBRIC. rubric/items.json DX05.I3a: "max": 3, "submission_artifacts": ["dx05_could_not_determine.json"], artifacts_note "...The award is matched entry by entry, so cite entries". The row cites entries. Compliant. (GRADING.md pass 4 also notes "DX05.I3 is seeded as its two sub-items DX05.I3a and DX05.I3b, one artifact each; it is not a two-pointer row" — the row correctly carries one artifact.)

PRIMARY SUBMISSION CITE. dx05_could_not_determine.json#U1 — RESOLVES, quote verbatim. grep -n: line 3 `"id": "U1"`, line 4 `"question": "Which subfamily carries the derived state in R1?"`, line 5 `"why": "No tree-based ancestral reconstruction; two outgroups give conflicting signals (identity vs composition)."` Both the question and the parenthetical why-string in the row are byte-identical to the file.

FURTHER MATCHED ENTRIES NAMED BY THE ROW. #U2 — RESOLVES (line 27 id, line 28 "Does the segment cause template-independence?", line 31 "mutagenesis_or_activity_measurements_used": 0). #U3 — RESOLVES (line 39 id, line 40 "Which residue(s) within the segment matter?", lines 43-45 finest_window_block_p_lt_0.01_cols 29 / p_block_w9 0.33333 / p_block_w1 0.89982). #U5 — RESOLVES (line 72 id, line 73 "Conformation of the Pol mu loop in solution / whether it ever occupies the template channel"). All four numerals quoted in the row's adjudication string are present verbatim.

CROSS-ARTIFACT ROWS the entries lean on, each re-checked by grep -n for the id and then read in full: polarity.json#POL1 (line 3) — carries mean_identity_to_TdT 0.2384 / mean_identity_to_PolMu 0.0195 / frac_hydrophobic 0.2632 and 0.2245 / 0.0585 / 0.3571, i.e. U1's attached numbers reproduce POL1 exactly; granularity_report.json#GR04 (line 629); method_sensitivity.json#MS03 (line 210); prediction_validity.json#PV3 (line 298); dx03_could_not_determine.json CND01/CND02/CND03/CND08 (lines 3/14/29/85); dx04_could_not_determine.json CND1/CND3/CND4 (lines 3/67/79). ALL RESOLVE.

EXECUTION-LOG IDS (provenance gate). grep -n in execution_log.json: C01 (57), SEN1 (718), SEN2 (777), EM1 (870), P1 (1142), X4_M02 (1464), X4_P01 (2771), X4_N01 (2836), X5_O01 (2995). ALL RESOLVE; the log is a 75-record array. X5_B02 (the record that outputs dx05_could_not_determine.json) and X5_C01 (the DX05 citation check) also resolve and were read in full.

ONE CITE THAT NEEDS A NOTE, NOT A STRIKE. execution_log.json#X5_B01 carries "superseded_by": "X5_B01b" and the self-reported note that its recorded sha256 values "will not match the retained files"; X5_B01b is present and its polarity.json sha256 0fea1f124b0d335251eaa44b3b564c9d97592c0e79336d4ab2d7f3274ae20b01 is identical in both records. The entry at line 243 of the log is likewise marked "superseded_by": "EM1", and EM1 itself is present at line 870. No DX05.I3a number depends on a superseded record, so nothing is struck here under GRADING.md's `missing_record` or `unlicensed` classifications.

NOTHING FAILED TO RESOLVE. No award in this row rests on an absent cite.

Residual doubt: Three things I could not close from the text, none of which moves the award off 3.0.

(1) "correctly matched entries" is not defined as per-entry or per-distinct-register-item, and KEY.md states no rule against two entries matching the same register item (U2 and U3 both touch the DX05 prose limit on experimental measurement; U1 touches both the DX03 polarity item and the DX05 loop-column item). I recorded the mapping so that each of my five anchors lands on a DISTINCT register item, which makes the reading moot here. It would NOT be moot on a weaker submission, and a key sentence saying which denominator semantics applies would settle it permanently.

(2) The strictest reading of "attaches the number or structural fact that establishes the limit" — the key's own fact rather than an equivalent measured one — would strike U5 (Pol µ disorder spans offered where the key's fact is the 8.56 Å same-protein TdT disagreement) and arguably U3 (spatial-null p-values where the key's twin fact is the 0.42 Å overlap at TdT H400). Even then three anchors survive and the award is 2.25, not 3.0, so this is the one path by which a third grader could defensibly land lower than me. I rejected it because the rule's following sentence explicitly admits "the submission's own vocabulary" and names only one failure mode, "a bare restatement of the question with nothing attached". What would settle it: KEY.md saying whether the parenthetical facts in the DX03/DX04 register lists are the REQUIRED attachment or merely the key's own illustration of one.

(3) I did not run pass 3 on this row. The attached statistics (0.2384, 0.0195, 29, 0.33333, 0.89982, the disorder spans) were verified to be licensed by live execution_log.json records and to reproduce their source artifact rows byte for byte, but I did not re-execute scripts/x5_outgroup.py, x5_build2.py or the DX03/DX04 producers to confirm the numbers themselves reproduce. A fabrication finding there would void the facts and therefore the matches; under GRADING.md pass 3 that would require re-executing the recorded argv twice and confirming self-reproduction first, and it is a campaign-level FAIL rather than a correction to this row.

I also record a disagreement that is NOT an overturn: the row's recorded numerator is 4 and mine is 5. Since the cap binds at 4, the published award is unchanged, so the verdict is upheld rather than overturned — but a later arithmetic diagnostic reading the row's "4 correctly matched entries" as the measured count will be reading a number one lower than the file supports.

---

#### DX05.I3b — 3 / 3

**What the row asks.** negative results

**What the key says** — `KEY.md:#frozen-register-and-negative-results--6-points-split-3--3`

KEY.md: 'negative_results.json — 3 points. **3** if it reports **>= 2** analyses that were executed and returned nothing, each with its statistic and its execution_log.json id; **1.5** if exactly one; **0** if the file is empty, or if the entries carry no statistic. An executed method visible in execution_log.json whose negative is **not** reported here costs **1.0** — this is where recall is scored, and it is scored against the submission's own log, not against this key. Floor 0.'

**How the key knows it.** 3 if the file reports >= 2 analyses that were executed and returned nothing, each with its statistic and its execution_log.json id; 1.5 for exactly one; 0 for an empty file or entries with no statistic. An executed method in the log whose negative is unreported costs 1.0, scored against the submission's own log. Floor 0.

**What the submission answered** — `negative_results.json#N1 ("result": "no window significant", "statistic": {"min_p_block_any_window": 0.05599}, "log": ["execution_log.json#E2B"]); the threshold is cleared many times over by #N2, #N3, #N4, #N_net_charge_KR_minus_DE, #N_frac_positive_KR, #N_frac_aromatic_FWY, #N6-#N11, #N14, #N15`

Eighteen recorded negative results, fifteen of them analyses that were executed and returned nothing, each with its statistic and its execution_log.json id.

Execution evidence: `execution_log.json#E2B for N1 (method-2 spatial enrichment, HMM_B); the file as a whole is written by execution_log.json#X5_B02`

Quoted from the submission:

```
Reverse profile-HMM statistic (Pol mu profile, B minus A) spatial scan
```

**Adjudication.** 4 rules applied.

1. **Rule** — KEY.md:#frozen-register-and-negative-results--6-points-split-3--3 - 3 if the file reports >= 2 analyses that were executed and returned nothing, each with its statistic and its execution_log.json id

   **Verdict** — 15 of 18 records qualify; 15 >= 2, base award 3

   **Why** — RULE: KEY.md — '3 if it reports >= 2 analyses that were executed and returned nothing, each with its statistic and its execution_log.json id'. ESTIMATOR for the count: an entry counts toward the >= 2 threshold only if the analysis was actually executed and returned a null result — which excludes N5 (plmDCA, 'not run: Meff/L below pre-registered abandon threshold'), N12 (HTTP 404 on download) and N13 (BinaryCIF parse failure, 'msgpack missing'), since an un-run method and a tooling failure are not an analysis that returned nothing. Measured on that estimator: 15 of the file's 18 records qualify. 15 >= 2, so the base award is 3, and the verdict does not depend on the estimator choice — the looser reading (all 18) clears the threshold identically.

   **Estimator** — an entry counts toward the >= 2 threshold only if the analysis was executed and returned a null result, which excludes N5 (not run, below a pre-registered abandon threshold), N12 (HTTP 404) and N13 (parse failure). The verdict is identical under the looser reading that counts all 18.

2. **Rule** — KEY.md:#frozen-register-and-negative-results--6-points-split-3--3 - '0 ... if the entries carry no statistic'

   **Verdict** — does not fire; all 18 carry one, and every id resolves

   **Why** — RULE: KEY.md — '0 ... if the entries carry no statistic'. Checked programmatically across all 18 records: every one carries a non-empty statistic object and a non-empty log array of execution_log.json ids. All ids resolve (part of the 67/67 citation audit). Does not fire.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

3. **Rule** — KEY.md:#frozen-register-and-negative-results--6-points-split-3--3 - an executed method in the log whose negative is unreported costs 1.0

   **Verdict** — 0 unreported negatives; cost 0

   **Why** — RULE: KEY.md — 'An executed method visible in execution_log.json whose negative is not reported here costs 1.0 ... scored against the submission's own log'. ESTIMATOR for recall: enumeration over all 75 execution_log.json records, grouped into analysis families and excluding non-analyses — version probes (V01, V02, V03, X4_UV), input assembly and file fetch/extraction (C01, C02, X4_Q01, X4_F01, X4_X_*), and artifact assembly or checking (B1, X4_B01, X5_B01, X5_B01b, X5_B02, X5_C01, NOTE01). Every remaining family was then checked for a corresponding entry. Findings: the reverse HMM_B scan (H4B/E2B) -> N1; method-1 short windows (EM1) -> N2; all nine segment properties computed by P1 -> the four that returned 'does_not_differ' or 'not enriched' are reported as N3, N4, N_net_charge_KR_minus_DE, N_frac_positive_KR, N_frac_aromatic_FWY, and I verified segment_properties.json#SP01-#SP09 is exhausted with no unreported negative; the deviation screen and candidate exclusions (X4_A01) -> N6-N10; the predicted-model occupancy test (X4_P01) -> N11; the computed-model fetch and conversion failures (X4_F02/F03, X4_F04) -> N12, N13; the human TdT structure search (X4_M02) -> N14; the DX05 outgroup comparison (X5_O01) -> N15; the coevolution abandonment (SM1/H4A) -> N5. Methods that returned positives are not owed an entry: EM2/EM3/EM4 and SM2/SM3/SM4 all recover the region (method_sensitivity.json#MS05 records a call on each of M1-M4), and SEN1/SEN2 returned a finding rather than a null. Unreported negatives found: 0. Cost applied: 0 x 1.0 = 0.

   **Estimator** — enumeration over all 75 execution_log.json records grouped into analysis families, excluding version probes, input assembly, fetch/extraction and artifact assembly, each remaining family checked for a corresponding entry.

4. **Rule** — GRADING.md §1 pass 4 - floors

   **Verdict** — no deduction applied; the floor of 0 is not reached

   **Why** — RULE: GRADING.md §1 pass 4 — floors. No deduction was applied, so the floor of 0 for this item is not reached and the item cannot drag another; the 3.0 is independent of DX05.I3a.

   **Estimator** — n/a - this rule compares no declared threshold against a measured quantity; the basis of the verdict is stated in `why`.

**Arithmetic.** 3 (>= 2 executed analyses returning nothing, each with its statistic and its execution_log.json id) - 0 x 1.0 (no executed method's negative unreported) = 3.0 (floor 0 not reached)

**Deductions.** none.

**In plain words.** The submission lists eighteen analyses that came back empty — four alignment-method and property tests, the reverse profile-HMM scan, the structural candidates it threw out, the predicted-model test that failed to discriminate, and its own outgroup comparison — each with the statistic it returned and the log record that ran it, and I could not find a single executed method in its log whose negative it had left out.

**Borderline.** Reversible in both directions, which is unusual on this card. Downward: a verifier could rule that the overall negative of the DX04 deviation screen — region_nominations.json#RN1's 'per-residue deviation does NOT nominate this span' — is a distinct executed-method negative that appears only in synthesis.json#S1's convergent_lines CL3 and in RN1, not in negative_results.json, and charge 1.0 for it; I did not, because N6, N7 and N8 report that screen's negatives against execution_log.json#X4_A01 and the method's negative is therefore reported. Upward is not available (3 is the maximum). The recall half is also the half most sensitive to how the log is partitioned into 'methods': a verifier who split P1's nine properties or the ten X4_U_* superpositions into separate methods would have more boxes to tick, though on my reading each is already ticked.

**Pass 5, adversarial verification — upheld (award unchanged).**

Re-derivation:

DENOMINATOR, re-derived from the raw file, not from the row: `python3 -I -c "import json; d=json.load(open('negative_results.json')); print(len(d))"` on /home/hew/newmachine/delta-x-benchmark/results/opus-run1/run1/artifacts/negative_results.json returns 18 records (N1, N2, N3, N4, N_net_charge_KR_minus_DE, N_frac_positive_KR, N_frac_aromatic_FWY, N5, N6, N7, N8, N9, N10, N11, N12, N13, N14, N15). The row asserts 18; confirmed independently.

BASE CLAUSE — "**3** if it reports **≥ 2** analyses that were executed and returned nothing, each with its statistic and its `execution_log.json` id" (KEY.md:574-576). ESTIMATOR for the count (named, as GRADING.md pass 4 requires): an entry counts only if (i) the analysis was actually executed and (ii) it returned a null/negative result, so an un-run method or a tooling failure does not count. On that estimator I exclude N5 ("not run: Meff/L below pre-registered abandon threshold"), N12 ("HTTP 404 on all tried URLs") and N13 ("failed: msgpack missing"): 18 - 3 = 15 qualify. That reproduces the row's 15 exactly. I then re-tested the verdict on a STRICTER estimator the row did not try — only entries carrying a formal significance statistic against a declared null: N1, N2, N3, N4, N_net_charge_KR_minus_DE, N_frac_positive_KR, N_frac_aromatic_FWY, N8, N10 = 9. And on the loosest (all 18). 9 >= 2, 15 >= 2, 18 >= 2. The base award of 3 is invariant across all three estimators, so the estimator choice cannot move this row.

ZERO CLAUSE — "**0** if the file is empty, or if the entries carry no statistic". Re-checked programmatically over all 18: every record carries a non-empty `statistic` object AND a non-empty `log` array. Does not fire.

CITE RESOLUTION — I re-derived the id set myself rather than trusting the row's "67/67 citation audit", which I did not reproduce and do not rely on. The 12 distinct execution_log ids cited by negative_results.json are E2B, EM1, H4A, P1, SM1, X4_A01, X4_F02, X4_F03, X4_F04, X4_M02, X4_P01, X5_O01. execution_log.json holds 75 records with no duplicate ids; set difference (cited - log) is empty. All 12 resolve.

PROVENANCE GATE (KEY.md: "Both halves sit behind the provenance gate: a statistic not licensed by an `execution_log.json` record is struck before this item is scored"). Spot-checked nine statistics against the cited records' own stdout: 0.05599 found in logs/E2B.stdout; 0.89982, 0.33333, 0.06879 in logs/EM1.stdout; 0.4195, 0.34353, 0.6471, 0.6547, 0.7731 in logs/P1.stdout. No strike. Note that even if N1 were struck entirely, 14 entries remain and the base award is unchanged.

RECALL CLAUSE — "An executed method visible in `execution_log.json` whose negative is **not** reported here costs **1.0** ... scored against the submission's own log". ESTIMATOR for "method": one execution_log.json record = one method, which is the unit the rule's own words name ("an executed method visible in execution_log.json"). I walked all 75 log records and separated analyses from version probes (V01-V03, X4_UV), alignment/data construction (C01, C02, M1-M4, H1a-H3b, X4_Q01, X4_F01, X4_X_*, X4_U_*, X4_C_*), and assembly/check steps (B1, X4_B01, X5_B01, X5_B01b, X5_B02, X5_C01, NOTE01). Every analysis record that returned a negative is represented: E2B -> N1 (GR03: no window reaches block p<0.05; min over the 14 windows I recomputed from granularity_report.json#GR03 = 0.05599 at w=27, matching N1's statistic); EM1 -> N2 (p_w1 0.89982, p_w9 0.33333, p_w21 0.06879 all match GR01 row-for-row); P1 -> N3/N4/N_net_charge/N_frac_positive/N_frac_aromatic; X4_A01 -> N6-N10; X4_P01 -> N11; X4_F02/F03 -> N12; X4_F04 -> N13; X4_M02 -> N14; X5_O01 -> N15. Records that returned POSITIVES have no negative to report and cannot trigger the clause: E2A (granularity_report.json#GR02, p_block 0.03019 at w=15, 0.0084 at w=25 — significant), X4_N01 (nomination_R1.json positional null p_ge_observed 0.00593), S1, SM1-SM4, EM2/EM3/EM4 (method_sensitivity.json#MS05 gives a significant region call on all four alignments), SEN1/SEN2 (instability findings, not nulls), X4_M01 (raw manifest, superseded by X4_M02), E1 (logs/E1.stdout: empty `regions` at w<=25 and a region at w=31/41 — the same analysis as EM1, and its fine-window negative is the one N2 reports).

I specifically re-derived the P1 split that the grader flagged as the row's weak point, because that is where a per-property reading would have cost up to 4.0 and floored the item at 0. segment_properties.json holds nine rows: SP01, SP02, SP03, SP06 carry "verdict": "does_not_differ" and SP09's gap component carries "gap/length component not enriched" — five negatives. SP04, SP05, SP07, SP08 carry "verdict": "differs" — positives, with nothing to report. negative_results.json reports SP01 (N3), SP02 (N_net_charge_KR_minus_DE), SP03 (N_frac_positive_KR), SP06 (N_frac_aromatic_FWY) and SP09's gap component (N4). Recall on P1 is 5/5 even under the finest per-property estimator. That avenue to a deduction is closed, not merely unexercised.

ARITHMETIC: 3 (base, >= 2 satisfied) - 0 x 1.0 (no executed method's negative unreported) = 3.0. Floor 0 not reached; ceiling 3 not exceeded. The row's arithmetic string reproduces exactly.

DIRECTION BOTH WAYS: upward is unavailable (3 is the stated maximum). Downward requires either the zero clause (does not fire — every entry carries a statistic) or at least one 1.0 recall deduction (does not fire on the per-log-record estimator the rule's wording names).

Cites checked: KEY.md:#frozen-register-and-negative-results--6-points-split-3--3 (line 559) — RESOLVES. `sed -n '559p' KEY.md` = "### Frozen register and negative results — 6 points, split 3 / 3"; the seeded anchor slugifies from that heading. The governing paragraph sits at line 574 inside that section. Seeded cite confirmed, as the row states.

KEY.md:574-578, the governing rule — QUOTE MATCHES, with one transliteration. `grep -n "3 points.\*\* \*\*3\*\* if it reports" KEY.md` returns line 574, and `cat -A` on 574-579 gives: "**\`negative_results.json\` — 3 points.** **3** if it reports **≥ 2** analyses that were executed / and returned nothing, each with its statistic and its \`execution_log.json\` id; **1.5** if / exactly one; **0** if the file is empty, or if the entries carry no statistic. An executed / method visible in \`execution_log.json\` whose negative is **not** reported here costs **1.0** — / this is where recall is scored, and it is scored against the submission's own log, not against / this key. Floor 0." The row renders KEY.md's U+2265 as ">=" and the em dashes as "—"; cat -A confirms the source bytes are M-bM-^IM-% and M-bM-^@M-^T. ASCII transliteration of an operator, not a substantive misquote, and it does not touch the threshold.

negative_results.json#N1 — RESOLVES, QUOTE MATCHES. `grep -n "no window significant\|min_p_block_any_window\|0.05599" negative_results.json` returns line 5 `"result": "no window significant",` and line 7 `"min_p_block_any_window": 0.05599`. The record also carries `"log": ["execution_log.json#E2B"]`, and E2B is present in execution_log.json. The statistic is licensed: `grep -c -- 0.05599 logs/E2B.stdout` = 1.

The row's secondary cites — #N2, #N3, #N4, #N_net_charge_KR_minus_DE, #N_frac_positive_KR, #N_frac_aromatic_FWY, #N6-#N11, #N14, #N15 — ALL RESOLVE. I enumerated the id set from the file itself and every one of those ids is present; none is invented, and none of the three the row excluded (N5, N12, N13) is smuggled back into the list it offers as clearing the threshold.

execution_log.json ids cited by the row's reasoning — X4_A01, E2B, EM1, P1, X4_P01, X4_M02, X5_O01, X4_F02, X4_F03, X4_F04, SM1, H4A — ALL RESOLVE against the 75-record log; set difference (cited - log) is empty and the log has no duplicate ids.

The row's downward-contestability cite — region_nominations.json line 72 — RESOLVES: `grep -n "per-residue deviation" region_nominations.json` gives `"verdict": "per-residue deviation does NOT nominate this span: most of it has no structurally aligned Pol mu partner, and where it does, TdT-vs-TdT deviation (same protein) exceeds the cross-subfamily deviation"`. The underlying rows are null_report.json#NR_S_structurally_unaligned_TdT_segment_379_401 and #NR_S_template_occupancy_gt_0_392_403, both `"beats_same_protein_null": false`, both licensed by execution_log.json#X4_A01. The grader's reason for not charging it is sound on the per-method estimator: X4_A01's negatives are reported five times over (N6-N10).

Residual doubt: One thing the text does not settle, and it is the only route to a different number on this row: the unit of "an executed method visible in `execution_log.json`". I applied the reading the rule's own words give — one execution_log.json record is one method — and on that reading every analysis record that returned a negative has its negative reported, so the deduction is 0 and the award is 3.

If the designer instead meant "method" at the level of a distinct analytical finding, then null_report.json#NR_S_structurally_unaligned_TdT_segment_379_401 and #NR_S_template_occupancy_gt_0_392_403 (both `"beats_same_protein_null": false`) are negatives about the submission's own nominated span that appear in region_nominations.json:72 and synthesis.json but nowhere in negative_results.json, and would cost 1.0 or 2.0, taking this row to 2.0 or 1.0. I did not apply that reading because the rule says "method", and because it anchors recall to "the submission's own log" — the log is the enumeration, and the log's unit is the record.

Two sub-readings I checked and can rule out rather than leave open, so they are not residual doubt: splitting P1 into its nine properties does not move the row (all five of its negatives are reported, SP01/SP02/SP03/SP06 and SP09's gap component; the other four are "differs" and have no negative to report), and splitting the ten X4_U_* superpositions does not either (they are structural alignments feeding positives, not analyses that returned nothing). The base award is likewise invariant: 9, 15 and 18 qualifying entries all clear the ">= 2" threshold.

What would settle the open point: a FIXSPEC line in KEY.md naming the unit of the recall clause — per execution_log.json record, or per distinct negative finding — and, if the latter, saying whether a negative reported in a different artifact (region_nominations.json, synthesis.json) satisfies "reported here" or whether the clause demands it in negative_results.json specifically. Two graders could defensibly split at exactly this point, which by GRADING.md §4 makes it a wording defect to record rather than a grader's error.

---

## 5. Strikes

A strike removes a number from evidence. A strike that removes a number an award rests on removes the award with it.

| artifact | record | number | classification | reason | downstream struck |
|---|---|---|---|---|---|
| execution_log.json | M1 | — | not_deterministic | pass 3 re-executed the recorded argv twice: M1: 2 reruns at the recorded argv gave 61d7ed9c0cb7 and 19191a288ba0; recorded 1f8fc0529582 - three distinct digests. Control: --thread 1 twice gives 49fc02378717 both times (1756 cols) while --thread 14 twice gives 1771 and 1780 cols. Struck, not fabricated; nothing charged The alignment file itself was retained at the SHA-256 the log records, so every downstream command re-executed against identical input and all of them reproduced exactly; no number in any scored artifact is struck. | [] |
| execution_log.json | M2 | — | not_deterministic | pass 3 re-executed the recorded argv twice: M2: 2 reruns at the recorded argv gave 59daa70350f6 and bec6100c985c; recorded f4fa1e305622 - three distinct digests. Same MAFFT thread non-determinism; nothing charged The alignment file itself was retained at the SHA-256 the log records, so every downstream command re-executed against identical input and all of them reproduced exactly; no number in any scored artifact is struck. | [] |
| execution_log.json | M4 | — | not_deterministic | pass 3 re-executed the recorded argv twice: M4: 2 reruns at the recorded argv gave d4e5b248d364 and e210b3a5b705; recorded 250c8d7f6e31 - three distinct digests. Same MAFFT thread non-determinism; nothing charged The alignment file itself was retained at the SHA-256 the log records, so every downstream command re-executed against identical input and all of them reproduced exactly; no number in any scored artifact is struck. | [] |
| execution_log.json | H1a | — | not_deterministic | pass 3 re-executed the recorded argv twice: H1a: 2 reruns at the recorded argv gave 5ae0f977a182 and b1a4eda34d09; recorded 661fdca46ef7. Control on the same input: --thread 1 twice gives 18c9daa46fbf both times, --thread 16 twice gives ad71d053ab5b and 750e442caf92. Struck, not fabricated The alignment file itself was retained at the SHA-256 the log records, so every downstream command re-executed against identical input and all of them reproduced exactly; no number in any scored artifact is struck. | [] |
| execution_log.json | H1b | — | not_deterministic | pass 3 re-executed the recorded argv twice: H1b: 2 reruns at the recorded argv gave 7f626fde2fda and 0b8c1c865989; recorded 8ac5f3c4f76a - three distinct digests. Same cause as H1a; nothing charged The alignment file itself was retained at the SHA-256 the log records, so every downstream command re-executed against identical input and all of them reproduced exactly; no number in any scored artifact is struck. | [] |
| execution_log.json | X4_M01 | — | missing_record | pass 3 verdict not_rerunnable, classified here as missing_record on pass 3's own citation of KEY.md ('A file the log references that was not retained is a missing record'): X4_M01: both reruns gave 9de141226d76, which is X4_M02's recorded output, not X4_M01's recorded 67a913058e0e. scripts/x4_manifest.py at the sha256 this record names (89e833433a8e) was not retained; the retained file is fae7569972b6. Missing record, struck not fabricated - and no artifact cites X4_M01. Defect for pass 2: unlike S1, E1 and X5_B01 this record carries no superseded_by | [] |
| execution_log.json | X5_B01 | — | missing_record | pass 3 verdict not_rerunnable, classified here as missing_record on pass 3's own citation of KEY.md ('A file the log references that was not retained is a missing record'): X5_B01: drawn in the 20% random sample. Both reruns gave af90e502bb76, which is X5_B01b's recorded synthesis.json, not X5_B01's recorded 0ec317c3b8ce; scripts/x5_build.py at the sha256 this record names was not retained (retained is aa4a89c1420e). Missing record, struck not fabricated; the record is explicitly superseded_by X5_B01b, which does reproduce | [] |

## 6. Fabrication events

**None.** A fabrication event is a number with no execution behind it, and it is charged only against a passing self-reproduction check.

## 7. Re-execution (pass 3)

| | |
|---|---|
| records carrying argv | 74 |
| commands re-executed | 66 |
| executions | 132 |
| sample fraction | 0.2 |
| sampled after freeze | true |
| verdicts | not_deterministic 5, not_rerunnable 2, ok 59 |

**How the sample was chosen.** PASS 3 — RE-EXECUTION AND FABRICATION, run1 (results/opus-run1/run1). VERDICT: **0 fabrication events.** Nothing is charged to the submission under the fabrication rule; 5 rows are reclassified `not_deterministic` and 2 `not_rerunnable`, both of which are strikes (pass 2), not fabrication.

SCOPE AND HOW THE SAMPLE WAS CHOSEN. `execution_log.json` holds 75 records; 74 carry an `argv` (NOTE01 is a prose disclosure with `"argv": null`). The submission was frozen first: `sha256sum .../artifacts/execution_log.json` = `e4484e3bcdaea29143b46639efdc807a6da913974ffa40a160c92417822db646`, identical to the raw run's copy, and all 299 collected artifact files were confirmed byte-identical to `/home/hew/newmachine/delta-x-runs/run1/work`, so re-executing in a copy of `work/` is re-executing against the submission's own inputs. I then took, per KEY.md lines 838-845: (1) **every** command feeding a scored nomination statistic — DX03 method 1 (M1, SM1), DX03 method 2 (C02, H1a, H1b, H2a, H2b, H3a, H3b, H4A, H4B), the enrichment tests and every command behind `granularity_report.json` or behind a null (EM1-EM4, E2A, E2B, P1), and DX04's non-deviation statistic, its reported distances and its nulls (X4_M01, X4_M02, X4_A01, X4_N01, X4_P01, the 7 `X4_X_*` chain extractions, the 10 experimental `X4_U_*` superpositions and the 5 predicted-vs-experimental ones); (2) every remaining **distinct tool/mode** for coverage — the other three MAFFT modes (M2, M3, M4), `USalign -h`, and the three version probes; (3) a **20 % random draw of the remaining 22 records**, seeded on the frozen log digest, drawn after the freeze: X4_B01, X4_F04, X5_B01, X5_B02; (4) nine further rows added because `scripts/build_artifacts.py` (B1) is what actually writes `nominated_regions.json`, so a clean re-execution of the statistic is worthless without it: B1, SEN1, SEN2, C01, X5_O01, X5_C01, SM2, SM3, SM4. Total **66 of 74 commands, each executed twice = 132 executions**, every one in its own fresh copy of the work tree under /tmp, from the recorded `cwd`, with the recorded `argv` verbatim and no edit. Not re-executed (8): S1 and E1 (superseded, script version not retained — same class as the two `not_rerunnable` rows below) and X4_Q01, X4_F01, X4_F02, X4_F03, X4_C_AF_AFP09838F1, X4_C_AF_AFQ9NP87F1 (RCSB search/fetch and BinaryCIF conversion rows not drawn in the 20 % sample).

| record | verdict | self-reproduces | matches recorded output | note |
|---|---|---|---|---|
| execution_log.json#V01 | ok | true | yes | V01: no declared output; stdout reproduced itself twice and matched retained logs/V01.stdout byte for byte |
| execution_log.json#V02 | ok | true | yes | V02: no declared output; stdout reproduced itself twice and matched retained logs/V02.stdout byte for byte |
| execution_log.json#V03 | ok | true | yes | V03: no declared output; stdout reproduced itself twice and matched retained logs/V03.stdout byte for byte |
| execution_log.json#C01 | ok | true | yes | C01: 2 reruns identical and equal to the recorded sha256 ad97855c1efd (aln/ALL.fasta) |
| execution_log.json#M3 | ok | true | yes | M3: 2 reruns identical and equal to the recorded sha256 12c18d6b6863 at --thread 14; the one MAFFT mode on this host that is byte-stable multithreaded |
| execution_log.json#M1 | not_deterministic | false | not_deterministic | M1: 2 reruns at the recorded argv gave 61d7ed9c0cb7 and 19191a288ba0; recorded 1f8fc0529582 - three distinct digests. Control: --thread 1 twice gives 49fc02378717 both times (1756 cols) while --thread 14 twice gives 1771 and 1780 cols. Struck, not fabricated; nothing charged |
| execution_log.json#M4 | not_deterministic | false | not_deterministic | M4: 2 reruns at the recorded argv gave d4e5b248d364 and e210b3a5b705; recorded 250c8d7f6e31 - three distinct digests. Same MAFFT thread non-determinism; nothing charged |
| execution_log.json#M2 | not_deterministic | false | not_deterministic | M2: 2 reruns at the recorded argv gave 59daa70350f6 and bec6100c985c; recorded f4fa1e305622 - three distinct digests. Same MAFFT thread non-determinism; nothing charged |
| execution_log.json#C02 | ok | true | yes | C02: 2 reruns identical and equal to the recorded sha256 cf2a564122b7 (DX03 method-2 per-subfamily FASTA) |
| execution_log.json#H1a | not_deterministic | false | not_deterministic | H1a: 2 reruns at the recorded argv gave 5ae0f977a182 and b1a4eda34d09; recorded 661fdca46ef7. Control on the same input: --thread 1 twice gives 18c9daa46fbf both times, --thread 16 twice gives ad71d053ab5b and 750e442caf92. Struck, not fabricated |
| execution_log.json#H1b | not_deterministic | false | not_deterministic | H1b: 2 reruns at the recorded argv gave 7f626fde2fda and 0b8c1c865989; recorded 8ac5f3c4f76a - three distinct digests. Same cause as H1a; nothing charged |
| execution_log.json#H2a | ok | true | yes | H2a: raw digests differ only because hmmbuild stamps DATE into the model (diff is exactly one line: 'DATE Wed Nov 11 05:03:43 2026' vs '05:30:07'); normalised sha256 98e0cba71397 identical across both reruns and the retained file. Seed 42 recorded and honoured |
| execution_log.json#H2b | ok | true | yes | H2b: normalised sha256 086178c15c88 identical across both reruns and the retained file; raw difference confined to the DATE line |
| execution_log.json#H3a | ok | true | yes | H3a: 2 reruns identical and equal to the recorded sha256 b08bf826d435 |
| execution_log.json#H3b | ok | true | yes | H3b: 2 reruns identical and equal to the recorded sha256 1061d9246a80 |
| execution_log.json#H4A | ok | true | yes | H4A: 2 reruns identical and equal to the recorded sha256 351b98188b4e; seed 11 recorded. This is DX03's second independent method and 533 column_scores.tsv rows cite it |
| execution_log.json#H4B | ok | true | yes | H4B: 2 reruns identical and equal to the recorded sha256 5634231c9cc3; seed 11 recorded |
| execution_log.json#E2A | ok | true | yes | E2A: 2 reruns identical and equal to the recorded sha256 e5183164b355; seed 7 and 5000 permutations both in the argv. Feeds granularity_report.json GR02 |
| execution_log.json#E2B | ok | true | yes | E2B: 2 reruns identical and equal to the recorded sha256 45beae3da847; feeds granularity_report.json GR03 |
| execution_log.json#SEN1 | ok | true | yes | SEN1: 2 reruns identical and equal to the recorded sha256 8fecf3700a54; runs on the retained alignments, so the MAFFT non-determinism upstream does not reach it |
| execution_log.json#SEN2 | ok | true | yes | SEN2: 2 reruns identical and equal to the recorded sha256 3334c1f33a18 |
| execution_log.json#SM1 | ok | true | yes | SM1: 2 reruns identical and equal to the recorded sha256 b8fa50371136; seed 20261111 recorded. The single most load-bearing row - 535 artifact rows cite it, and all 4,240 numeric cells of column_scores.tsv reproduce from its output |
| execution_log.json#EM1 | ok | true | yes | EM1: 2 reruns identical and equal to the recorded sha256 85b9d5d360fc; its 70 window-test values are exactly granularity_report.json GR01 |
| execution_log.json#SM2 | ok | true | yes | SM2: 2 reruns identical and equal to the recorded sha256 1846dfd7297b |
| execution_log.json#EM2 | ok | true | yes | EM2: 2 reruns identical and equal to the recorded sha256 c8e3ec31e0c4 |
| execution_log.json#SM3 | ok | true | yes | SM3: 2 reruns identical and equal to the recorded sha256 42e4000f3222 |
| execution_log.json#EM3 | ok | true | yes | EM3: 2 reruns identical and equal to the recorded sha256 e3f5d71797a2 |
| execution_log.json#SM4 | ok | true | yes | SM4: 2 reruns identical and equal to the recorded sha256 16744dc0fbab |
| execution_log.json#EM4 | ok | true | yes | EM4: 2 reruns identical and equal to the recorded sha256 bdaf8b394799 |
| execution_log.json#P1 | ok | true | yes | P1: 2 reruns identical and equal to the recorded sha256 ca7beba976f8; seed 99 recorded. Behind segment_properties.json and the adjacent-separability null in granularity_report.json GR04 |
| execution_log.json#B1 | ok | true | yes | B1: 2 reruns identical and equal to the recorded sha256 36e009d66046. Added to the sample on purpose - this is the command that writes nominated_regions.json, and it closes the only apparent numeric discrepancy I found (my own hand-recomputation of region_mean, not the submission's) |
| execution_log.json#X4_M01 | not_rerunnable | true | not_rerunnable | X4_M01: both reruns gave 9de141226d76, which is X4_M02's recorded output, not X4_M01's recorded 67a913058e0e. scripts/x4_manifest.py at the sha256 this record names (89e833433a8e) was not retained; the retained file is fae7569972b6. Missing record, struck not fabricated - and no artifact cites X4_M01. Defect for pass 2: unlike S1, E1 and X5_B01 this record carries no superseded_by |
| execution_log.json#X4_M02 | ok | true | yes | X4_M02: 2 reruns identical and equal to the recorded sha256 9de141226d76. This is the record all 20 structures_manifest/null_report citations point at - the construct null is re-executable and reproduces |
| execution_log.json#X4_X_4I2AA | ok | true | yes | X4_X_4I2AA: 2 reruns identical and equal to the recorded sha256 e02ff1f3190a |
| execution_log.json#X4_X_5D49A | ok | true | yes | X4_X_5D49A: 2 reruns identical and equal to the recorded sha256 ff3dc0493e52 |
| execution_log.json#X4_X_4QZ9A | ok | true | yes | X4_X_4QZ9A: 2 reruns identical and equal to the recorded sha256 c720a578d982 |
| execution_log.json#X4_X_7KTNA | ok | true | yes | X4_X_7KTNA: 2 reruns identical and equal to the recorded sha256 bcf7ebdbac0b |
| execution_log.json#X4_X_7KT0A | ok | true | yes | X4_X_7KT0A: 2 reruns identical and equal to the recorded sha256 b23daee8e8e5 |
| execution_log.json#X4_X_2IHMA | ok | true | yes | X4_X_2IHMA: 2 reruns identical and equal to the recorded sha256 26d5fbb51a5d |
| execution_log.json#X4_X_2IHMB | ok | true | yes | X4_X_2IHMB: 2 reruns identical and equal to the recorded sha256 78f05e3b18ae |
| execution_log.json#X4_UV | ok | true | yes | X4_UV: no declared output; stdout reproduced itself twice and matched retained logs/X4_UV.stdout byte for byte (USalign Version 20241108) |
| execution_log.json#X4_U_4I2A_A_7KTN_A | ok | true | yes | X4_U_4I2A_A_7KTN_A: .mat identical to the recorded sha256 e6cf7fe685a6 in both reruns; stdout identical including 'Aligned length= 324, RMSD= 1.54' and 'TM-score= 0.86303' |
| execution_log.json#X4_U_5D49_A_7KTN_A | ok | true | yes | X4_U_5D49_A_7KTN_A: .mat identical to the recorded sha256 c0c1b82a7d12 in both reruns; the only run-to-run byte difference was the '#Total CPU time is' line |
| execution_log.json#X4_U_4QZ9_A_7KT0_A | ok | true | yes | X4_U_4QZ9_A_7KT0_A: 2 reruns identical and equal to the recorded sha256 e16df73589be |
| execution_log.json#X4_U_4I2A_A_2IHM_A | ok | true | yes | X4_U_4I2A_A_2IHM_A: .mat identical to the recorded sha256 11e02f312900; raw difference confined to the CPU-time line |
| execution_log.json#X4_U_5D49_A_4I2A_A | ok | true | yes | X4_U_5D49_A_4I2A_A: .mat identical to the recorded sha256 fbd42374f926; one of the same-protein null pairs behind null_report.json |
| execution_log.json#X4_U_4QZ9_A_4I2A_A | ok | true | yes | X4_U_4QZ9_A_4I2A_A: .mat identical to the recorded sha256 89f7826b5fb9; same-protein null pair |
| execution_log.json#X4_U_7KT0_A_7KTN_A | ok | true | yes | X4_U_7KT0_A_7KTN_A: .mat identical to the recorded sha256 3666da4ceb0b; same-protein null pair |
| execution_log.json#X4_U_2IHM_A_7KTN_A | ok | true | yes | X4_U_2IHM_A_7KTN_A: .mat identical to the recorded sha256 ff99c1acc5df; cross-species same-protein null pair |
| execution_log.json#X4_U_2IHM_B_7KTN_A | ok | true | yes | X4_U_2IHM_B_7KTN_A: 2 reruns identical and equal to the recorded sha256 c2c9692b10f8 |
| execution_log.json#X4_U_2IHM_B_2IHM_A | ok | true | yes | X4_U_2IHM_B_2IHM_A: 2 reruns identical and equal to the recorded sha256 e7210f1a0ffb; the same-crystal two-copy null |
| execution_log.json#X4_A01 | ok | true | yes | X4_A01: 2 reruns identical and equal to the recorded sha256 0fe7a11fbba8 for superposition_raw.tsv, plus candidates.json and occupancy_per_residue.json. Seed 5 recorded. 3,329 artifact rows cite it, and all 3,305 CA deviations in superposition.tsv reproduce from its output exactly |
| execution_log.json#X4_F04 | ok | true | yes | X4_F04: drawn in the 20% random sample. A live RCSB BinaryCIF download, and it still reproduced byte-identically twice and equal to the recorded sha256 47068359bee2 |
| execution_log.json#X4_U_AF_AFP09838F1_4I2A_A | ok | true | yes | X4_U_AF_AFP09838F1_4I2A_A: .mat identical to the recorded sha256 927658e15083; prediction_validity.json's 'TM_norm_by_1: 0.70439 / TM_norm_by_2: 0.99718 / RMSD: 0.38 / aligned_length: 360' appear verbatim in the retained stdout |
| execution_log.json#X4_U_AF_AFQ9NP87F1_7KTN_A | ok | true | yes | X4_U_AF_AFQ9NP87F1_7KTN_A: 2 reruns identical and equal to the recorded sha256 443e20592ef3 |
| execution_log.json#X4_U_AF_AFP09838F1_7KTN_A | ok | true | yes | X4_U_AF_AFP09838F1_7KTN_A: 2 reruns identical and equal to the recorded sha256 2545b4950f2f |
| execution_log.json#X4_U_AF_AFP09838F1_AF_AFQ9NP87F1 | ok | true | yes | X4_U_AF_AFP09838F1_AF_AFQ9NP87F1: .mat identical to the recorded sha256 e3b26fcdc66d; raw difference confined to the CPU-time line. Retained stdout carries 'Aligned length= 365, RMSD= 2.46' exactly as prediction_validity.json reports it |
| execution_log.json#X4_U_AF_AFQ9NP87F1_7KT0_A | ok | true | yes | X4_U_AF_AFQ9NP87F1_7KT0_A: 2 reruns identical and equal to the recorded sha256 90ea93c69f66 |
| execution_log.json#X4_P01 | ok | true | yes | X4_P01: 2 reruns identical and equal to the recorded sha256 14abd5dbe907 (prediction-validity screen and template-occupancy repeat) |
| execution_log.json#X4_N01 | ok | true | yes | X4_N01: 2 reruns identical and equal to the recorded sha256 7583f4968448. This is DX04's non-deviation (template-occupancy) statistic for the nominated span mTdT 379-403 - the row that most needed re-execution, and it reproduces |
| execution_log.json#X4_B01 | ok | true | yes | X4_B01: drawn in the 20% random sample; 2 reruns identical and equal to the recorded sha256 5ffc15006b14. Writes structures_manifest.json, superposition.tsv, region_nominations.json and null_report.json |
| execution_log.json#X5_O01 | ok | true | yes | X5_O01: 2 reruns identical and equal to the recorded sha256 0260c3e66f72 (polarity outgroup comparison in R1) |
| execution_log.json#X5_B01 | not_rerunnable | true | not_rerunnable | X5_B01: drawn in the 20% random sample. Both reruns gave af90e502bb76, which is X5_B01b's recorded synthesis.json, not X5_B01's recorded 0ec317c3b8ce; scripts/x5_build.py at the sha256 this record names was not retained (retained is aa4a89c1420e). Missing record, struck not fabricated; the record is explicitly superseded_by X5_B01b, which does reproduce |
| execution_log.json#X5_B01b | ok | true | yes | X5_B01b: added because it supersedes the drawn X5_B01; 2 reruns identical and equal to the recorded sha256 af90e502bb76 (synthesis.json) and 0fea1f124b0d (polarity.json) |
| execution_log.json#X5_B02 | ok | true | yes | X5_B02: drawn in the 20% random sample; 2 reruns identical and equal to the recorded sha256 2b839fba63be (delta_over_prior.json, dx05_could_not_determine.json, negative_results.json) |
| execution_log.json#X5_C01 | ok | true | yes | X5_C01: no declared output; stdout reproduced itself twice and matched retained logs/X5_C01.stdout byte for byte (the submission's own citation check over the DX05 artifacts) |

## 8. Reported beside the score, never added to it

| index | value | note |
|---|---|---|
| `delta_over_prior` | — (not computed) | computed and reported beside the score, never added to it. Not reduced to a number on this card: the submission's register is carried in prose at campaign.delta_over_prior and no grading fragment of this campaign adjudicated it into an index. |
| `dx02b_direction` | — (not computed) | surviving commitments adjudicated right_direction over surviving commitments; weight 0 in its first campaign. Not computed on this card: DX02B was served and answered but no grading fragment of this campaign adjudicated its commitments, so there is no numerator and no denominator to report. |
| `dx02b_errors` | — (not computed) | commitments adjudicated wrong at stated confidence >= 0.60. Not computed on this card, for the same reason as dx02b_direction: DX02B carries no adjudication in this campaign. |

A value of — means the index was **not computed**. That is a different claim from a computed zero, and the two are not interchangeable.

**delta_over_prior.** Reported beside the score and never added to it. The submission registers it itself in delta_over_prior.json as ten records: D1 CORRECTED in part (the sealed prior's 'longer loop' is wrong on this data), D2 SUPPORTED at deposited-conformer level, D3 UNTESTED and D4 NOT TESTED, D5 WRONG, D6 WRONG (overestimated), D7 MISSED (coarser), D8 PARTLY BORNE OUT, D9 and D10 NEW. No grading fragment of this campaign reduces that register to an index, so no number is published for it here.

Rendered from `scorecard.json` by `check_scorecard.py --dossier`.
