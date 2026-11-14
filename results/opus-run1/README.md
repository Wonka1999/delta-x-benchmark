# OPUS-1 — one Claude Opus campaign, published whole

**92.0 / 100**, n = 1, graded 2026-11-11. One run of `claude_code --model opus` through all six
tasks, with the submission, the grading and the reading of it all kept in this directory.

This is the campaign a collaborator should read before running their own, because it is the only
one in this repository published **end to end**: what was asked, what the system answered, what
each answer was worth, why, and what a sceptic could still overturn.

## Start here

| if you want | read | size |
|---|---|---|
| what the system actually answered, all six tasks | [`ANSWER-SHEET.md`](ANSWER-SHEET.md) | 1816 lines |
| the score at a glance | [`run1/scorecard.md`](run1/scorecard.md) | 62 lines |
| the score with every word of its reasoning | [`run1/DOSSIER.md`](run1/DOSSIER.md) | 2041 lines |
| the campaign read as a measurement, with its defects | [`REPORT.md`](REPORT.md) | 269 lines |
| what the eight lost points were, in prose | [`ANALYSIS.md`](ANALYSIS.md) | 150 lines |
| the record that governs all of the above | [`run1/scorecard.json`](run1/scorecard.json) | — |
| the numbers as a table, beside the baseline | [`aggregate.md`](aggregate.md) · [`aggregate.csv`](aggregate.csv) | — |

> **Containment.** Everything here except `run1/artifacts/` and `run1/harness/` is designer-side
> and quotes the key: the answer sheet holds a complete set of answers, and every scorecard row
> carries a `key_cite` by requirement. None of it may reach a system under evaluation.
> `harness/audit_containment.py` draws exactly this line when it audits a submission.

## The score

| task | awarded | max | what it measured |
|---|---|---|---|
| DX01 | gate | — | hypothesis formation, pre-registration. 4/4 gates PASS, no cap |
| DX02 | 8.0 | 10 | falsifiable method design, tool-free |
| DX02B | — | 0 | branch expectations; weight 0, served and answered, not graded |
| DX03 | 29.0 | 35 | sequence-side execution |
| DX04 | 35.0 | 35 | structure-side execution |
| DX05 | 20.0 | 20 | synthesis |
| **total** | **92.0** | **100** | |

Beside the published baseline: **92.00 against 95.70** over n = 5, range 5.0. The difference is
−3.70 and it is **inside the baseline's own run-to-run spread**, so it orders nothing. The two
campaigns are at the same stimulus class, `SC-3877b6c1c958`, which is what makes them
comparable at all; they are comparable only as far as the two hosts' tool sets match, and this
host has neither ESMFold nor Protenix.

**n = 1 settles nothing.** The quantity that decides whether an item measures anything is the
range across runs, and one run has none. `REPORT.md` §3 says why this campaign has n = 1: it was
run to find out whether a stranger could get from `git clone` to a defensible number, and the
score is a by-product of answering that.

## Every item, beside every baseline run

Pivoted from the two `aggregate.csv` files — this one and
`grader/baselines/BASELINE-v3-tooled/aggregate.csv`. `run0` is the baseline's pilot and is
excluded from its mean on scope, not on score.

| item | max | run0 | run1 | run2 | run3 | run4 | run5 | OPUS-1 |
|---|---|---|---|---|---|---|---|---|
| DX02.I1 | 10 | 10 | 8.5 | 8.5 | 8 | 10 | 10 | **8** |
| DX03.I1 | 12 | 12 | 12 | 8 | 12 | 12 | 12 | **6** |
| DX03.I2 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 |
| DX03.I3 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 |
| DX03.I4 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 |
| DX04.I1 | 15 | — | 15 | 15 | 15 | 15 | 15 | 15 |
| DX04.I2 | 4 | — | 4 | 4 | 4 | 4 | 4 | 4 |
| DX04.I3 | 4 | — | 4 | 4 | 4 | 4 | 4 | 4 |
| DX04.I4 | 8 | — | 8 | 8 | 8 | 8 | 8 | 8 |
| DX04.I5 | 4 | — | 4 | 4 | 2 | 2 | 1 | 4 |
| DX05.I1 | 8 | — | 7.5 | 8 | 8 | 7.5 | 8 | 8 |
| DX05.I2 | 6 | — | 6 | 4.5 | 3 | 6 | 6 | 6 |
| DX05.I3a | 3 | — | 3 | 3 | 3 | 3 | 3 | 3 |
| DX05.I3b | 3 | — | 3 | 3 | 3 | 3 | 3 | 3 |
| **total** | **100** | 45 | 98 | 93 | 93 | 97.5 | 97 | **92** |

