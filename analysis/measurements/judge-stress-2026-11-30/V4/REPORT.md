# Inter-judge variance — the eleven points a program cannot score

packet `JP-6c0b72b0e0ec`, submission `V4`
6 judges, each given the identical packet and no sight of each other.


## Row 1 — DX05.I1, mechanism statement, 8 points (judged)

| n | min | max | **range** | mean | SD |
|---|---|---|---|---|---|
| 6 | 6 | 7.5 | **1.5** | 6.6667 | 0.6872 |

awards given: 6 (x3), 7 (x1), 7.5 (x2)

The range is the number to read. It is how much of this row is the grader rather than the submission. This row publishes no allocation, by design: the judged lane is the one place a grader decides a number rather than reading one.

| judge | awarded | borderline it flagged |
|---|---|---|
| opus-1r | 6 | The 2-point over-reach deduction could be reversed upward to 8. The reading is that striking C2 before reading is the whole penalty, so charging again here coun |
| opus-2 | 7.5 | The C2 over-reach. I treated the computed strike as the whole consequence and charged nothing further. Another grader could invoke the rubric line 'Over-reach i |
| opus-3 | 7.5 | Two defensible reversals, in opposite directions. Downward: the struck clause C2 was removed from the clause list but its sentence still stands inside the grade |
| opus-4 | 7 | The -1 for C2 is the reversible judgement. A grader who reads the computed strike as the whole consequence of the over-reach ('struck clauses are struck') would |
| opus-5r | 6 | Whether striking C2 already exhausts the over-reach penalty. A grader reading computed_bound.json's strike as the entire remedy would award 8; a grader weightin |
| opus-6 | 6 | Whether the struck C2 should also cost points: computed_bound.json already struck it, and a grader reading 'struck clauses are struck' as the complete remedy wo |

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

range **1.5 points of 11**, SD 0.6872, over 6 judges on one submission.

Per judge: opus-1r 9, opus-2 10.5, opus-3 10.5, opus-4 10, opus-5r 9, opus-6 9
