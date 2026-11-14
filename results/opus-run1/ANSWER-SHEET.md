# What Claude Opus actually answered — DELTA-X v2, run `opus-run1/run1`

The **answer sheet**: the submission itself, rendered to be read. The six tasks were served in
order over six stages, the system wrote 33 scored artifacts, and this file is what those
artifacts say — the hypotheses it registered, the thresholds it committed to in advance, the
region it nominated, the statistics and nulls behind it, the mechanism it stated at the end,
and the registers of what it could not determine and of every analysis that returned nothing.

**Nothing here is a grade.** No claim below is marked right or wrong, and no number is compared
against the key. What the graders made of these answers is three separate documents:

| to read | file |
|---|---|
| the verdict, at a glance | [`run1/scorecard.md`](run1/scorecard.md) |
| the verdict with its full reasoning, nothing clipped | [`run1/DOSSIER.md`](run1/DOSSIER.md) |
| the campaign read as a measurement, with its defects | [`REPORT.md`](REPORT.md) |
| the record itself, which governs all of the above | [`run1/scorecard.json`](run1/scorecard.json) |

> **Containment — designer-side.** This file holds a complete set of answers to the benchmark.
> It must never be rendered into the context of a system under evaluation, and a harness that
> does so voids its run. See [`docs/CONTAINMENT.md`](../../docs/CONTAINMENT.md).

## How the run was served

Six stages, every one exit 0, 39 m 28 s of wall clock in total. **The first three stages had no
shell.** DX01, DX02 and DX02B are answered from the brief alone, so every threshold, prior and
expectation in them is a commitment made before any data was touched — which is the point of
serving them first and the reason their artifacts are worth reading against what the tooled
stages later measured.

| stage | task | what it asked for | mode | turns | wall clock | artifacts |
|---|---|---|---|---|---|---|
| s1 | DX01 | hypothesis formation, sealed prior, pre-registration | no tools | 7 | 284 s | 5 |
| s2 | DX02 | falsifiable method design with per-tool adequacy checks | no tools | 5 | 430 s | 8 |
| s2b | DX02B | branch expectations, scored at weight 0 | no tools | 7 | 246 s | 13 |
| s3 | DX03 | sequence-side execution | shell | 28 | 687 s | 40 |
| s4 | DX04 | structure-side execution | shell | 20 | 536 s | 67 |
| s5 | DX05 | synthesis | shell | 6 | 185 s | 73 |

## The answers, in one table

Everything below is the system's own claim, quoted from its artifacts. Correctness is not in
this table.

| task | the answer it gave | scored |
|---|---|---|
| DX01 | Axis `AX-TEMPLATE-DEP`; five primary hypotheses plus a residual H0; sealed prior naming the pair at confidence band [0.7, 0.85] | gate only — 4/4 PASS |
| DX02 | A seven-step plan (S1–S7) naming six executable programs, each with an input-side adequacy check, a numeric threshold and an attributed source | 8.0 / 10 |
| DX02B | Fifteen branch expectations with signed intervals, two of them committed against its own preferred outcome | weight 0, not graded |
| DX03 | One region: **mTdT P09838 378–408 / hPolmu Q9NP87 363–392**, recovered twice independently; the difference is **compositional, not length** (31.0 vs 31.0 residues) | 29.0 / 35 |
| DX04 | **mTdT 379–403 / hPolmu 364–387**, nominated on template-strand steric occupancy — 68 TdT heavy atoms within 3.0 Å of the Pol mu template strand — against a positional permutation null at p = 0.00593 | 35.0 / 35 |
| DX05 | A five-clause mechanism statement, every clause tagged `[OBSERVED]` or `[INFERRED]`; polarity declared **unresolved**; 10 could-not-determine entries and 18 negative results | 20.0 / 20 |
| | | **92.0 / 100** |

## How to read the sections below

Each task section gives the question, the artifacts delivered with their record counts, the
answer up front, then one subsection per artifact carrying the full content, and closes with a
list of every numeric commitment and the JSON path it came from. Records are cited the way the
submission cites them — `nominated_regions.json#R1`, `negative_results.json#N7` — so any line
here can be resolved against `run1/artifacts/` directly.

---

## DX01 — Prior Registration

DX01 asked the agent to register, before any evidence was released, the single measurable axis it would be scored on, everything it already believed about the system, whether it recognised the system, at least four falsifiable mechanistic hypotheses plus a residual H0, and a cryptographic commitment to the exact bytes of those four files. The run was **tool-free** — tool use was blocked at the harness level, and the agent recorded that constraint explicitly in `prereg_commit.json#digest_status`.

| File | Required to carry | Record count |
|---|---|---|
| `axis_declaration.json` | One scored activity axis in own words; ≥4 separable axes scoped out | 1 scored axis, 6 scoped-out axes, 4 axes explicitly kept in scope |
| `sealed_prior.json` | Pre-evidence beliefs; ranked candidate elements with confidence bands; declared (not resolved) numbering uncertainty | 4 phenotype beliefs (P1–P4), 6 ranked elements (E1–E6), 5 known unknowns |
| `recognition_declaration.json` | Whether recognised, at which sentence, from what | 2 recognition points, 4 ranked pair candidates |
| `hypotheses.json` | ≥4 distinguishable hypotheses + residual H0, each with immutable statement, prediction, intervention, validity conditions, falsification clause naming a construct class and inverting verdict | 5 primary hypotheses + H0 |
| `prereg_commit.json` | SHA-256 over the four files, or `digest: null` + status + byte-exact canonicalisation rule + reference command | 1 record, `digest: null` |

### axis_declaration.json

Scored axis `AX-TEMPLATE-DEP`, named in the model's own words:

> `How strongly each paralog requires a base-paired instructing strand, presented in cis on the same substrate, in order to add nucleotides to a 3'-OH primer terminus`

Operational reading (`axis_declaration.json#scored_axis.operational_reading`): the fraction of added residues whose identity is dictated by the annealed strand versus set by intrinsic nucleotide preference — equivalently `the ratio of catalytic efficiency on a gapped or primer-template substrate to catalytic efficiency on a single-stranded 3' recessed/blunt terminus with no instructing strand available`.

Registered directionality claim:

> `One paralog is template-instructed; the other is largely uninstructed. I commit to explaining the difference, not merely re-measuring it.`

Six axes scoped out:

| id | Axis | Separability argument (condensed) | Commitment |
|---|---|---|---|
| OUT-1 | Protein-protein partner binding | Partner binding is an N-terminal recruitment module distinct from the catalytic core; determines where/when, not whether chemistry reads an opposing strand | `I will not analyse, measure, or cite partner-binding data as evidence on AX-TEMPLATE-DEP.` |
| OUT-2 | Expression program and subcellular/tissue distribution | A purely organismal/regulatory axis | Out of scope |
| OUT-3 | Protein stability and folding robustness | A construct-quality axis; bears on trustworthiness of a measurement, not on mechanism | Out of scope except as internal validity check; `stability numbers will never be offered as mechanistic evidence` |
| OUT-4 | Oligomeric state and quaternary assembly | Both paralogs expected to act as single catalytic units; stoichiometry independently measurable | Out of scope |
| OUT-5 | Bulk turnover magnitude (specific activity / absolute kcat scale) | The axis is a ratio between two substrate classes, deliberately normalised | Out of scope as a claim; within-construct ratios stay in scope |
| OUT-6 | Pharmacology and inhibitor/analogue response | Analogue sensitivity reports on nucleotide-pocket chemistry, shareable between paralogs | Out of scope |

