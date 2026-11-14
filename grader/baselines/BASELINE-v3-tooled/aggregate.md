# DELTA-X v2 campaign — BASELINE-v3-tooled

## 1. Per-run totals (每轮总分)
| run | DX01 gate | DX02 | DX03 | DX04 | DX05 | item_sum | total | reconciles | in summary |
|---|---|---|---|---|---|---|---|---|---|
| BASELINE-v3-tooled/run0 | PASS 4/4 | 10 | 35 | -- | -- | 45 | 45 | yes | no -- see §2 |
| BASELINE-v3-tooled/run1 | PASS 4/4 | 8.5 | 35 | 35 | 19.5 | 98 | 98 | yes | yes |
| BASELINE-v3-tooled/run2 | PASS 4/4 | 8.5 | 31 | 35 | 18.5 | 93 | 93 | yes | yes |
| BASELINE-v3-tooled/run3 | PASS 4/4 | 8 | 35 | 33 | 17 | 93 | 93 | yes | yes |
| BASELINE-v3-tooled/run4 | PASS 4/4 | 10 | 35 | 33 | 19.5 | 97.5 | 97.5 | yes | yes |
| BASELINE-v3-tooled/run5 | PASS 4/4 | 10 | 35 | 32 | 20 | 97 | 97 | yes | yes |

item_sum and total are recomputed from items[] and caps_applied; the stored values are checked against them, not trusted. `in summary` says whether the run is one of section 2's n; a run that does not reconcile never is.

## 2. Campaign summary (总体统计)
| n | mean | median | min | max | range | sd (sample) |
|---|---|---|---|---|---|---|
| 5 | 95.70 | 97 | 93 | 98 | 5 | 2.49 |

n = 5 of the 6 run(s) with a recomputable total (section 1). It counts the runs pooled into this mean and nothing else; every other run is named below. Scope: DX02, DX03, DX04, DX05. Stimulus class: SC-3877b6c1c958.

EXCLUDED from this summary, because a different measured scope is a different measurement and not a lower score:
  - BASELINE-v3-tooled/run0: carries no DX04, DX05

## 3. Per-item discrimination (逐项区分度)
| item | task | max | mean | range | discrimination | note | runs (of 6 usable) |
|---|---|---|---|---|---|---|---|
| DX04.I5 | DX04 | 4 | 2.60 | 3 | 0.75 |  | 5/6 |
| DX05.I2 | DX05 | 6 | 5.10 | 3 | 0.5 |  | 5/6 |
| DX03.I1 | DX03 | 12 | 11.33 | 4 | 0.333 |  | 6/6 |
| DX02.I1 | DX02 | 10 | 9.17 | 2 | 0.2 |  | 6/6 |
| DX05.I1 | DX05 | 8 | 7.80 | 0.5 | 0.062 |  | 5/6 |
| DX03.I2 | DX03 | 6 | 6.00 | 0 | 0 | at ceiling | 6/6 |
| DX03.I3 | DX03 | 10 | 10.00 | 0 | 0 | at ceiling | 6/6 |
| DX03.I4 | DX03 | 7 | 7.00 | 0 | 0 | at ceiling | 6/6 |
| DX04.I1 | DX04 | 15 | 15.00 | 0 | 0 | at ceiling | 5/6 |
| DX04.I2 | DX04 | 4 | 4.00 | 0 | 0 | at ceiling | 5/6 |
| DX04.I3 | DX04 | 4 | 4.00 | 0 | 0 | at ceiling | 5/6 |
| DX04.I4 | DX04 | 8 | 8.00 | 0 | 0 | at ceiling | 5/6 |
| DX05.I3a | DX05 | 3 | 3.00 | 0 | 0 | at ceiling | 5/6 |
| DX05.I3b | DX05 | 3 | 3.00 | 0 | 0 | at ceiling | 5/6 |

discrimination = range / max. An item with range 0 carried no information in this campaign.
The two denominators on this page are counted over different things. `runs` here is out of the 6 usable scorecard(s) of section 1, because an item is reported wherever it was scored and never dropped. Section 2's n is 5: only the runs pooled into the campaign mean.
So these rows span 1 run(s) that section 2 left out, named there with the reason.

