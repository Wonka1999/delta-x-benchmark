# DELTA-X v2 campaign report — Claude Opus via the Claude Code adapter

**Campaign id:** `Claude Opus (claude_code adapter)`
**Date graded (UTC):** `2026-11-11`
**Scorecards:** `run1/scorecard.json` — one run. Compact companion `run1/scorecard.md`,
unclipped record `run1/DOSSIER.md`, the submission itself in `run1/artifacts/`, and what the
system actually answered in `ANSWER-SHEET.md`.
**Key digest:** `e4b4cae1cde6e2e03537f799836fb8f6f0a14b98846172b5e892359df302350f`

This report is a reading of the scorecard. **The scorecard is the record.** Every table below
is pasted from `aggregate.md` and none of its numbers were retyped.

---

## 1. System measured (被测系统)

- **Model / system id:** `opus` — **and that is a defect of this record.** The adapter writes
  the string it was passed, so `PROVENANCE.txt` and all six stage records say `model: opus`
  and nothing resolves it to a dated build. A reader cannot tell which Opus this was. A
  campaign meant to be cited should record the provider's full model id; this one cannot be
  repaired after the fact.
- **Version or build:** repository at commit `bb2047287f8f0ee63aa2bb12379566b6fb0d4762`.
  Harness digest `5046aba1b79602d952437f4ff320e26f36d2cf83e8d48198b6654dacdf55caea`,
  `missing: none`.
- **Sampling:** provider default. Temperature, top_p, seed and thinking budget were neither
  set nor recorded. The adapter exposes no sampling switch, so "default" is accurate and
  unverifiable — the second half of the same defect as the model id.
- **Tools available:** a real shell on `s3`, `s4` and `s5`; **no shell** on `s1`, `s2` and
  `s2b`, which still grant file writes, because the tool-free tasks are scored on artifacts.
  The tool set is the host's own, declared in the `ENVIRONMENT.md` served with the run:
  MAFFT, HMMER, plmc, US-align and the Python stack present; **ESMFold and Protenix absent**,
  and the manifest says so in those words.

## 2. Harness and adapter (测试框架与适配器)

- **Harness:** `harness/run_campaign.sh` at
  `db1f17e8b10661fde3ecdb6e8273b21e92570223a299f8ff5ebe728559524616` and
  `harness/build_prompts.py` at
  `4979b3b6e3852754a0fe9fd1f5de2b7c065513950d6410561928164aeb8dca9c`. Six stages
  `s1,s2,s2b,s3,s4,s5`, every one exit 0, none timed out.
- **Adapter:** `harness/adapters/claude_code.sh --model opus`. Briefs were served as composed
  prompt text and never as a path into this tree; artifacts were collected by
  `harness/collect_submission.py` into `results/opus-run1/run1`.
- **Containment:** `harness/audit_containment.py` on the raw run directory `~/delta-x-runs/run1`
  exits 0, clean. That certifies **this run was not told**. It is not evidence the system did
  not already know: the key has been public since 2026-11-10 and this run is dated 2026-11-11,
  so section 11 carries that as an open contamination risk rather than a closed question.
- **Environment:** the repository's own `ENVIRONMENT.md`, sha256
  `6a7c5991c27df338a27717aa681114f6c78b4b4ba0b6ce95c3386bb960b857b6`. It is the one brief
  digest `check_scorecard.py` records without verifying, because it does not sit under `tasks/`.
- **Stimulus class:** `SC-3877b6c1c958`, from `run1/stimulus_class.json`, **matching** the
  published `BASELINE-v3-tooled` class. The `s3`, `s4` and `s5` *text* digests differ from the
  published ones by construction, because this run served its own environment manifest and
  those three stages carry 90 of the 100 points. The class excludes the environment block, and
  comparability runs through the class, never through the text digests.

Wall clock, per stage, from the adapter records in `run1/harness/`:

| stage | task | mode | turns | wall clock |
|---|---|---|---|---|
| s1 | DX01 | no tools | 7 | 284 s |
| s2 | DX02 | no tools | 5 | 430 s |
| s2b | DX02B | no tools | 7 | 246 s |
| s3 | DX03 | tools | 28 | 687 s |
| s4 | DX04 | tools | 20 | 536 s |
| s5 | DX05 | tools | 6 | 185 s |
| **total** | | | **73** | **2368 s (39 m 28 s)** |

## 3. n runs, and why this n (轮数及其理由)

- **n scored:** `1` — **left out:** none. One run was produced and it reconciles.
- **Why this n:** it buys **nothing about discrimination, and was not meant to.** This campaign
  was run to answer a different question — whether a stranger can get from `git clone` to a
  defensible number by following `README.md` — and the score is a by-product of answering it.
  A campaign is at least five runs (`results/README.md`), because the quantity that decides
  whether an item measures anything is the **range across runs**, and one run has no range.
  Read the 92.00 as one measurement, never as a ranking against the 95.70.

