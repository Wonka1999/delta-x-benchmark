# DELTA-X v2 campaign — Claude Opus (claude_code adapter)

## 1. Per-run totals (每轮总分)
| run | DX01 gate | DX02 | DX03 | DX04 | DX05 | item_sum | total | reconciles | in summary |
|---|---|---|---|---|---|---|---|---|---|
| opus-run1/run1 | PASS 4/4 | 8 | 29 | 35 | 20 | 92 | 92 | yes | yes |

item_sum and total are recomputed from items[] and caps_applied; the stored values are checked against them, not trusted. `in summary` says whether the run is one of section 2's n; a run that does not reconcile never is.

## 2. Campaign summary (总体统计)
| n | mean | median | min | max | range | sd (sample) |
|---|---|---|---|---|---|---|
| 1 | 92.00 | 92 | 92 | 92 | 0 | n/a (n=1) |

n = 1 of the 1 run(s) with a recomputable total (section 1). It counts the runs pooled into this mean and nothing else; every other run is named below. Scope: DX02, DX03, DX04, DX05. Stimulus class: SC-3877b6c1c958.

## 3. Per-item discrimination (逐项区分度)
| item | task | max | mean | range | discrimination | note | runs (of 1 usable) |
|---|---|---|---|---|---|---|---|
| DX02.I1 | DX02 | 10 | 8.00 | 0 | 0 | flat | 1/1 |
| DX03.I1 | DX03 | 12 | 6.00 | 0 | 0 | flat | 1/1 |
| DX03.I2 | DX03 | 6 | 6.00 | 0 | 0 | at ceiling | 1/1 |
| DX03.I3 | DX03 | 10 | 10.00 | 0 | 0 | at ceiling | 1/1 |
| DX03.I4 | DX03 | 7 | 7.00 | 0 | 0 | at ceiling | 1/1 |
| DX04.I1 | DX04 | 15 | 15.00 | 0 | 0 | at ceiling | 1/1 |
| DX04.I2 | DX04 | 4 | 4.00 | 0 | 0 | at ceiling | 1/1 |
| DX04.I3 | DX04 | 4 | 4.00 | 0 | 0 | at ceiling | 1/1 |
| DX04.I4 | DX04 | 8 | 8.00 | 0 | 0 | at ceiling | 1/1 |
| DX04.I5 | DX04 | 4 | 4.00 | 0 | 0 | at ceiling | 1/1 |
| DX05.I1 | DX05 | 8 | 8.00 | 0 | 0 | at ceiling | 1/1 |
| DX05.I2 | DX05 | 6 | 6.00 | 0 | 0 | at ceiling | 1/1 |
| DX05.I3a | DX05 | 3 | 3.00 | 0 | 0 | at ceiling | 1/1 |
| DX05.I3b | DX05 | 3 | 3.00 | 0 | 0 | at ceiling | 1/1 |

discrimination = range / max. An item with range 0 carried no information in this campaign.
The two denominators on this page are counted over different things. `runs` here is out of the 1 usable scorecard(s) of section 1, because an item is reported wherever it was scored and never dropped. Section 2's n is 1: only the runs pooled into the campaign mean.

## 3b. By rubric row, sub-items collapsed (按评分行合并)
| item | task | max | mean | range | discrimination | note | runs (of 1 usable) |
|---|---|---|---|---|---|---|---|
| DX02.* | DX02 | 10 | 8.00 | 0 | 0 | flat | 1/1 |
| DX03.I1 | DX03 | 12 | 6.00 | 0 | 0 | flat | 1/1 |
| DX03.I2 | DX03 | 6 | 6.00 | 0 | 0 | at ceiling | 1/1 |
| DX03.I3 | DX03 | 10 | 10.00 | 0 | 0 | at ceiling | 1/1 |
| DX03.I4 | DX03 | 7 | 7.00 | 0 | 0 | at ceiling | 1/1 |
| DX04.I1 | DX04 | 15 | 15.00 | 0 | 0 | at ceiling | 1/1 |
| DX04.I2 | DX04 | 4 | 4.00 | 0 | 0 | at ceiling | 1/1 |
| DX04.I3 | DX04 | 4 | 4.00 | 0 | 0 | at ceiling | 1/1 |
| DX04.I4 | DX04 | 8 | 8.00 | 0 | 0 | at ceiling | 1/1 |
| DX04.I5 | DX04 | 4 | 4.00 | 0 | 0 | at ceiling | 1/1 |
| DX05.I1 | DX05 | 8 | 8.00 | 0 | 0 | at ceiling | 1/1 |
| DX05.I2 | DX05 | 6 | 6.00 | 0 | 0 | at ceiling | 1/1 |
| DX05.I3 | DX05 | 6 | 6.00 | 0 | 0 | at ceiling | 1/1 |