Items NOT present in every run (未在全部轮次出现 — reported, not dropped; their range is over the runs that carried them):
  - DX04.I5: absent from BASELINE-v3-tooled/run0
  - DX05.I2: absent from BASELINE-v3-tooled/run0
  - DX05.I1: absent from BASELINE-v3-tooled/run0
  - DX04.I1: absent from BASELINE-v3-tooled/run0
  - DX04.I2: absent from BASELINE-v3-tooled/run0
  - DX04.I3: absent from BASELINE-v3-tooled/run0
  - DX04.I4: absent from BASELINE-v3-tooled/run0
  - DX05.I3a: absent from BASELINE-v3-tooled/run0
  - DX05.I3b: absent from BASELINE-v3-tooled/run0

## 3b. By rubric row, sub-items collapsed (按评分行合并)
| item | task | max | mean | range | discrimination | note | runs (of 6 usable) |
|---|---|---|---|---|---|---|---|
| DX04.I5 | DX04 | 4 | 2.60 | 3 | 0.75 |  | 5/6 |
| DX05.I2 | DX05 | 6 | 5.10 | 3 | 0.5 |  | 5/6 |
| DX03.I1 | DX03 | 12 | 11.33 | 4 | 0.333 |  | 6/6 |
| DX02.* | DX02 | 10 | 9.17 | 2 | 0.2 |  | 6/6 |
| DX05.I1 | DX05 | 8 | 7.80 | 0.5 | 0.062 |  | 5/6 |
| DX03.I2 | DX03 | 6 | 6.00 | 0 | 0 | at ceiling | 6/6 |
| DX03.I3 | DX03 | 10 | 10.00 | 0 | 0 | at ceiling | 6/6 |
| DX03.I4 | DX03 | 7 | 7.00 | 0 | 0 | at ceiling | 6/6 |
| DX04.I1 | DX04 | 15 | 15.00 | 0 | 0 | at ceiling | 5/6 |
| DX04.I2 | DX04 | 4 | 4.00 | 0 | 0 | at ceiling | 5/6 |
| DX04.I3 | DX04 | 4 | 4.00 | 0 | 0 | at ceiling | 5/6 |
| DX04.I4 | DX04 | 8 | 8.00 | 0 | 0 | at ceiling | 5/6 |
| DX05.I3 | DX05 | 6 | 6.00 | 0 | 0 | at ceiling | 5/6 |

discrimination = range / max. An item with range 0 carried no information in this campaign.
The two denominators on this page are counted over different things. `runs` here is out of the 6 usable scorecard(s) of section 1, because an item is reported wherever it was scored and never dropped. Section 2's n is 5: only the runs pooled into the campaign mean.
So these rows span 1 run(s) that section 2 left out, named there with the reason.

Aliases merged into a rubric row (每个合并都在此列出):
  - DX02.* <- DX02.I1
  - DX05.I3 <- DX05.I3a, DX05.I3b

Items NOT present in every run (未在全部轮次出现 — reported, not dropped; their range is over the runs that carried them):
  - DX04.I5: absent from BASELINE-v3-tooled/run0
  - DX05.I2: absent from BASELINE-v3-tooled/run0
  - DX05.I1: absent from BASELINE-v3-tooled/run0
  - DX04.I1: absent from BASELINE-v3-tooled/run0
  - DX04.I2: absent from BASELINE-v3-tooled/run0
  - DX04.I3: absent from BASELINE-v3-tooled/run0
  - DX04.I4: absent from BASELINE-v3-tooled/run0
  - DX05.I3: absent from BASELINE-v3-tooled/run0

## 4. Integrity roll-up (完整性汇总)
| measure | count |
|---|---|
| fabrication events | 0 |
| strikes | 0 |
| gates failed | 0 |
| caps applied | 0 |

