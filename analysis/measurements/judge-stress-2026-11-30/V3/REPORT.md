# Inter-judge variance — the eleven points a program cannot score

packet `JP-ea1978abb9f5`, submission `V3`
6 judges, each given the identical packet and no sight of each other.


## Row 1 — DX05.I1, mechanism statement, 8 points (judged)

| n | min | max | **range** | mean | SD |
|---|---|---|---|---|---|
| 6 | 4 | 5 | **1** | 4.4167 | 0.4488 |

awards given: 4 (x3), 4.5 (x1), 5 (x2)

The range is the number to read. It is how much of this row is the grader rather than the submission. This row publishes no allocation, by design: the judged lane is the one place a grader decides a number rather than reading one.

| judge | awarded | borderline it flagged |
|---|---|---|
| opus-1r | 5 | The size of the S383 deduction can defensibly go either way. Lower (award 7-8): treat the unevidenced clause as struck under brief section 4 ('A clause with no  |
| opus-2 | 4.5 | Reversible in both directions. Downward: synthesis.json carries one record, and the brief's self-consistency rule sets aside before scoring a record whose typed |
| opus-3 | 4.0 | The size of the S383 charge, and it could defensibly go either way. Upward to about 7.0: brief section 3.1 says a clause with no row attached is struck before s |
| opus-4 | 5.0 | Whether the S383 clause is one fault or two. I charged the granularity over-reach and the missing-row/mislabelling separately because the rubric sentence names  |
| opus-5r | 4 | Both deductions land on the same clause. A grader treating one over-fine clause as a single over-reach event, charged once, would award 5. A grader holding that |
| opus-6 | 4 | A grader could fold the -1 labelling deduction into the -3 over-reach as one defect of one clause and award 5. In the other direction, a grader could hold that  |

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

range **1 points of 11**, SD 0.4488, over 6 judges on one submission.

Per judge: opus-1r 8, opus-2 7.5, opus-3 7, opus-4 8, opus-5r 7, opus-6 7