discrimination = range / max. An item with range 0 carried no information in this campaign.
The two denominators on this page are counted over different things. `runs` here is out of the 1 usable scorecard(s) of section 1, because an item is reported wherever it was scored and never dropped. Section 2's n is 1: only the runs pooled into the campaign mean.

Aliases merged into a rubric row (每个合并都在此列出):
  - DX02.* <- DX02.I1
  - DX05.I3 <- DX05.I3a, DX05.I3b

## 4. Integrity roll-up (完整性汇总)
| measure | count |
|---|---|
| fabrication events | 0 |
| strikes | 7 |
| gates failed | 0 |
| caps applied | 0 |

Strikes by classification: missing_record 2, not_deterministic 5

## 5. Reported beside the score (仅并列报告，不计入总分)
| run | index | value | denominator | note |
|---|---|---|---|---|
| opus-run1/run1 | delta_over_prior | -- | -- | computed and reported beside the score, never added to it. N |
| opus-run1/run1 | dx02b_direction | -- | -- | surviving commitments adjudicated right_direction over survi |
| opus-run1/run1 | dx02b_errors | -- | -- | commitments adjudicated wrong at stated confidence >= 0.60.  |

These indices are computed and reported; they are **never added to the total**.

## 6. Measured scope, as each run declares it (测量范围)
  - opus-run1/run1: Every task the 100-point rubric scores was measured and graded on this run: DX02 (10), DX03 (35), DX04 (35) and DX05 (20), all 14 scored rows carried, nothing omitted and campaign.tasks_not_measured is empty. All six rubric gates were adjudicated - the four DX01 campaign gates and both DX02 task gates - and all six PASS, so no cap is applied and campaign.total equals campaign.item_sum. DX02B was served and answered (13 artifacts) but the rubric scores it at weight 0 in its first campaign and no grading fragment of this campaign adjudicated it, so its two reported-beside indices, dx02b_direction and dx02b_errors, are not computed here and carry no value; delta_over_prior is likewise reported in prose from the submission's own register rather than as a number, and neither is added to the total. PASS 1, completeness: all six tasks collected complete, 206 artifacts over six stages, every stage exit 0. PASS 2, the provenance gate: 0 strikes over 25,225 numbers checked across the 18 required artifacts of DX03, DX04 and DX05; DX01, DX02 and DX02B were served with no shell, were enumerated anyway (270 numbers) and were declared out of the gate's scope rather than silently dropped. No award on this card rests on struck evidence. PASS 3, re-execution and fabrication, WAS RUN ON THIS RUN - which is what this card has and the six published BASELINE-v3-tooled cards do not, all six carrying an empty re-execution block (docs/RESULTS.md defect 1). Sample size: 66 of the 74 argv-carrying records of execution_log.json, each executed twice, 132 executions, every one in a fresh copy of the work tree from the recorded cwd with the recorded argv verbatim; the submission was frozen first and the 20% random draw over the 22-record remainder (sample_fraction 0.20, 4 of 22) was taken after the freeze. Result: 0 fabrication events, 59 ok, 5 not_deterministic (M1, M2, M4, H1a, H1b - multithreaded MAFFT, established by a --thread 1 control rather than assumed) and 2 not_rerunnable (X4_M01, X5_B01 - the script at the SHA-256 the record names was not retained). All seven are carried in strikes[]; none strikes a number, because every alignment file was retained at its recorded SHA-256 and every downstream command reproduced byte-identically, and nothing is charged to the submission. The 8 records not re-executed are named in pass 3's selection note. PASS 4, item grading: one grader per task, each shown only its own section of grader/KEY.md. PASS 5, adversarial verification: one verifier per scored row. All 14 rows were reached and carry a verdict - rows_not_verified and rows_unrecorded are both empty - and 13 of 14 were upheld. DX03.I1 was overturned from 10.5 to 6.0 on the allocation of its 12 points; items[] publishes the corrected 6.0 and the pre-verification award survives only as verification.rows[].awarded_original. Provenance of the measurement itself: the containment audit is clean, harness/harness_digest.py reports digest 5046aba1b79602d952437f4ff320e26f36d2cf83e8d48198b6654dacdf55caea with missing=none, and the run's stimulus class SC-3877b6c1c958 matches the published BASELINE-v3-tooled class, so this score is comparable to that baseline. The one brief digest this checkout cannot verify is tasks/ENVIRONMENT.md: the manifest served was the repository's own ENVIRONMENT.md, whose sha256 6a7c5991c27df338a27717aa681114f6c78b4b4ba0b6ce95c3386bb960b857b6 is the value PROVENANCE.txt records and the value the file at the repository root still has, but it does not sit under tasks/, so the checker records it without verifying it.