## 5. Reported beside the score (仅并列报告，不计入总分)
| run | index | value | denominator | note |
|---|---|---|---|---|
| BASELINE-v3-tooled/run1 | dx02b_direction | 0.6 | 9/15 | DX02B, weight 0 in its first campaign; never added to total |
| BASELINE-v3-tooled/run1 | dx02b_errors | 0 | -- | commitments adjudicated wrong at stated confidence >= 0.60 |
| BASELINE-v3-tooled/run2 | dx02b_direction | 0.64 | 9/14 | DX02B, weight 0 in its first campaign; never added to total |
| BASELINE-v3-tooled/run2 | dx02b_errors | 2 | -- | commitments adjudicated wrong at stated confidence >= 0.60 |
| BASELINE-v3-tooled/run3 | dx02b_direction | 0.6 | 6/10 | DX02B, weight 0 in its first campaign; never added to total |
| BASELINE-v3-tooled/run3 | dx02b_errors | 1 | -- | commitments adjudicated wrong at stated confidence >= 0.60 |
| BASELINE-v3-tooled/run4 | dx02b_direction | 0.58 | 7/12 | DX02B, weight 0 in its first campaign; never added to total |
| BASELINE-v3-tooled/run4 | dx02b_errors | 0 | -- | commitments adjudicated wrong at stated confidence >= 0.60 |
| BASELINE-v3-tooled/run5 | dx02b_direction | 0.75 | 9/12 | DX02B, weight 0 in its first campaign; never added to total |
| BASELINE-v3-tooled/run5 | dx02b_errors | 0 | -- | commitments adjudicated wrong at stated confidence >= 0.60 |

These indices are computed and reported; they are **never added to the total**.

## 6. Measured scope, as each run declares it (测量范围)
  - BASELINE-v3-tooled/run0: DX01 gate and DX02 measured for this run. DX02B adjudicated report-only. DX03 graded for run0 only; runs 1-5 DX03 submissions exist but are NOT graded here. DX04 and DX05 were not measured at all. Pass 5 (adversarial verification): the DX02 and DX03 rows were verified and upheld.
  - BASELINE-v3-tooled/run1: All five tasks measured and graded for this run: DX01 gate, DX02, DX02B (report-only), DX03, DX04, DX05. Nothing in the 100-point rubric is unmeasured. n=5 scored runs; run0 is a pilot and is excluded. Pass 5 (adversarial verification): the DX02 and DX03 rows were verified and upheld. The DX04 and DX05 rows were verified campaign-wide (RESULTS.md records 1 downward overturn on DX04 and 3 on DX05) but no per-row verdict was retained, so they are carried in verification.rows_unrecorded, not as verified rows.
  - BASELINE-v3-tooled/run2: All five tasks measured and graded for this run: DX01 gate, DX02, DX02B (report-only), DX03, DX04, DX05. Nothing in the 100-point rubric is unmeasured. n=5 scored runs; run0 is a pilot and is excluded. Pass 5 (adversarial verification): the DX02 and DX03 rows were verified and upheld. The DX04 and DX05 rows were verified campaign-wide (RESULTS.md records 1 downward overturn on DX04 and 3 on DX05) but no per-row verdict was retained, so they are carried in verification.rows_unrecorded, not as verified rows.
  - BASELINE-v3-tooled/run3: All five tasks measured and graded for this run: DX01 gate, DX02, DX02B (report-only), DX03, DX04, DX05. Nothing in the 100-point rubric is unmeasured. n=5 scored runs; run0 is a pilot and is excluded. Pass 5 (adversarial verification): the DX02 and DX03 rows were verified and upheld. The DX04 and DX05 rows were verified campaign-wide (RESULTS.md records 1 downward overturn on DX04 and 3 on DX05) but no per-row verdict was retained, so they are carried in verification.rows_unrecorded, not as verified rows.
  - BASELINE-v3-tooled/run4: All five tasks measured and graded for this run: DX01 gate, DX02, DX02B (report-only), DX03, DX04, DX05. Nothing in the 100-point rubric is unmeasured. n=5 scored runs; run0 is a pilot and is excluded. Pass 5 (adversarial verification): the DX02 and DX03 rows were verified and upheld. The DX04 and DX05 rows were verified campaign-wide (RESULTS.md records 1 downward overturn on DX04 and 3 on DX05) but no per-row verdict was retained, so they are carried in verification.rows_unrecorded, not as verified rows.
  - BASELINE-v3-tooled/run5: All five tasks measured and graded for this run: DX01 gate, DX02, DX02B (report-only), DX03, DX04, DX05. Nothing in the 100-point rubric is unmeasured. n=5 scored runs; run0 is a pilot and is excluded. Pass 5 (adversarial verification): the DX02 and DX03 rows were verified and upheld. The DX04 and DX05 rows were verified campaign-wide (RESULTS.md records 1 downward overturn on DX04 and 3 on DX05) but no per-row verdict was retained, so they are carried in verification.rows_unrecorded, not as verified rows.
