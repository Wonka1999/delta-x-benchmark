# DELTA-X v2.2 — the stability measurement, nine campaigns

**What this directory is.** Nine complete campaigns run on 2026-12-01 against DELTA-X v2.2,
three systems × three repeats, one campaign at a time. For each: the system's own answers as it
wrote them, the harness record of how every stage ended, and the deterministic score with its
per-row trace.

**What it is for.** It is the evidence behind one result: **this instrument's run-to-run spread
is larger than the differences it was about to be used to rank**, so no ranking may be published
from it. The adjudication is `grader/FIXSPEC-3.md` D29; the reader-facing version is
`docs/RESULTS.md`.

| system | r1 | r2 | r3 | mean | **range** |
|---|---|---|---|---|---|
| Opus | 85.00 | 89.00 | 82.00 | 85.33 | **7.00** |
| Sonnet | 82.00 | 78.00 | 73.00 | 77.67 | **9.00** |
| Haiku | 47.25 | 65.25 | 33.25 | 48.58 | **32.00** |

Computed lane, 89 points, against a 6.0 run-to-run floor. `scores.md` has every row.

## What is in each campaign directory

| | |
|---|---|
| `artifacts/` | **the answers.** Everything the system wrote in its working directory — the typed artifacts the briefs ask for, plus every script, log and intermediate file it produced getting there. Nothing is curated. |
| `fragment.json` | **the score.** `grader/autoscore.py`'s card fragment: every computed row with its award, the rule that produced it and the records it read. |
| `harness/` | the per-stage records (`s1.json` … `s5.json`), stdout, stderr and transcripts, and the pre-registration seal at open and close. |
| `completeness.json` | which artifact each task required, and whether it arrived. |
| `excluded.json` | what the collector did **not** copy, with why. See below. |
| `MANIFEST.sha256` | a digest per file. |
| `SUBMISSION.md`, `PROVENANCE.txt`, `stimulus_class.json` | what was run, against which stimulus, on what host. |

## How to re-derive any number here

```bash
python3 -I grader/autoscore.py results/v23-stability/v23-opus-r1 \
        --seal results/v23-stability/v23-opus-r1/harness/prereg_seal_close.json
```

It is deterministic against `grader/key/answers.json`; the fragment in the directory is that
command's output. Every awarded row carries a `trace` naming the check and a `cites` naming the
records it read, so a disagreement can be taken to a specific record rather than to the total.

## What these fragments are not

They are **card fragments, not finished scorecards.** 89 of the 100 points are arithmetic and
are here. The other 11 — `DX05.I1` (judged, 8) and `DX05.I3a` (matched, 3) — are `awarded: null`
in all nine, identically, and **were never graded for these campaigns**. The stability
measurement was conducted on the computed lane alone, so every number in this directory and in
`scores.md` is out of 89 and never out of 100. `grader/check_scorecard.py` will report a card
built from one of these fragments as UNGRADED until a grader fills those two rows and runs the
five passes of `grader/GRADING.md`; that refusal is correct and is not a defect in this data.

## What was excluded, and why it is recorded

`v23-opus-r2` set a Hugging Face cache inside its working directory and downloaded the ESMFold
weights there. Collected verbatim, that submission was **16 GB** — 8.4 GB of model weights
stored twice — against 12–45 MB for the other eight, with the same few hundred kilobytes of
scored JSON. `harness/collect_submission.py` now skips tool caches and any single file over
`--max-file-mb` (64 by default) and writes `excluded.json` in every submission naming what it
dropped and how large it was. The file is written even when nothing was excluded, so an empty
list is a statement rather than a silence.

Nothing excluded is read by any scored rule: re-collected without the cache, `v23-opus-r2`
scores 89.00, exactly as it did before. If a typed artifact ever appears in an `excluded.json`,
that is a defect in the exclusion list and not a property of the submission.

## Containment

These directories hold **answers**. They are designer-side and must never be placed in the
context of a system being evaluated — the same rule that governs `grader/` and `docs/`. The
briefs under `tasks/` are the only agent-visible part of this package.