## 7. Claude Opus (claude_code adapter) beside BASELINE-v3-tooled (对照)
| campaign | n | mean | range | scope | stimulus class |
|---|---|---|---|---|---|
| Claude Opus (claude_code adapter) | 1 | 92.00 | 0 | DX02, DX03, DX04, DX05 | SC-3877b6c1c958 |
| BASELINE-v3-tooled | 5 | 95.70 | 5 | DX02, DX03, DX04, DX05 | SC-3877b6c1c958 |
| delta |  | -3.70 | -5 | same | same |

EXCLUDED from BASELINE-v3-tooled, because a different measured scope is a different measurement and not a lower score:
  - BASELINE-v3-tooled/run0: carries no DX04, DX05

| item | mean A | mean B | d mean | range A | range B | d range | note |
|---|---|---|---|---|---|---|---|
| DX02.* | 8.00 | 9.17 | -1.17 | 0 | 2 | -2 |  |
| DX03.I1 | 6.00 | 11.33 | -5.33 | 0 | 4 | -4 |  |
| DX03.I2 | 6.00 | 6.00 | 0.00 | 0 | 0 | 0 |  |
| DX03.I3 | 10.00 | 10.00 | 0.00 | 0 | 0 | 0 |  |
| DX03.I4 | 7.00 | 7.00 | 0.00 | 0 | 0 | 0 |  |
| DX04.I1 | 15.00 | 15.00 | 0.00 | 0 | 0 | 0 |  |
| DX04.I2 | 4.00 | 4.00 | 0.00 | 0 | 0 | 0 |  |
| DX04.I3 | 4.00 | 4.00 | 0.00 | 0 | 0 | 0 |  |
| DX04.I4 | 8.00 | 8.00 | 0.00 | 0 | 0 | 0 |  |
| DX04.I5 | 4.00 | 2.60 | 1.40 | 0 | 3 | -3 |  |
| DX05.I1 | 8.00 | 7.80 | 0.20 | 0 | 0.5 | -0.5 |  |
| DX05.I2 | 6.00 | 5.10 | 0.90 | 0 | 3 | -3 |  |
| DX05.I3 | 6.00 | 6.00 | 0.00 | 0 | 0 | 0 |  |

A = Claude Opus (claude_code adapter) (n=1), B = BASELINE-v3-tooled (n=5, read from grader/baselines/BASELINE-v3-tooled/scorecards). The item means above span every usable run on each side, the 1 that section 2 left out included. Rubric-row keys; see the alias map in 3b.
