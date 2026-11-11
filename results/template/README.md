# Campaign template

**There is nothing to copy.** `harness/collect_submission.py --out results/<campaign>/run1`
creates the run directory and everything in it that is not yours to write, including the empty
`artifacts/` and `harness/` this template holds. The directory survives as a reference for the
shape, not as a step in the pipeline.

The shape, and who produces each part:

| file | produced by |
|---|---|
| `run1/PROVENANCE.txt` | `harness/run_campaign.sh` |
| `run1/artifacts/` | the run itself, copied by `collect_submission.py` |
| `run1/harness/` | the adapter's result records, copied by `collect_submission.py` |
| `run1/SUBMISSION.md`, `completeness.json`, `MANIFEST.sha256` | `collect_submission.py` |
| `run1/scorecard.json` | `grader/check_scorecard.py --skeleton`, then **you**, following `grader/GRADING.md` |
| `run1/scorecard.md` | **you** — the companion written for someone who cannot read the key |
| `aggregate.md`, `aggregate.csv` | `analysis/aggregate.py` |
| `REPORT.md` | **you**, from `analysis/REPORT_TEMPLATE.md` |

A `scorecard.json` that does not pass `grader/check_scorecard.py` is reported as **ungraded**,
not as a low score.
