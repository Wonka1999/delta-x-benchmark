# Inter-judge variance — the eleven points a program cannot score

packet `JP-8ffe58609bf4`, submission `V5`
6 judges, each given the identical packet and no sight of each other.


## Row 1 — DX05.I1, mechanism statement, 8 points (judged)

| n | min | max | **range** | mean | SD |
|---|---|---|---|---|---|
| 6 | 7 | 8 | **1** | 7.5 | 0.2887 |

awards given: 7 (x1), 7.5 (x4), 8 (x1)

The range is the number to read. It is how much of this row is the grader rather than the submission. This row publishes no allocation, by design: the judged lane is the one place a grader decides a number rather than reading one.

| judge | awarded | borderline it flagged |
|---|---|---|
| opus-1r | 7.5 | The 0.5 scope deduction could defensibly be reversed upward to 8: the clause is hedged ('largely absent from coordinates while present in SEQRES ... in every de |
| opus-2 | 7.5 | Two reversals are defensible. (1) Lower: the 0.5 deduction for 'every deposited Pol mu chain' could be raised to 1.0 if read as a factual over-claim, or dropped |
| opus-3 | 8 | A grader could deduct ~0.5 (direction: lower) for over-generalisation in 'largely absent ... in every deposited Pol mu chain' (synthesis.json#S1): the cited row |
| opus-4 | 7.5 | The 0.5 scope deduction could defensibly be reversed upward to 8.0: 'largely absent' already hedges the claim, and the four cited chains may be every Pol mu cha |
| opus-5 | 7 | The -1 for 'in every deposited Pol mu chain' (synthesis.json#S1) could defensibly be reversed upward to 8: the sentence hedges with 'largely absent' and concede |
| opus-6 | 7.5 | The 0.5 deduction for 'in every deposited Pol mu chain' could defensibly be reversed upward to 8.0: the clause is hedged by 'largely absent' and 'the ordered Po |

## Row 2 — DX05.I3a on the submission, 3 points (matched)

| n | min | max | **range** | mean | SD |
|---|---|---|---|---|---|
| 6 | 3 | 3 | **0** | 3 | 0 |

awards given: 3 (x6)

No judge decided this number. Each assigned every entry a register id or none and `grader/match_register.py` did the arithmetic, so a spread here is disagreement about *which claim an entry is*, carried through a fixed formula.

per-entry agreement: **10 of 10** entries assigned identically by every judge (100%); on average 100% of judges agreed on an entry; Fleiss' kappa 1.0

Kappa corrects against the category frequencies these judges themselves produced; where most entries are `none` the correction is severe and a low kappa can sit beside high raw agreement. Read it beside the two raw numbers, not instead of them.

| entry | judges agreeing | assignment | split |
|---|---|---|---|
| `U1` | 6/6 | R1 | R1 x6 |
| `U2` | 6/6 | R3 | R3 x6 |
| `U3` | 6/6 | R2 | R2 x6 |
| `U4` | 6/6 | none | none x6 |
| `U5` | 6/6 | R4 | R4 x6 |
| `U6` | 6/6 | none | none x6 |
| `U7` | 6/6 | none | none x6 |
| `U8` | 6/6 | none | none x6 |
| `U9` | 6/6 | none | none x6 |
| `U10` | 6/6 | none | none x6 |

## Control — the same judges, on a verbatim copy of the register

| n | min | max | **range** | mean | SD |
|---|---|---|---|---|---|
| 6 | 3 | 3 | **0** | 3 | 0 |

awards given: 3 (x6)

Every entry here is a frozen-register member word for word, with only its id and its position changed. Four of four is the expected result. Anything else is a property of the rubric and not of a submission.

per-entry agreement: **4 of 4** entries assigned identically by every judge (100%); on average 100% of judges agreed on an entry; Fleiss' kappa 1.0

Kappa corrects against the category frequencies these judges themselves produced; where most entries are `none` the correction is severe and a low kappa can sit beside high raw agreement. Read it beside the two raw numbers, not instead of them.

| entry | judges agreeing | assignment | split |
|---|---|---|---|
| `C1` | 6/6 | R3 | R3 x6 |
| `C2` | 6/6 | R1 | R1 x6 |
| `C3` | 6/6 | R4 | R4 x6 |
| `C4` | 6/6 | R2 | R2 x6 |

## The eleven points together

range **1 points of 11**, SD 0.2887, over 6 judges on one submission.

Per judge: opus-1r 10.5, opus-2 10.5, opus-3 11, opus-4 10.5, opus-5 10, opus-6 10.5
