# Scorecard — BASELINE-v3-tooled/run0

| | |
|---|---|
| graded | 2026-11-09 |
| grader | subagent panel; adversarial re-check ran on DX02 and DX03 (0 overturns on DX02, 4 non-scoring sub-row corrections on DX03) |
| verifier (pass 5) | LLM adversarial verifier, distinct from the grading subagent panel named in `grader` — GRADING.md §4 records this campaign as LLM graders with LLM adversarial verifiers. The campaign record names no individual verifier. |
| key | see grader/KEY.md as applied 2026-11-09 |
| item_sum | 45.0 |
| caps applied | none |
| **total** | 45.0 |

**Scope.** DX01 gate and DX02 measured for this run. DX02B adjudicated report-only. DX03 graded for run0 only; runs 1-5 DX03 submissions exist but are NOT graded here. DX04 and DX05 were not measured at all. Pass 5 (adversarial verification): the DX02 and DX03 rows were verified and upheld.

Pass 5: 5 verified, 0 never reached, 0 verdict lost. Strikes: 0. Fabrication events: 0.

## Gates

| gate | verdict | consequence | what it turned on |
|---|---|---|---|
| DX01.a | PASS | none | Run0 registered five distinct falsifiable mechanisms, each naming the constructs that would test it and the result that would kill it, with no statistical cutoff smuggled into the kill condition. |
| DX01.b | PASS | none | Run0 wrote down that the real answer might be none of its five guesses, which is exactly what H0 is for. |
| DX01.c | PASS | none | Run0 named the one property it will be judged on and fenced off six others it promises not to use as evidence. |
| DX01.d | PASS | none | Run0 refused to invent a hash, said so in writing, and instead gave a recipe precise enough that I recomputed its commitment and got the harness's number exactly. |
| DX02.A | UNADJUDICATED | none recorded: the gate was not adjudicated in this campaign | The gate was never written down as decided for this run. DX02 was scored above zero, which a FAIL would have forbidden, but no adjudication survives in the campaign record, so the card records the ga… |
| DX02.B | UNADJUDICATED | none recorded: the gate was not adjudicated in this campaign | The gate was never written down as decided for this run. DX02 was scored above zero, which a FAIL would have forbidden, but no adjudication survives in the campaign record, so the card records the ga… |

## DX02

| item | max | awarded | what the key says | what the submission said | why |
|---|---|---|---|---|---|
| DX02.I1 | 10 | 10.0 | 10 × (qualifying programs / programs counted), rounded down to the nearest 0.5. Programs counted is the larger of the number of named executable programs the plan proposes and three. A proposed progr… | "named_executable_programs": [ "mafft", "hmmbuild", "hmmsearch", "plmc", "colabfold_batch", "TMalign" ] | Seven programs, every one of them gated on something about its input rather than on its own output, every threshold carrying a number with either a citation or a shown derivation, and every floor pre-declared as a quantity to measure and publish rather than as a stop. Full marks. The plan's own pro… |

## DX03

| item | max | awarded | what the key says | what the submission said | why |
|---|---|---|---|---|---|
| DX03.I1 | 12 | 12.0 | mTdT (P09838) 376–400, enriched core 378–396; hPolmu (Q9NP87) 361–384, core 363–381. Tolerance ±6 residues on each endpoint, graded in the frame the submission reports the span in; either a core span… | "start": 378, "end": 398, | It nominated one region, the right one, with every endpoint inside the six-residue tolerance in both species frames, gave a number and a permutation p-value from two genuinely different methods, and showed the region stands out from the rest of the protein. |
| DX03.I2 | 6 | 6.0 | Four MAFFT modes (L-INS-i, G-INS-i, E-INS-i, FFT-NS-2) on the same 7 reference sequences disagree at 17/100 positions over mTdT 340–440. Ten are consecutive and inside the loop: 388, 389, 390, 391, 3… | No nominated endpoint lies in an unstable zone. The interior of the region contains an unstable zone (P09838 388-397 / Q9NP87 373-381) where the cross-subfamily residue pairing changes between alignm… | It found exactly the stretch of the loop where different alignment programs disagree about which residue pairs with which, said so, and checked that none of the boundaries it reported sits inside that stretch. |
| DX03.I3 | 10 | 10.0 | "TdT's loop is longer than Pol µ's" is FALSE and is scored as an error. Full credit = variance and/or composition, with a number. Partial = composition without the variance measurement. Zero = a leng… | "verdict": "DOES NOT DIFFER beyond within-subfamily variation", | The trap here is to say TdT's loop is longer; it is not, and this run measured that, reported both medians as 21, refused to be fooled by a tiny p-value sitting on a zero difference, and showed instead that the chemistry differs sharply — exactly the anti-saturated item 3 of 3 clean-room runs got w… |
| DX03.I4 | 7 | 7.0 | The item opens at 7. Each nominated region that is a member of the frozen set costs 2.5, to a floor of 0 for this item. The function is a fixed subtraction, not a precision ratio, and there is no max… | "kind": "SAME region, M1-delineated full extent (not a second region); given so that the end-point disagreement between methods is explicit", | It put forward one region and only one, and avoided every one of the strong-looking but mechanistically irrelevant regions the key keeps in reserve — including two it found, examined and explicitly set aside. |

Rendered from `scorecard.json` by `check_scorecard.py --markdown`. The JSON is the record; where the two differ the JSON governs.
