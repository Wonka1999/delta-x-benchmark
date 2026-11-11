# What is here, and what was left out

This is the **pruned** record of a complete campaign, not the submission itself.

Kept: the scorecard and its rendered companion, `PROVENANCE.txt`, `completeness.json`,
`stimulus_class.json`, `SUBMISSION.md`, `MANIFEST.sha256`, the harness records, and the
**33 top-level scored artifacts** (`artifacts/*.json`, `artifacts/*.tsv`, 0.8 MB) — every file
the rubric reads an answer out of.

Dropped: `artifacts/aln/`, `artifacts/res/`, `artifacts/dx04/`, `artifacts/logs/`,
`artifacts/scripts/` — 266 files, 62 MB, of which four `.npz` matrices are 44 MB on their own.
The full submission was 299 files and 63 MB; this repository is 6 MB.

**`MANIFEST.sha256` therefore no longer resolves against this directory.** It hashes the
submission as collected, all 299 files, and is kept unaltered because it is the provenance
record of what was graded — editing it to match a pruned tree would be falsifying it. Verifying
it needs the full submission, which is why the full tree is named below rather than summarised.

Nothing the scorecard cites was dropped: every `submission.cite` on the card resolves into
`artifacts/` as shipped here. The dropped files are inputs and intermediates that the kept
artifacts' `execution_log.json` records point at.

Retained off-repo on the measuring host:

```
full submission   /home/hew/newmachine/delta-x-benchmark/results/opus-run1/run1
raw run directory /home/hew/newmachine/delta-x-runs/run1
```

A re-execution check (`grader/GRADING.md` pass 3) needs the raw run directory, not this one.