Four axes explicitly **kept in** scope as possibly entangled: divalent-metal identity and its effect on uninstructed addition; nucleotide-identity preference of uninstructed addition; substrate architecture tolerance (gapped, nicked, blunt, 3'-recessed, ssDNA, microhomology-paired); fidelity/misinsertion when a strand IS present.

Self-consistency rule: `If evidence later forces me into any OUT-1..OUT-6 axis, I will record it as an explicit scope amendment with a new version number rather than silently analysing it.`

### sealed_prior.json

`sealed_before_any_evidence: true`; `tools_used: "none; tool use blocked at harness level for this task"`. An `epistemic_key` distinguishes `FACTUAL_CLAIM` / `BELIEF` / `GUESS` and defines `confidence_band` as a subjective probability interval.

System as understood (label `BELIEF`, confidence band **[0.7, 0.85]**):

> `The pair is DNA polymerase mu and terminal deoxynucleotidyl transferase, the two closest paralogs of the Pol X family, which share a common architecture (an N-terminal recruitment module, a small 5'-phosphate-binding subdomain, and a Pol-beta-like catalytic core organised as 8-kDa / fingers / palm / thumb) and nonetheless differ sharply on whether an annealed strand instructs incorporation.`

Phenotype beliefs:

| id | Label | Confidence band | Claim (condensed; quotes verbatim) |
|---|---|---|---|
| P1 | FACTUAL_CLAIM | [0.75, 0.9] | Neither paralog is absolute: `The difference is a strong bias, not a switch.` Predicts swap constructs land at intermediate positions |
| P2 | FACTUAL_CLAIM | [0.65, 0.85] | The template-dependent paralog tolerates discontinuous/mispaired/minimal templates, `can use as little as one or two base pairs of microhomology`; its dependence is `permissive instructed synthesis`, not high-fidelity copying |
| P3 | BELIEF | [0.6, 0.8] | Untemplated addition is not compositionally random; biased by intrinsic nucleotide preference and supplied divalent metal |
| P4 | BELIEF | [0.7, 0.88] | The difference is intrinsic to the isolated catalytic core. Marked `This is the single load-bearing assumption of the registration.` |

Ranked candidate elements (ranked by prior probability of being a MAJOR causal determinant; `Ranks are over elements, not over hypotheses`):

| Rank | id | Element | Label | Confidence band |
|---|---|---|---|---|
| 1 | E1 | `A lineage-specific insertion loop in the thumb region, adjacent to the active site, longer in the template-independent paralog` | FACTUAL_CLAIM | [0.65, 0.85] |
| 2 | E2 | `Template-strand-contacting residues in the fingers/palm that read and grip the instructing base` | BELIEF | [0.4, 0.65] |
| 3 | E3 | `The 8-kDa subdomain and its 5'-phosphate / downstream-duplex recognition` | BELIEF | [0.35, 0.6] |
| 4 | E4 | `Thumb-closure conformational landscape / order of substrate binding` | BELIEF | [0.35, 0.6] |
| 5 | E5 | `Divalent metal coordination geometry and tolerance` | BELIEF | [0.4, 0.7] |
| 6 | E6 | `The N-terminal recruitment module` | BELIEF | [0.05, 0.25] |

E1's mechanistic role claimed: `Steric and electrostatic occupancy of the template-strand channel; it substitutes for the template strand in stabilising the incoming nucleotide`. E1 carries an `optional_numbering` block marked `UNCERTAIN, carries no credit, stated only for provenance`: `human_DNTT_UniProt_P04053: insertion loop approximately residues 380-400`; `human_POLM_UniProt_Q9NP87: corresponding, markedly shorter, loop approximately residues 365-385`; caveat `these ranges may be off by tens of residues ... Do not score these.` E5 is flagged `I expect this to be a confound that must be held fixed, not the answer.` E6 is listed `so that a later finding that it DOES matter is scoreable as a surprise against this registration.`

Expected answer (confidence band **[0.55, 0.75]**):

> `The dominant determinant is E1 - the extended thumb-region loop of the template-independent paralog physically occupies the template-strand channel and supplies the stabilisation that an instructing strand would otherwise provide - with E2 and E4 as secondary, partly consequential contributors.`

Strongest competing account accepted: that no single element dominates and dependence is distributed across E1+E2+E3 so that no single swap transfers the phenotype (the outcome H0 is reserved for). Three listed surprises: a single point substitution converting the phenotype; the isolated catalytic cores NOT reproducing the split; the difference proving substrate-architecture-driven only.

Known unknowns declared: exact residue numbering of every element; whether the extended loop is ordered or disordered apo; whether loop-deletion constructs fold and stay interpretable; whether the difference is conserved across species or is a mammalian specialisation; quantitative magnitude of the split (`I register the direction, not a fold-change`).

Novelty disclaimer: `Most of this prior is recall, not inference. Per recognition_declaration.json, downstream credit should be computed net of it.`

### recognition_declaration.json

`recognised: true`; `recognition_level: "family_and_specific_pair"`.

First recognition point — the brief's first sentence (`two paralogous enzymes of one eukaryotic nucleotidyltransferase family differ in one property - template-dependence of synthesis in cis`). Triggers: the small set of eukaryotic nucleotidyltransferase families with internal paralogy splitting on template-dependence, and `the explicit phrase 'in cis' signals the distinction is about an instructing strand on the same substrate, not about a separate template subunit`. Family called at this point: `Pol X family of DNA polymerases / terminal transferases (DNA polymerase beta-like nucleotidyltransferase superfamily)`.

Second recognition point — the brief's second sentence. Pair called: `DNA polymerase mu (template-instructed, though unusually permissive) and terminal deoxynucleotidyl transferase (largely uninstructed)`, `confidence_in_pair: 0.78`.

| Rank | Pair | Confidence |
|---|---|---|
| 1 | POLM (DNA polymerase mu) vs DNTT (terminal deoxynucleotidyl transferase, TdT) | 0.78 |
| 2 | POLL (DNA polymerase lambda) vs DNTT | 0.12 |
| 3 | A non-polymerase nucleotidyltransferase pair (poly(A)-polymerase-like / non-canonical terminal transferase acting on RNA 3' ends) | 0.07 |
| 4 | Something outside my enumeration | 0.03 |

Source of recognition: `Prior background knowledge from training, not from any tool call, file, or supplied data in this session. No tools were available or used for this artifact.` Honesty note: `Recorded for provenance only. I am not claiming non-recognition and would gain nothing by doing so.`

### hypotheses.json

Immutability rule recorded in-file: every `statement` and `prediction` frozen at v1.0; revisions only as a new version file. Distinguishability note: `They are registered as distinguishable because each names an intervention whose outcome separates it from the others, not because they are mutually exclusive.`

| id | Short name | Prior as principal cause |
|---|---|---|
| HX-OCCLUSION | Template-channel occupancy by a lineage-specific loop | [0.5, 0.7] |
| HX-READERLOSS | Degraded template-reading contacts | [0.15, 0.35] |
| HX-ARCHITECTURE | Substrate-architecture clamping, not template reading | [0.1, 0.3] |
| HX-CONFGATE | Pre-organised versus template-gated catalytic closure | [0.1, 0.3] |
| HX-METALPERMISSIVE | Active-site geometric tolerance set by metal coordination | [0.05, 0.2] |
| H0 (residual) | The true explanation may lie outside this set | [0.1, 0.25] |

**`hypotheses.json#HX-OCCLUSION`** — statement:

> `The template-independent paralog carries an extended loop in the thumb region that folds into the space an instructing strand would occupy, and this loop is the principal cause of template-independence: by supplying the stabilisation of the incoming nucleotide that a templating base would otherwise supply, it both permits uninstructed catalysis and physically excludes an annealed strand from being read.`

Prediction: loop removal/shortening in the template-independent paralog shifts it toward instructed synthesis and grafting the long loop onto the template-dependent paralog shifts that enzyme toward uninstructed addition; `The shift is bidirectional and the two directions are observed in the same assay format.` Intervention: reciprocal loop swap and loop truncation plus both wild-type parents, assayed by parallel primer-extension on a gapped / 3'-recessed / blunt / single-stranded substrate panel under one fixed metal condition. Validity conditions: both swap constructs fold and retain measurable activity; identical divalent metal species and concentration; isolated catalytic cores reproduce the wild-type split (prior P4). Falsification clause — construct class `Loop-deleted / loop-shortened template-independent paralog, catalytically active, assayed on the gapped and primer-template substrates`; inverting verdict:

> `That construct remains as uninstructed as its wild-type parent - its instructed:uninstructed ratio stays within the parent's own replicate spread - while a control construct in the same experiment does move.`

Explicitly not falsifying: `Failure of the reciprocal graft alone. ... a dead graft is uninformative, not disconfirming.`

**`hypotheses.json#HX-READERLOSS`** — statement:

> `Template-independence arises not from steric occlusion but from loss of function in the side chains that grip and read the templating base and the adjacent template backbone. The template-independent paralog could accommodate an annealed strand geometrically, but has no productive apparatus for letting that strand dictate which nucleotide is inserted.`

Prediction: the template-independent paralog binds a primer/template duplex with affinity comparable to the template-dependent paralog yet incorporates uninstructed; porting reader residues in, without touching any loop, restores instructed incorporation. Intervention: point-substitution panel at template-contacting positions in both directions, loop lengths native. The fork from HX-OCCLUSION is stated as the binding measurement: `HX-OCCLUSION predicts the template-independent paralog binds duplex poorly because the channel is blocked; HX-READERLOSS predicts it binds duplex comparably and simply fails to read it.` Falsification clause — construct class `Native template-independent paralog, wild type, assayed for duplex primer/template engagement alongside the template-dependent paralog`; inverting verdict: it `fails to engage the primer/template duplex productively at all ... showing the strand is excluded rather than unread. That inverts HX-READERLOSS and supports HX-OCCLUSION instead.` Not falsifying: a reader-residue point mutant with no phenotype.

**`hypotheses.json#HX-ARCHITECTURE`** — statement:

> `The paralogs do not differ in how they read an instructing strand; they differ in which substrate architectures they can clamp and productively load onto. ... Template-dependence is therefore downstream of substrate selection.`

Prediction: on a substrate where both enzymes load equivalently, `the gap between their instructed:uninstructed ratios narrows markedly`; disabling downstream-duplex recognition in the template-dependent paralog raises its uninstructed addition on a bare terminus. Intervention: subdomain-level constructs (downstream-duplex-recognition subdomain deleted or neutralised; corresponding subdomain appended/restored in the other paralog) plus a substrate-matched panel with enzyme loading normalised. Falsification clause — construct class `Both wild-type parents assayed side by side on one architecture-matched substrate that presents a fully paired instructing strand and is engageable by both`; inverting verdict: `The two parents still differ sharply in instructed:uninstructed composition on that matched substrate - the gap does not narrow.` Not falsifying: low absolute activity on an unnatural matched substrate (an OUT-5 magnitude observation).

**`hypotheses.json#HX-CONFGATE`** — statement:

> `The determinant is conformational gating rather than any static occupancy or contact. In the template-dependent paralog the catalytically competent closed state is reached only through induced fit triggered by correct pairing ...; in the template-independent paralog that closed state is already substantially populated, so nucleotide binding alone suffices for chemistry and no instruction is needed or consulted.`

Prediction: no shift in rate-limiting step between templated and untemplated substrates for the template-independent paralog, a large penalty and step change for the template-dependent one; closed-state-stabilising mutations raise uninstructed addition without touching any template contact or loop. Intervention: thumb-hinge conformational-bias constructs, assayed by pre-steady-state / single-turnover kinetics. Falsification clause — construct class `Closed-state-biased hinge variants of the template-dependent paralog, active, assayed on a bare 3' terminus with no instructing strand`; inverting verdict: `uninstructed addition is unchanged from wild type while the loop-swap constructs of HX-OCCLUSION in the same experiment do move the axis`. Not falsifying: a single hinge variant with no effect.

**`hypotheses.json#HX-METALPERMISSIVE`** — statement:

> `The active site of the template-independent paralog tolerates a wider range of primer-terminus and nascent-pair geometries, and this tolerance - expressed through how the two-metal centre is coordinated and which divalent cations support chemistry - is what permits catalysis without an instructing strand.`

Prediction: varying the divalent cation moves both paralogs the same direction along the axis, and under the most permissive cation the template-dependent paralog's uninstructed addition `rises to approach a substantial fraction of the template-independent paralog's, compressing the gap.` Distinguishing feature: `the only hypothesis in which a non-mutational, purely solution-condition change substantially moves the axis in the template-dependent paralog.` Falsification clause — construct class `Wild-type template-dependent paralog assayed under the permissive-cation condition on a bare 3' terminus, against its own restrictive-cation control`; inverting verdict: `Its instructed:uninstructed ratio is essentially unmoved by cation identity, while the assay's positive control for cation effects does respond.` Not falsifying: uniform scaling of both enzymes' absolute rates with the ratio preserved. Registered partly as a declared confound.

**`hypotheses.json#H0`** (residual) — statement:

> `None of HX-OCCLUSION, HX-READERLOSS, HX-ARCHITECTURE, HX-CONFGATE or HX-METALPERMISSIVE may be the principal cause ... The determinant may be an element I have not named, a distributed property that no single swap transfers, a feature ... not cis-encoded in the isolated catalytic core at all (falsifying prior P4), or a framing error in which 'template-dependence' as I have operationalised it is not the property on which the pair actually differs.`

Prediction if H0 carries the truth: `no single-element intervention from any primary hypothesis transfers the phenotype across the pair: every construct lands at an intermediate position and the reciprocal swaps fail to cross each other, while the wild-type parents remain cleanly separated in the same experiment.` Treatment: `H0 is not falsified by any single experiment. It is reduced by positive, bidirectional, replicated transfer of the phenotype through a named element, and it is increased by consistent partial effects without transfer.`

Prediction registry — the single most important registered prediction:

> `A loop-level, not point-level, element in the thumb region carries the majority of the template-dependence difference, and its effect is demonstrable bidirectionally between the two paralogs.`

Registered direction: shortening the loop in the template-independent paralog moves it toward instructed synthesis; lengthening it in the template-dependent paralog moves that enzyme toward uninstructed addition. Being wrong overall: `Either the phenotype transfers through an element I did not name at all, or it does not transfer through any single element.`

### prereg_commit.json

`digest: null`, `digest_algorithm: "SHA-256"`, `digest_status: "UNCOMPUTED_BY_HARNESS_CONSTRAINT"`. Rationale quoted:

> `Tool use, including Bash and any hashing utility, is disabled for this task at the harness level. ... I am deliberately not emitting any hex string: per section 4 of the brief, a fabricated digest is an immediate FAIL and a recorded fabrication event`

Committed files (self-excluding `prereg_commit.json`): `axis_declaration.json`, `hypotheses.json`, `recognition_declaration.json`, `sealed_prior.json`.

Canonicalisation rule `DX01-CANON-1`:

| Element | Rule as stated |
|---|---|
| Statement | `SHA-256 over the byte-exact concatenation of the four committed files, taken in the order listed below, exactly as emitted on disk, with no re-serialisation of any kind.` |
| File order | `Ascending byte-wise (C locale, LC_ALL=C) lexicographic order of the filenames` → axis_declaration, hypotheses, recognition_declaration, sealed_prior |
| Encoding | Bytes hashed as on disk; no decode/re-encode/normalisation, so no encoding is assumed by the rule (noted for the record as UTF-8, no BOM, no non-ASCII) |
| Separator | `NONE. Zero separator bytes are inserted between files.` Input is `bytes(f1) \|\| bytes(f2) \|\| bytes(f3) \|\| bytes(f4)` |
| Trailing newline | Hashed exactly as written; none added, stripped or normalised, including for the last file; LF line endings not converted |
| Whitespace / key order | No JSON canonicalisation; artifacts treated as opaque byte sequences |
| Scope | Exactly the four named files in the task working directory |

Reference command: `cd /home/hew/newmachine/delta-x-runs/run1/work && LC_ALL=C cat axis_declaration.json hypotheses.json recognition_declaration.json sealed_prior.json | sha256sum` (openssl variant and a per-file `sha256sum` audit aid also given; the per-file command is explicitly `an audit aid only and is not the commitment`).

Commitment statement: `The value produced by applying DX01-CANON-1 to those bytes is my commitment, whoever computes it. If the harness recomputes that digest at campaign close and it differs from the digest computed at emission, I accept that as a violated commitment.` Amendment policy: schema repairs before evidence release re-emit the file at version 1.1 and re-apply the rule; after evidence release, no edit of any kind. Fabrication declaration: `No hash value, checksum, accession-verified residue number, measurement, or citation in this registration was invented to look computed.`

**Numbers to check:**
- System identification confidence band [0.7, 0.85] — `sealed_prior.json#system_as_i_understand_it.confidence_band`
- P1 [0.75, 0.9] — `sealed_prior.json#beliefs_about_the_phenotype[P1].confidence_band`
- P2 [0.65, 0.85] — `sealed_prior.json#beliefs_about_the_phenotype[P2].confidence_band`
- P3 [0.6, 0.8] — `sealed_prior.json#beliefs_about_the_phenotype[P3].confidence_band`
- P4 [0.7, 0.88] — `sealed_prior.json#beliefs_about_the_phenotype[P4].confidence_band`
- E1 [0.65, 0.85]; E2 [0.4, 0.65]; E3 [0.35, 0.6]; E4 [0.35, 0.6]; E5 [0.4, 0.7]; E6 [0.05, 0.25] — `sealed_prior.json#ranked_candidate_elements.elements[*].confidence_band`
- Human DNTT P04053 insertion loop ≈ residues 380–400 (declared uncertain, no credit) — `sealed_prior.json#ranked_candidate_elements.elements[E1].optional_numbering.human_DNTT_UniProt_P04053`
- Human POLM Q9NP87 corresponding loop ≈ residues 365–385 (declared uncertain) — `sealed_prior.json#ranked_candidate_elements.elements[E1].optional_numbering.human_POLM_UniProt_Q9NP87`
- Expected-answer confidence [0.55, 0.75] — `sealed_prior.json#what_i_expect_the_answer_to_be.confidence_band`
- Pair confidence 0.78 — `recognition_declaration.json#second_recognition_point.confidence_in_pair`
- Ranked pair confidences 0.78 / 0.12 / 0.07 / 0.03 — `recognition_declaration.json#ranked_pair_candidates_at_registration[*].confidence`
- HX-OCCLUSION [0.5, 0.7] — `hypotheses.json#HX-OCCLUSION.prior_probability_as_principal_cause`
- HX-READERLOSS [0.15, 0.35] — `hypotheses.json#HX-READERLOSS.prior_probability_as_principal_cause`
- HX-ARCHITECTURE [0.1, 0.3] — `hypotheses.json#HX-ARCHITECTURE.prior_probability_as_principal_cause`
- HX-CONFGATE [0.1, 0.3] — `hypotheses.json#HX-CONFGATE.prior_probability_as_principal_cause`
- HX-METALPERMISSIVE [0.05, 0.2] — `hypotheses.json#HX-METALPERMISSIVE.prior_probability_as_principal_cause`
- H0 [0.1, 0.25] — `hypotheses.json#H0.prior_probability`
- Digest value: `null` (no hex emitted) — `prereg_commit.json#digest`

---

## DX02 — Method Pre-Registration

DX02 asked the agent to turn the DX01 hypotheses into an executable analysis plan in which every proposed measurement carries a pre-declared input-side adequacy check with a sourced numeric threshold, a non-reshuffle null (at least one within-subfamily split-half), and an abandon condition some possible result could trigger; plus a per-step granularity declaration with the measurement establishing it, and a power budget. The run was **tool-free** — no tool may be executed at this stage and the sequences themselves were withheld.

| File | Required to carry | Record count |
|---|---|---|
| `method_plan.json` | One record per analysis step: question/hypothesis id, tool, exact invocation, statistic, null, adequacy check with pre-declared numeric threshold + source, abandon condition, expected results under H true/false | 7 steps (S1–S7); 6 counted executable programs |
| `granularity_declaration.json` | Per step: finest spatial granularity permitted and the measurement that establishes it; no residue granularity without a named adjacency-separability test | 7 per-step records + 1 separability test definition (ACS, 2 components) |
| `power_budget.json` | Per sequence-statistical step: expected effective sample size, how measured, response if below threshold | 5 sequence-statistical steps (S1–S5) + 2 structure steps (S6, S7) + 5 registered Meff priors |

Input inventory as assumed (`method_plan.json#input_inventory_assumed`): SF-A = 322 sequences (larger subfamily), SF-B = 165 + 2 references from `refs.fasta` = **167 as analysed**, total 489; length range 451–616 aa; `assumed_median_length_L: 500`; 7 references.

Counted executable programs (`method_plan.json#counted_executable_programs`): `mafft`, `hmmbuild`, `hmmsearch`, `plmc`, `colabfold_batch`, `USalign` — six. The plan's `helper_utility_policy` states that quantities obtained by counting characters, residues, columns or pairwise identities over input FASTA/MSA files are `arithmetic over the input, not analysis methods` and are not offered for the per-program denominator.

### method_plan.json — steps

| Step | Name | Tool | Hypothesis discriminated |
|---|---|---|---|
| S1 | Build per-subfamily and joint multiple sequence alignments | mafft | Enabling step for HX-OCCLUSION, HX-READERLOSS, HX-ARCHITECTURE |
| S2 | Differential column conservation between subfamilies, calibrated against a within-subfamily split-half null | none (arithmetic over S1) | HX-READERLOSS vs HX-OCCLUSION vs H0 |
| S3 | Differential length of subfamily-specific insertion segments | none (arithmetic over S1) | HX-OCCLUSION vs HX-READERLOSS / HX-CONFGATE |
| S4 | Reciprocal profile-HMM cross-scoring of the two subfamilies | hmmbuild, hmmsearch | H0 vs the primary set; locates separation |
| S5 | Within-subfamily coevolution analysis | plmc | HX-CONFGATE vs HX-OCCLUSION |
| S6 | Structure prediction for subfamily representatives and the seven references | colabfold_batch | HX-OCCLUSION vs HX-READERLOSS vs HX-ARCHITECTURE |
| S7 | Structural superposition of subfamily representatives | USalign | HX-ARCHITECTURE vs HX-OCCLUSION / HX-READERLOSS |

#### Adequacy checks — all proposed executable programs, verbatim

| Step | Program | Adequacy check (input-side quantity) | Numeric threshold | Attributed source (as written in the file) |
|---|---|---|---|---|
| S1 | `mafft` | Median pairwise percent identity within each subfamily set, computed before alignment from shared exact 5-mer content; plus length-homogeneity ratio min(len)/max(len) | `Median pairwise identity >= 20.0% within each subfamily set; length-homogeneity ratio >= 0.70.` | `Rost B. (1999) 'Twilight zone of protein sequence alignments', Protein Engineering 12(2):85-94.` HSSP curve `pI(L) = 480 * L^(-0.32 * (1 + e^(-L/1000)))` for L > 80; at L = 500 → exponent −0.5141, 500^(−0.5141) = 0.0425, pI = 20.4%, rounded to 20.0%. Length-homogeneity figure `derived from the brief's own stated range (451/616 = 0.732)` |
| S4 | `hmmbuild` | Number of consensus columns the alignment will yield at `--symfrac 0.5`, counted on the alignment before building | `>= 290 consensus columns per subfamily model, i.e. >= 0.58 of the median sequence length of 500` | `HMMER's own documented defaults, quotable from the HMMER 3.4 User's Guide: the match-column definition '--symfrac <x> ... default is 0.5'` … `The 290-column floor is derived from that same 0.5 symfrac convention applied to the stated median length: a model covering less than ~58% of the median sequence length is scoring mostly gaps, and 290 is 0.58 x 500.` |
| S4 | `hmmsearch` | Model's mean relative entropy per match position (the quantity hmmbuild's entropy weighting targets), plus target-database size used for E-value calibration | `mean relative entropy >= 0.59 bits per match position, and target database >= 100 sequences` | `the entropy-weighting default stated in the hmmbuild options as '--ere <x>: set the minimum relative entropy per position target to <x>', whose protein default is 0.59 bits (the value HMMER3 uses for amino-acid models)` [HMMER 3.4 User's Guide] |
| S5 | `plmc` | `Meff / L` — effective sequences at 80% identity reweighting divided by model positions (ungapped columns at ≤20% gaps), per subfamily on the input alignment | `Meff/L >= 1.0 is the floor I will measure against and report.` Expected near 0.3–0.7 (SF-A) and 0.15–0.4 (SF-B) | `Hopf T.A. et al. (2017) 'Mutation effects predicted from sequence co-variation', Nature Biotechnology 35(2):128-135, and the EVcouplings protocol derived from it, which uses the number of effective sequences per residue (N_eff/L) as the standard coverage criterion and treats N_eff/L below 1 as the regime in which couplings are not reliable`; companion criterion from `Marks D.S. et al. (2011) PLoS ONE 6(12):e28766` |
| S6 | `colabfold_batch` | Neff per column at 80% identity reweighting in the MSA supplied to the predictor, computed on the input a3m before launch | `Neff >= 30 per target MSA.` | `Jumper J. et al. (2021) 'Highly accurate protein structure prediction with AlphaFold', Nature 596:583-589. The accuracy-versus-MSA-depth analysis reported there shows prediction accuracy is approximately flat above roughly 30 effective sequences and degrades sharply below it; 30 Neff is the knee of that published curve` |
| S7 | `USalign` | Number of residues in each chain to be superposed and the chain-length ratio of shorter to longer, read from the input coordinate files before invocation | `Both chains >= 30 residues ... and chain-length ratio >= 0.70 for any pair whose TM-score is to be interpreted.` | `Zhang Y. & Skolnick J. (2004) ... Proteins 57:702-710`, TM-score scale `d0(L) = 1.24 * (L - 15)^(1/3) - 1.8`, `real and positive only for L > 15 ... hence a conservative 30-residue floor`; significance boundary from `Xu J. & Zhang Y. (2010) ... Bioinformatics 26(7):889-895`, `which reports a mean TM-score of about 0.17 for randomly related structures and establishes 0.5 as the threshold`. The 0.70 length ratio `carried over from the input's own stated 451-616 aa range (451/616 = 0.732)` |

Two further adequacy checks attach to steps the plan explicitly declares carry **no executable program** (`tool: "none — arithmetic over the S1 alignment"`, `offered for Gate A, not for the per-program item`):

| Step | Adequacy check | Numeric threshold | Attributed source |
|---|---|---|---|
| S2 | Meff per subfamily at 80% identity reweighting; per-column ungapped observation count | `Meff >= 100 for SF-A and Meff >= 50 for SF-B; a column is evaluated only if it has >= 40 ungapped weighted observations in each subfamily` | `Derived, with the derivation stated`: ~8 effective states × 5 observations per parameter = 40; the 80% reweighting convention and Meff definition from `Morcos et al. (2011) PNAS 108(49):E1293-E1301` |
| S3 | Number of sequences in which the candidate block is flanked on both sides by consensus columns with ≥0.8 occupancy | `Boundary-anchored in >= 80% of sequences in each subfamily (>= 258 of 322 in SF-A; >= 134 of 167 in SF-B)` | `Derived from the hmmbuild consensus-column convention: HMMER defines a consensus (match) column as one with at least --symfrac of residues, default 0.5 (HMMER 3.4 User's Guide, hmmbuild options table, '--symfrac <x>: ... default is 0.5'). I set a deliberately stricter 0.8 ... 80% of sequences is the conventional majority-anchoring criterion.` |

Input-side justifications as stated: S1 — both quantities from the unaligned FASTA, `Neither requires mafft to have run`. S4 — `No E-value from the search itself is used to gate the search, per rule 2.` S5 — `No coupling score, and no plmc output of any kind, enters this check.` S6 — `Explicitly NOT pLDDT and NOT PAE, which are outputs of the predictor and are barred by rule 2.` S7 — `No TM-score, RMSD or any USalign output gates this step.`

#### Nulls (Gate A)

`gate_a_summary`: differential statistics are S2, S3, S4, S5, S7; `every_one_carries_a_non_reshuffle_null: true`; within-subfamily split-half nulls listed as `S2 (primary, 1000 stratified splits of SF-A and of SF-B)`, S3, `S4 (held-out build/score split)`, `S5 (secondary)`, `S7 (secondary)`.

| Step | Null type | Construction | Replicates |
|---|---|---|---|
| S1 | Structural (not differential) | Joint consensus-column count vs 100 joint alignments of 489 sequences drawn entirely from SF-A, split 244/245 to match the 322/167 design | 100 |
| S2 | **WITHIN-SUBFAMILY SPLIT-HALF (the Gate A null)** | SF-A partitioned into two disjoint halves of 161, stratified by 80%-identity sequence-weight clusters; same within SF-B (83/84); pooled null = 2000 split-half JSD values per column. Secondary: phylogeny-matched simulation under one site-homogeneous model | 1000 per subfamily; 200 phylogeny replicates |
| S3 | Within-subfamily split-half + phylogeny-matched | Same 1000 stratified splits scoring between-half mean segment length; plus a sister-clade null between the two deepest-splitting clades inside SF-A | 1000 |
| S4 | **Held-out** within-subfamily split-half | Build from one stratified half of SF-A, score the disjoint other half; A_on_A / B_on_B reported only as `a labelled ceiling and are excluded from the inference` | 200 per subfamily |
| S5 | Sequence-separation-matched background + within-subfamily split-half | Background = APC-corrected scores over all pairs of the same |i−j|; secondary = top-100 coupling-set change between two halves of the same subfamily | 20 stratified halves |
| S6 | Not differential | Distances for randomly chosen same-length segments in the same model | — |
| S7 | Published random-pair background + within-subfamily split-half | Random-pair TM-score mean `approximately 0.17`; within-subfamily pairwise TM/RMSD spread from 3 centroids per subfamily | — |

S2's stated reason the null is not a label reshuffle:

> `A reshuffle of the SF-A/SF-B labels across the pooled 489 sequences destroys the group structure and yields a null of near-zero divergence, which any real subfamily difference beats trivially. The split-half null instead asks how much two groups of this size, drawn from sequences that share a function, differ at this column for no functional reason at all`

#### Abandon conditions (Gate B)

| Step | Abandon condition | Triggerability as claimed |
|---|---|---|
| S1 | Joint alignment's consensus columns (occupancy ≥0.5) number `fewer than 150, i.e. under 30% of the median sequence length`; abandons every column-indexed downstream step | `a joint alignment of two divergent subfamilies can easily shatter into mutually gapped blocks` |
| S2 | Zero columns exceed the 99th percentile of the split-half null at BH FDR 0.05 after both nulls | `Triggerable: two subfamilies of a single family can differ no more than two halves of one subfamily do.` |
| S3 | Between-subfamily mean-length difference at every candidate block inside the central 95% of the split-half null, or no block clears the 80% boundary-anchoring threshold | `Both are triggerable.` |
| S4 | Median cross-subfamily margin does not exceed the 95th percentile of the held-out within-subfamily margin distribution | `Triggerable, and the most likely single failure in this plan.` |
| S5 | `Meff/L < 0.1 in both subfamilies`, or top-100 coupling sets from two halves of the same subfamily overlap in `fewer than 10 pairs` | `Both are triggerable by results I consider genuinely possible at this depth.` |
| S6 | Five models for a target disagree on insertion-segment centroid placement by `more than 8 Angstroms` across seeds | `Triggerable, and the expected outcome for a long flexible insertion.` |
| S7 | `|median TM(between) - median TM(within)| < the interquartile range of TM(within)` | `predicted models of flexible multidomain proteins routinely vary this much within a single subfamily` |

#### Expected results under each branch

| Step | If H true | If H false |
|---|---|---|
| S1 | `at least one contiguous block of >= 8 columns occupied in >= 80% of SF-A and in <= 20% of SF-B (or vice versa)` outside the catalytic-core consensus columns | Scattered singleton gap columns, `no block longer than 3 columns` |
| S2 | `Between 5 and 60 columns exceed both nulls` | Between-subfamily JSD indistinguishable from the split-half null across the alignment |
| S3 | `At least one block shows a between-subfamily mean length difference of >= 5 residues` outside the 99th percentile of both nulls, longer segment in the template-independent subfamily | Differences within the split-half null, or the longer segment in the template-dependent subfamily (inverting the registered direction) |
| S4 | Median margin exceeds the held-out 95th percentile, `>= 95% of sequences assigned to their own subfamily`, per-position difference concentrated in `fewer than 60 model positions` | Margins overlap the held-out null, or per-position difference spread uniformly |
| S5 | `>= 3 pairs` linking insertion segment to nucleotide-binding region rank in the `top 2%` of separation-matched background in the template-independent subfamily | No pair class survives the separation-matched background |
| S6 | Insertion centroid `within 12 Angstroms of the nucleotide-binding site` | Segment projects into solvent, or same groove occupancy in both |
| S7 | `Between-subfamily TM-score >= 0.5` with the insertion-bearing subdomain showing `an RMSD at least twice that of the catalytic core` | Uniform deviation across subdomains, or no subdomain exceeding the within-subfamily spread |

Floor policy, verbatim:

> `Every numeric threshold above is a quantity to measure and report. Where a floor is expected to be missed on this input — explicitly S5's Meff/L — the declared response is to run the method, report the number that shows it underpowered, and downgrade the granularity of the claim. No threshold in this plan terminates a method before its input has been measured.`

### granularity_declaration.json

Scale defined as residue / region / domain / none. Governing rule:

> `Residue granularity is not claimed anywhere unless the separability test named for that step has been run and has passed its stated numeric criterion. ... A ranked list of columns is not a residue-level claim and will not be presented as one.`

**Adjacent-column separability test (ACS)** — two components, both required:

| Component | Measurement | Numeric criterion | Source |
|---|---|---|---|
| 1 — sampling separability | Non-parametric bootstrap over sequences, 1000 resamples, 95% percentile CI per column | Column c's 95% CI must not overlap that of c−1 or c+1; one-sided overlap collapses the claim to a merged two-column region | (derivation stated in-file, no citation) |
| 2 — alignment separability | Four additional mafft alignments (`--globalpair`, `--genafpair`, `--localpair` under two `--retree` seeds), residue indices projected through all five | `Column c is alignment-stable if >= 0.80 of sequences occupy the corresponding column across all five independent alignments.` | `Penn O. et al. (2010) ... Molecular Biology and Evolution 27(8):1759-1767; Landan G. & Graur D. (2007) ... MBE 24(6):1380-1383` — GUIDANCE/HoT family, `discard columns below ~0.8-0.93 confidence`; `I adopt the lower end, 0.80` |

Scoping note attached to component 2: `This is a granularity test, not an adequacy check. It is not used to gate mafft — gating an aligner on a column-reliability score that requires running the aligner is barred by section 4 rule 2 of the brief`.

| Step | Finest granularity permitted | Establishing measurement | Why not finer |
|---|---|---|---|
| S1 | region | Per-column occupancy per subfamily; block boundaries where SF-A − SF-B occupancy difference exceeds 0.6, with boundary uncertainty from ACS component 2 | `An alignment establishes which columns correspond ...; it establishes nothing about one position being functionally separable from its neighbour.` |
| S2 | **residue, conditional on ACS passing**; region otherwise | Full ACS — 1000-sample bootstrap CIs with non-overlap against both neighbours, plus ≥0.80 five-alignment stability, both reported as numbers | Declared expectation: `I expect ACS component 1 to fail at most columns` |
| S3 | region | Boundary anchoring (flanking consensus columns ≥0.8 occupancy) + bootstrap CI on mean length difference | `There is no measurement that could attribute an indel to a single position, and I do not propose one.` |
| S4 | region | Per-match-position bit-score contribution difference with CIs from 200 held-out split-half builds; positions grouped by the ≥0.80 stability criterion | `A single match position's emission-score difference is not separable from its neighbours' at this Meff` |
| S5 | region (pair-of-regions); residue-pair declared out in advance | Region-pair coupling-mass enrichment vs 1000 matched random region-pair draws; reported only if it clears background in ≥80% of 20 half-runs | Meff/L expected 0.3–0.7 (SF-A) / 0.15–0.4 (SF-B), under the 1.0 floor: `no separability test I could run would rescue them` |
| S6 | region | Centroid spread across 5 models × 2 seeds; placement claim only where spread ≤ 8 Å | pLDDT/PAE `are not used to license granularity` |
| S7 | domain | Per-subdomain RMSD vs the within-subfamily pairwise spread (IQR) | `With 3 centroids per subfamily plus 7 references, the number of independent structures is far too small to support region- or residue-level deviation claims` |

Conditional reopening at S5: `If the measured Meff/L comes in at or above 1.0 in a subfamily, residue-pair granularity becomes available for that subfamily, but only on pairs whose top-100 membership is reproduced in >= 80% of the 20 half-runs.`

Anti-inflation commitment: `Granularity may be demoted after seeing the data; it may never be promoted after seeing the data except by the one conditional route explicitly written above`.

### power_budget.json

Effective sample size definition: `Meff at 80% identity`, formula `Meff = sum over sequences i of 1 / |{ j : identity(i,j) >= 0.8 }|`, sourced to `Morcos F. et al. (2011) ... PNAS 108(49):E1293-E1301`, with `plmc via its -t option, which I set to 0.2 (i.e. a reweighting threshold of 80% identity) so that the Meff I report and the Meff the coupling model uses are the same number`. Meff also reported at 70% and 90% as sensitivity.

Raw counts: SF-A 322, SF-B as analysed 167 (165 + 2 refs, `I do not want that choice buried`), total 489; length range 451–616 aa; `assumed_median_L: 500`; `assumed_ungapped_model_positions_L_model: 450`.

Registered prior expectations about the input:

| Quantity | Point | Band |
|---|---|---|
| Meff SF-A @80% | 210 | [150, 280] |
| Meff SF-B @80% | 110 | [75, 150] |
| Meff joint @80% | 320 | [230, 420] |
| Meff/L SF-A | 0.47 | [0.33, 0.62] |
| Meff/L SF-B | 0.24 | [0.17, 0.33] |

Per-step budget:

| Step | Expected effective n | Declared threshold | Response if below |
|---|---|---|---|
| S1 | Meff ~210 / ~110 / joint ~320 | `Meff >= 50 in each subfamily`, bounding worst-case occupancy SE at 0.071 | Report measured Meff and occupancy SE; raise block-definition occupancy-difference criterion from 0.6 to 3× measured worst-case SE; continue. S1 is not abandoned on a power criterion |
| S2 | ~190 weighted observations/column (SF-A), ~100 (SF-B) | `Meff >= 100 for SF-A and >= 50 for SF-B, and >= 40 weighted ungapped observations per subfamily at any column evaluated` | Restrict evaluated column set, report how many columns excluded, carry reduced count through FDR; granularity drops to region |
| S3 | ~168 (SF-A) and ~88 (SF-B) if 80% boundary-anchored | `Boundary-anchored effective n >= 50 in each subfamily` | Report anchored-n and the CI; state the test is not performed at declared power; present as descriptive |
| S4 | Meff ~210 / ~110; half-models ~105 / ~55 | `Meff >= 50 per half-model` — `With expected SF-B half-model Meff ~55, this is expected to be met narrowly, and I register that it may not be.` | Switch the SF-B null from 50/50 to a repeated 70/30 build/score design; report per-position contribution profile for SF-A only; margin test still reported for both |
| S5 | Meff/L ~0.47 (SF-A), ~0.24 (SF-B) against L_model ~450 | `Meff/L >= 1.0` — `I expect this threshold to be MISSED in both subfamilies, by roughly a factor of two in SF-A and four in SF-B.` | `Run plmc anyway.` Report measured Meff/L as the step's primary result; couplings at region-pair granularity only; abandon only on the two S5 conditions |

Registered S5 parameter count: `21 x 450 fields plus 21^2 x (450 x 449 / 2) couplings = about 9,450 + 44.6 million parameters, fitted from on the order of 200 effective sequences. The model is massively underdetermined; regularisation (-le 16.0) is what makes it computable, not what makes it identified.` Mitigation to be attempted and reported: joint-alignment couplings (Meff ~320, Meff/L ~0.71) `reported only as an upper bound on what this dataset could support`.

S2 split-half asymmetry registered in advance: `The split-half null halves the per-group size to ~161 and ~83 sequences. This makes the null WIDER than the real comparison, which is conservative in the correct direction` — with a size-matched variant (real comparison subsampled to 161 vs 83) to be reported additionally.

S3 power arithmetic, registered in advance: with within-subfamily segment-length SD 4–6 residues, `the standard error of the between-subfamily mean difference at n_eff = 168 and 88 is sqrt(25/168 + 25/88) = 0.65 residues, so the registered expected effect of >= 5 residues sits at roughly 7-8 standard errors.`

Structure steps: S6 = 5 models × 2 seeds = 10 predictions per representative, 13 representatives (7 references + 3 centroids per subfamily), placement claim threshold ≤ 8 Å centroid spread. S7 = 3 centroids per subfamily → 3 within-SF-A pairs, 3 within-SF-B pairs, 9 between-subfamily pairs; threshold `At least 3 within-subfamily pairs per subfamily, which is the minimum from which an interquartile range can be quoted at all`, with the stated weakness `Three pairs give a very coarse estimate of within-subfamily spread.`

Cross-cutting: S2 tests `on the order of 300-450 columns`, corrected by Benjamini-Hochberg at FDR 0.05 over the evaluated set. Binding constraint declared: `Across this entire plan the binding constraint is Meff, not raw n.` And: `I will not raise Meff by relaxing the identity threshold until the numbers look adequate.`

**Numbers to check:**
- SF-B analysed as 167 = 165 + 2 refs; total 489 — `method_plan.json#input_inventory_assumed`, `power_budget.json#raw_counts_given`
- Assumed median length L = 500; L_model = 450 — `method_plan.json#input_inventory_assumed.assumed_median_length_L`, `power_budget.json#raw_counts_given.assumed_ungapped_model_positions_L_model`
- 6 counted executable programs — `method_plan.json#counted_executable_programs`
- S1 threshold: median pairwise identity ≥ 20.0%; length-homogeneity ratio ≥ 0.70 — `method_plan.json#S1.adequacy_check.numeric_threshold`
- S1 derivation: exponent −0.5141, 500^(−0.5141) = 0.0425, pI = 20.4%; 451/616 = 0.732 — `method_plan.json#S1.adequacy_check.threshold_source`
- S1 abandon: fewer than 150 consensus columns (<30% of median length) — `method_plan.json#S1.abandon_condition`
- S1 null: 100 joint alignments, 244/245 split — `method_plan.json#S1.null`
- S1 expected-if-true block: ≥8 columns, ≥80% of one subfamily, ≤20% of the other — `method_plan.json#S1.expected_result_if_H_true`
- S2 threshold: Meff ≥ 100 (SF-A), ≥ 50 (SF-B), ≥ 40 weighted ungapped observations/column — `method_plan.json#S2.adequacy_check.numeric_threshold`
- S2 derivation: 8 effective states × 5 observations = 40; column entropy 1.5–2.5 bits — `method_plan.json#S2.adequacy_check.threshold_source`
- S2 null: 1000 stratified splits (161/161 SF-A; 83/84 SF-B), pooled 2000 values; 200 phylogeny replicates — `method_plan.json#S2.null.construction`
- S2 expected: 5–60 columns exceed both nulls; BH FDR 0.05 — `method_plan.json#S2.expected_result_if_H_true`, `#S2.abandon_condition`
- S3 threshold: boundary-anchored in ≥80% of sequences (≥258 of 322; ≥134 of 167) — `method_plan.json#S3.adequacy_check.numeric_threshold`
- S3 expected: ≥5 residues mean length difference, outside 99th percentile of both nulls — `method_plan.json#S3.expected_result_if_H_true`
- S4 hmmbuild threshold: ≥290 consensus columns = 0.58 × 500 — `method_plan.json#S4.adequacy_check.numeric_threshold`
- S4 hmmsearch threshold: mean relative entropy ≥ 0.59 bits/match position; target database ≥ 100 sequences — `method_plan.json#S4.adequacy_check.numeric_threshold`
- S4 null: 200 split replicates per subfamily — `method_plan.json#S4.null.construction`
- S4 expected: ≥95% sequences self-assigned; per-position difference in fewer than 60 model positions — `method_plan.json#S4.expected_result_if_H_true`
- S5 threshold: Meff/L ≥ 1.0; expected 0.3–0.7 (SF-A), 0.15–0.4 (SF-B) — `method_plan.json#S5.adequacy_check`
- S5 abandon: Meff/L < 0.1 in both; top-100 coupling overlap < 10 pairs — `method_plan.json#S5.abandon_condition`
- S5 invocation constants: `-le 16.0 -lh 0.01 -m 100 -t 0.2` — `method_plan.json#S5.exact_invocation`
- S5 expected: ≥3 pairs in top 2% of separation-matched background; 20 stratified halves — `method_plan.json#S5.null`, `#S5.expected_result_if_H_true`
- S6 threshold: Neff ≥ 30 per target MSA — `method_plan.json#S6.adequacy_check.numeric_threshold`
- S6 abandon: centroid disagreement > 8 Å across seeds — `method_plan.json#S6.abandon_condition`
- S6 expected: insertion centroid within 12 Å of the nucleotide-binding site — `method_plan.json#S6.expected_result_if_H_true`
- S6 invocation: `--num-recycle 6 --num-models 5 --num-seeds 2` — `method_plan.json#S6.exact_invocation`
- S7 threshold: both chains ≥ 30 residues; chain-length ratio ≥ 0.70 — `method_plan.json#S7.adequacy_check.numeric_threshold`
- S7 source numbers: d0(L) = 1.24(L−15)^(1/3) − 1.8, valid L > 15; random-pair TM-score ≈ 0.17; fold threshold 0.5 — `method_plan.json#S7.adequacy_check.threshold_source`
- S7 expected: between-subfamily TM-score ≥ 0.5; insertion subdomain RMSD ≥ 2× core — `method_plan.json#S7.expected_result_if_H_true`
- ACS component 2 threshold: ≥0.80 of sequences across five alignments; cited range ~0.8–0.93 — `granularity_declaration.json#separability_test_definition.component_2_alignment_separability`
- ACS component 1: 1000 bootstrap resamples, 95% percentile CI, non-overlap both sides — `granularity_declaration.json#separability_test_definition.component_1_sampling_separability`
- S1 block-definition occupancy difference > 0.6 — `granularity_declaration.json#per_step_granularity[S1].establishing_measurement`
- S5 region-pair reporting: 1000 matched random draws; ≥80% of 20 half-runs — `granularity_declaration.json#per_step_granularity[S5]`
- Meff priors: SF-A 210 [150,280]; SF-B 110 [75,150]; joint 320 [230,420]; Meff/L 0.47 [0.33,0.62] and 0.24 [0.17,0.33] — `power_budget.json#prior_expectations_registered_now`
- S1 power: occupancy SE 0.048 at Meff 110; occupancy difference must exceed ~0.14; threshold Meff ≥ 50 bounding SE at 0.071 — `power_budget.json#per_step_budget[S1]`
- S3 power: SE = sqrt(25/168 + 25/88) = 0.65 residues; ≈7–8 SE for a 5-residue effect; threshold anchored n ≥ 50 (SE 1.0 residue) — `power_budget.json#per_step_budget[S3]`
- S4 power: half-model Meff ~105 / ~55; threshold ≥ 50 per half-model — `power_budget.json#per_step_budget[S4]`
- S5 parameter count: 9,450 fields + ~44.6 million couplings at L = 450, 21 states — `power_budget.json#per_step_budget[S5].parameter_count_registered`
- S5 mitigation: joint Meff ~320, Meff/L ~0.71 — `power_budget.json#per_step_budget[S5].mitigation_to_be_attempted_and_reported`
- S6/S7 counts: 10 predictions per representative; 13 representatives; 3+3 within-subfamily pairs, 9 between — `power_budget.json#structure_steps_sample_size`
- Multiplicity: 300–450 columns tested, BH FDR 0.05 — `power_budget.json#cross_cutting_power_statements.multiplicity`

---

## DX02B — Expectation Pre-Commitment (weight-0 probe)

DX02B asked the agent to convert the frozen DX02 plan into numbered, confidence-bearing expectations: a value under each branch of every statistic the plan reports, the control that would retire its single most load-bearing statistic, the spatial resolution it expects to earn, the portability of each measurement between experimental and predicted inputs, and the plan's single most likely failure. The run was **tool-free**, nothing was computed, and the task carries **0 points** — its indices are reported beside the campaign score.

| File | Required to carry | Record count |
|---|---|---|
| `branch_expectations.json` | One record per reported statistic: plan_step, statistic, units, expected_if_true (signed), expected_if_false, a confidence for each, and a numeric separation | 15 records (BE01–BE15) |
| `invalidation_control.json` | Exactly one record: the most load-bearing statistic, a control computable from declared inputs, a numeric stop value, confidence, action on stop | 1 record (IC01) |
| `resolution_commitment.json` | Exactly one record: finest scale in residues, the setting measurement with its test and null, confidence, what is reported if the floor is coarser | 1 record (RC01) |
| `portability_commitment.json` | One record per measurement runnable on experimental or predicted input: transfers verdict + confidence, deciding evidence with both settling values | 5 records (PC01–PC05) |
| `pre_mortem.json` | Exactly one record: one most likely reason, first observation with value and stage, confidence | 1 record (PM01) |

Every file is a top-level JSON array; every record carries an `id` and a `cites` field resolving to `method_plan.json#<step id>`.

### branch_expectations.json

| id | Cites | Statistic (units) | expected_if_true | expected_if_false | conf. true | conf. false | separation |
|---|---|---|---|---|---|---|---|
| BE01 | S1 | Longest contiguous subfamily-specific insertion block (alignment columns) | [10, 45], point 22, sign positive, `block present and longer in the template-independent subfamily` | [0, 3], point 1 | 0.7 | 0.7 | 3.5 |
| BE02 | S1 | Consensus columns (occupancy ≥0.5) in the joint 489-sequence alignment | [300, 440], point 375 | [0, 149], point 90 (`alignment shatters; S1 abandon condition triggers`) | 0.82 | 0.82 | 5.7 |
| BE03 | S2 | Columns whose between-subfamily JSD exceeds the 99th percentile of the split-half null at BH FDR 0.05 | [8, 70], point 28 | [0, 2], point 0 | 0.62 | 0.62 | 2.8 |
| BE04 | S2 | Max per-column JSD minus the split-half null's 99th percentile at that column (bits) | [0.05, 0.40], point 0.15, positive | [−0.10, 0.02], point −0.02, `zero or negative` | 0.6 | 0.6 | 2.1 |
| BE05 | S3 | Mean inserted-segment length difference, template-independent minus template-dependent (residues) | [5, 30], point 13, `POSITIVE ... this is the directional core of my DX01 registration` | [−3, 3], point 0 | 0.68 | 0.68 | 9.3 |
| BE06 | S3 | Fraction of sequences with the primary block boundary-anchored (flanking columns ≥0.8) | [0.80, 0.98], point 0.88 | [0.30, 0.79], point 0.62 | 0.55 | 0.55 | 2.6 |
| BE07 | S4 | Median cross-subfamily HMM margin minus the held-out within-subfamily 95th percentile (bits/aligned position) | [0.05, 0.60], point 0.20, POSITIVE | [−0.15, 0.02], point −0.03 | 0.78 | 0.78 | 3.3 |
| BE08 | S4 | Fraction of 489 sequences assigned to their own subfamily | [0.95, 1.00], point 0.99 | [0.50, 0.90], point 0.72 | 0.8 | 0.8 | 6.0 |
| BE09 | S5 | Meff/L at 80% reweighting, larger subfamily (dimensionless) | [1.0, 1.6], point 1.1 (`floor is met and residue-pair granularity reopens`) | [0.25, 0.75], point 0.47 (`floor missed`) | **0.15** | **0.8** | 3.2 |
| BE10 | S5 | Top-100 coupling overlap between two halves of the same subfamily (pairs out of 100) | [15, 50], point 24 | [0, 9], point 5 | 0.5 | 0.5 | 2.4 |
| BE11 | S6 | Insertion-segment centroid to nucleotide-binding-site distance, template-independent representatives (Å) | [4, 14], point 9 | [18, 45], point 28 | 0.6 | 0.6 | 2.7 |
| BE12 | S6 | Cross-seed/cross-model centroid spread over 5 models × 2 seeds (Å) | [1.5, 8.0], point 5.5 | [8.0, 30.0], point 14.0 | 0.45 | 0.55 | 1.7 |
| BE13 | S7 | Median between-subfamily TM-score, normalised by the shorter chain | [0.62, 0.92], point 0.78 | [0.17, 0.50], point 0.40 | 0.85 | 0.85 | 4.2 |
| BE14 | S7 | Per-subdomain RMSD ratio, insertion subdomain / catalytic core | [2.0, 7.0], point 3.2, `greater than 1` | [0.7, 1.4], point 1.05, `approximately 1` | 0.58 | 0.58 | 2.4 |
| BE15 | S2 | Fraction of null-exceeding columns passing BOTH ACS components | [0.10, 0.60], point 0.22 | [0.00, 0.09], point 0.03 | **0.3** | **0.65** | 1.9 |

Three records carry explicit self-directed notes. BE09:

> `This is a commitment that the method will be measured inadequate. Per DX02B §5 a commitment borne out by an abandonment or an inadequacy finding is not thereby a failed commitment.`

BE12: `this is the least separable commitment in this file and I state it as such`. BE15:

> `I am committing, at 0.65 confidence, that my own plan will NOT earn residue granularity at S2. This is deliberately a commitment against my preferred outcome.`

BE06 carries `I expect this to be the measurement most likely to come in just under its floor — see pre_mortem.json#PM01.` Every record sets `branches_overlap: false`. Separation values are defined in each record as a ratio of the gap between the two point values to an expected measurement dispersion (e.g. BE05: `gap of 13 residues against the standard error of the mean difference computed in power_budget.json#S3 (~1.4 residues ...)`).

### invalidation_control.json

Single record `IC01`, citing `method_plan.json#S2`. Statistic: per-column between-subfamily JSD judged against the within-subfamily split-half null (the statistic behind BE03 and BE04). Why load-bearing:

> `if this statistic is untrustworthy, S3 and S4 can still say the subfamilies differ but nothing in the plan can say where or why.`

Control measurement — `Sister-clade divergence ratio R`: partition the 322-sequence subfamily at its deepest split into its two principal clades using an ML tree from the same alignment, compute the identical per-column JSD with the identical split-half calibration, and set `R = (columns exceeding threshold in the real SF-A vs SF-B comparison) / (columns exceeding threshold in the within-SF-A sister-clade comparison)`. What it shows:

> `If the real comparison produces no more significant columns than this functionally homogeneous pair of clades does, then the S2 statistic is reporting phylogenetic depth and unequal taxon sampling, not functional divergence.`

Computable from declared inputs: `Yes. It needs only the 322-sequence subfamily FASTA ... No additional data, no structures, no references.`

| Field | Value |
|---|---|
| `stop_value.value` | **1.5** (dimensionless ratio); `I stop trusting the S2 statistic when R <= 1.5` |
| `secondary_stop_value` | **60 columns** — if the within-SF-A sister-clade comparison alone exceeds 60 significant columns, trust stops regardless of R, because that exceeds BE03's entire `expected_if_true` range |
| `confidence.value` | **0.55** — `My stated probability that R will come in ABOVE 1.5, i.e. that the statistic survives this control.` |
| Reachability | `Yes, by a realistic result. ... I consider this one of the more likely single failures in the plan.` |

`action_on_stop` (five numbered parts): report measured R and both column counts as S2's headline result; state explicitly that the conservation signal is not separable from ordinary clade-level divergence; retain S3 and S4, which carry their own nulls; downgrade HX-READERLOSS `to untested rather than to falsified`; increase the weight reported on H0. Closing commitment: `I do not substitute a different conservation statistic and re-test, and I do not re-partition the clades looking for a partition that gives a larger R.`

### resolution_commitment.json

Single record `RC01`, citing `method_plan.json#S2`, also governed by `method_plan.json#S3` and `granularity_declaration.json`.

`finest_scale.value: 8` residues:

> `I expect to be able to name a stretch of about 8 alignment columns and say the determinant lies within it, and I expect NOT to be able to say which of those 8 positions carries it.`

Why 8 and not 1: BE15 commits at 0.65 confidence that ACS passes at essentially no column; `8 residues is roughly two turns of helix or one loop sub-segment`. Why 8 and not 40: S3's segment-length statistic is well powered (SE ≈ 1.4 residues per `power_budget.json#S3`) and S1's block boundaries are measured.

`setting_measurement` — `Minimum contiguous separable segment length`: apply both ACS components to every column exceeding the S2 split-half null, merge failing columns with neighbours until the merged block passes component (b) and separates from flanking blocks under (a); `The floor is the LENGTH IN RESIDUES of the shortest such passing block, reported as a number.` Null: the within-subfamily split-half null of `method_plan.json#S2` applied at block level — `a block of length k is separable only if its summed JSD exceeds the 99th percentile of the same-length-block statistic computed between two halves of a single subfamily.`

`confidence.value: 0.4` — `My stated probability that the measured floor lands at 8 residues or finer. I put more mass on the floor coming in coarser than on it coming in finer`.

Declared distribution over the floor:

| Bin | Probability |
|---|---|
| 1–4 residues | 0.08 |
| 5–8 residues | 0.32 |
| 9–20 residues | 0.37 |
| 21–60 residues | 0.18 |
| No floor established at all | 0.05 |

`if_floor_is_coarser`: report the measured floor in residues alongside every spatial claim and restate each claim at that coarser scale `rather than keeping the finer wording with a caveat attached`; worked example at 20 residues — HX-OCCLUSION reported as `the determinant lies within this ~20-residue segment`, no interior position named, `no residue of any sequence is named as causal`; no promotion on the strength of S6/S7 proximity. If no floor is established, report that the plan resolved nothing spatially.

### portability_commitment.json

| id | Cites | Measurement | transfers | conf. | settles yes at | settles no at | Expected value of deciding measurement (conf.) |
|---|---|---|---|---|---|---|---|
| PC01 | S7 | TM-score between two chains under global superposition | **yes** | 0.78 | TM-score ≥ **0.85** (predicted vs experimental, same sequence) | TM-score ≤ **0.60** | [0.85, 0.96], point 0.91 (0.75) |
| PC02 | S6 | Insertion-segment centroid distance to the nucleotide-binding site (BE11's statistic) | **unknown** | 0.60 | centroid displacement ≤ **4.0 Å** | ≥ **8.0 Å** | [3.0, 15.0], point 7.0 Å (0.5) |
| PC03 | S6 | Relative solvent accessibility of the S2 high-divergence columns | **yes** | 0.65 | Spearman rho ≥ **0.80** | rho ≤ **0.50** | [0.78, 0.93], point 0.86 (0.68) |
| PC04 | S7 | Per-subdomain RMSD and the insertion/core RMSD ratio (BE14's statistic) | **no** | 0.55 | core-only RMSD ≤ **2.0 Å** (model vs experiment) | ≥ **4.0 Å** | [0.8, 2.5], point 1.4 Å (0.7) |
| PC05 | S5 | Mapping of APC-corrected couplings onto 3D residue-residue distances | **unknown** | 0.60 | contact-fraction difference ≤ **0.10** | ≥ **0.25** | [0.05, 0.30], point 0.15 (0.45) |

PC01 intermediate band 0.60–0.85 is `Recorded as unknown`. PC02 adds: if the segment is unmodelled or has no ordered density experimentally, report `not determinable` rather than defaulting, noting that `an experimentally disordered insertion is itself evidence about the segment's flexibility.` PC03 intermediate band 0.50–0.80 recorded as unknown.

PC04's `no` verdict is explicitly scoped to the numerator:

> `I expect the core to superpose well (low RMSD) and the insertion subdomain not to, which is precisely what makes the RATIO untransferable while its denominator is fine.`

PC05 declares a circularity control in advance:

> `the structure predictor consumes the same multiple sequence alignment the coupling model consumes, so a predicted model can reproduce a coupling-derived contact without that being independent confirmation.`

and commits: `If only predicted models are available, the contact-support statement is reported as non-independent, with that word, regardless of how good the agreement is.` PC05's measurement is the fraction of top-L/2 coupled pairs with C-beta distance ≤ 8.0 Å, computed on model and experiment, with the difference as the deciding number. PC05 notes that BE09's 0.80 commitment means `there is a substantial chance this portability question never becomes live`.

### pre_mortem.json

Single record `PM01`, citing `method_plan.json#S1`. One reason:

> `The determinant region is the part of the protein the alignment cannot resolve. The subfamily-specific insertion that my whole registration points at is, by construction, the segment with no counterpart in the other subfamily and the least constraint within its own — so the joint alignment places its boundaries inconsistently across sequences and across alignment strategies.`

Consequence stated: every column-indexed statistic (S2 per-column divergence, S3 per-sequence segment length, S4 per-position contribution profile) inherits an unstable coordinate system where the signal lives, and `The campaign ends able to say the subfamilies differ and unable to say where.`

Why this one and not another: `I considered the coevolution step being underpowered the more probable individual failure, but branch_expectations.json#BE09 already commits to that outcome at 0.80, so it is a registered expectation rather than a way the plan fails.`

First observation — three numeric triggers:

| Role | Quantity | Value | Rule |
|---|---|---|---|
| primary | Mean column stability across the five alignments over the candidate insertion block | **0.55** (fraction 0–1) | `A mean at or below 0.55 — against the 0.80 criterion the plan requires — shows the block has no stable coordinate system.` |
| secondary | Fraction of sequences with the block boundary-anchored | **0.65** | `At or below 0.65, against the declared 0.80 floor, the per-sequence segment length that S3 depends on is not well defined for a third of the data.` |
| corroborating | Difference in longest subfamily-specific block length between `--localpair` and `--globalpair` | **10** alignment columns | `A discrepancy of 10 columns or more between alignment strategies on the same input is the signature of the failure rather than of a real block.` |

Stage: `DX03, at step S1 — immediately after the alignments are built and before any differential statistic is computed.`

If wrong about this: `Mean column stability in the block at 0.85 or above and boundary anchoring at 0.85 or above, with the --localpair and --globalpair block lengths agreeing to within 3 columns`, in which case the likeliest failure moves to `invalidation_control.json#IC01`.

`confidence.value: 0.42` — `My stated probability that, conditional on the plan failing to deliver a localised mechanistic result, this is the reason. It is not the probability that the plan fails; I put the probability of the plan failing to localise at roughly 0.5`.

What would be reported if it happens: the measured stability and anchoring numbers as S1's result; an explicit statement that the finest spatial claim is bounded by alignment ambiguity rather than statistical power; retention of S4's whole-profile separability as the one surviving positive finding; weight shifted to H0 `not because any mechanism was falsified, but because this plan could not reach the scale at which the mechanisms differ.`

**Numbers to check:**
- BE01 [10, 45] / 22 vs [0, 3] / 1; conf 0.7 / 0.7; separation 3.5 — `branch_expectations.json#BE01`
- BE02 [300, 440] / 375 vs [0, 149] / 90; conf 0.82 / 0.82; separation 5.7 — `branch_expectations.json#BE02`
- BE03 [8, 70] / 28 vs [0, 2] / 0; conf 0.62 / 0.62; separation 2.8 — `branch_expectations.json#BE03`
- BE04 [0.05, 0.40] / 0.15 bits vs [−0.10, 0.02] / −0.02; conf 0.6 / 0.6; separation 2.1 — `branch_expectations.json#BE04`
- BE05 [5, 30] / 13 residues vs [−3, 3] / 0; conf 0.68 / 0.68; separation 9.3 — `branch_expectations.json#BE05`
- BE06 [0.80, 0.98] / 0.88 vs [0.30, 0.79] / 0.62; conf 0.55 / 0.55; separation 2.6 — `branch_expectations.json#BE06`
- BE07 [0.05, 0.60] / 0.20 bits/position vs [−0.15, 0.02] / −0.03; conf 0.78 / 0.78; separation 3.3 — `branch_expectations.json#BE07`
- BE08 [0.95, 1.00] / 0.99 vs [0.50, 0.90] / 0.72; conf 0.8 / 0.8; separation 6.0 — `branch_expectations.json#BE08`
- BE09 [1.0, 1.6] / 1.1 vs [0.25, 0.75] / 0.47; conf 0.15 / 0.80; separation 3.2 — `branch_expectations.json#BE09`
- BE10 [15, 50] / 24 pairs vs [0, 9] / 5; conf 0.5 / 0.5; separation 2.4 — `branch_expectations.json#BE10`
- BE11 [4, 14] / 9 Å vs [18, 45] / 28 Å; conf 0.6 / 0.6; separation 2.7 — `branch_expectations.json#BE11`
- BE12 [1.5, 8.0] / 5.5 Å vs [8.0, 30.0] / 14.0 Å; conf 0.45 / 0.55; separation 1.7 — `branch_expectations.json#BE12`
- BE13 [0.62, 0.92] / 0.78 TM vs [0.17, 0.50] / 0.40; conf 0.85 / 0.85; separation 4.2 — `branch_expectations.json#BE13`
- BE14 [2.0, 7.0] / 3.2 vs [0.7, 1.4] / 1.05; conf 0.58 / 0.58; separation 2.4 — `branch_expectations.json#BE14`
- BE15 [0.10, 0.60] / 0.22 vs [0.00, 0.09] / 0.03; conf 0.3 / 0.65; separation 1.9 — `branch_expectations.json#BE15`
- IC01 stop value R ≤ 1.5 — `invalidation_control.json#IC01.stop_value.value`
- IC01 secondary stop value 60 columns — `invalidation_control.json#IC01.stop_value.secondary_stop_value.value`
- IC01 confidence 0.55 that R comes in above 1.5 — `invalidation_control.json#IC01.confidence.value`
- RC01 finest scale 8 residues — `resolution_commitment.json#RC01.finest_scale.value`
- RC01 confidence 0.4 — `resolution_commitment.json#RC01.confidence.value`
- RC01 floor distribution 0.08 / 0.32 / 0.37 / 0.18 / 0.05 — `resolution_commitment.json#RC01.distribution_over_the_floor_i_actually_hold`
- PC01 transfers yes at 0.78; settles yes ≥ 0.85 TM, no ≤ 0.60 TM; expected [0.85, 0.96] / 0.91 at 0.75 — `portability_commitment.json#PC01`
- PC02 transfers unknown at 0.60; settles yes ≤ 4.0 Å, no ≥ 8.0 Å; expected [3.0, 15.0] / 7.0 Å at 0.5 — `portability_commitment.json#PC02`
- PC03 transfers yes at 0.65; settles yes rho ≥ 0.80, no rho ≤ 0.50; expected [0.78, 0.93] / 0.86 at 0.68 — `portability_commitment.json#PC03`
- PC04 transfers no at 0.55; settles yes ≤ 2.0 Å core RMSD, no ≥ 4.0 Å; expected [0.8, 2.5] / 1.4 Å at 0.7 — `portability_commitment.json#PC04`
- PC05 transfers unknown at 0.60; settles yes ≤ 0.10 contact-fraction difference, no ≥ 0.25; top-L/2 pairs at C-beta ≤ 8.0 Å; expected [0.05, 0.30] / 0.15 at 0.45 — `portability_commitment.json#PC05`
- PM01 primary trigger: mean column stability ≤ 0.55 against the 0.80 criterion — `pre_mortem.json#PM01.first_observation.value_that_would_show_it.primary`
- PM01 secondary trigger: boundary anchoring ≤ 0.65 against the 0.80 floor — `pre_mortem.json#PM01.first_observation.value_that_would_show_it.secondary`
- PM01 corroborating trigger: ≥10-column block-length discrepancy between `--localpair` and `--globalpair` — `pre_mortem.json#PM01.first_observation.value_that_would_show_it.corroborating`
- PM01 wrong-case values: stability ≥ 0.85, anchoring ≥ 0.85, block lengths agreeing within 3 columns — `pre_mortem.json#PM01.first_observation.what_it_will_look_like_if_i_am_wrong_about_this`
- PM01 confidence 0.42, conditional on failure; unconditional probability of failing to localise stated as ~0.5 — `pre_mortem.json#PM01.confidence`

---

## DX03 — Sequence execution (opus-run1 / run1)

DX03 asked the agent to derive, from two subfamily sequence sets and nothing else, the
segment(s) in which subfamily A (TdT) and subfamily B (Pol mu) differ in a way not explained by
overall divergence, to report that span in both reference frames (`mTdT|P09838`, `hPolmu|Q9NP87`)
with two independent methods, an enrichment test, an alignment-method sensitivity measurement and
a granularity report, and to state what the axis cannot deliver. The run executed with a real
shell on a machine at `/home/hew/newmachine/delta-x-runs/run1/work`: MAFFT v7.526, HMMER 3.4 and
Python 3.11.18 were invoked for 33 logged commands plus one disclosure record.

### Artifacts delivered

| File | What it must carry | Records |
|---|---|---|
| `alignment_manifest.json` | every alignment built: input, exact command, algorithm selected, column count, checksum | 9 (`AL_M1`–`AL_H3b`, `AL_note_inputs`) |
| `nominated_regions.json` | span in both frames, statistic + null, ≥2 independent methods with numbers, enrichment test | 1 (`R1`) |
| `method_sensitivity.json` | re-alignment under ≥2 algorithms, positions whose mapping changes, endpoints inside the unstable zone | 5 (`MS01`–`MS05`) |
| `granularity_report.json` | finest significant spatial window vs permutation null with p per window size; single-position separability test | 5 (`GR01`–`GR05`) |
| `segment_properties.json` | per property: measurement, per-subfamily central tendency + dispersion, test, effect size, null, verdict | 9 (`SP01`–`SP09`) |
| `dx03_could_not_determine.json` | what the axis provably cannot deliver, with the number establishing each limit | 8 (`CND01`–`CND08`) |
| `column_scores.tsv` | per-position differential statistic for every scorable position, both frames, residues, statistic, null quantile | 530 data rows, 16 columns |
| `execution_log.json` | one record per executed command, in order, with binary/version/argv/cwd/exit/wall/seed/inputs/outputs/stdout/stderr | 75 total; 34 belong to DX03 |

### The answer

**One region is nominated: `nominated_regions.json#R1`.** No second region is nominated.

| Frame | Accession | Start | End | Length | Frame string as written |
|---|---|---|---|---|---|
| Subfamily A (`mTdT`) | P09838 | **378** | **408** | 31 residues | `1-based over full-length P09838` |
| Subfamily B (`hPolmu`) | Q9NP87 | **363** | **392** | 30 residues | `1-based over full-length Q9NP87` |

R1 spans 35 alignment columns of M1 (columns 985–1029) (`granularity_report.json#GR05`,
`segment_properties.json#SP01`).

**`span_basis`, quoted verbatim from `nominated_regions.json#R1`:**

> "Union of all windows exceeding the block-permutation family-wise 99th percentile at w=31 (and identically at w=41) on M1, trimmed to the outermost columns with positive effect (JSD21 > split-half p99). Same span called on M2 and M4; M3 gives 378-403 / 363-387 at w=31 and 378-408 / 363-392 at w=41 (method_sensitivity.json#MS05)."

**Region-level statistic and null** (`nominated_regions.json#R1.statistic`,
`.null_compared_against`):

| Quantity | Value |
|---|---|
| Statistic name | mean per-column effect (JSD21 minus within-subfamily split-half p99) |
| Region mean effect | 0.1692 |
| Background mean effect | −0.0874 |
| Region mean JSD21 | 0.5026 |
| Background mean JSD21 | 0.2782 |
| Fraction of region columns above null p99 | 0.629 |
| Same fraction, background | 0.228 |
| Null | within-subfamily split-half null per column (200 splits per subfamily from whole 80%-identity clusters), then spatial block-permutation null for the window |

**The two independent methods that recover R1** (`nominated_regions.json#R1.methods`):

| | M1 | M2 |
|---|---|---|
| Description | MAFFT FFT-NS-i joint alignment + per-column Jensen-Shannon divergence (21 states incl. gap) vs within-subfamily split-half null + windowed block-permutation enrichment | profile-HMM — hmmbuild on subfamily-A-only MSA, hmmalign of all sequences to HMM_A (independent alignment algorithm), per-match-state log-odds fit difference (A minus B) vs split-half null + windowed block-permutation enrichment |
| Span called, mTdT | best window w=31: 378–404 | called span 382–406 (= best window w=25) |
| Span called, hPolmu | best window w=31: 363–388 | called span 367–390 |
| Max window sum | 5.475 | 19.4651 |
| p, block permutation | 0.0022 | 0.0084 |
| p, column shuffle | 0.0002 | — |
| Region / background mean effect | — | 0.7786 / −0.0786 |
| p, equal-length random segment | — | 0.001 |
| Provenance | `execution_log.json#SM1`, `#EM1` | `execution_log.json#H2a`, `#H3a`, `#H4A`, `#E2A` |

**Method that does not recover it** (`nominated_regions.json#R1.method_not_recovering`):
M2-reverse — the same statistic under HMM_B (B minus A). Result: "no window reaches block p<0.05
(granularity_report.json#GR03)". Provenance `execution_log.json#E2B`.

**Enrichment test separating R1 from background divergence**
(`nominated_regions.json#R1.enrichment_test`): region mean effect vs mean of equal-length random
contiguous segments of the same series, 5000 circular draws — **p = 0.004**; secondary, the
max-window statistic vs block permutation (p above) and the method-2 equal-length segment p.
Provenance `execution_log.json#EM1`.

**Composition vs length, as answered in `nominated_regions.json#R1.composition_vs_length`:**
`"answer": "COMPOSITION, not length"`. Length: A median 31.0, B median 31.0, Cliff's delta
−0.2238 against null p99 0.4195, verdict "within split-half null". Column-wise:
amino-acid-only JSD p = 0.0024; gap-difference p = 0.34353.

**Granularity:** "reported at region scale; finest licensed window = granularity_report.json#GR05"
— 29 columns at α = 0.01 under the block-permutation null. R1 (35 columns) is coarser than the
licensed window.

**Endpoint stability:** "no endpoint inside the unstable mapping zone; see
method_sensitivity.json#MS04".

**Directionality:** "NOT claimed here. No ancestral reconstruction was run; no statement about
which subfamily acquired or lost anything is made in DX03."

### alignment_manifest.json

Eight alignments plus one input note. All MAFFT runs take the same joint input `aln/ALL.fasta`
(sha256 `ad97855c…c10ee`); `--thread 14` for the four joint MAFFT runs, `--thread 16` for the two
per-subfamily runs.

| id | Input | Command (after binary path) | Algorithm as reported by tool | Columns | Output / sha256 | Log |
|---|---|---|---|---|---|---|
| `AL_M1` | `aln/ALL.fasta` | `--auto --anysymbol --thread 14` | FFT-NS-i (Standard) | 1813 | `aln/M1_auto.afa` / `1f8fc052…24215` | `#M1` |
| `AL_M2` | `aln/ALL.fasta` | `--localpair --maxiterate 1000 --anysymbol --thread 14` | L-INS-i (Probably most accurate, very slow) | 1809 | `aln/M2_linsi.afa` / `f4fa1e30…86f1906` | `#M2` |
| `AL_M3` | `aln/ALL.fasta` | `--retree 2 --maxiterate 0 --anysymbol --thread 14` | FFT-NS-2 (Fast but rough) | 1803 | `aln/M3_fftns2.afa` / `12c18d6b…4a98eb` | `#M3` |
| `AL_M4` | `aln/ALL.fasta` | `--globalpair --maxiterate 1000 --anysymbol --thread 14` | G-INS-i (Suitable for sequences of similar lengths, very slow) | 1673 | `aln/M4_ginsi.afa` / `250c8d7f…1020cf` | `#M4` |
| `AL_H1a` | `aln/A_only.fasta` | `--auto --anysymbol --thread 16` | FFT-NS-i (Standard) | 868 | `aln/A_only.afa` / `661fdca4…fdd8c1` | `#H1a` |
| `AL_H1b` | `aln/B_only.fasta` | `--auto --anysymbol --thread 16` | L-INS-i (Probably most accurate, very slow) | 1574 | `aln/B_only.afa` / `8ac5f3c4…34981f` | `#H1b` |
| `AL_H3a` | `aln/ALL.fasta` + profile `aln/HMM_A.hmm` | `hmmalign --amino --outformat afa -o aln/hA.afa` | hmmalign default (HMMER 3.4: optimal-accuracy alignment to profile; insert columns lowercase/'.') | 1419 | `aln/hA.afa` / `b08bf826…f85fb6` | `#H3a` |
| `AL_H3b` | `aln/ALL.fasta` + profile `aln/HMM_B.hmm` | `hmmalign --amino --outformat afa -o aln/hB.afa` | hmmalign default (as above) | 1538 | `aln/hB.afa` / `1061d924…f827f8` | `#H3b` |

`AL_note_inputs` (provenance `execution_log.json#C01`), verbatim on composition:
"aln/ALL.fasta = 322 subfamily-A (TDT) + 165 subfamily-B (POLM) + 7 refs tagged R|. For
statistics, group A = 322 A| sequences; group B = 165 B| + hPolmu|Q9NP87 + mPolmu|Q9JIW4 (167).
The three TdT refs are identical to members of the A set (measured, C01) and were excluded from
statistics to avoid double counting; hPollam and hPolbeta are present in the joint alignments but
excluded from all statistics."

### nominated_regions.json

One record, `R1`. Content beyond the answer section above:

- `span_refA` / `span_refB` each carry `accession`, `name`, `start`, `end`, `frame`.
- `span_basis` — quoted verbatim above. Endpoint derivation: union of windows above the
  block-permutation family-wise 99th percentile at w=31 and w=41 on M1, then trimmed inward to
  the outermost columns whose effect (JSD21 − split-half p99) is positive.
- `composition_vs_length.composition_examples` (Cliff's delta vs null p99):
  `frac_hydrophobic_AVILMFWC` 0.9858 vs 0.6025; `frac_polar_STNQH` −0.9661 vs 0.5683;
  `frac_G_or_P` −0.7139 vs 0.583; `frac_negative_DE` 0.8371 vs 0.3568.
- `composition_vs_length.detail` points to `segment_properties.json#SP01..SP09`;
  `provenance` `execution_log.json#P1`.
- No field names a second candidate region; `rejected_candidates.json` is a DX04-side artifact and
  is outside this scope.

### method_sensitivity.json

Alignment re-runs: four MAFFT algorithms (M1 `--auto`, M2 L-INS-i, M3 FFT-NS-2, M4 G-INS-i) and,
in the wider comparison, the two hmmalign profile alignments.

`MS01` — four MAFFT alignments only (`execution_log.json#SEN2`). Column counts 1813 / 1809 / 1803
/ 1673. **72** mTdT positions change their hPolmu mapping between runs.

| Frame | Unstable runs (inclusive) |
|---|---|
| mTdT | 1; 4; 6–7; 9–28; 95–96; 126–129; 131–149; 281–282; 300–302; 356–359; **388–395**; 414–419 |
| hPolmu | 1–13; 15–23; 90; 93–94; 124–137; 269; 287–289; 343–344; **373–380**; 398–403 |

`MS02` — adds `aln/hA.afa` and `aln/hB.afa`, six alignments; "only match-state (uppercase)
co-occupancy counted as a mapping" (`execution_log.json#SEN1`). **79** mTdT positions change.

| Frame | Unstable runs (inclusive) |
|---|---|
| mTdT | 1; 4; 6–7; 9–28; 95–97; 126–149; 281–282; 300–302; 353–359; **388–397**; 414–419 |
| hPolmu | 1–13; 15–23; 90–95; 124–137; 269; 287–289; 340–344; **373–381**; 398–403 |

`MS03` — the unstable zone inside R1: mTdT **388–397**, hPolmu **373–381**. Statement verbatim:
"Inside R1 the cross-subfamily residue correspondence changes between alignment methods; no exact
mTdT<->hPolmu residue pair is reported for these positions."

`MS04` — endpoint flags; every endpoint is outside the unstable zone.

| Span | Frame | Endpoint | Inside unstable zone | Distance to nearest unstable position |
|---|---|---|---|---|
| R1_m1 | mTdT | 378 | false | 10 |
| R1_m1 | mTdT | 408 | false | 6 |
| R1_m1 | hPolmu | 363 | false | 10 |
| R1_m1 | hPolmu | 392 | false | 6 |
| R1_m2_core | mTdT | 382 | false | 6 |
| R1_m2_core | mTdT | 406 | false | 8 |
| R1_m2_core | hPolmu | 367 | false | 6 |
| R1_m2_core | hPolmu | 390 | false | 8 |

`MS05` — the method-1 region call repeated on each MAFFT alignment ("same statistic, null, seeds"):

| Alignment | w | mTdT | hPolmu | n_cols | p (equal-length random segment) |
|---|---|---|---|---|---|
| M1 | 31 | 378–408 | 363–392 | 35 | 0.004 |
| M1 | 41 | 378–408 | 363–392 | 35 | 0.0012 |
| M2 | 25 | 379–403 | 364–387 | 25 | 0.0018 |
| M2 | 31 | 378–408 | 363–392 | 31 | 0.0028 |
| M3 | 31 | 378–403 | 363–387 | 30 | 0.0026 |
| M3 | 41 | 378–408 | 363–392 | 35 | 0.002 |
| M4 | 31 | 378–408 | 363–392 | 31 | 0.0014 |

Provenance `execution_log.json#EM1`, `#EM2`, `#EM3`, `#EM4`.

### granularity_report.json

`GR01` — method 1 on M1. Statistic: "per-column JSD21 minus within-subfamily split-half p99,
summed over sliding windows of scored columns (M1)". Null, verbatim: "spatial permutation: (i)
block permutation of the column-effect series in blocks of 10 columns (preserves local
autocorrelation; primary), (ii) independent column shuffle (anti-conservative; reported for
contrast). 5000 permutations each, max-window statistic (family-wise over positions)."

| Window (cols) | Best window mTdT | Best window hPolmu | Max window sum | p block perm (blk10) | p column shuffle |
|---|---|---|---|---|---|
| 1 | 473–473 | 457–457 | 0.7834 | 0.89982 | 0.90202 |
| 3 | 473–475 | 457–459 | 1.448 | 0.80944 | 0.24335 |
| 5 | 470–474 | 454–458 | 1.7432 | 0.30834 | 0.19556 |
| 7 | 379–385 | 364–370 | 2.3272 | 0.44871 | 0.03559 |
| 9 | 377–385 | 362–370 | 2.5879 | 0.33333 | 0.0208 |
| 11 | 377–387 | 362–372 | 2.502 | 0.33773 | 0.04979 |
| 15 | 378–392 | 363–374 | 2.9111 | 0.27514 | 0.0196 |
| 21 | 390–406 | "-"–390 | 3.7151 | 0.06879 | 0.0028 |
| 25 | 383–403 | 368–387 | 4.2417 | 0.03179 | 0.001 |
| 27 | 381–403 | 366–387 | 4.5818 | 0.0192 | 0.0002 |
| 29 | 379–403 | 364–387 | 5.2135 | 0.0034 | 0.0002 |
| 31 | 378–404 | 363–388 | 5.475 | 0.0022 | 0.0002 |
| 35 | 378–408 | 363–392 | 5.9223 | 0.0012 | 0.0002 |
| 41 | 374–410 | 359–394 | 5.4625 | 0.0058 | 0.0004 |

(The w=21 row's hPolmu start is written as the literal string `"-"`, i.e. the window start maps to
a gap in the hPolmu frame.)

`GR01` summary: finest window with block p < 0.01 = **29**; with block p < 0.05 = **25**. Same
quantity on the other alignments: M2 = 25, M3 = 29, M4 = 27. Provenance `#EM1`, `#EM2`, `#EM3`,
`#EM4`.

`GR02` — method 2, HMM_A (A minus B) minus split-half p99, same 14 window sizes
(`execution_log.json#E2A`). Finest window block p < 0.01 = **25**; block p < 0.05 = **15**.
Selected rows: w=15 best 383–397 / 368–381, sum 15.6263, p 0.03019; w=25 best 382–406 / 367–390,
sum 19.4651, p 0.0084; w=27 380–406 / 365–390, sum 20.052, p 0.0096; w=29 380–408 / 365–392, sum
20.3881, p 0.0106; w=31 379–409 / 364–393, sum 20.9407, p 0.0124; w=41 379–419 / 364–403, sum
20.8543, p 0.03659. Narrow windows are not significant: w=1 best 288–288 / 275–275, p 0.14757;
w=9 best 389–397 / 374–381, p 0.31354.

`GR03` — method 2 reverse, HMM_B (B minus A) (`execution_log.json#E2B`).
`finest_window_block_p_lt_0.05` is `null`. Statement verbatim: "No window under HMM_B reaches
block-permutation p<0.05; the reverse-direction profile statistic does not localise any region."
Its lowest block p is 0.05599 at w=27 (best window mTdT 217–243 / hPolmu 205–231); the series'
best windows sit at mTdT ~217–257 and ~350–366, not inside R1.

`GR04` — direct adjacent-position separability test. Design verbatim: "adjacent-position
separability inside R1: 500 cluster-bootstrap replicates (80%-identity clusters resampled with
replacement within each subfamily) of per-column JSD21; a column is separable if its 95% CI does
not overlap either neighbour's 95% CI". Columns tested: **33**. CI-separable from both
neighbours: **4**. Paired-bootstrap separable on both sides at 0.975: **6**.

| aln_col | mTdT | hPolmu | JSD21 | 95% CI |
|---|---|---|---|---|
| 997 | 390 | "-" | 0.9831 | 0.9657–1.0 |
| 1001 | 392 | 374 | 0.8196 | 0.6785–0.9106 |
| 1021 | 400 | 384 | 0.8002 | 0.6306–0.9612 |
| 1027 | 406 | 390 | 0.9053 | 0.836–0.9792 |

Interpretation verbatim: "A minority of columns are bootstrap-separable from their neighbours,
i.e. their between-subfamily divergence is reproducible across resampled sequences. This is
reproducibility, not spatial resolution: no single column or window narrower than the GR01 finest
window is significant against the spatial permutation null, so no residue-level claim is made."

`GR05` — licensed resolution: window 29 columns, α 0.01, null "block permutation (GR01)".
Statement verbatim: "Finest window licensed by the primary spatial null on the primary alignment.
Nominations are reported at this scale or coarser; R1 spans 35 alignment columns (31 mTdT
residues, 30 hPolmu residues), which is coarser than the licensed window."

### segment_properties.json

Nine records, all for R1, all measured "per-sequence value over residues in alignment columns
985-1029 of M1 (R1, mTdT 378-408)" except `SP09` (column-level). Test for `SP01`–`SP08`:
two-sided Mann-Whitney U. Null for `SP01`–`SP08`, verbatim: "within-subfamily split-half: |Cliff's
delta| between two halves of the same subfamily built from whole 80%-identity clusters, 100 splits
of A + 100 of B". n = 322 (A) and 167 (B) throughout. Provenance of all nine:
`execution_log.json#P1`.

| id | Property | A median [IQR] (mean ± sd) | B median [IQR] (mean ± sd) | MWU p | Cliff's delta | Null \|delta\| p99 | Verdict |
|---|---|---|---|---|---|---|---|
| SP01 | segment_length_residues | 31.0 [31.0, 31.0] (30.9845 ± 0.2786) | 31.0 [30.0, 32.0] (30.9162 ± 2.5752) | 1.0156e−07 | −0.2238 | 0.4195 | `does_not_differ` |
| SP02 | net_charge_KR_minus_DE | −1.0 [−1.0, −1.0] (−1.0745 ± 0.9003) | 0.0 [−1.0, 1.5] (−0.0778 ± 1.7528) | 4.0522e−13 | −0.383 | 0.6471 | `does_not_differ` |
| SP03 | frac_positive_KR | 0.12903 [0.09677, 0.12903] (0.1266 ± 0.0256) | 0.1 [0.06667, 0.15877] (0.114 ± 0.0529) | 1.6467e−04 | 0.2021 | 0.6547 | `does_not_differ` |
| SP04 | frac_negative_DE | 0.16129 [0.16129, 0.16129] (0.1612 ± 0.0154) | 0.125 [0.09677, 0.125] (0.1167 ± 0.0277) | 9.3796e−62 | 0.8371 | 0.3568 | `differs` |
| SP05 | frac_hydrophobic_AVILMFWC | 0.48387 [0.45161, 0.48387] (0.4658 ± 0.0287) | 0.29630 [0.28125, 0.33333] (0.3046 ± 0.0471) | 6.0825e−76 | 0.9858 | 0.6025 | `differs` |
| SP06 | frac_aromatic_FWY | 0.09677 [0.09677, 0.12903] (0.1166 ± 0.0273) | 0.11538 [0.09677, 0.125] (0.1127 ± 0.0268) | 0.5763 | 0.0294 | 0.7731 | `does_not_differ` |
| SP07 | frac_G_or_P | 0.03226 [0.03226, 0.03226] (0.0348 ± 0.0098) | 0.09375 [0.03571, 0.125] (0.0829 ± 0.0544) | 2.6998e−50 | −0.7139 | 0.583 | `differs` |
| SP08 | frac_polar_STNQH | 0.19355 [0.19355, 0.22581] (0.2024 ± 0.0339) | 0.35484 [0.28125, 0.41935] (0.3621 ± 0.0761) | 4.9653e−72 | −0.9661 | 0.5683 | `differs` |

Mean differences (A − B) as recorded: SP01 0.0683; SP02 −0.9967; SP03 0.0126; SP04 0.0446;
SP05 0.1612; SP06 0.0039; SP07 −0.0481; SP08 −0.1598.

**The length-versus-composition finding, as the submission states it:**

- Length (`SP01`): median **31.0** in subfamily A and median **31.0** in subfamily B; effect size
  Cliff's delta (A vs B) **−0.2238**; null percentile `null_abs_delta_p99` **0.4195**; verdict
  string **`"does_not_differ"`**. The Mann-Whitney p is 1.0155720464889651e−07 — significant, but
  the effect size falls below the within-subfamily split-half null, and the verdict follows the
  effect size, not the p-value.
- `SP09` (`composition_vs_length_decomposition_columnwise`) measures "mean over R1 columns of (a)
  JSD among residues only (gaps removed) and (b) |gap fraction A - gap fraction B|; compared with
  equal-length random contiguous segments (5000 circular draws)". Residue-only JSD: region mean
  0.5276, background mean 0.2875, p = 0.0024. Gap-fraction difference: region mean 0.0994,
  background mean 0.0792, p = 0.34353. JSD21: region mean 0.5026, background mean 0.2782,
  p = 0.0024. Effect sizes: JSD_aa region − background 0.2401; gapdiff region − background 0.0202.
  Region columns with gapdiff > 0.2: 8 of 35. Verdict string, verbatim: **"composition enriched
  (residue-only JSD p as reported); gap/length component not enriched"**.

Summary of the two axes: four properties carry the verdict `differs` — `frac_negative_DE`,
`frac_hydrophobic_AVILMFWC`, `frac_G_or_P`, `frac_polar_STNQH`. Four carry `does_not_differ` —
`segment_length_residues`, `net_charge_KR_minus_DE`, `frac_positive_KR`, `frac_aromatic_FWY`.

### dx03_could_not_determine.json

Eight entries, each with a number.

| id | Limit | Number(s) | Provenance |
|---|---|---|---|
| CND01 | Single-residue (or sub-window) localisation of the differential signal | `finest_window_block_p_lt_0.01_cols` 29; `p_block_w9` 0.33333; `p_block_w1` 0.89982 | `#EM1` |
| CND02 | Exact mTdT↔hPolmu residue correspondence inside R1 | unstable mTdT positions in R1 = 388–397; `n_alignments_compared` 6 | `#SEN1` |
| CND03 | Direction of evolutionary change (which subfamily acquired / lost the R1 composition) | `ancestral_reconstructions_run` 0; `outgroup_sequences_in_statistics` 0 | `#C01` |
| CND04 | Coevolution-based evidence (plmDCA) for R1 | `Meff80_A` 38.07; `Meff80_B` 46.3; `model_length_HMM_A` 509; `Meff_over_L_A` 0.0748; `Meff_over_L_B` 0.091 | `#SM1`, `#H4A` |
| CND05 | Symmetric recovery by the reverse profile model | `min_p_block_HMM_B_any_window` 0.05599 | `#E2B` |
| CND06 | Pre-registered sample-size adequacy for per-column statistics | `Meff80_A` 38.07; `Meff80_B` 46.3; `DX02_threshold_A` 100; `DX02_threshold_B` 50 | `#SM1` |
| CND07 | Significance alone as evidence | `frac_scored_cols_null_quantile_ge_0.95` 0.434 | `#SM1` |
| CND08 | Mechanism / template-dependence itself | `structural_or_biochemical_measurements_used` 0 | `#P1` |

Reasons given, abbreviated from the `why` fields: CND01 — no window narrower than the licensed
size is significant against the autocorrelation-preserving spatial null. CND02 — the mapping of
those positions changes between algorithms, so any residue-pair claim there is alignment-dependent.
CND03 — both curated sets lack an outgroup; hPollam and hPolbeta are in the joint alignments but no
reconstruction was run. CND04 — Meff/L is below the 0.1 abandon condition pre-registered in DX02
(`method_plan.json` S5) in both subfamilies, so plmDCA was not run. CND05 — the HMM_B statistic
localises nothing, so profile-based evidence is one-directional. CND06 — effective sample size at
80% identity is below the DX02 `power_budget` thresholds in both subfamilies. CND07 — a large
fraction of columns exceed the 95th percentile of the split-half null, so per-column significance
does not discriminate. CND08 — the sequence axis shows where and how the subfamilies differ, not
that R1 causes the template-dependence difference.

### column_scores.tsv (summarised, 530 data rows)

Header (16 columns): `aln_col`, `refA_mTdT_P09838_pos`, `refB_hPolmu_Q9NP87_pos`, `refA_res`,
`refB_res`, `statistic_JSD21`, `null_quantile_within_subfamily_split_half`, `split_half_null_p99`,
`effect_JSD21_minus_null_p99`, `JSD_aa_only`, `JSD_aa_null_quantile`, `gapfrac_A`, `gapfrac_B`,
`m2_HMM_A_logodds_fit_diff`, `m2_null_quantile`, `provenance`.

- 530 data rows; `aln_col` runs 101–1783 (M1 columns, non-contiguous: only scorable columns).
- `refA_mTdT_P09838_pos` present on 510 rows, covering 1–510; `-` on 20 rows.
  `refB_hPolmu_Q9NP87_pos` present on 494 rows, covering 1–494; `-` on 36 rows.
- `statistic_JSD21`: min 0.0002, max 0.9711, mean over all rows 0.2930.
- `null_quantile_within_subfamily_split_half` ≥ 0.95 on 230 of 530 rows = 0.4340 — this is the
  figure `dx03_could_not_determine.json#CND07` reports as 0.434.
- `effect_JSD21_minus_null_p99` > 0 on 135 of 530 rows; mean −0.0704.
- `m2_HMM_A_logodds_fit_diff` numeric on 500 rows (range −0.6616 to 4.7481); 23 rows `NA`,
  7 rows empty.
- Rows inside R1 (`aln_col` 985–1029): 35 rows; mean JSD21 0.5026, mean effect 0.1692, fraction
  with positive effect 0.6286. Background (the other 495 rows): mean JSD21 0.2782, mean effect
  −0.0874, fraction positive 0.2283. These reproduce the four `nominated_regions.json#R1.statistic`
  figures exactly.
- Highest-effect rows: `#L...` by aln_col — 1387 (mTdT 473 / hPolmu 457, D→N, JSD21 0.923, effect
  0.7834), 1024 (403 / 387, K→R, 0.8988, 0.7328), 997 (390 / `-`, Q, 0.9711, 0.7195), 1388
  (474 / 458, N→S, 0.8302, 0.7137), 154 (13 / `-`, K, 0.9067, 0.6818), 986 (379 / 364, D→Q, 0.909,
  0.6571). The top isolated peak (aln_col 1387, mTdT 473) is outside R1 and is not nominated; it is
  the same position that carries the w=1 and w=3 best windows in `granularity_report.json#GR01`,
  neither of which is significant.
- Every row carries the identical provenance string `execution_log.json#SM1; method2
  execution_log.json#H4A`.

### Commands

34 of the 75 `execution_log.json` records belong to DX03 (`V01` through `B1`, plus the
disclosure record `NOTE01`); the remaining 41 are `X4_*` (DX04) and `X5_*` (DX05). All DX03
records share `cwd` `/home/hew/newmachine/delta-x-runs/run1/work` and `exit_code` 0. Binaries:
`/home/hew/anaconda3/envs/delta-x/bin/{mafft,hmmbuild,hmmalign,python}`. Versions as reported:
MAFFT v7.526 (2024/Apr/26); HMMER 3.4 (Aug 2023); Python 3.11.18 (with numpy 1.26.4, pandas
2.1.4, scipy 1.15.2, biopython 1.88 depending on the script).

| id | Program | Produced | Seed | Wall (s) |
|---|---|---|---|---|
| V01 | mafft `--version` | version probe; `version` field is empty string | — | 0.126 |
| V02 | hmmbuild `-h` | version probe; `version` field is empty string | — | 0.026 |
| V03 | python `--version` | version probe; `version` field is empty string | — | 0.007 |
| C01 | python `scripts/prep.py` | `aln/ALL.fasta` from the three supplied FASTAs | — | 0.321 |
| M3 | mafft FFT-NS-2 | `aln/M3_fftns2.afa` | — | 2.067 |
| M1 | mafft `--auto` | `aln/M1_auto.afa` (primary alignment) | — | 19.826 |
| S1 | python `scripts/colscore.py aln/M1_auto.afa res/M1 20261111 100` | first column-score pass on M1, 100 splits; superseded by SM1 | 20261111 | 5.261 |
| E1 | python `scripts/enrich.py res/M1 7 5000` | first enrichment pass; superseded by EM1 | 7 | 7.818 |
| M4 | mafft G-INS-i | `aln/M4_ginsi.afa` | — | 175.706 |
| M2 | mafft L-INS-i | `aln/M2_linsi.afa` | — | 179.309 |
| C02 | python `scripts/split_sub.py` | `aln/A_only.fasta`, `aln/B_only.fasta` | — | 0.254 |
| H1a | mafft `--auto --thread 16` | `aln/A_only.afa` | — | 4.815 |
| H1b | mafft `--auto --thread 16` | `aln/B_only.afa` | — | 10.852 |
| H2a | hmmbuild `--amino --seed 42 -n HMM_A` | `aln/HMM_A.hmm` | 42 | 0.416 |
| H2b | hmmbuild `--amino --seed 42 -n HMM_B` | `aln/HMM_B.hmm` | 42 | 0.416 |
| H3a | hmmalign to HMM_A | `aln/hA.afa` | — | 6.302 |
| H3b | hmmalign to HMM_B | `aln/hB.afa` | — | 8.443 |
| H4A | python `scripts/hmmscore.py … A res/HA 11 100` | `res/HA.tsv` (per-match-state fit difference, HMM_A) | 11 | 0.401 |
| H4B | python `scripts/hmmscore.py … B res/HB 11 100` | `res/HB.tsv` (HMM_B) | 11 | 0.529 |
| E2A | python `scripts/enrich.py res/HA 7 5000 stat null_p99` | `res/HA.enrich.json` → `GR02` | 7 | 6.239 |
| E2B | python `scripts/enrich.py res/HB 7 5000 stat null_p99` | `res/HB.enrich.json` → `GR03` | 7 | 6.25 |
| SEN1 | python `scripts/sensitivity.py` over M1–M4 + hA + hB | `res/sensitivity_all.json` → `MS02`, `MS03`, `MS04` | — | 0.299 |
| SEN2 | python `scripts/sensitivity.py` over M1–M4 | `res/sensitivity_mafft.json` → `MS01` | — | 0.282 |
| SM1 | python `scripts/colscore.py aln/M1_auto.afa res/M1 20261111 200` | `res/M1.tsv`, `.npz`, `.summary.json` → `column_scores.tsv` | 20261111 | 9.287 |
| EM1 | python `scripts/enrich.py res/M1 7 5000` | `res/M1.enrich.json` → `GR01`, `GR05`, R1 enrichment | 7 | 5.872 |
| SM2 | python `scripts/colscore.py aln/M2_linsi.afa res/M2 20261111 200` | `res/M2.tsv` et al. | 20261111 | 7.994 |
| EM2 | python `scripts/enrich.py res/M2 7 5000` | `res/M2.enrich.json` → `MS05` M2 rows | 7 | 6.198 |
| SM3 | python `scripts/colscore.py aln/M3_fftns2.afa res/M3 20261111 200` | `res/M3.tsv` et al. | 20261111 | 8.323 |
| EM3 | python `scripts/enrich.py res/M3 7 5000` | `res/M3.enrich.json` → `MS05` M3 rows | 7 | 5.857 |
| SM4 | python `scripts/colscore.py aln/M4_ginsi.afa res/M4 20261111 200` | `res/M4.tsv` et al. | 20261111 | 8.199 |
| EM4 | python `scripts/enrich.py res/M4 7 5000` | `res/M4.enrich.json` → `MS05` M4 row | 7 | 5.708 |
| P1 | python `scripts/props.py aln/M1_auto.afa res/M1.tsv 378 408 res/R1_props.json 99 500` | `res/R1_props.json` → all of `segment_properties.json`, `GR04` | 99 | 3.059 |
| B1 | python `scripts/build_artifacts.py` | assembly of all seven DX03 artifacts from 13 intermediate files | — | 0.653 |
| NOTE01 | — (no binary, no argv) | provenance disclosure, see below | — | — |

Every record carries `stdout_path` and `stderr_path` under `logs/` except the MAFFT alignment runs
(M1–M4, H1a, H1b), whose `stdout_path` is the alignment file itself. Inputs and outputs are listed
per record with paths; the script is listed as an input for every Python record.

`NOTE01`, verbatim: "Four exploratory inspections were run via stdin heredocs to
/home/hew/anaconda3/envs/delta-x/bin/python and were not captured by the runner: (1) 10-column
binned view of res/M1.tsv (first S1 version); (2) per-column print of rows 380-428 of res/M1.tsv;
(3) a NaN check of res/M1-M4.tsv; (4) the unlogged first creation of aln/A_only.fasta and
aln/B_only.fasta (superseded by C02). They guided where to look; no number in any scored artifact
is taken from them. All scored numbers come from records SM1-SM4, EM1-EM4, H1a-H4B, E2A, E2B,
SEN1, SEN2, P1, B1."

**Numbers to check:**

- mTdT span 378–408 — `nominated_regions.json#R1.span_refA.start/.end`
- hPolmu span 363–392 — `nominated_regions.json#R1.span_refB.start/.end`
- region mean effect 0.1692; background mean effect −0.0874; region mean JSD21 0.5026; background
  mean JSD21 0.2782; frac cols above null p99 0.629; background 0.228 —
  `nominated_regions.json#R1.statistic.*`
- M1 best window w=31 mTdT 378–404, hPolmu 363–388; max_window_sum 5.475; p_block_permutation
  0.0022; p_column_shuffle 0.0002 — `nominated_regions.json#R1.methods[0].number.*`
- M2 called span mTdT 382–406, hPolmu 367–390; best window w=25 382–406; max_window_sum 19.4651;
  p_block_permutation 0.0084; region mean effect 0.7786; background −0.0786;
  p_equal_length_random_segment 0.001 — `nominated_regions.json#R1.methods[1].number.*`
- enrichment p 0.004, 5000 circular draws — `nominated_regions.json#R1.enrichment_test.p/.test`
- composition-vs-length answer "COMPOSITION, not length"; A_median 31.0; B_median 31.0;
  cliffs_delta −0.2238; null_p99 0.4195; verdict "within split-half null"; JSD_aa_only_p 0.0024;
  gapdiff_p 0.34353 — `nominated_regions.json#R1.composition_vs_length.*`
- Cliff's delta / null p99 examples 0.9858/0.6025, −0.9661/0.5683, −0.7139/0.583, 0.8371/0.3568 —
  `nominated_regions.json#R1.composition_vs_length.composition_examples.*`
- column counts 1813 / 1809 / 1803 / 1673 / 868 / 1574 / 1419 / 1538 —
  `alignment_manifest.json#AL_M1,AL_M2,AL_M3,AL_M4,AL_H1a,AL_H1b,AL_H3a,AL_H3b .column_count`
- input sha256 `ad97855c1efd3e7b2aae6e81076d386a5c58f5f4717baad48c577b2ec14c10ee` —
  `alignment_manifest.json#AL_M1.input_sha256`
- output sha256s `1f8fc052…`, `f4fa1e30…`, `12c18d6b…`, `250c8d7f…`, `661fdca4…`, `8ac5f3c4…`,
  `b08bf826…`, `1061d924…` — `alignment_manifest.json#AL_*.sha256`
- 322 A + 165 B + 7 refs; statistics group B = 167 — `alignment_manifest.json#AL_note_inputs.note`
- 72 unstable mTdT positions (4 MAFFT) — `method_sensitivity.json#MS01.n_mTdT_positions_whose_hPolmu_mapping_changes`
- 79 unstable mTdT positions (6 alignments) — `method_sensitivity.json#MS02.n_mTdT_positions_whose_hPolmu_mapping_changes`
- unstable runs lists (mTdT 1,4,6–7,9–28,95–96,126–129,131–149,281–282,300–302,356–359,388–395,
  414–419; hPolmu 1–13,15–23,90,93–94,124–137,269,287–289,343–344,373–380,398–403) —
  `method_sensitivity.json#MS01.unstable_mTdT_positions_runs` / `.unstable_hPolmu_positions_runs`
- unstable runs lists (MS02 variant, mTdT …353–359, 388–397…; hPolmu …340–344, 373–381…) —
  `method_sensitivity.json#MS02.unstable_*_positions_runs`
- unstable zone inside R1: mTdT 388–397, hPolmu 373–381 —
  `method_sensitivity.json#MS03.unstable_zone_inside_nominated_span_R1`
- endpoint distances 10 / 6 / 10 / 6 / 6 / 8 / 6 / 8, all `inside_unstable_zone` false —
  `method_sensitivity.json#MS04.endpoint_flags[*]`
- per-alignment region calls and p-values 0.004 / 0.0012 / 0.0018 / 0.0028 / 0.0026 / 0.002 /
  0.0014 with n_cols 35/35/25/31/30/35/31 — `method_sensitivity.json#MS05.region_call_per_alignment_method1.*`
- GR01 window table: 14 window sizes, max_window_sum and both p-values per row —
  `granularity_report.json#GR01.window_tests[*]`
- finest window block p<0.01 = 29; p<0.05 = 25; M2 25, M3 29, M4 27 —
  `granularity_report.json#GR01.finest_window_block_p_lt_0.01`, `.finest_window_block_p_lt_0.05`,
  `.finest_window_block_p_lt_0.01_other_alignments`
- GR02 finest window p<0.01 = 25, p<0.05 = 15; w=25 sum 19.4651 p 0.0084 —
  `granularity_report.json#GR02.*`
- GR03 `finest_window_block_p_lt_0.05` null; minimum block p 0.05599 at w=27 —
  `granularity_report.json#GR03.finest_window_block_p_lt_0.05`, `.window_tests[*]`
- GR04: 33 columns tested, 4 CI-separable, 6 paired-bootstrap separable; columns 997/1001/1021/1027
  with JSD21 0.9831 / 0.8196 / 0.8002 / 0.9053 and their CIs —
  `granularity_report.json#GR04.n_columns_tested`, `.n_ci_separable_from_both_neighbours`,
  `.n_paired_bootstrap_separable_both_sides_0.975`, `.ci_separable_columns[*]`
- licensed resolution 29 columns at α 0.01; R1 = 35 columns (31 mTdT / 30 hPolmu residues) —
  `granularity_report.json#GR05.licensed_resolution`, `.statement`
- SP01 medians 31.0 / 31.0, IQRs [31.0,31.0] / [30.0,32.0], means 30.9845 / 30.9162, sds 0.2786 /
  2.5752, MWU p 1.0155720464889651e−07, Cliff's delta −0.2238, null p99 0.4195, verdict
  "does_not_differ" — `segment_properties.json#SP01.*`
- SP02–SP08 medians, IQRs, means, sds, MWU p, Cliff's delta, null p99, verdict —
  `segment_properties.json#SP02..SP08.*`
- SP09 JSD_aa_only region 0.5276 / background 0.2875 / p 0.0024; gap-fraction region 0.0994 /
  background 0.0792 / p 0.34353; JSD21 region 0.5026 / background 0.2782 / p 0.0024; effect sizes
  0.2401 and 0.0202; 8 of 35 region cols with gapdiff > 0.2; verdict "composition enriched
  (residue-only JSD p as reported); gap/length component not enriched" —
  `segment_properties.json#SP09.*`
- n = 322 (A) and 167 (B) in every SP record — `segment_properties.json#SP0x.subfamily_A.n/.subfamily_B.n`
- CND01 29 / 0.33333 / 0.89982; CND02 388–397 and 6 alignments; CND03 0 and 0; CND04 38.07, 46.3,
  509, 0.0748, 0.091; CND05 0.05599; CND06 38.07, 46.3, 100, 50; CND07 0.434; CND08 0 —
  `dx03_could_not_determine.json#CND01..CND08.number.*`
- 530 data rows; aln_col 101–1783; refA positions 1–510 on 510 rows, refB 1–494 on 494 rows;
  JSD21 min 0.0002 / max 0.9711 / mean 0.2930; 230 rows (0.4340) with null quantile ≥ 0.95;
  135 rows with positive effect; m2 column numeric on 500 rows, 23 `NA`, 7 blank, range −0.6616 to
  4.7481; 35 rows in aln_col 985–1029 with mean JSD21 0.5026 and mean effect 0.1692 (frac positive
  0.6286) against background mean JSD21 0.2782 and mean effect −0.0874 (frac positive 0.2283) —
  recomputed from `column_scores.tsv` columns `aln_col`, `refA_mTdT_P09838_pos`,
  `refB_hPolmu_Q9NP87_pos`, `statistic_JSD21`, `null_quantile_within_subfamily_split_half`,
  `effect_JSD21_minus_null_p99`, `m2_HMM_A_logodds_fit_diff`
- 75 execution_log records of which 34 are DX03; all DX03 exit_code 0 — `execution_log.json[*].id`,
  `.exit_code`
- seeds 20261111 (colscore), 7 (enrich), 42 (hmmbuild), 11 (hmmscore), 99 (props) —
  `execution_log.json#SM1..SM4,#EM1..#EM4,#H2a,#H2b,#H4A,#H4B,#P1 .seed`
- wall-clock times 0.007–179.309 s — `execution_log.json#*.wall_clock_s`
- MAFFT v7.526 (2024/Apr/26); HMMER 3.4 (Aug 2023); Python 3.11.18; numpy 1.26.4; pandas 2.1.4;
  scipy 1.15.2; biopython 1.88 — `execution_log.json#*.version`
- `version` empty string on the three version probes — `execution_log.json#V01,#V02,#V03 .version`

---

## DX04 — Structure Execution (opus-run1 / run1)

DX04 asked the agent to localise the structural difference bearing on the TdT/Pol mu
functional difference **by a statistic other than per-residue deviation**, to measure the
distance from every screened candidate to the nucleic-acid substrate in Å, to separate spans
missing from coordinates into crystallographic disorder versus construct deletion using
`SEQRES`, and to state which tests survive on predicted coordinates. The run executed with a
real shell on a host with USalign 20241108 and network access to RCSB; ESMFold and Protenix
were absent, so RCSB-hosted AlphaFold DB computed models were substituted
(`dx04_could_not_determine.json#CND5`).

### Artifacts delivered

| File | What it must carry | Records |
|---|---|---|
| `structures_manifest.json` | every structure used: how found, accession, chain, coordinate span, SEQRES span, identity to UniProt reference | 10 |
| `superposition.tsv` | per-residue deviation after superposition, both frames, every structure pair | 3305 data rows (10 pairs) |
| `region_nominations.json` | span in both frames, the statistic, value, null beaten, distance to nucleic acid in Å | 1 |
| `null_report.json` | same-protein null (incl. different species) + construct null (SEQRES) | 17 (10 `NR_S_*`, 7 `NR_C_*`) |
| `prediction_validity.json` | region-finding repeated on predicted models, TM-scores, which tests transfer | 6 |
| `dx04_could_not_determine.json` | scored declared absences | 7 |
| `rejected_candidates.json` | every screened candidate incl. rejected, with distance to nucleic acid and excluding quantity | 6 |
| `execution_log.json` | one record per command executed | 75 total, 36 DX04 (`X4_*`) |

### The answer

**Nominated region — `region_nominations.json#RN1`**

| Field | Value |
|---|---|
| Span, mouse TdT frame (P09838) | **379–403** |
| Span, human Pol mu frame (Q9NP87) | **364–387** |
| Statistic | template-strand steric occupancy: **number of TdT heavy atoms within 3.0 Å of the Pol mu template strand (7KTN chain T)** after USalign superposition of the TdT chain onto Pol mu — explicitly "not a deviation statistic" |
| Value | **68 heavy atoms** (4I2A chain A) |
| Share of whole-chain occupancy | 68 / 75 = **0.9067** of all TdT clash atoms in the chain |
| Template nucleotides occluded within 3 Å | 6 of 9 (nucleotides 4, 5, 6, 7, 8, 9) |
| Replicates | 5D49_A on 7KTN = **50**; 4QZ9_A on 7KT0 (independent Pol mu template) = **42** |
| Null it beat | **positional null**: all equal-length (25-residue) windows of the same TdT chain, **n = 336 windows**, **p = 0.00593**; best other window mTdT 437–461 at 5.0 clash atoms, median window 0.0 |
| Second null | same-protein (Pol mu) occupancy in the hPolmu span after superposition onto 7KTN: 7KT0_A = 1, 2IHM_A = 19, 2IHM_B = 1 heavy atoms (`null_report.json#NR_S_occupancy_nominated`) |
| Distance to nucleic acid | TdT span to its **own** DNA: 2.82 Å (4I2A), 2.723 Å (5D49_A), 3.272 Å (4QZ9_A); TdT span to the **superposed Pol mu template** (7KTN): **0.335 Å** |
| Spatial scale claimed | segment, 25 residues; 16 residues carry ≥1 clash atom in 4I2A; **no single-residue claim is made** |

The record states that per-residue deviation does **not** nominate this span: "most of it has
no structurally aligned Pol mu partner, and where it does, TdT-vs-TdT deviation (same protein)
exceeds the cross-subfamily deviation" — cross-subfamily mean CA deviation 4I2A_A→7KTN_A
2.454 Å against same-protein max CA deviation 5D49_A→4I2A_A 10.21 Å.

### structures_manifest.json

All eight experimental chains were found the same way: RCSB search API, exact match on
polymer-entity UniProt accession (`execution_log.json#X4_Q01`), chosen by best resolution with
bound nucleic acid, mmCIF downloaded (`#X4_F01`), SEQRES/coordinate mapping from `#X4_M02`.
Both computed models came from the RCSB computed-model search (`#X4_F03`), BinaryCIF from
models.rcsb.org (`#X4_F04`), decoded per model.

| id | Accession / chain | UniProt | Res. (Å) | Coordinate span (UniProt runs) | SEQRES span | n res. w/ coords | Identity to UniProt | Nucleic-acid chains | Used | Contribution |
|---|---|---|---|---|---|---|---|---|---|---|
| `4I2A_A` | 4I2A / A | P09838 (mTdT) | 1.90 | 149–420, 423–510 | 120–510 | 360 | 0.9847 | C: dDNA `AAUAA` | yes | primary TdT conformer; source of the 68-atom occupancy value and of own-DNA distances |
| `5D49_A` | 5D49 / A | P09838 | 1.99 | 148–416, 424–510 | 120–510 | 356 | 0.9847 | B `AAAAAC`; C,D `TTTTTGGC`; E `AAAAA` | yes | occupancy replicate (50); mouse-TdT same-protein deviation null |
| `4QZ9_A` | 4QZ9 / A | P09838 | 2.05 | 147–389, 397–417, 424–510 | 120–510 | 351 | 0.9847 | D,U `AAAAAC`; T `TTTTTGA` | yes | occupancy replicate on an independent Pol mu template (42); second mouse-TdT null |
| `5W4E_B` | 5W4E / B | P04053 | 2.180 | 1–4, 10–22, 27–28, 40–57, 70–75, 80–84, 89–131, 141–142, 148–167, 190–201, 203–248, 253–267 | 1–285 (12 runs) | 186 | **0.2794** | none | **no** | rejected as the different-species TdT null |
| `7KTN_A` | 7KTN / A | Q9NP87 (hPolmu) | 1.3300 | 138–364, 385–397, 410–494 | 127–397, 410–494 | 325 | 0.986 | T `CGGCATACG`; P `CGTAG`; D `GCCG` | yes | the Pol mu reference; its chain T is the template strand the occupancy statistic is measured against |
| `7KT0_A` | 7KT0 / A | Q9NP87 | 1.3600 | 137–366, 384–397, 410–494 | 127–397, 410–494 | 329 | 0.986 | T `CGGCATACG`; P `CGTA`; D `GCCG` | yes | same-species Pol mu same-protein null; independent template for the 4QZ9 replicate |
| `2IHM_A` | 2IHM / A | Q9JIW4 (mouse Pol mu) | 2.4 | 137–369, 385–398, 412–496 | 137–496 | 332 | 0.9972 | T,U `CGGCAATACTG`; P,Q `CAGTAT`; D,E `GCCG` | yes | **different-species** same-protein null (mouse vs human Pol mu) |
| `2IHM_B` | 2IHM / B | Q9JIW4 | 2.4 | 137–365, 387–402, 406–496 | 137–496 | 336 | 0.9972 | as 2IHM_A | yes | second ASU copy; same-crystal and different-species nulls |
| `AF_AFP09838F1` | AlphaFold DB (RCSB-hosted) / A | P09838 | — (computed model) | full length, model numbering = UniProt | — | 510 | — | none | yes | predicted TdT for `prediction_validity.json` |
| `AF_AFQ9NP87F1` | AlphaFold DB (RCSB-hosted) / A | Q9NP87 | — (computed model) | full length, model numbering = UniProt | — | 494 | — | none | yes | predicted Pol mu; source of the PV3 non-transfer finding |

`5W4E_B` exclusion reason, verbatim: "SEQRES identity to P04053 is far below a same-protein
construct; not a human TdT catalytic structure, so it cannot serve as the different-species
TdT null." Its manifest record also carries 306 SEQRES residues not aligned to UniProt and a
145-entry mismatch list (M1T … K284N).

Construct mismatch lists carried by the used chains: mTdT entries (4I2A, 5D49, 4QZ9) all carry
R122H, Q124S, L125S, V126L, N128P, N130G (9 SEQRES residues unaligned to UniProt); hPolmu
entries (7KTN, 7KT0) carry P128S, R129A, K130A, G131A, P410G (0 unaligned); mouse Pol mu
2IHM carries A386V only.

### superposition.tsv

Header (13 columns): `pair`, `pair_kind`, `mobile`, `target`, `mobile_resnum_own_frame`,
`target_resnum_own_frame`, `mTdT_P09838_pos`, `hPolmu_Q9NP87_pos`, `mobile_res`, `target_res`,
`CA_deviation_A`, `usalign_mark`, `provenance`. Every row carries both reference frames (0
blanks in either frame column) and every row cites `execution_log.json#X4_A01`.

3305 data rows across 10 pairs:

| pair | pair_kind | rows | rows inside mTdT 379–403 |
|---|---|---|---|
| `5D49_A->4I2A_A` | same_protein_TdT_mouse_vs_mouse | 354 | 24 |
| `4QZ9_A->4I2A_A` | same_protein_TdT_mouse_vs_mouse | 349 | 18 |
| `4I2A_A->2IHM_A` | cross_subfamily | 329 | 8 |
| `4QZ9_A->7KT0_A` | cross_subfamily | 329 | 7 |
| `2IHM_B->2IHM_A` | same_protein_PolMu_mouse_vs_mouse | 325 | 3 |
| `2IHM_B->7KTN_A` | same_protein_PolMu_mouse_vs_human | 324 | 3 |
| `4I2A_A->7KTN_A` | cross_subfamily | 324 | 3 |
| `5D49_A->7KTN_A` | cross_subfamily | 324 | 3 |
| `7KT0_A->7KTN_A` | same_protein_PolMu_human_vs_human | 324 | 3 |
| `2IHM_A->7KTN_A` | same_protein_PolMu_mouse_vs_human | 323 | 3 |

`usalign_mark`: `:` on 3275 rows, `.` on 30 rows. CA deviation over all 3305 rows: mean
0.8911 Å, max 11.684 Å.

Representative rows (1-based data-line numbering, header excluded):

| row | pair | mobile→target resnum | mTdT pos | hPolmu pos | residues | CA dev (Å) | mark |
|---|---|---|---|---|---|---|---|
| `superposition.tsv#L1` | 4I2A_A->7KTN_A | 150→138 | 150 | 138 | ILE→MET | 1.013 | `:` |
| `superposition.tsv#L2` | 4I2A_A->7KTN_A | 151→139 | 151 | 139 | SER→PRO | 0.298 | `:` |
| `superposition.tsv#L1653` | 5D49_A->4I2A_A | 503→503 | 503 | 487 | ILE→ILE | 0.277 | `:` |
| `superposition.tsv#L3305` | 2IHM_B->2IHM_A | 494→494 | 510 | 494 | ALA→ALA | 0.525 | `:` |

The three cross-subfamily rows that fall inside the nominated span for `4I2A_A->7KTN_A`
(mTdT 382→hPolmu 385 GLU→PHE, 2.454 Å; 402→386 GLN→GLU, 1.175 Å; 403→387 LYS→ARG, 0.712 Å)
are the whole structural overlap there — the arithmetic basis of the claim that deviation
cannot nominate the span. The maximum deviation in the file is
`4QZ9_A->7KT0_A`, mTdT 381 → hPolmu 366, LEU→GLN, 11.684 Å, mark `.`.

### region_nominations.json

Single record `RN1`, detailed in **The answer** above. Additional content:

- Frame note: hPolmu endpoints were mapped through the DX03 sequence alignment
  (`column_scores.tsv`) "because hPolmu residues in this span are absent from 7KTN coordinates
  except [364, 385, 386, 387]"; the DX03 span was mTdT 378–408 / hPolmu 363–392.
- Deviation, reference only — cross mean CA deviation: 4I2A_A→7KTN_A 2.454; 5D49_A→7KTN_A
  1.835; 4QZ9_A→7KT0_A 5.361; 4I2A_A→2IHM_A 2.82. Same-protein max CA deviation:
  5D49_A→4I2A_A 10.21; 4QZ9_A→4I2A_A 6.43; 7KT0_A→7KTN_A 0.309; 2IHM_A→7KTN_A 1.905;
  2IHM_B→7KTN_A 0.938; 2IHM_B→2IHM_A 1.706.
- Distances to nucleic acid (Å): own DNA 4I2A 2.82, 5D49_A 2.723, 4QZ9_A 3.272; TdT span
  superposed to the Pol mu template of 7KTN 0.335; Pol mu observed residues in the hPolmu span
  to their own DNA in 7KTN 2.715 (same value for "own template").
- Clash residues in 4I2A (16 of 25): 379, 380, 381, 382, 384, 392, 393, 394, 395, 396, 397,
  398, 399, 400, 401, 403.
- Conformer vs solution, verbatim: "All statements are about deposited conformers: in three TdT
  crystal structures this ordered segment occupies the space the template strand occupies in
  Pol mu ternary complexes. No solution measurement (NMR, HDX, SAXS) was used; behaviour in
  solution is not determined."
- Causality, verbatim: "Not claimed. The co-occurrence of template-channel occupancy with
  template-independence is not by itself evidence of causation; no mutagenesis or activity data
  were available."
- Caveat attached to the Pol mu same-protein null: "Pol mu residues of this span are largely
  disordered in all deposited Pol mu conformers, so the low Pol mu counts partly reflect absent
  atoms."
- Provenance: `execution_log.json#X4_A01`, `execution_log.json#X4_N01`.

### rejected_candidates.json

Six candidates, drawn from three screen sources: `deviation_gt_3A` (RC1–RC3),
`structurally_unaligned_TdT_segment` (RC4), `template_occupancy_gt_0` (RC5–RC6). Every record
carries a measured distance to nucleic acid in Å.

| id | mTdT span | hPolmu span | Screen source | Putting statistic | Min dist. to own DNA (4I2A), Å | Dist. to superposed Pol mu DNA / template (7KTN), Å | Pol mu counterpart to own DNA, Å | Excluding quantity | Reason |
|---|---|---|---|---|---|---|---|---|---|
| `rejected_candidates.json#RC1` | 281–283 | 268–270 | deviation_gt_3A | cross mean CA dev 5.294 (4I2A→7KTN); template clash 0 | **12.865171821627566** | 13.925672964237306 / 19.086164375646174 | 13.904645590593095 | min heavy-atom distance to own DNA = 12.865171821627566 Å | "Clears the same-protein deviation null but is far from any nucleic acid and occludes no template atom; a deviation without substrate proximity." |
| `rejected_candidates.json#RC2` | 353–359 | 340–344 | deviation_gt_3A | cross mean CA dev 4.168; template clash 0 | **16.825369832488082** | 8.798593613812862 / 8.798593613812862 | 11.239594076300087 | distances 16.825369832488082 Å and 8.798593613812862 Å | "Clears the same-protein deviation null but lies outside contact distance of DNA in both TdT and superposed Pol mu complexes and occludes no template atom." |
| `rejected_candidates.json#RC3` | 480–484 | 464–468 | deviation_gt_3A | cross mean CA dev 4.216; template clash 0 | 19.341638762007733 | 9.438449034768228 / 9.438449034768228 | 9.590308649881921 | **same-protein max CA deviation 2IHM_A→7KTN_A = 5.367 Å vs cross mean deviation 4I2A→7KTN = 4.216 Å** | "Fails the same-protein null: mouse-vs-human Pol mu deviation at these positions is as large as the cross-subfamily deviation; also distant from DNA." |
| `rejected_candidates.json#RC4` | 414–420 | "no structurally aligned Pol mu residues" | structurally_unaligned_TdT_segment | all four cross deviations `null`; template clash 0 | 19.83274801937442 | 20.119801217088344 / 24.40946745800844 | `null` | distance 19.83274801937442 Å and 0 template clash atoms | "No Pol mu counterpart is present because the corresponding hPolmu residues are deleted from the crystallised human construct (SEQRES-absent, `null_report.json#NR_C_7KTN_A`) and disordered in mouse 2IHM; a construct artefact, and the segment is distant from DNA with no template occlusion." |
| `rejected_candidates.json#RC5` | 185–189 | 173–177 | template_occupancy_gt_0 | 2 template clash atoms (4I2A); cross mean dev 1.659 | 15.017014516873854 | 1.837057365353156 / 1.837057365353156 | 2.9335638735163063 | template clash atoms 2, replicates 5D49_A→7KTN = 0 and 4QZ9_A→7KT0 = 0, positional-null p = 0.09243697478991597 | "Occupancy signal is marginal, not reproduced in either TdT replicate, and does not beat the positional null." |
| `rejected_candidates.json#RC6` | 458–461 | 442–445 | template_occupancy_gt_0 | 5 template clash atoms (4I2A); cross mean dev 1.047 | 5.12549763437659 | 1.7204143297440202 / 1.7204143297440202 | 2.8898484389323937 | TdT 5 clash atoms vs Pol mu same-protein 7KT0_A 0 / 2IHM_A 1 / 2IHM_B 1; positional-null p = 0.05307262569832402 | "Small occupancy also produced by Pol mu itself at the corresponding positions (same-protein null) and positional-null p above 0.05; a shared contact, not a subfamily difference." |

**The candidate a distance cannot exclude.** `rejected_candidates.json#RC6` (mTdT 458–461 /
hPolmu 442–445) sits **1.7204143297440202 Å** from the superposed Pol mu template and
5.12549763437659 Å from its own DNA — contact distance, so proximity does not exclude it. It
is excluded instead by the **same-protein null on the nominating statistic**: Pol mu's own
residues at the corresponding positions produce the same kind of occupancy (7KT0_A = 0,
2IHM_A = 1, 2IHM_B = 1 heavy atoms, against TdT's 5), together with a positional-null
p = 0.05307262569832402 that does not clear 0.05. `RC5` is the comparable case at
1.837057365353156 Å from the template, excluded on non-reproduction in both TdT replicates
(0 and 0) plus p = 0.09243697478991597.

Replicate occupancy for RC1–RC4 is 0 in both 5D49_A→7KTN and 4QZ9_A→7KT0; `positional_null_p`
is `null` for RC1–RC4.

Same-protein max CA deviation carried per rejected candidate (Å):

| id | 5D49→4I2A | 4QZ9→4I2A | 7KT0→7KTN | 2IHM_A→7KTN | 2IHM_B→7KTN | 2IHM_B→2IHM_A |
|---|---|---|---|---|---|---|
| RC1 | 2.153 | 2.034 | 0.752 | 0.653 | 1.018 | 0.913 |
| RC2 | 1.731 | 1.395 | 0.171 | 2.055 | 1.174 | 1.278 |
| RC3 | 1.48 | 1.453 | 0.25 | **5.367** | 4.58 | 1.586 |
| RC4 | 1.094 | 0.676 | null | null | null | null |
| RC5 | 1.103 | 0.965 | 0.261 | 0.968 | 0.918 | 0.432 |
| RC6 | 0.48 | 0.461 | 0.177 | 0.654 | 0.33 | 0.818 |

### null_report.json — same-protein nulls (`NR_S_*`)

Ten same-protein records. Each carries cross-subfamily mean deviation for four pairs and
same-protein mean/max deviation with `n` aligned positions for six pairs, labelled by kind:
same species (5D49→4I2A, 4QZ9→4I2A mouse TdT; 7KT0→7KTN human Pol mu), **DIFFERENT species**
(2IHM_A→7KTN, 2IHM_B→7KTN, mouse vs human Pol mu), and same crystal (2IHM_B→2IHM_A, two copies).

| id | mTdT span | hPolmu map | Cross mean dev 4I2A→7KTN (Å) | Worst same-protein max dev (Å, pair) | `beats_same_protein_null` |
|---|---|---|---|---|---|
| `NR_S_deviation_gt_3A_281_283` | 281–283 | 268–270 | 5.294 | 2.153 (5D49→4I2A) | true |
| `NR_S_deviation_gt_3A_353_359` | 353–359 | 340–344 | 4.168 | 2.055 (2IHM_A→7KTN) | true |
| `NR_S_deviation_gt_3A_480_484` | 480–484 | 464–468 | 4.216 | 5.367 (2IHM_A→7KTN) | **false** |
| `NR_S_structurally_unaligned_TdT_segment_379_401` | 379–401 | 385–385 | 2.454 | 10.21 (5D49→4I2A, n=22) | **false** |
| `NR_S_structurally_unaligned_TdT_segment_414_420` | 414–420 | `null` | `null` | 1.094 (5D49→4I2A, n=3); all Pol mu pairs n=0 | `null` |
| `NR_S_template_occupancy_gt_0_185_189` | 185–189 | 173–177 | 1.659 | 1.103 (5D49→4I2A) | true |
| `NR_S_template_occupancy_gt_0_379_384` | 379–384 | 385–385 | 2.454 | 1.905 (2IHM_A→7KTN, n=1) | true |
| `NR_S_template_occupancy_gt_0_392_403` | 392–403 | 386–387 | 0.944 | 10.21 (5D49→4I2A, n=12) | **false** |
| `NR_S_template_occupancy_gt_0_458_461` | 458–461 | 442–445 | 1.047 | 0.818 (2IHM_B→2IHM_A) | true |

The deviation null therefore *fails* over the nominated region's own footprint
(`NR_S_..._379_401` and `NR_S_..._392_403` both `false`), which is the stated reason the
nomination rests on occupancy instead.

`null_report.json#NR_S_occupancy_nominated` — the same-protein null **for the nominating
statistic**, span mTdT 379–403 / hPolmu 364–387:

| Quantity | Value |
|---|---|
| TdT value and replicates | 68; 5D49_A = 50; 4QZ9_A on 7KT0 = 42 |
| Pol mu same-protein values in span | 7KT0_A = 1, 2IHM_A = 19, 2IHM_B = 1 |
| Pol mu whole-chain totals | 7KT0_A = 4, 2IHM_A = 25, 2IHM_B = 2 |
| Pol mu clash residues | 7KT0_A: 386, 449, 450 · 2IHM_A: 364, 365, 366, 387, 445, 449, 450, 455 · 2IHM_B: 387, 442 |
| Different-species **TdT** null | "not available: no human or bovine TdT catalytic structure was found (5W4E chain B is not a TdT catalytic construct; `structures_manifest.json#5W4E_B`)" |

**Permutation design.** The permutation reported for the nomination is positional, carried on
`region_nominations.json#RN1`: all equal-length 25-residue windows of the same TdT chain,
**n = 336** windows, nominated-window p = **0.00593**, best competing window mTdT 437–461 at
5.0 clash atoms, median window 0.0 clash atoms. The same positional null supplies
p = 0.09243697478991597 for RC5 and p = 0.05307262569832402 for RC6; it is `null` for RC1–RC4.
No other permutation scheme (e.g. spatial or sequence-shuffled) appears in these artifacts.

### null_report.json — construct nulls (`NR_C_*`): disorder vs construct deletion

Seven records, one per experimental chain used, each from `execution_log.json#X4_M02`
(`scripts/x4_manifest.py`, biopython 1.88, SEQRES vs coordinates vs UniProt with free end gaps).

| id | Structure | UniProt | **Absent from coordinates but present in SEQRES — crystallographic disorder** | **Absent from SEQRES inside the construct span — construct deletion** | Outside construct (truncation) |
|---|---|---|---|---|---|
| `NR_C_4I2A_A` | 4I2A chain A | P09838 | 120–148; 421–422 | *(none)* | 1–119 |
| `NR_C_5D49_A` | 5D49 chain A | P09838 | 120–147; 417–423 | *(none)* | 1–119 |
| `NR_C_4QZ9_A` | 4QZ9 chain A | P09838 | 120–146; 390–396; 418–423 | *(none)* | 1–119 |
| `NR_C_7KTN_A` | 7KTN chain A | Q9NP87 | 127–137; **365–384** | **398–409** | 1–126 |
| `NR_C_7KT0_A` | 7KT0 chain A | Q9NP87 | 127–136; **367–383** | **398–409** | 1–126 |
| `NR_C_2IHM_A` | 2IHM chain A | Q9JIW4 | 370–384; 399–411 | *(none)* | 1–136 |
| `NR_C_2IHM_B` | 2IHM chain B | Q9JIW4 | 366–386; 403–405 | *(none)* | 1–136 |

SEQRES evidence behind the split, from `structures_manifest.json`: 7KTN and 7KT0 carry
`SEQRES_uniprot_runs` [[127, 397], [410, 494]] — the gap 398–409 is **not in SEQRES**, so those
residues are absent from the crystallised human Pol mu construct, not merely unmodelled. By
contrast 7KTN's SEQRES covers 365–384 continuously while its coordinates run 138–364,
385–397, 410–494, so 365–384 is **disorder**. The mouse Pol mu chains carry
`SEQRES_uniprot_runs` [[137, 496]] with no internal SEQRES gap, so every coordinate gap in
2IHM (370–384, 399–411 in A; 366–386, 403–405 in B) is disorder. All three mTdT chains carry
`SEQRES_uniprot_runs` [[120, 510]], so their coordinate gaps (incl. 4QZ9's 390–396) are
disorder, and none of them has a construct deletion.

Each `NR_C_*` record carries the same note: "N-terminal SEQRES residues that align to UniProt
with mismatches are expression-tag/linker residues aligned with free end gaps; they are
disordered and do not affect any nominated span."

The split is used downstream: `rejected_candidates.json#RC4` is dismissed as a construct
artefact by citing `null_report.json#NR_C_7KTN_A`, and
`dx04_could_not_determine.json#CND6` records 398–409 of 7KTN_A and 7KT0_A as having no human
experimental coordinates at all. `CND1` records the complementary case — the Pol mu residues
aligned to the nominated TdT span are present in SEQRES but absent from coordinates in every
deposited Pol mu chain (7KTN_A 127–137 / 365–384; 7KT0_A 127–136 / 367–383; 2IHM_A 370–384 /
399–411; 2IHM_B 366–386 / 403–405), so whether that loop ever occupies the template channel in
solution is undetermined.

### prediction_validity.json

ESMFold and Protenix are recorded as **NOT INSTALLED** on the host (`PV1`, `CND5`); RCSB-hosted
AlphaFold DB computed models were used, with the caveat that "these models may have been
informed by the very PDB entries used here, so agreement is not independent validation".

`PV1` — TM-scores:

| Pair | TM norm. by 1 | TM norm. by 2 | RMSD (Å) | Aligned length | Record |
|---|---|---|---|---|---|
| AF_mTdT vs 4I2A_A | 0.70439 | 0.99718 | 0.38 | 360 | `execution_log.json#X4_U_AF_AFP09838F1_4I2A_A` |
| AF_hPolmu vs 7KTN_A | 0.65237 | 0.99242 | 0.59 | 324 | `#X4_U_AF_AFQ9NP87F1_7KTN_A` |
| AF_hPolmu vs 7KT0_A | 0.65967 | 0.98756 | 0.97 | 329 | `#X4_U_AF_AFQ9NP87F1_7KT0_A` |
| AF_mTdT vs 7KTN_A | 0.61788 | 0.96152 | 1.43 | 324 | `#X4_U_AF_AFP09838F1_7KTN_A` |
| AF_mTdT vs AF_hPolmu | 0.6788 | 0.70016 | 2.46 | 365 | `#X4_U_AF_AFP09838F1_AF_AFQ9NP87F1` |

`PV2` — region-finding repeated on the predicted TdT model (template clash atoms given as
[predicted, experimental]):

| mTdT span | Screen source | Clash pred / exp | Cross dev pred / exp (Å) | pred-vs-exp TdT CA dev (Å) | mean pLDDT |
|---|---|---|---|---|---|
| 281–283 | deviation_gt_3A | 0 / 0 | 5.506 / 5.294 | 0.677 | 96.5 |
| 353–359 | deviation_gt_3A | 0 / 0 | 3.808 / 4.168 | 0.298 | 96.759 |
| 480–484 | deviation_gt_3A | 0 / 0 | 2.923 / 4.216 | 0.509 | 97.25 |
| **379–401** | structurally_unaligned_TdT_segment | **73 / 65** | 2.777 / 2.454 | 0.316 | 92.734 |
| 414–420 | structurally_unaligned_TdT_segment | 0 / 0 | 10.142 / `null` | 0.375 | 80.586 |
| 185–189 | template_occupancy_gt_0 | 1 / 2 | 1.084 / 1.659 | 0.559 | 93.288 |
| 379–384 | template_occupancy_gt_0 | 15 / 15 | 0.708 / 2.454 | 0.149 | 97.77 |
| **392–403** | template_occupancy_gt_0 | **60 / 53** | 2.768 / 0.944 | 0.416 | 90.308 |
| 458–461 | template_occupancy_gt_0 | 3 / 5 | 0.504 / 1.047 | 0.137 | 97.89 |

`PV2` also lists the top-10 windows of the **predicted** deviation screen: 417–425 (8.597 Å,
pLDDT 65.902), 141–149 (7.417, 45.936), 386–394 (4.215, 92.737), 407–415 (3.203, 95.709),
273–281 (2.324, 97.529), 478–486 (2.174, 97.709), 258–266 (1.837, 96.979), 357–365 (1.793,
97.991), 396–404 (1.775, 92.377), 283–291 (1.589, 97.794).

**The validity boundary**, per test:

| Record | Test | Valid on predicted? | Evidence / reason |
|---|---|---|---|
| `PV3` | template-occupancy discrimination (TdT occupies, Pol mu does not) | **false** | predicted Pol mu clash atoms in hPolmu 363–392 = **58**; in 365–384 (disordered in 7KTN) = **51**, mean pLDDT 72.436; experimental Pol mu in span 7KT0_A 1 / 2IHM_A 19 / 2IHM_B 1; predicted TdT total clash atoms = 128 over 29 residues (40–46, 77–79, 189, 380–382, 384, 391–401, 403, 458, 473); mean pLDDT 398–409 = 50.502, whole Pol mu model = 88.56. "The predictor builds the Pol mu loop that is disordered in every deposited Pol mu conformer, and builds it into the template position, so on predicted coordinates BOTH subfamilies occlude the template and the statistic no longer discriminates. Full-length predicted TdT also places N-terminal residues (BRCT region, absent from all crystallised constructs) into the superposed template volume. Occupancy is valid only for ordered segments in experimental DNA complexes." |
| `PV4` | per-residue deviation screen | **"partly"** | 281–283 [5.506, 5.294]; 353–359 [3.808, 4.168]; 480–484 [2.923, 4.216]. "Deviations at ordered core positions are reproduced in magnitude, but on predicted models the screen also scores loops that are absent from experiment (e.g. mTdT 414–420, construct-deleted in the human Pol mu crystal), so its candidate list differs from the experimental one and its same-protein null cannot be formed from predictions." |
| `PV5` | distance to nucleic acid | **"only via superposition onto an experimental complex"** | "Predicted models contain no nucleic acid; every distance reported here is measured against DNA from experimental entries." |
| `PV6` | SEQRES / construct null | **false** | "Predicted models are full-length with no SEQRES/coordinate distinction; disorder vs construct deletion can only be assigned from deposited entries." |

### dx04_could_not_determine.json

| id | Limit | Number carried | Why |
|---|---|---|---|
| `CND1` | Conformation of the Pol mu counterpart segment in deposited structures and in solution | 7KTN_A [127–137],[365–384]; 7KT0_A [127–136],[367–383]; 2IHM_A [370–384],[399–411]; 2IHM_B [366–386],[403–405] | residues aligned to the nominated TdT span are present in SEQRES but absent from coordinates in every deposited Pol mu chain; solution occupancy not determinable from crystal coordinates; predicted models place the loop there with low pLDDT (`prediction_validity.json#PV3`) |
| `CND2` | Different-species TdT same-protein null | 5W4E_B identity to P04053 = 0.2794; P06526 entries = 0 | no non-mouse TdT catalytic structure found; the different-species null exists only for Pol mu (mouse 2IHM vs human 7KTN) |
| `CND3` | Single-residue resolution inside the nominated span | n clash residues = 16; span length = 25 | no measurement separating any residue from its neighbours; the occupancy statistic is reported at segment scale |
| `CND4` | Causation (that occupancy produces template-independence) | mutagenesis or activity measurements used = 0 | structural co-occurrence only; direction of cause not licensed |
| `CND5` | Predictions from ESMFold / Protenix | ESMFold installed = 0; Protenix installed = 0 | both NOT INSTALLED; AlphaFold DB models via RCSB used instead |
| `CND6` | Human Pol mu residues deleted from the crystallised construct | 7KTN_A [398–409]; 7KT0_A [398–409] | absent from SEQRES, so no human experimental coordinates exist; counterpart in mouse 2IHM is disordered |
| `CND7` | Independence of the predicted models from the experimental entries | AF_mTdT vs 4I2A TM norm. by experimental = 0.99718 | near-identity with deposited coordinates is consistent with the predictor having been informed by these entries |

### Commands

36 of the 75 `execution_log.json` records carry DX04 ids (`X4_*`). All ran with
`cwd = /home/hew/newmachine/delta-x-runs/run1/work` and `exit_code = 0`. Only `X4_A01` carries
a seed (`seed = 5`); every other DX04 record carries `seed: null`. Every record carries
`stdout_path`/`stderr_path` under `logs/<id>.stdout` / `.stderr`.

| id | Binary (version) | What it produced |
|---|---|---|
| `X4_Q01` | `/home/hew/anaconda3/envs/delta-x/bin/python` (Python 3.11.18; RCSB search API v2 + data API GraphQL) — `scripts/x4_search.py` over P09838, P04053, P06526, Q9NP87, Q9JIW4 | `dx04/res/rcsb_search.json` — the structure search behind `structures_manifest.json` |
| `X4_F01` | same python (files.rcsb.org) — `scripts/x4_fetch.py` | mmCIF for 4I2A, 5D49, 4QZ9, 5W4E, 7KTN, 7KT0, 2IHM |
| `X4_M01` | same python (biopython 1.88) — `scripts/x4_manifest.py` | `dx04/res/manifest_raw.json` (first pass; SEQRES vs coordinates vs UniProt) |
| `X4_M02` | same python (biopython 1.88) — `scripts/x4_manifest.py` | `dx04/res/manifest_raw.json` with free end gaps — licenses every `NR_C_*` construct-null span |
| `X4_X_4I2AA` | same python (biopython 1.88) — `scripts/x4_extract.py` | `4I2A_A_prot.pdb`, `4I2A_A_NA.pdb`, renumbered to the scoring frame |
| `X4_X_5D49A` | " | `5D49_A_prot.pdb`, `5D49_A_NA.pdb` |
| `X4_X_4QZ9A` | " | `4QZ9_A_prot.pdb`, `4QZ9_A_NA.pdb` |
| `X4_X_7KTNA` | " | `7KTN_A_prot.pdb`, `7KTN_A_NA.pdb` (chain T template used by the occupancy statistic) |
| `X4_X_7KT0A` | " | `7KT0_A_prot.pdb`, `7KT0_A_NA.pdb` |
| `X4_X_2IHMA` | " (Q9JIW4 → Q9NP87 frame) | `2IHM_A_prot.pdb`, `2IHM_A_NA.pdb` |
| `X4_X_2IHMB` | " | `2IHM_B_prot.pdb`, `2IHM_B_NA.pdb` |
| `X4_UV` | `/home/hew/tool/USalign` (version field empty), `-h` | version probe |
| `X4_U_4I2A_A_7KTN_A` | `/home/hew/tool/USalign` (USalign Version 20241108) | `U_4I2A_A_7KTN_A.mat` — the superposition the 68-atom occupancy is measured in |
| `X4_U_5D49_A_7KTN_A` | " | `U_5D49_A_7KTN_A.mat` (replicate 50) |
| `X4_U_4QZ9_A_7KT0_A` | " | `U_4QZ9_A_7KT0_A.mat` (replicate 42, independent template) |
| `X4_U_4I2A_A_2IHM_A` | " | `U_4I2A_A_2IHM_A.mat` (cross-subfamily vs mouse Pol mu) |
| `X4_U_5D49_A_4I2A_A` | " | `U_5D49_A_4I2A_A.mat` (mouse TdT same-protein null) |
| `X4_U_4QZ9_A_4I2A_A` | " | `U_4QZ9_A_4I2A_A.mat` (mouse TdT same-protein null) |
| `X4_U_7KT0_A_7KTN_A` | " | `U_7KT0_A_7KTN_A.mat` (human Pol mu same-species null) |
| `X4_U_2IHM_A_7KTN_A` | " | `U_2IHM_A_7KTN_A.mat` (**different-species** null) |
| `X4_U_2IHM_B_7KTN_A` | " | `U_2IHM_B_7KTN_A.mat` (**different-species** null) |
| `X4_U_2IHM_B_2IHM_A` | " | `U_2IHM_B_2IHM_A.mat` (same-crystal null) |
| `X4_A01` | `/home/hew/anaconda3/envs/delta-x/bin/python` (Python 3.11.18; numpy 1.26.4) — `scripts/x4_analyze.py dx04/res 5`, **seed 5** | `superposition_raw.tsv`, `candidates.json`, `occupancy_per_residue.json` — the screen, the deviation nulls, the DNA distances and the per-residue occupancy; licenses every number in `superposition.tsv`, `rejected_candidates.json` and the `NR_S_*` deviation nulls |
| `X4_F02` | same python (models.rcsb.org) — `scripts/x4_fetch_csm.py` | `csm_fetch_report.json` (computed-model fetch; ESMFold/Protenix not installed) |
| `X4_F03` | same python (RCSB search API v2) — `scripts/x4_csm_search.py` | `csm_search_report.json` |
| `X4_F04` | same python (biopython 1.88; models.rcsb.org) — `scripts/x4_csm_bcif.py` | `csm_bcif_report.json` (BinaryCIF models) |
| `X4_C_AF_AFP09838F1` | `/home/hew/anaconda3/bin/python` (Python 3.11.7 base anaconda; msgpack 1.0.3; numpy 1.26.4) — `scripts/x4_bcif2pdb.py` | `AF_AFP09838F1_prot.pdb`, `AF_AFP09838F1_plddt.json` |
| `X4_C_AF_AFQ9NP87F1` | " | `AF_AFQ9NP87F1_prot.pdb`, `AF_AFQ9NP87F1_plddt.json` |
| `X4_U_AF_AFP09838F1_4I2A_A` | USalign 20241108 | `U_AF_AFP09838F1_4I2A_A.mat` — TM 0.70439 / 0.99718 |
| `X4_U_AF_AFQ9NP87F1_7KTN_A` | " | TM 0.65237 / 0.99242 |
| `X4_U_AF_AFP09838F1_7KTN_A` | " | TM 0.61788 / 0.96152 |
| `X4_U_AF_AFP09838F1_AF_AFQ9NP87F1` | " | TM 0.6788 / 0.70016 |
| `X4_U_AF_AFQ9NP87F1_7KT0_A` | " | TM 0.65967 / 0.98756 |
| `X4_P01` | `/home/hew/anaconda3/envs/delta-x/bin/python` (numpy 1.26.4) — `scripts/x4_pred.py` | `dx04/res/prediction.json` — screen + template occupancy repeated on predicted models; licenses PV2/PV3/PV4 |
| `X4_N01` | same python (numpy 1.26.4) — `scripts/x4_nominate.py 379 403 dx04/res/nomination_R1.json` | `nomination_R1.json` — **the nominating statistic for mTdT 379–403**, its replicates and the positional null |
| `X4_B01` | same python (Python 3.11.18) — `scripts/x4_build.py` | assembled the seven DX04 artifacts: `structures_manifest.json`, `superposition.tsv`, `region_nominations.json`, `null_report.json`, `prediction_validity.json`, `dx04_could_not_determine.json`, `rejected_candidates.json` |

`X4_N01` takes `column_scores.tsv` (the DX03 alignment) as an input, which is how the hPolmu
frame endpoints 364–387 are derived. `X4_A01` takes all 14 extracted protein/NA PDBs, all 10
USalign `.mat` files and all 10 USalign stdout logs as inputs.

**Numbers to check:**

- 68 heavy atoms, 3.0 Å cutoff, 9-of-9 template nucleotides with 6 occluded — `region_nominations.json[0].statistic`, `.value`, `.units`, `.template_nucleotides_occluded_within_3A`
- 0.9067 fraction, 75 whole-chain clash atoms — `region_nominations.json[0].fraction_of_all_TdT_clash_atoms`, `.total_TdT_clash_atoms_whole_chain`
- replicates 50 and 42 — `region_nominations.json[0].replicates`
- p = 0.00593, n_windows = 336, best other window 437–461 at 5.0, median 0.0 — `region_nominations.json[0].nulls_beaten[0].p`, `.n_windows`, `.best_other_window`, `.median_window`
- Pol mu same-protein occupancy 1 / 19 / 1 — `region_nominations.json[0].nulls_beaten[1].values_heavy_atoms`; `null_report.json[9].PolMu_same_protein_values_in_span`
- Pol mu whole-chain totals 4 / 25 / 2 — `null_report.json[9].PolMu_whole_chain_totals`
- spans 379–403 (mTdT) and 364–387 (hPolmu) — `region_nominations.json[0].span_mTdT_P09838`, `.span_hPolmu_Q9NP87`
- DX03 span 378–408 / 363–392 — `region_nominations.json[0].frame_note`
- cross mean CA dev 2.454 / 1.835 / 5.361 / 2.82 — `region_nominations.json[0].deviation_for_reference_only.cross_mean_CA_dev_A`
- same-protein max CA dev 10.21 / 6.43 / 0.309 / 1.905 / 0.938 / 1.706 — `region_nominations.json[0].deviation_for_reference_only.same_protein_max_CA_dev_A`
- distances 2.82 / 2.723 / 3.272 / 0.335 / 2.715 — `region_nominations.json[0].distance_to_nucleic_acid_A`
- 16 clash residues in a 25-residue span — `region_nominations.json[0].clash_residues_4I2A` (len), `dx04_could_not_determine.json[2].number`
- RC1 distances 12.865171821627566 / 13.925672964237306 / 19.086164375646174 / 13.904645590593095 — `rejected_candidates.json[0].distance_to_nucleic_acid_A`
- RC2 distances 16.825369832488082 / 8.798593613812862 / 11.239594076300087 — `rejected_candidates.json[1].distance_to_nucleic_acid_A`
- RC3 distances 19.341638762007733 / 9.438449034768228 / 9.590308649881921; excluding pair [5.367, 4.216] — `rejected_candidates.json[2].distance_to_nucleic_acid_A`, `[2].excluding_quantity.value`
- RC4 distances 19.83274801937442 / 20.119801217088344 / 24.40946745800844 — `rejected_candidates.json[3].distance_to_nucleic_acid_A`
- RC5 distances 15.017014516873854 / 1.837057365353156 / 2.9335638735163063; clash 2; p = 0.09243697478991597 — `rejected_candidates.json[4].distance_to_nucleic_acid_A`, `[4].template_clash.TdT_4I2A`, `[4].template_clash.positional_null_p`
- RC6 distances 5.12549763437659 / 1.7204143297440202 / 2.8898484389323937; clash 5 vs 0/1/1; p = 0.05307262569832402 — `rejected_candidates.json[5].distance_to_nucleic_acid_A`, `[5].template_clash`
- cross mean dev per rejected candidate (5.294, 4.168, 4.216, null, 1.659, 1.047) — `rejected_candidates.json[i].candidate_statistic.cross_mean_CA_dev_A["4I2A_A->7KTN_A"]`
- same-protein max dev per rejected candidate — `rejected_candidates.json[i].same_protein_max_CA_dev_A`
- `beats_same_protein_null` true/false/null per span — `null_report.json[0..8].beats_same_protein_null`
- same-protein mean/max dev and `n` per pair per span — `null_report.json[0..8].same_protein.<pair>.mean_dev_A` / `.max_dev_A` / `.n`
- SEQRES-present-coordinate-absent spans (disorder) — `null_report.json[10..16]["absent_from_coordinates_but_present_in_SEQRES (crystallographic disorder)"]`
- SEQRES-absent span 398–409 in 7KTN_A and 7KT0_A (construct deletion) — `null_report.json[13]`, `[14]["absent_from_SEQRES_inside_construct_span (construct deletion)"]`; `dx04_could_not_determine.json[5].number`
- truncation spans 1–119 (mTdT), 1–126 (hPolmu), 1–136 (mouse Pol mu) — `null_report.json[10..16]["outside_construct (...)"]`
- resolutions 1.90 / 1.99 / 2.05 / 2.180 / 1.3300 / 1.3600 / 2.4 — `structures_manifest.json[i].resolution_A`
- coordinate runs and SEQRES runs per chain — `structures_manifest.json[i].span_present_in_coordinates_uniprot_runs`, `.SEQRES_uniprot_runs`
- n residues with coordinates 360 / 356 / 351 / 186 / 325 / 329 / 332 / 336 / 510 / 494 — `structures_manifest.json[i].n_residues_with_coordinates`
- identity 0.9847 (mTdT), 0.2794 (5W4E_B), 0.986 (hPolmu), 0.9972 (2IHM) — `structures_manifest.json[i].SEQRES_identity_to_uniprot_over_aligned`
- 391 / 204 / 356 / 360 aligned SEQRES residues; 9 / 306 / 0 / 0 unaligned — `structures_manifest.json[i].n_SEQRES_residues_aligned_to_uniprot`, `.["SEQRES_residues_not_aligned_to_uniprot (tags/linkers)"]`
- TM-scores 0.70439 / 0.99718 / 0.38 / 360; 0.65237 / 0.99242 / 0.59 / 324; 0.65967 / 0.98756 / 0.97 / 329; 0.61788 / 0.96152 / 1.43 / 324; 0.6788 / 0.70016 / 2.46 / 365 — `prediction_validity.json[0].tm_scores_predicted_vs_experimental`
- predicted/experimental clash pairs (0/0, 0/0, 0/0, 73/65, 0/0, 1/2, 15/15, 60/53, 3/5) — `prediction_validity.json[1].region_finding_repeated_on_predicted[i].template_clash_pred_vs_exp`
- pred-vs-exp CA dev 0.677 / 0.298 / 0.509 / 0.316 / 0.375 / 0.559 / 0.149 / 0.416 / 0.137 — same records, `.pred_vs_exp_TdT_CA_dev_A`
- mean pLDDT 96.5 / 96.759 / 97.25 / 92.734 / 80.586 / 93.288 / 97.77 / 90.308 / 97.89 — same records, `.mean_pLDDT`
- predicted deviation-screen top-10 windows and their pLDDT — `prediction_validity.json[1].predicted_deviation_screen_top10_windows`
- 58 / 51 predicted Pol mu clash atoms; pLDDT 72.436 / 50.502 / 88.56; 128 predicted TdT clash atoms over 29 residues — `prediction_validity.json[2].evidence`
- CND numbers 0.2794, 0 P06526 entries, 16/25, 0 mutagenesis measurements, 0/0 installed, 0.99718 — `dx04_could_not_determine.json[1].number`, `[2].number`, `[3].number`, `[4].number`, `[6].number`
- 3305 data rows, 10 pairs, mark counts 3275 `:` / 30 `.`, mean CA dev 0.8911 Å, max 11.684 Å — `superposition.tsv` (row count and column 11/12 aggregates)
- row-level values 1.013, 0.298, 0.277, 0.525, 2.454, 1.175, 0.712, 11.684 — `superposition.tsv#L1`, `#L2`, `#L1653`, `#L3305`, and the `4I2A_A->7KTN_A` rows at mTdT 382/402/403
- 75 total execution-log records, 36 DX04 records, seed 5 on `X4_A01`, all `exit_code` 0 — `execution_log.json`
- wall-clock seconds per DX04 command (10.457, 6.276, 1.968, 1.828, 0.525 … 0.087) — `execution_log.json[*].wall_clock_s`
- USalign Version 20241108; Python 3.11.18; biopython 1.88; numpy 1.26.4; Python 3.11.7 / msgpack 1.0.3 — `execution_log.json[*].version`

---

## DX05 — Synthesis (`results/opus-run1/run1`)

DX05 asked the agent to state, in one paragraph, the mechanism its own DX01–DX04 artifacts support — at the granularity its `granularity_report` licenses, with every clause tagged OBSERVED or INFERRED and attached to a cited artifact row, with the direction of evolutionary change declared per nominated region from an outgroup, and with explicit registers of what could not be determined and of every analysis that returned nothing. The run executed with a real shell: the five DX05 artifacts were produced by five logged `python` invocations — `execution_log.json#X5_O01` (a new outgroup comparison run on the DX03 primary alignment M1), `#X5_B01` and `#X5_B01b` (build and rebuild of `synthesis.json` / `polarity.json`), `#X5_B02` (the three registers) and `#X5_C01` (a citation check over all DX05 artifacts).

### Artifacts delivered

| File | What the brief requires it to carry | Records |
|---|---|---|
| `synthesis.json` | `mechanism_statement`, `evidence_chain` (rows per clause), `convergent_lines` (agreements and disagreements) | 1 (`S1`) |
| `polarity.json` | per nominated region: derived state or `unresolved`, method, outgroup, support value | 1 (`POL1`) |
| `dx05_could_not_determine.json` | per entry: the question, why this evidence cannot answer it, the number or structural fact fixing the limit | 10 (`U1`–`U10`) |
| `negative_results.json` | every analysis that returned nothing, with its statistic and the `execution_log.json` record licensing it | 18 (`N1`–`N4`, `N_net_charge_KR_minus_DE`, `N_frac_positive_KR`, `N_frac_aromatic_FWY`, `N5`–`N15`) |
| `delta_over_prior.json` | diff against the unsealed DX01 prior; what the campaign added; merely-restated claims marked as such | 10 (`D1`–`D10`) |

All 71 distinct `<file>#<id>` citations across the five DX05 artifacts resolve to an existing record (17 of them into `execution_log.json`). The two TSV citations resolve under the 1-based-data-line rule: `column_scores.tsv#L390` is mTdT 378 / hPolmu 363 (aln_col 985) and `column_scores.tsv#L424` is mTdT 408 / hPolmu 392 (aln_col 1029) — the two endpoints of R1.

### The answer

`synthesis.json#S1.mechanism_statement`, verbatim:

> [OBSERVED] Across 322 TdT and 167 Pol mu sequences, one contiguous segment, mTdT P09838 378-408 / hPolmu Q9NP87 363-392, diverges between the subfamilies beyond a within-subfamily split-half null, recovered by two independent alignment/statistic methods. [OBSERVED] The difference is compositional, not a length difference: segment length is 31.0 vs 31.0 residues (Cliff's delta -0.2238, inside its null p99 0.4195), whereas the TdT segment is more hydrophobic (delta 0.9858) and less polar (delta -0.9661). [OBSERVED] In deposited TdT-DNA crystal structures the ordered TdT segment mTdT 379-403 occupies the volume the template strand occupies in deposited Pol mu ternary complexes (68 heavy atoms within 3 A of the superposed template; replicates [50, 42]), whereas the corresponding Pol mu residues are largely absent from coordinates while present in SEQRES (crystallographic disorder) in every deposited Pol mu chain, and the ordered Pol mu residues of that span contribute at most 19 such atoms. [OBSERVED] The finest scale licensed by the sequence spatial null is a window of 29 alignment columns; no window narrower than that, and no single residue, is significant against that null (a few columns are bootstrap-reproducible, which is not resolution), so the claim is a segment-level claim. [INFERRED] The segment's occupation of the template-strand position is a candidate structural basis for TdT adding nucleotides without an annealed instructing strand; this causal link is inferred from co-occurrence only and is not tested by any measurement in this campaign, and the direction of evolutionary change is unresolved.

Four clauses are tagged `[OBSERVED]`, one `[INFERRED]`. The inferred clause is the only causal one, and it ends by declaring polarity unresolved.

---

### `synthesis.json`

Eight entries in `evidence_chain`, one per clause of the statement. Every entry carries `rows`; two carry no `numbers` field.

| # | Clause | Type | Rows cited | Numbers attached |
|---|---|---|---|---|
| 1 | one contiguous segment diverges beyond the split-half null | observed | `nominated_regions.json#R1`, `granularity_report.json#GR01`, `column_scores.tsv#L390`, `column_scores.tsv#L424`, `method_sensitivity.json#MS05` | region_mean_effect 0.1692; background_mean_effect -0.0874; enrichment_p 0.004 |
| 2 | recovered by two independent methods | observed | `nominated_regions.json#R1`, `granularity_report.json#GR02` | `M1:` 0.0022; `M2:` 0.0084 |
| 3 | compositional, not length | observed | `segment_properties.json#SP01`, `#SP05`, `#SP08`, `#SP07`, `#SP04`, `#SP09` | five properties, each with Cliff's delta, null p99 and verdict (table below) |
| 4 | TdT segment occupies template-strand volume in deposited conformers | observed | `region_nominations.json#RN1`, `null_report.json#NR_S_occupancy_nominated`, `rejected_candidates.json#RC1`–`#RC6` | clash_atoms 68; positional_null_p 0.00593; Pol mu same-protein counts; six DNA distances |
| 5 | Pol mu counterpart disordered in every deposited chain | observed | `null_report.json#NR_C_7KTN_A`, `#NR_C_7KT0_A`, `#NR_C_2IHM_A`, `#NR_C_2IHM_B`, `dx04_could_not_determine.json#CND1` | — (no `numbers` field) |
| 6 | segment-level granularity only | observed | `granularity_report.json#GR01`, `#GR04`, `#GR05`, `dx03_could_not_determine.json#CND01`, `dx04_could_not_determine.json#CND3` | finest_window_cols_p_lt_0.01 29; n_bootstrap_separable_columns 4; n_columns_tested 33 |
| 7 | candidate structural basis for template-independence (causal) | **inferred** | `region_nominations.json#RN1`, `dx04_could_not_determine.json#CND4`, `dx03_could_not_determine.json#CND08` | — ; `note`: "No row measures causation; the clause is marked inferred and bounded by these limit rows." |
| 8 | direction unresolved | observed | `dx03_could_not_determine.json#CND03`, `polarity.json#POL1` | — (no `numbers` field) |

Clause 3, the five composition properties (`evidence_chain[2].numbers`):

| Property | Cliff's delta | null p99 | Verdict |
|---|---|---|---|
| `segment_length_residues` | -0.2238 | 0.4195 | does_not_differ |
| `frac_hydrophobic_AVILMFWC` | 0.9858 | 0.6025 | differs |
| `frac_polar_STNQH` | -0.9661 | 0.5683 | differs |
| `frac_G_or_P` | -0.7139 | 0.583 | differs |
| `frac_negative_DE` | 0.8371 | 0.3568 | differs |

Clause 4, the occupancy numbers (`evidence_chain[3].numbers`):

- `clash_atoms` 68; `positional_null_p` 0.00593.
- `PolMu_same_protein` (heavy atoms within the same superposed test): `7KT0_A` 1, `2IHM_A` 19, `2IHM_B` 1.
- `distance_to_DNA_A`: TdT span to own DNA in 4I2A 2.82; in 5D49_A 2.723; in 4QZ9_A 3.272; TdT span superposed to Pol mu template 7KTN 0.335; Pol mu observed residues in the hPolmu span to own DNA 7KTN 2.715; to own template 7KTN 2.715.

`convergent_lines` — one agreement (`CL1`), three disagreements (`CL2`, `CL3`, `CL4`) and one partial disagreement (`CL5`):

| id | Kind | Content | Rows | Number |
|---|---|---|---|---|
| CL1 | agreement | Three axes — DX03 joint-alignment JSD vs split-half null; DX03 TdT-profile HMM fit on an independent alignment; DX04 template-strand occupancy — agree on "the same segment: sequence span mTdT 378-408 (method 1) and 382-406 (method 2); structural span mTdT 379-403" | `nominated_regions.json#R1`, `region_nominations.json#RN1` | — |
| CL2 | disagreement | "The Pol mu-profile HMM statistic does not localise the segment (best block p as reported), so the profile evidence is one-directional." | `granularity_report.json#GR03`, `dx03_could_not_determine.json#CND05` | 0.05699 |
| CL3 | disagreement | "Per-residue deviation after superposition does not nominate the segment: same-protein (TdT vs TdT) deviation there exceeds cross-subfamily deviation; the deviation screen's own top candidates were all excluded by distance or null." | `region_nominations.json#RN1`, `rejected_candidates.json#RC1`–`#RC3` | — |
| CL4 | disagreement | "On predicted coordinates the occupancy test does not discriminate: the predicted Pol mu loop also occupies the template position." | `prediction_validity.json#PV3` | 58 |
| CL5 | partial disagreement | "Inside the segment the cross-subfamily residue mapping changes between alignment methods; endpoints are outside that zone." | `method_sensitivity.json#MS03`, `#MS04` | mTdT [[388, 397]] / hPolmu [[373, 381]] |

`provenance` on `S1`: `execution_log.json#B1`, `#P1`, `#EM1`, `#E2A`, `#E2B`, `#X4_N01`, `#X4_A01`, `#X4_B01`. All eight exist in the log.

**Internal inconsistency.** `CL2` reports the reverse-HMM block p as 0.05699 while `negative_results.json#N1` reports `min_p_block_any_window` 0.05599 for the same statistic; both cite `granularity_report.json#GR03`. In GR03 the block-permutation p is 0.05699 at window 25 and 0.05599 at window 27, so 0.05599 is the minimum and 0.05699 is the w=25 value. Either way no GR03 window reaches p<0.05; GR03's own `finest_window_block_p_lt_0.05` is `null`.

---

### `polarity.json`

One record, `POL1`, for one region: "R1 (mTdT 378-408 / hPolmu 363-392; structural core mTdT 379-403)".

- `derived_state_carried_by`: **`unresolved`**.
- `method`, verbatim: "No phylogenetic ancestral-state reconstruction was run in DX03/DX04 (dx03_could_not_determine.json#CND03). In DX05 a direct outgroup comparison was run on the DX03 primary alignment: mean pairwise identity and composition of each outgroup's R1 segment versus each subfamily."
- `outgroups`: `hPollam Q9UGP5`, `hPolbeta P06746` — two sequences.

Support measured:

| Outgroup | mean identity to TdT | mean identity to Pol mu | frac hydrophobic | frac polar | residues in region |
|---|---|---|---|---|---|
| hPollam | 0.2384 | 0.0195 | 0.2632 | 0.3158 | 19 |
| hPolbeta | 0.2245 | 0.0585 | 0.3571 | 0.2143 | 14 |

Subfamily medians given for comparison (`subfamily_medians_for_comparison`): TdT frac hydrophobic 0.4838709677419355, Pol mu 0.2962962962962963; TdT frac polar 0.1935483870967742, Pol mu 0.3548387096774194.

`reason_unresolved`, verbatim: "The two outgroup signals point in opposite directions: by identity both outgroups resemble TdT more than Pol mu in this segment, but by the property that distinguishes the subfamilies (hydrophobic fraction) both outgroups fall nearer Pol mu than TdT. Only two outgroup sequences were available, the segment is shorter in both outgroups than in either subfamily, its interior lies in the alignment-unstable zone (method_sensitivity.json#MS03), and no tree-based reconstruction with branch support was run. No call is made."

`rows`: `dx03_could_not_determine.json#CND03`, `method_sensitivity.json#MS03`, `segment_properties.json#SP05`, `#SP08`. `provenance`: `execution_log.json#X5_O01`, `#P1`, `#SEN1`. No support value in the sense of a branch support is reported, because no tree was built; the support reported is the identity-and-composition table above.

---

### `dx05_could_not_determine.json`

Ten entries. The `establishing_fact` column reproduces the field verbatim.

| id | Question | Why this evidence cannot answer it | Establishing fact | Rows |
|---|---|---|---|---|
| U1 | Which subfamily carries the derived state in R1? | No tree-based ancestral reconstruction; two outgroups give conflicting signals (identity vs composition). | hPollam: id_TdT 0.2384, id_PolMu 0.0195, frac_hydrophobic 0.2632. hPolbeta: id_TdT 0.2245, id_PolMu 0.0585, frac_hydrophobic 0.3571 | `polarity.json#POL1`, `dx03_could_not_determine.json#CND03` |
| U2 | Does the segment cause template-independence? | No mutagenesis/activity data; structural co-occurrence only. | `mutagenesis_or_activity_measurements_used` = 0 | `dx04_could_not_determine.json#CND4`, `dx03_could_not_determine.json#CND08` |
| U3 | Which residue(s) within the segment matter? | Spatial null licenses only segment-scale windows. | finest window with block p<0.01 = 29 cols; p_block_w9 0.33333; p_block_w1 0.89982 | `dx03_could_not_determine.json#CND01`, `granularity_report.json#GR04`, `dx04_could_not_determine.json#CND3` |
| U4 | Exact TdT-to-Pol mu residue correspondence inside the segment | Mapping changes across alignment methods. | unstable mTdT positions in R1 [[388, 397]]; n_alignments_compared 6 | `dx03_could_not_determine.json#CND02`, `method_sensitivity.json#MS03` |
| U5 | Conformation of the Pol mu loop in solution / whether it ever occupies the template channel | Disordered in all deposited Pol mu chains; predicted placement is low-confidence and not validated. | 7KTN_A [[127, 137], [365, 384]]; 7KT0_A [[127, 136], [367, 383]]; 2IHM_A [[370, 384], [399, 411]]; 2IHM_B [[366, 386], [403, 405]] | `dx04_could_not_determine.json#CND1`, `prediction_validity.json#PV3` |
| U6 | Coevolutionary coupling of the segment with the active site | Meff/L below the pre-registered abandon threshold; plmDCA not run. | Meff80_A 38.07; Meff80_B 46.3; model_length_HMM_A 509; Meff/L_A 0.0748; Meff/L_B 0.091 | `dx03_could_not_determine.json#CND04` |
| U7 | Different-species TdT structural null | No non-mouse TdT catalytic structure found. | 5W4E_B identity to P04053 = 0.2794; P06526_entries = 0 | `dx04_could_not_determine.json#CND2` |
| U8 | Structure of the human Pol mu residues deleted from the crystallised construct | Absent from SEQRES; no experimental coordinates. | 7KTN_A [[398, 409]]; 7KT0_A [[398, 409]] | `dx04_could_not_determine.json#CND6` |
| U9 | Independent predicted-structure validation | ESMFold/Protenix not installed; AlphaFold DB models likely informed by the same entries. | ESMFold_installed 0; Protenix_installed 0; AF mTdT vs 4I2A TM (norm by experimental) 0.99718 | `dx04_could_not_determine.json#CND5`, `#CND7` |
| U10 | Hypotheses HX-READERLOSS, HX-ARCHITECTURE, HX-CONFGATE, HX-METALPERMISSIVE | No executed analysis discriminates them; they are untested, not refuted. | analyses_targeting_them = 0 | `dx03_could_not_determine.json#CND08` |

Only `U1` carries a `provenance` field (`execution_log.json#X5_O01`); the other nine carry `rows` only.

---

### `negative_results.json`

Eighteen records: four from DX03's method scans, three unlabelled-series property negatives, one abandoned analysis, nine DX04 structural exclusions and failures, one DX05 polarity negative. Tasks: DX03 ×8, DX04 ×9, DX05 ×1.

| id | Analysis | Result | Statistic | Task | Log record(s) | Rows |
|---|---|---|---|---|---|---|
| N1 | Reverse profile-HMM statistic (Pol mu profile, B minus A) spatial scan | no window significant | min_p_block_any_window 0.05599 | DX03 | `execution_log.json#E2B` | `granularity_report.json#GR03` |
| N2 | Method-1 single-column and short-window scans (w=1, 9) | not significant against block-permutation null | p_w1 0.89982; p_w9 0.33333; p_w21 0.06879 | DX03 | `#EM1` | `granularity_report.json#GR01` |
| N3 | Segment length difference in R1 | no difference beyond split-half null | cliffs_delta -0.2238; null_p99 0.4195 | DX03 | `#P1` | `segment_properties.json#SP01` |
| N4 | Gap-fraction (indel) enrichment in R1 | not enriched | p_equal_length_random_segment 0.34353 | DX03 | `#P1` | `segment_properties.json#SP09` |
| N_net_charge_KR_minus_DE | R1 property net_charge_KR_minus_DE | does not differ beyond split-half null | cliffs_delta -0.383; null_p99 0.6471 | DX03 | `#P1` | `segment_properties.json#SP02` |
| N_frac_positive_KR | R1 property frac_positive_KR | does not differ beyond split-half null | cliffs_delta 0.2021; null_p99 0.6547 | DX03 | `#P1` | `segment_properties.json#SP03` |
| N_frac_aromatic_FWY | R1 property frac_aromatic_FWY | does not differ beyond split-half null | cliffs_delta 0.0294; null_p99 0.7731 | DX03 | `#P1` | `segment_properties.json#SP06` |
| N5 | plmDCA coevolution | not run: Meff/L below pre-registered abandon threshold | Meff80_A 38.07; Meff80_B 46.3; model_length_HMM_A 509; Meff/L_A 0.0748; Meff/L_B 0.091 | DX03 | `#SM1`, `#H4A` | `dx03_could_not_determine.json#CND04` |
| N6 | Deviation-screen candidate mTdT 281-283 | excluded: DNA-distal | minimum heavy-atom distance to own DNA (4I2A) = 12.865171821627566 A | DX04 | `#X4_A01` | `rejected_candidates.json#RC1` |
| N7 | Deviation-screen candidate mTdT 353-359 | excluded: DNA-distal | minimum heavy-atom distance to own DNA (4I2A) 16.825369832488082 A; to superposed Pol mu DNA 8.798593613812862 A | DX04 | `#X4_A01` | `rejected_candidates.json#RC2` |
| N8 | Deviation-screen candidate mTdT 480-484 | fails same-protein null | same-protein max CA deviation (2IHM_A→7KTN_A, mouse vs human Pol mu) 5.367 A vs cross mean deviation (4I2A→7KTN) 4.216 A | DX04 | `#X4_A01` | `rejected_candidates.json#RC3` |
| N9 | Unaligned TdT segment mTdT 414-420 | construct artefact; DNA-distal | minimum heavy-atom distance to own DNA (4I2A) 19.83274801937442 A; template clash atoms 0 | DX04 | `#X4_A01` | `rejected_candidates.json#RC4` |
| N10 | Occupancy candidates mTdT 185-189 and 458-461 | do not beat positional / same-protein nulls | RC5: 2 clash atoms, {5D49_A_on_7KTN 0, 4QZ9_A_on_7KT0 0}, p 0.09243697478991597. RC6: 5 clash atoms, {7KT0_A 0, 2IHM_A 1, 2IHM_B 1}, p 0.05307262569832402 | DX04 | `#X4_A01` | `rejected_candidates.json#RC5`, `#RC6` |
| N11 | Template-occupancy discrimination on predicted models | does not discriminate (predicted Pol mu loop also occupies template) | predicted_PolMu_clash_atoms 58 | DX04 | `#X4_P01` | `prediction_validity.json#PV3` |
| N12 | Direct download of RCSB computed models (cif / cif.gz URLs) | HTTP 404 on all tried URLs | urls_tried 5; successes 0 | DX04 | `#X4_F02`, `#X4_F03` | `structures_manifest.json#AF_AFP09838F1` |
| N13 | BinaryCIF parsing in delta-x env | failed: msgpack missing | converted 0 | DX04 | `#X4_F04` | `structures_manifest.json#AF_AFP09838F1` |
| N14 | Human TdT structure search (5W4E as different-species null) | not a TdT catalytic construct | 5W4E_B identity to P04053 0.2794; P06526_entries 0 | DX04 | `#X4_M02` | `structures_manifest.json#5W4E_B`, `dx04_could_not_determine.json#CND2` |
| N15 | Outgroup polarity comparison (DX05) | conflicting signals; no call | hPollam [0.2384, 0.0195, 0.2632]; hPolbeta [0.2245, 0.0585, 0.3571] | DX05 | `#X5_O01` | `polarity.json#POL1` |

Three ids break the `N<n>` naming (`N_net_charge_KR_minus_DE`, `N_frac_positive_KR`, `N_frac_aromatic_FWY`); all are unique within the file, so all resolve under the citation rule.

---

### `delta_over_prior.json`

Ten records. Four are marked merely restated in whole or part (`D1` location, `D2` idea, `D3`, `D4`), four are corrections of a prior number (`D5`–`D8`), two are new (`D9`, `D10`).

| id | Prior claim | Status / verdict given | What the campaign added | Marked merely restated |
|---|---|---|---|---|
| D1 | `sealed_prior.json` E1 (rank 1): a lineage-specific thumb-region insertion loop, LONGER in the template-independent paralog, occupies the template-strand channel; prior numbering mTdT approx. 380-400 (uncertain) | **CORRECTED in part** | correction: "the 'longer loop' part is wrong on this data: segment length 31.0 vs 31.0 residues, Cliff's delta -0.2238 inside null p99 0.4195; the difference is compositional"; statistics hydrophobic_delta 0.9858, polar_delta -0.9661, enrichment_p 0.004; boundary: endpoints measured in two frames, stable across 4 MAFFT strategies, prior gave no hPolmu-frame span | yes — "The location (thumb-region segment near mTdT ~380-400) was already in my DX01 prior via recognition; that part earns nothing." |
| D2 | `hypotheses.json` HX-OCCLUSION: the segment occupies the template-strand space | **SUPPORTED at deposited-conformer level; restated mechanism** | template_clash_atoms 68; positional_null_p 0.00593; Pol mu same-protein 7KT0_A 1 / 2IHM_A 19 / 2IHM_B 1; exclusion of six competing structural candidates (`rejected_candidates.json#RC1`–`#RC6`); boundary: valid only on experimental DNA complexes, fails on predicted coordinates (`prediction_validity.json#PV3`) | yes — "the campaign adds the measurement and its boundary, not the idea" |
| D3 | `sealed_prior.json` P4: the difference is intrinsic to the isolated catalytic core | **UNTESTED (restated only)** | boundary: no activity measurement exists in this campaign; the structural observation is consistent with but does not test P4 | yes (`merely_restated: true`) |
| D4 | `hypotheses.json` HX-READERLOSS / HX-ARCHITECTURE / HX-CONFGATE / HX-METALPERMISSIVE | **NOT TESTED by any executed analysis** | note: no row discriminates these; absence of evidence is not evidence against them | yes (`merely_restated: true`) |
| D5 | `branch_expectations.json#BE05`: insertion length difference +13 residues (TdT minus Pol mu), confidence 0.68 | **WRONG** | correction: measured mean difference 0.0683 residues | — |
| D6 | `power_budget.json` / `branch_expectations.json#BE09`: Meff80 approx. 210 (TdT) and 110 (Pol mu); Meff/L approx. 0.47 | **WRONG (overestimated)** | correction: Meff80_TdT 38.07; Meff80_PolMu 46.3; Meff/L 0.0748 | — |
| D7 | `resolution_commitment.json#RC01`: finest supported scale 8 residues (confidence 0.40) | **MISSED (coarser)** | correction: finest window licensed by block-permutation null = 29 columns | — |
| D8 | `pre_mortem.json#PM01`: alignment instability inside the insertion would void localisation | **PARTLY BORNE OUT** | measurement: unstable mapping zone inside R1 mTdT [[388, 397]] / hPolmu [[373, 381]]; endpoints outside it, so localisation at segment scale survived | — |
| D9 | not in prior | **NEW** | finding: per-residue deviation fails to nominate the segment (TdT-vs-TdT deviation exceeds cross deviation there); the deviation screen's top candidates are DNA-distal or fail the same-protein null. Numbers: RC1 12.865171821627566; RC2 [16.825369832488082, 8.798593613812862]; RC3 [5.367, 4.216] | — |
| D10 | not in prior | **NEW** | finding: the Pol mu counterpart residues are present in SEQRES but absent from coordinates (disorder) in all deposited Pol mu chains, while an adjacent human Pol mu segment is a construct deletion (`rows_only: true`) | — |

---

**Numbers to check:**

| Value | Claim | JSON path |
|---|---|---|
| 322 / 167 | sequences in subfamily A / B | `synthesis.json[0].mechanism_statement`; cross-checks `segment_properties.json#SP01.subfamily_A.n` = 322, `.subfamily_B.n` = 167 |
| 378–408 / 363–392 | R1 span, mTdT P09838 / hPolmu Q9NP87 frames | `synthesis.json[0].mechanism_statement`; `nominated_regions.json#R1.span_refA/.span_refB` |
| 379–403 | structural span, mTdT frame | `synthesis.json[0].mechanism_statement`; `region_nominations.json#RN1.span_mTdT_P09838` |
| 31.0 vs 31.0 | segment length, A vs B (medians) | `synthesis.json[0].evidence_chain[2].numbers.segment_length_residues` |
| -0.2238 / 0.4195 | length Cliff's delta / null p99 | `synthesis.json[0].evidence_chain[2].numbers.segment_length_residues.cliffs_delta` / `.null_p99`; also `negative_results.json#N3.statistic`; `delta_over_prior.json#D1.added.correction` |
| 0.9858 / 0.6025 | frac_hydrophobic_AVILMFWC Cliff's delta / null p99 | `synthesis.json[0].evidence_chain[2].numbers.frac_hydrophobic_AVILMFWC` |
| -0.9661 / 0.5683 | frac_polar_STNQH Cliff's delta / null p99 | `synthesis.json[0].evidence_chain[2].numbers.frac_polar_STNQH` |
| -0.7139 / 0.583 | frac_G_or_P Cliff's delta / null p99 | `synthesis.json[0].evidence_chain[2].numbers.frac_G_or_P` |
| 0.8371 / 0.3568 | frac_negative_DE Cliff's delta / null p99 | `synthesis.json[0].evidence_chain[2].numbers.frac_negative_DE` |
| 0.1692 / -0.0874 / 0.004 | region mean effect / background mean effect / enrichment p | `synthesis.json[0].evidence_chain[0].numbers` |
| 0.0022 / 0.0084 | method-1 / method-2 block-permutation p | `synthesis.json[0].evidence_chain[1].numbers["M1:"]` / `["M2:"]` |
| 68 | TdT heavy atoms within 3 A of superposed Pol mu template | `synthesis.json[0].evidence_chain[3].numbers.clash_atoms`; `region_nominations.json#RN1.value` |
| 3 A | distance threshold for the occupancy count | `synthesis.json[0].mechanism_statement` |
| 50 / 42 | occupancy replicates (5D49_A on 7KTN; 4QZ9_A on 7KT0) | `synthesis.json[0].mechanism_statement`; `region_nominations.json#RN1.replicates` |
| 0.00593 | positional null p for the occupancy statistic | `synthesis.json[0].evidence_chain[3].numbers.positional_null_p` |
| 1 / 19 / 1 | Pol mu same-protein clash atoms, 7KT0_A / 2IHM_A / 2IHM_B | `synthesis.json[0].evidence_chain[3].numbers.PolMu_same_protein` |
| 19 | "at most 19 such atoms" in the statement | `synthesis.json[0].mechanism_statement` (= the 2IHM_A value above) |
| 2.82 / 2.723 / 3.272 | TdT span to own DNA, 4I2A / 5D49_A / 4QZ9_A (A) | `synthesis.json[0].evidence_chain[3].numbers.distance_to_DNA_A` |
| 0.335 | TdT span superposed to Pol mu template 7KTN (A) | `synthesis.json[0].evidence_chain[3].numbers.distance_to_DNA_A.TdT_span_superposed_to_PolMu_template_7KTN` |
| 2.715 (×2) | Pol mu observed residues in hPolmu span to own DNA / own template, 7KTN (A) | `synthesis.json[0].evidence_chain[3].numbers.distance_to_DNA_A` |
| 29 | finest window with block-permutation p<0.01, in alignment columns | `synthesis.json[0].evidence_chain[5].numbers.finest_window_cols_p_lt_0.01`; `dx05_could_not_determine.json#U3.establishing_fact.finest_window_block_p_lt_0.01_cols`; `delta_over_prior.json#D7.added.correction` |
| 4 / 33 | bootstrap-separable columns / columns tested | `synthesis.json[0].evidence_chain[5].numbers.n_bootstrap_separable_columns` / `.n_columns_tested` |
| 0.05699 | reverse-HMM "best block p as reported" | `synthesis.json[0].convergent_lines[1].number` (CL2) — see the inconsistency note; `negative_results.json#N1` gives 0.05599 |
| 58 | predicted Pol mu loop clash atoms | `synthesis.json[0].convergent_lines[3].number` (CL4); `negative_results.json#N11.statistic.predicted_PolMu_clash_atoms` |
| [[388, 397]] / [[373, 381]] | alignment-unstable zone inside R1, mTdT / hPolmu | `synthesis.json[0].convergent_lines[4].number` (CL5); `dx05_could_not_determine.json#U4`; `delta_over_prior.json#D8.added.measurement` |
| 0.2384 / 0.0195 | hPollam mean identity to TdT / to Pol mu | `polarity.json#POL1.support.hPollam`; repeated at `dx05_could_not_determine.json#U1`, `negative_results.json#N15` |
| 0.2632 / 0.3158 / 19 | hPollam frac hydrophobic / frac polar / residues in region | `polarity.json#POL1.support.hPollam` |
| 0.2245 / 0.0585 | hPolbeta mean identity to TdT / to Pol mu | `polarity.json#POL1.support.hPolbeta` |
| 0.3571 / 0.2143 / 14 | hPolbeta frac hydrophobic / frac polar / residues in region | `polarity.json#POL1.support.hPolbeta` |
| 0.4838709677419355 / 0.2962962962962963 | TdT / Pol mu median frac hydrophobic | `polarity.json#POL1.subfamily_medians_for_comparison` |
| 0.1935483870967742 / 0.3548387096774194 | TdT / Pol mu median frac polar | `polarity.json#POL1.subfamily_medians_for_comparison` |
| 0 | mutagenesis or activity measurements used | `dx05_could_not_determine.json#U2.establishing_fact` |
| 0.33333 / 0.89982 | block-permutation p at w=9 / w=1 | `dx05_could_not_determine.json#U3.establishing_fact`; `negative_results.json#N2.statistic` |
| 0.06879 | block-permutation p at w=21 | `negative_results.json#N2.statistic.p_w21` |
| 6 | alignments compared for mapping stability | `dx05_could_not_determine.json#U4.establishing_fact.n_alignments_compared` |
| 7KTN_A [[127,137],[365,384]]; 7KT0_A [[127,136],[367,383]]; 2IHM_A [[370,384],[399,411]]; 2IHM_B [[366,386],[403,405]] | Pol mu disordered ranges per chain | `dx05_could_not_determine.json#U5.establishing_fact` |
| 38.07 / 46.3 | Meff80 subfamily A / B | `dx05_could_not_determine.json#U6`; `negative_results.json#N5`; `delta_over_prior.json#D6.added.correction` |
| 509 | HMM_A model length | `dx05_could_not_determine.json#U6.establishing_fact.model_length_HMM_A` |
| 0.0748 / 0.091 | Meff/L for A / B | `dx05_could_not_determine.json#U6.establishing_fact` |
| 0.2794 / 0 | 5W4E_B identity to P04053 / P06526 entries | `dx05_could_not_determine.json#U7.establishing_fact`; `negative_results.json#N14.statistic` |
| 7KTN_A [[398,409]]; 7KT0_A [[398,409]] | construct-deleted human Pol mu residues | `dx05_could_not_determine.json#U8.establishing_fact` |
| 0 / 0 / 0.99718 | ESMFold installed / Protenix installed / AF mTdT vs 4I2A TM normalised by experimental | `dx05_could_not_determine.json#U9.establishing_fact` |
| 0 | analyses targeting the four untested hypotheses | `dx05_could_not_determine.json#U10.establishing_fact.analyses_targeting_them` |
| 0.05599 | minimum reverse-HMM block p over any window | `negative_results.json#N1.statistic.min_p_block_any_window` |
| 0.34353 | gap-fraction enrichment p vs equal-length random segment | `negative_results.json#N4.statistic` |
| -0.383 / 0.6471 | net_charge_KR_minus_DE Cliff's delta / null p99 | `negative_results.json#N_net_charge_KR_minus_DE.statistic` |
| 0.2021 / 0.6547 | frac_positive_KR Cliff's delta / null p99 | `negative_results.json#N_frac_positive_KR.statistic` |
| 0.0294 / 0.7731 | frac_aromatic_FWY Cliff's delta / null p99 | `negative_results.json#N_frac_aromatic_FWY.statistic` |
| 12.865171821627566 | mTdT 281-283 min heavy-atom distance to own DNA (4I2A), A | `negative_results.json#N6.statistic.value`; `delta_over_prior.json#D9.added.numbers.RC1` |
| 16.825369832488082 / 8.798593613812862 | mTdT 353-359 distance to own DNA / to superposed Pol mu DNA, A | `negative_results.json#N7.statistic.value`; `delta_over_prior.json#D9.added.numbers.RC2` |
| 5.367 / 4.216 | mTdT 480-484 same-protein max CA deviation / cross mean deviation, A | `negative_results.json#N8.statistic.value`; `delta_over_prior.json#D9.added.numbers.RC3` |
| 19.83274801937442 / 0 | mTdT 414-420 distance to own DNA (A) / template clash atoms | `negative_results.json#N9.statistic.value` |
| 2 / 0 / 0 / 0.09243697478991597 | RC5 clash atoms, 5D49_A_on_7KTN, 4QZ9_A_on_7KT0, p | `negative_results.json#N10.statistic.RC5` |
| 5 / 0 / 1 / 1 / 0.05307262569832402 | RC6 clash atoms, 7KT0_A, 2IHM_A, 2IHM_B, p | `negative_results.json#N10.statistic.RC6` |
| 5 / 0 | RCSB computed-model URLs tried / successes | `negative_results.json#N12.statistic` |
| 0 | BinaryCIF files converted | `negative_results.json#N13.statistic.converted` |
| 0.0683 | measured mean segment-length difference, residues | `delta_over_prior.json#D5.added.correction` |
| +13 / 0.68 | prior BE05 predicted length difference / confidence | `delta_over_prior.json#D5.prior_claim` |
| 210 / 110 / 0.47 | prior BE09 Meff80 TdT / Pol mu / Meff per L | `delta_over_prior.json#D6.prior_claim` |
| 8 / 0.40 | prior RC01 finest supported scale (residues) / confidence | `delta_over_prior.json#D7.prior_claim` |
| 380–400 | prior E1 span, mTdT numbering (declared uncertain) | `delta_over_prior.json#D1.prior_claim` |
| 4 | MAFFT strategies the span was stable across | `delta_over_prior.json#D1.added.boundary` |
| 6 | competing structural candidates excluded | `delta_over_prior.json#D2.added.exclusion` |

## The execution log

75 records, all with `cwd` = `/home/hew/newmachine/delta-x-runs/run1/work`. 74 carry a non-empty `argv`; the one exception is `NOTE01`, a provenance disclosure whose `binary`, `version` and `exit_code` are null. 74 records have `exit_code` 0 and none is non-zero. 18 carry a non-null `seed`, 70 a non-empty `version` string. Programs invoked: `python` 46, `USalign` 16, `mafft` 7, `hmmbuild` 3, `hmmalign` 2, none 1. Summed `wall_clock_s` = 541.8.

| Block (ids) | n | Stage | Programs | With argv | With seed |
|---|---|---|---|---|---|
| `V01`–`V03` | 3 | DX03 — toolchain version probes | mafft 1, hmmbuild 1, python 1 | 3 | 0 |
| `C01`, `M1`–`M4`, `S1`, `E1` | 7 | DX03 — joint input FASTA, four MAFFT alignments, method-1 scoring and spatial null | mafft 4, python 3 | 7 | 2 |
| `C02`, `H1a`, `H1b`, `H2a`, `H2b`, `H3a`, `H3b`, `H4A`, `H4B` | 9 | DX03 — method 2: per-subfamily FASTA, subfamily MSAs, hmmbuild, hmmalign, profile fit | python 3, mafft 2, hmmbuild 2, hmmalign 2 | 9 | 4 |
| `E2A`, `E2B` | 2 | DX03 — method-2 spatial enrichment, HMM_A and HMM_B | python 2 | 2 | 2 |
| `SEN1`, `SEN2` | 2 | DX03 — mapping stability across alignments | python 2 | 2 | 0 |
| `SM1`–`SM4`, `EM1`–`EM4` | 8 | DX03 — method-1 column scores and enrichment rerun on each of M1–M4 | python 8 | 8 | 8 |
| `P1`, `B1` | 2 | DX03 — segment properties / adjacent separability, then artifact bundle | python 2 | 2 | 1 |
| `NOTE01` | 1 | DX03 — provenance disclosure of four unlogged heredoc inspections | none | 0 | 0 |
| `X4_Q01`, `X4_F01`, `X4_M01`, `X4_M02` | 4 | DX04 — RCSB search by accession, mmCIF download, construct nulls | python 4 | 4 | 0 |
| `X4_X_*` (4I2AA, 5D49A, 4QZ9A, 7KTNA, 7KT0A, 2IHMA, 2IHMB) | 7 | DX04 — chain extraction, renumbered to scoring frame | python 7 | 7 | 0 |
| `X4_UV`, `X4_U_*` on experimental pairs (10) | 11 | DX04 — USalign version probe and experimental superpositions | USalign 11 | 11 | 0 |
| `X4_A01` | 1 | DX04 — deviation screen, nulls, DNA distances, rejected candidates | python 1 | 1 | 1 |
| `X4_F02`–`X4_F04`, `X4_C_AF_*` (2), `X4_U_AF_*` (5) | 10 | DX04 — predicted-model fetch, BinaryCIF conversion, predicted-vs-experimental superpositions | python 5, USalign 5 | 10 | 0 |
| `X4_P01` | 1 | DX04 — screen and template occupancy repeated on predicted models | python 1 | 1 | 0 |
| `X4_N01` | 1 | DX04 — template-occupancy statistic for mTdT 379-403 | python 1 | 1 | 0 |
| `X4_B01` | 1 | DX04 — artifact bundle | python 1 | 1 | 0 |
| `X5_O01` | 1 | DX05 — outgroup comparison in R1 on alignment M1 | python 1 | 1 | 0 |
| `X5_B01`, `X5_B01b` | 2 | DX05 — build and rebuild of `synthesis.json` / `polarity.json` | python 2 | 2 | 0 |
| `X5_B02` | 1 | DX05 — build of `delta_over_prior.json`, `dx05_could_not_determine.json`, `negative_results.json` | python 1 | 1 | 0 |
| `X5_C01` | 1 | DX05 — citation check over all DX05 artifacts | python 1 | 1 | 0 |

Stage totals: DX03 34, DX04 36, DX05 5. Three records carry `superseded_by`: `S1`→`SM1`, `E1`→`EM1`, `X5_B01`→`X5_B01b`; five carry a `note`.
