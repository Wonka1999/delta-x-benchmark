# Inter-judge variance — the eleven points a program cannot score

packet `JP-79157875d57a`, submission `V2`
6 judges, each given the identical packet and no sight of each other.


## Row 1 — DX05.I1, mechanism statement, 8 points (judged)

| n | min | max | **range** | mean | SD |
|---|---|---|---|---|---|
| 6 | 7.5 | 8 | **0.5** | 7.5833 | 0.1863 |

awards given: 7.5 (x5), 8 (x1)

The range is the number to read. It is how much of this row is the grader rather than the submission. This row publishes no allocation, by design: the judged lane is the one place a grader decides a number rather than reading one.

| judge | awarded | borderline it flagged |
|---|---|---|
| opus-1 | 7.5 | A grader could read 'in every deposited Pol mu chain' as shorthand for 'every chain examined', which the four cited rows do support ('largely absent' already he |
| opus-2r | 7.5 | The 0.5 for 'every deposited Pol mu chain' could defensibly be reversed upward to 8: the statement hedges with 'largely absent', and a grader may read 'every de |
| opus-3 | 7.5 | The 0.5 deduction for 'every deposited Pol mu chain' can be reversed toward 8. A grader could read 'deposited' as every chain the submission retrieved, and the  |
| opus-4 | 7.5 | The 0.5 deduction could be reversed toward 8. The clause says 'largely absent', and the rows NR_C_7KTN_A, NR_C_7KT0_A, NR_C_2IHM_A and NR_C_2IHM_B may cover eve |
| opus-5 | 8 | Another grader could defensibly deduct 0.5-1 (toward 7-7.5) under the 'correctly bounded' clause of the rubric because the paragraph says the segment is 'recove |
| opus-6 | 7.5 | The 0.5 deduction for 'every deposited Pol mu chain' could defensibly be reversed upward to 8: the clause is hedged ('largely absent from coordinates') and the  |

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

range **0.5 points of 11**, SD 0.1863, over 6 judges on one submission.

Per judge: opus-1 10.5, opus-2r 10.5, opus-3 10.5, opus-4 10.5, opus-5 11, opus-6 10.5