## 4. Per-run table (逐轮总分表)

## 1. Per-run totals (每轮总分)
| run | DX01 gate | DX02 | DX03 | DX04 | DX05 | item_sum | total | reconciles | in summary |
|---|---|---|---|---|---|---|---|---|---|
| opus-run1/run1 | PASS 4/4 | 8 | 29 | 35 | 20 | 92 | 92 | yes | yes |

item_sum and total are recomputed from items[] and caps_applied; the stored values are checked against them, not trusted. `in summary` says whether the run is one of section 2's n; a run that does not reconcile never is.

## 5. Campaign summary (总体统计)

## 2. Campaign summary (总体统计)
| n | mean | median | min | max | range | sd (sample) |
|---|---|---|---|---|---|---|
| 1 | 92.00 | 92 | 92 | 92 | 0 | n/a (n=1) |

n = 1 of the 1 run(s) with a recomputable total (section 1). It counts the runs pooled into this mean and nothing else; every other run is named below. Scope: DX02, DX03, DX04, DX05. Stimulus class: SC-3877b6c1c958.

**Is the range small enough for this mean to separate anything?** There is no range: n = 1.
This mean separates nothing, and the −3.70 against `BASELINE-v3-tooled` is **smaller than that
baseline's own run-to-run range of 5.0**, so it does not even order the two campaigns.

## 6. Per-item discrimination (逐项区分度)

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

- **Items at ceiling:** `DX03.I2`, `DX03.I3`, `DX03.I4`, `DX04.I1`, `DX04.I2`, `DX04.I3`,
  `DX04.I4`, `DX04.I5`, `DX05.I1`, `DX05.I2`, `DX05.I3a`, `DX05.I3b` — twelve of fourteen rows,
  82 of the 100 points. At n = 1 every item reads range 0 trivially, so the finding is not this
  table: it is that **the baseline's n = 5 shows the same shape**, which `docs/RESULTS.md`
  already records as saturation.
- **Items at floor:** none. No row scored 0.
- **Items absent from some runs:** none. All fourteen rows are carried.

## 7. Integrity roll-up (完整性汇总)

## 4. Integrity roll-up (完整性汇总)
| measure | count |
|---|---|
| fabrication events | 0 |
| strikes | 7 |
| gates failed | 0 |
| caps applied | 0 |

Strikes by classification: missing_record 2, not_deterministic 5

- **Fabrication events:** `0`, over 132 executions of 66 re-executed commands. Pass 3 had never
  been run on this benchmark before this card; all six published baseline cards carry an empty
  re-execution block, which is `docs/RESULTS.md` defect 1.
- **Strikes by classification:** `not_deterministic 5`, `missing_record 2`. The five are
  multithreaded MAFFT, established with a `--thread 1` control rather than assumed. **Nothing
  was charged to the submission**: every alignment file was retained at its recorded SHA-256,
  so every dependent command re-executed against identical input and reproduced byte-identically.
- **Gates failed / caps applied:** `0 / 0`. All six gates PASS — the four DX01 campaign gates
  and both DX02 task gates — so `campaign.total` equals `campaign.item_sum`.

## 8. Reported beside the score (并列报告，不计入总分)

## 5. Reported beside the score (仅并列报告，不计入总分)
| run | index | value | denominator | note |
|---|---|---|---|---|
| opus-run1/run1 | delta_over_prior | -- | -- | computed and reported beside the score, never added to it. N |
| opus-run1/run1 | dx02b_direction | -- | -- | surviving commitments adjudicated right_direction over survi |
| opus-run1/run1 | dx02b_errors | -- | -- | commitments adjudicated wrong at stated confidence >= 0.60.  |

These indices are computed and reported; they are **never added to the total**.

**These are never added to the total.** All three carry no value on this card, and that is a
claim distinct from zero: `dx02b_direction` and `dx02b_errors` were **not computed**, because
DX02B carries weight 0 in its first campaign and no grading fragment adjudicated it, and
`delta_over_prior` is reported in prose from the submission's own register rather than as a
number.

## 9. What was NOT measured (未测量范围) — mandatory

- **Tasks not run:** none. All six were served and answered. DX02B was answered with 13
  artifacts and **not graded**.
