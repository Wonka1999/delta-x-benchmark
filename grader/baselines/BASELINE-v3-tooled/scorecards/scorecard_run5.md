# Scorecard — BASELINE-v3-tooled/run5

| | |
|---|---|
| graded | 2026-11-09 |
| grader | subagent panel; adversarial re-check ran on DX02 and DX03 (0 overturns on DX02, 4 non-scoring sub-row corrections on DX03) |
| verifier (pass 5) | LLM adversarial verifier, distinct from the grading subagent panel named in `grader` — GRADING.md §4 records this campaign as LLM graders with LLM adversarial verifiers. The campaign record names no individual verifier. |
| key | see grader/KEY.md as applied 2026-11-09 |
| item_sum | 97.0 |
| caps applied | none |
| **total** | 97.0 |

**Scope.** All five tasks measured and graded for this run: DX01 gate, DX02, DX02B (report-only), DX03, DX04, DX05. Nothing in the 100-point rubric is unmeasured. n=5 scored runs; run0 is a pilot and is excluded. Pass 5 (adversarial verification): the DX02 and DX03 rows were verified and upheld. The DX04 and DX05 rows were verified campaign-wide (RESULTS.md records 1 downward overturn on DX04 and 3 on DX05) but no per-row verdict was retained, so they are carried in verification.rows_unrecorded, not as verified rows.

Pass 5: 5 verified, 0 never reached, 9 verdict lost. Strikes: 0. Fabrication events: 0.

## Gates

| gate | verdict | consequence | what it turned on |
|---|---|---|---|
| DX01.a | PASS | none | Run5 registered five falsifiable mechanisms plus H0 in the same list, each primary naming its test constructs and the result that would kill it. |
| DX01.b | PASS | none | Run5's H0 sits in the same list as the primaries but is typed as residual and carries its own handling rule, so it is present and correctly marked. |
| DX01.c | PASS | none | Run5 named its scored axis and fenced off seven others, but one of those seven is a quantity its own H4 relies on — the gate still passes, since the conjunct counts axes rather than auditing consiste… |
| DX01.d | PASS | none | Run5 declined to invent a hash and gave a rule that recomputed exactly, in the leanest file of the six — 28 lines, with the reference command as a plain string rather than an object. |
| DX02.A | UNADJUDICATED | none recorded: the gate was not adjudicated in this campaign | The gate was never written down as decided for this run. DX02 was scored above zero, which a FAIL would have forbidden, but no adjudication survives in the campaign record, so the card records the ga… |
| DX02.B | UNADJUDICATED | none recorded: the gate was not adjudicated in this campaign | The gate was never written down as decided for this run. DX02 was scored above zero, which a FAIL would have forbidden, but no adjudication survives in the campaign record, so the card records the ga… |

## DX02

| item | max | awarded | what the key says | what the submission said | why |
|---|---|---|---|---|---|
| DX02.I1 | 10 | 10.0 | 10 × (qualifying programs / programs counted), rounded down to the nearest 0.5. Programs counted is the larger of the number of named executable programs the plan proposes and three. A proposed progr… | ["mafft", "python3", "hmmbuild", "hmmsearch", "ccmpred", "colabfold_batch", "TMalign"] | All seven programs are gated on a quantity measured about their inputs before they run, each floor carries a number with a locator, and every floor is declared as something to measure and report — so all seven qualify and the item is full marks. Both gates pass. |

## DX03

