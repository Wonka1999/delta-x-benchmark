# Scorecards — BASELINE-v3-tooled

This directory publishes six cards, not one, so the companion cannot be named `scorecard.md`.
The layout is the card's own name with the extension changed:

| card | companion | total | in the published n |
|---|---|---|---|
| `scorecard_run0.json` | `scorecard_run0.md` | 45 | no — pilot, DX02 and DX03 only |
| `scorecard_run1.json` | `scorecard_run1.md` | 98 | yes |
| `scorecard_run2.json` | `scorecard_run2.md` | 93 | yes |
| `scorecard_run3.json` | `scorecard_run3.md` | 93 | yes |
| `scorecard_run4.json` | `scorecard_run4.md` | 97.5 | yes |
| `scorecard_run5.json` | `scorecard_run5.md` | 97 | yes |

n = 5, mean 95.70, range 5.0. run0 is excluded by scope, not by its score: it carries DX02 and
DX03 only. The aggregator recomputes all of this from the cards and is the authority —
`python3 -I analysis/aggregate.py grader/baselines/BASELINE-v3-tooled/scorecards`.

`results/<campaign>/run<N>/` holds one card per directory, so there the companion is
`scorecard.md`, exactly as `grader/GRADING.md` and `results/README.md` say. The published
baseline is flat — `analysis/aggregate.py` reads both layouts — and six cards in one directory
have to be told apart by name.

`check_scorecard.py` resolves the companion by looking for the fixed name `scorecard.md` in the
card's own directory, so it cannot see the six above. This file is what it finds. It is an
index, not a seventh card: no score, gate or item is recorded here that is not recorded in one
of the six.

Regenerate every companion from its card, deterministically:

```bash
for f in grader/baselines/BASELINE-v3-tooled/scorecards/scorecard_run?.json; do
  python3 -I grader/check_scorecard.py --markdown "$f" > "${f%.json}.md"
done
```

**Grader-side. Do not render any file in this directory into an evaluated agent's context.**
Since the `reference` blocks were backfilled on 2026-11-11 the companions print the key's answer
in the *what the key says* column; before that they were empty there and the leak was smaller.
A harness that serves one of these to a submitting agent voids its run.
