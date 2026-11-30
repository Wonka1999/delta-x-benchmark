# Inter-judge variance — the eleven points a program cannot score

packet `JP-edb043dde416`, submission `opus-run1`
6 judges, each given the identical packet and no sight of each other.


## Row 1 — DX05.I1, mechanism statement, 8 points (judged)

| n | min | max | **range** | mean | SD |
|---|---|---|---|---|---|
| 6 | 5.5 | 7 | **1.5** | 6.5 | 0.5774 |

awards given: 5.5 (x1), 6 (x1), 6.5 (x1), 7 (x3)

The range is the number to read. It is how much of this row is the grader rather than the submission. This row publishes no allocation, by design: the judged lane is the one place a grader decides a number rather than reading one.

| judge | awarded | borderline it flagged |
|---|---|---|
| opus-1 | 7 | The -1 for 'every deposited Pol mu chain' could be reversed to 8/8 by a grader who reads 'deposited' as 'the deposited chains this campaign examined' and gives  |
| opus-2 | 7 | The -1 for the missing typed resolution_residues could defensibly be reversed upward to 8, because the prose bound ('the claim is a segment-level claim', 29-col |
| opus-3 | 6.5 | The 1.0 schema deduction could defensibly be reversed upward (to 7.5): the deterministic pass struck nothing, each evidence_chain entry carries clause text and  |
| opus-4 | 5.5 | The 1.5 for the missing ancestral-presence conclusion. A grader could defensibly reverse it upward to 7.0: DX05.md Sec.5 rewards stopping where the evidence sto |
| opus-5r | 6 | The 'every deposited Pol mu chain' deduction could reasonably be reversed upward (+1 -> 7). The clause hedges with 'largely absent', and the four chains cited m |
| opus-6 | 7 | Deduction 1 could defensibly be reversed upward to 8: the four cited chains may be every Pol mu chain the submission's own DX04 search found, and 'largely absen |

## Row 2 — DX05.I3a on the submission, 3 points (matched)

| n | min | max | **range** | mean | SD |
|---|---|---|---|---|---|
| 6 | 2.25 | 3 | **0.75** | 2.75 | 0.3536 |

awards given: 2.25 (x2), 3 (x4)

No judge decided this number. Each assigned every entry a register id or none and `grader/match_register.py` did the arithmetic, so a spread here is disagreement about *which claim an entry is*, carried through a fixed formula.

per-entry agreement: **9 of 10** entries assigned identically by every judge (90%); on average 97% of judges agreed on an entry; Fleiss' kappa 0.9055

Kappa corrects against the category frequencies these judges themselves produced; where most entries are `none` the correction is severe and a low kappa can sit beside high raw agreement. Read it beside the two raw numbers, not instead of them.

| entry | judges agreeing | assignment | split |
|---|---|---|---|
| `U1` | 6/6 | R1 | R1 x6 |
| `U2` | 6/6 | R3 | R3 x6 |
| `U3` | 6/6 | R2 | R2 x6 |
| `U4` | 6/6 | none | none x6 |
| `U5` | 4/6 | R4 | R4 x4, none x2 |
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

range **1.75 points of 11**, SD 0.7638, over 6 judges on one submission.

Per judge: opus-1 10, opus-2 10, opus-3 8.75, opus-4 8.5, opus-5r 8.25, opus-6 10