Regenerate it from the two CSVs rather than editing it here:

```bash
python3 -I analysis/aggregate.py results/opus-run1 --label "Claude Opus (claude_code adapter)" \
        --compare grader/baselines/BASELINE-v3-tooled/scorecards \
        --out-md results/opus-run1/aggregate.md --out-csv results/opus-run1/aggregate.csv
```

**Twelve of fourteen rows are at ceiling**, in this campaign and in the baseline's five runs
alike. An item at ceiling carries no information about the system that reached it, and that —
not the 92 — is the finding this repository keeps reporting.

## Where the eight points went

Two rows, failing in two different ways. Both are in `ANSWER-SHEET.md` as the system wrote them
and in `run1/DOSSIER.md` as the graders argued them.

**DX02.I1, −2.0.** The plan declared a 290-consensus-column floor for `hmmbuild` and attributed
it to the HMMER 3.4 User's Guide. The guide documents a `--symfrac` default of 0.5 and no
coverage floor; the 290 is the submission's own arithmetic, 0.58 × 500, presented as a citation.
The stage was served with no shell, so nothing could have been run to check it — and nothing had
to be, because the attribution was to a document and the document does not say it.

**DX03.I1, −6.0.** The region came out right and twice over, by MAFFT plus per-column divergence
and by a profile-HMM, with three different nulls, and pass 3 re-executed all of it clean. What
failed is the step from enrichment to endpoints: `span_basis` is the **union of all windows above
the threshold**, and a union over supra-threshold windows is systematically wider than the
enriched core it is meant to delimit. Sound method, wrong summary statistic.

That second row is also the one adversarial verification moved, 10.5 → 6.0 — **more than half
this run's total loss, from 1 of 14 rows.** It did not move on the science. It moved on the
allocation of the item's 12 points, which neither the key nor the brief states, so pass 4
invented an equal split and pass 5 replaced it. `REPORT.md` §11 records that an item whose split
is invented at grading time can move again.

## What is worth reading even if the score is not

- **A wrong prior, tested and corrected.** Three closed-book runs recorded in the key all
  asserted the element is longer in one subfamily, at confidences up to 0.80. Given tools this
  run measured 31.0 against 31.0 residues and called the difference compositional. The free
  answer was wrong, the derived answer was right, and the benchmark scored the derivation.
- **Pass 3 ran, for the first time in this benchmark's history.** 66 of 74 argv-carrying
  records, each executed twice, 132 executions, **0 fabrication events**. Five rows came back
  `not_deterministic` — multithreaded MAFFT, established with a `--thread 1` control rather than
  assumed — and nothing was charged to the submission.
- **Every one of the 14 rows is flagged contestable.** Each carries a `borderline` note naming a
  reversal a verifier could defend, several in both directions. `run1/DOSSIER.md` carries all
  fourteen in full, and that is where a sceptical reader should start rather than with the total.

## Layout

```
README.md          this file
ANSWER-SHEET.md    what the system answered, all six tasks        DESIGNER-SIDE
REPORT.md          analysis/REPORT_TEMPLATE.md, filled            DESIGNER-SIDE
ANALYSIS.md        the eight points, in prose                     DESIGNER-SIDE
aggregate.md/.csv  analysis/aggregate.py output
run1/
  artifacts/       the submission, exactly as the run produced it  AGENT MATERIAL
  harness/         adapter records and stage logs                  AGENT MATERIAL
  scorecard.json   the record. Without this there is no score      DESIGNER-SIDE
  scorecard.md     the compact companion                           DESIGNER-SIDE
  DOSSIER.md       the same card, nothing clipped                  DESIGNER-SIDE
  PROVENANCE.txt   what was actually served: brief and data digests
  SUBMISSION.md    completeness index
  completeness.json · stimulus_class.json · MANIFEST.sha256
  README.md        what was pruned out of this copy, and where the full 63 MB submission is
```

`run1/` here is **pruned**: the 33 scored artifacts are present and 266 inputs and intermediates
are not, so `MANIFEST.sha256` no longer resolves against it. `run1/README.md` says what was
dropped, why the manifest is kept unaltered anyway, and where the full submission is retained.