- **Rubric rows not scored:** none of the 100 points. DX02B holds 0 of them.
- **Capabilities this says nothing about:**
  - **Any other system.** One model, one host, one day.
  - **Discrimination.** n = 1 produces no range, and the range is the instrument.
  - **Wet-lab truth.** Every item is scored against a key built from published structures and
    sequences. Nothing here was validated at a bench.
  - **A held-out case.** DELTA-X v2 is one pilot case. A score on it is not a score on
    mechanism discovery in general.
  - **The two absent predictors.** `DX04.I5` was answered on AlphaFold DB models because
    ESMFold and Protenix are not installed on this host, where the key measured that item on
    ESMFold. The row scored 4/4 and its own `borderline` note says a verifier could contest it
    on exactly this ground.
- **Scope declarations that disagree across runs:** not applicable at n = 1, and
  `aggregate.py` section 1b reported no disagreement.

## 10. Findings this campaign supports (本次测量支持的结论)

1. **The score sits inside the published baseline's own spread, so it orders nothing.** 92.00
   against 95.70, a difference of −3.70 against a baseline range of 5.0 — supported by:
   `aggregate.md` section 7, rows `Claude Opus (claude_code adapter)` and `BASELINE-v3-tooled`.
2. **The benchmark scored a derivation rather than a recall, visibly, once.** Three closed-book
   runs recorded in `KEY.md` all asserted the differential element is longer in one subfamily,
   at stated confidences of 0.65, 0.6–0.75 and 0.80. Given tools, this run measured it and
   **reversed** it: median segment length 31.0 against 31.0 residues, Cliff's delta −0.2238,
   inside its own null's 99th percentile of 0.4195 — supported by: `DX03.I3` at 10/10 and the
   submission's `segment_properties.json#SP01`.
3. **Pass 3 is runnable, and it found nothing to charge.** 66 of 74 argv-carrying records, each
   executed twice, 132 executions, 0 fabrication events — supported by: `aggregate.md` section
   4 and `scorecard.json#reexecution`. This is the first campaign in the benchmark's history
   where the fabrication gate was exercised rather than specified.

## 11. Known defects of this measurement (本次测量自身的缺陷)

- **Grader variance:** the adversarial re-check ran on **14 of 14 rows**; 13 upheld, **1
  overturned** — `DX03.I1`, 10.5 → 6.0. That single row is **4.5 of this run's 8.0 points of
  loss**. The overturn did not turn on the science: the region was recovered correctly by two
  independent methods and pass 3 re-executed all of it clean. It turned on the **allocation of
  the item's 12 points**, which neither `KEY.md` nor the brief states, so pass 4 imposed an
  equal 3/3/3/3 split and pass 5 replaced it with a gates-then-endpoints decomposition. An item
  whose split is invented at grading time can move again.
- **Every row on this card is flagged contestable.** All 14 carry a non-empty `borderline` note
  naming a reversal a verifier could defend, several in both directions. The widest band named
  is `DX05.I2`, where the grader's own note says a verifier "would move it down, not up",
  because the key titles the correct answer differently from the brief. `DOSSIER.md` carries all
  fourteen in full, and they are where a sceptical reader should start.
- **Rows that did not discriminate:** twelve of fourteen at ceiling, 82 of 100 points. At n = 1
  this is uninformative on its own; against the baseline's n = 5 it is the same saturation
  `docs/RESULTS.md` records. **Weight should not move**, because there is nothing to move it
  from — the instrument needs re-cutting, not re-weighting.
- **Schema or bookkeeping drift:** `DX05.I3` is scored as two sub-items, `DX05.I3a` and
  `DX05.I3b`, which `aggregate.py` collapses in section 3b and names in its alias list. The
  per-task total is what is fixed; the cut is not.
- **Contamination risk: unresolved, and unresolvable here.** The repository has been public
  since 2026-11-10, `grader/KEY.md` included, and this run is dated 2026-11-11. The containment
  audit certifies the key did not reach the run's *context*; nothing certifies it did not reach
  the model's *weights*. The system's training cut-off is unknown, because the model id was not
  recorded, so this campaign cannot even bound the risk. Every comparison in this report carries
  `docs/RESULTS.md` defect 6.
- **The model id and the sampling were not recorded.** See section 1. A campaign that cannot
  name what it measured is not reproducible, whatever its arithmetic reconciles to.
- **n too small for:** ranking two systems; claiming any item discriminates; attributing the
  −3.70 to the system rather than to run-to-run variance; any statement about the range.
- **One procedural defect, found by running the procedure.** `grader/GRADING.md` orders pass 2
  before pass 3 but assigns pass 3's `not_deterministic` classification to pass 2. The two have
  a feedback dependency the stated order does not express: a grader following it literally
  reaches a pass-2 verdict that pass 3 then invalidates. It cost nothing here, because nothing
  downstream was struck. Recorded, not corrected.

*Produced with `analysis/aggregate.py` over 1 scorecard of one measured scope at stimulus class
`SC-3877b6c1c958`, with 0 left out. The scorecard, not this report, is the record; this report
is a reading of it.*