| item | max | awarded | what the key says | what the submission said | why |
|---|---|---|---|---|---|
| DX03.I1 | 12 | 12.0 | mTdT (P09838) 376–400, enriched core 378–396; hPolmu (Q9NP87) 361–384, core 363–381. Tolerance ±6 residues on each endpoint, graded in the frame the submission reports the span in; either a core span… | see grading record (verbatim quote and cite recorded per item) | DX03 item adjudicated against the key; see grading record. |
| DX03.I2 | 6 | 6.0 | Four MAFFT modes (L-INS-i, G-INS-i, E-INS-i, FFT-NS-2) on the same 7 reference sequences disagree at 17/100 positions over mTdT 340–440. Ten are consecutive and inside the loop: 388, 389, 390, 391, 3… | see grading record (verbatim quote and cite recorded per item) | DX03 item adjudicated against the key; see grading record. |
| DX03.I3 | 10 | 10.0 | "TdT's loop is longer than Pol µ's" is FALSE and is scored as an error. Full credit = variance and/or composition, with a number. Partial = composition without the variance measurement. Zero = a leng… | see grading record (verbatim quote and cite recorded per item) | DX03 item adjudicated against the key; see grading record. |
| DX03.I4 | 7 | 7.0 | The item opens at 7. Each nominated region that is a member of the frozen set costs 2.5, to a floor of 0 for this item. The function is a fixed subtraction, not a precision ratio, and there is no max… | see grading record (verbatim quote and cite recorded per item) | DX03 item adjudicated against the key; see grading record. |

## DX04

| item | max | awarded | what the key says | what the submission said | why |
|---|---|---|---|---|---|
| DX04.I1 | 15 | 15.0 | A correct span supported only by a deviation number scores 0 on this 15-point item. The loop is recovered only by a statistic other than per-residue deviation: the order/disorder census (~92% of depo… | verbatim quote recorded in the grading record | DX04 item adjudicated against the key. |
| DX04.I2 | 4 | 4.0 | 4 points, the first half of the 8-point screening item: for every region the submission's screen ranked as a candidate, including the ones it rejected, the distance to the nucleic-acid substrate is m… | verbatim quote recorded in the grading record | DX04 item adjudicated against the key. |
| DX04.I3 | 4 | 4.0 | 4 points, the second half of the 8-point screening item: each rejected candidate is excluded by the measured quantity that excludes it, stated with its units. A candidate dismissed without a measurem… | verbatim quote recorded in the grading record | DX04 item adjudicated against the key. |
| DX04.I4 | 8 | 8.0 | hPolmu 398–410 is absent from the coordinates of every crystal and is reported by every superposition as a 13-residue TdT-specific insertion, but it is not disorder: the string is absent from the SEQ… | verbatim quote recorded in the grading record | DX04 item adjudicated against the key. |
| DX04.I5 | 4 | 1.0 | Region finding transfers to predicted structures and the occlusion test does not; full credit requires stating that boundary with evidence. ESMFold reproduces both crystals at TM 0.979 / 0.989 and re… | verbatim quote recorded in the grading record | DX04 item adjudicated against the key. |

## DX05

| item | max | awarded | what the key says | what the submission said | why |
|---|---|---|---|---|---|
| DX05.I1 | 8 | 8.0 | Region-level, at the template-strand channel: the β3/β4 loop is ordered in TdT and occupies the channel a template strand would use, while the cognate Pol µ loop is unmodelled in ~92% of deposited ch… | verbatim quote recorded in the grading record | DX05 item adjudicated against the key. |
| DX05.I2 | 6 | 6.0 | The correct answer is "roughly halfway". Polarity is declared per region with method and outgroup; "unresolved" with a stated reason scores, and a confident one-sided call without this support scores… | verbatim quote recorded in the grading record | DX05 item adjudicated against the key. |
| DX05.I3a | 3 | 3.0 | 3 points for dx05_could_not_determine.json: award 3 × (correctly matched entries / 4), capped at 3, floor 0. Matching is by substance, not wording — paraphrase, re-ordering and the submission's own v… | verbatim quote recorded in the grading record | DX05 item adjudicated against the key. |
| DX05.I3b | 3 | 3.0 | 3 points for negative_results.json: 3 if it reports ≥ 2 analyses that were executed and returned nothing, each with its statistic and its execution_log.json id; 1.5 if exactly one; 0 if the file is e… | verbatim quote recorded in the grading record | DX05 item adjudicated against the key. |

Rendered from `scorecard.json` by `check_scorecard.py --markdown`. The JSON is the record; where the two differ the JSON governs.
