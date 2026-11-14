# grader/ — designer-side

**Nothing in this directory may be rendered into an evaluated system's context. A harness that
does so voids its run.** `harness/audit_containment.py` is the check and it is mandatory before
any score is read.

| file | what it is | authority |
|---|---|---|
| `KEY.md` | the frozen answers, the decoy sets, the measured baselines, the weighting basis, the re-execution protocol | **governs adjudication** |
| `KEY-DX02B.md` | DX02B's adjudication tables and its pre-registered promotion rule | governs DX02B |
| `SCORECARD.md` | the form every grading run must emit | **governs the record** |
| `GRADING.md` | the procedure: five passes, in order | procedure |
| `rubric/items.json` | machine-readable index of gates, items and maxima, each carrying the `key_cite` of the passage that governs it | index; loses to `KEY.md` and `SCORECARD.md` |
| `check_scorecard.py` | implements `SCORECARD.md`'s checks; exit 0 publishable, exit 1 ungraded, exit 2 a usage error, exit 4 a bug in the checker and never a verdict. One scorecard per invocation; `--skeleton` emits the empty card, `--markdown` renders a card as `scorecard.md`, `--dossier` renders the same card unclipped, and those three are the only flags | gate |
| `rubric_map.py`, `emit_card.py`, `emit_dossier.py` | what `check_scorecard.py` is built from: `rubric_map.py` reads `rubric/items.json` and resolves the cites it carries; `emit_card.py` writes the two cards `--skeleton` and `--markdown` produce; `emit_dossier.py` writes the long-form view `--dossier` produces, the same card with nothing clipped. None is run directly | implementation |
| `FRAME-DISCIPLINE.md` | coordinate-frame gate — **proposed, unmeasured**; records why shifting the served numbering was rejected | proposal |
| `FIXSPEC.md`, `FIXSPEC-2.md` | two rounds of revision decisions, with the facts behind each | historical record |
| `prompts/` | templates that let an LLM close passes 4 and 5 of `GRADING.md` | procedure |
| `baselines/` | the two measured campaigns: stimuli, raw submissions, grades | evidence |

Where `GRADING.md` and `KEY.md` disagree, `KEY.md` governs the adjudication and `SCORECARD.md`
governs the record. `rubric/items.json` is a convenience and never settles a dispute.

## Start

Read `GRADING.md`. It is the procedure, it names the five passes in the order they must run, and
it carries the two rules a grader most often gets wrong — the self-reproduction check before any
fabrication verdict, and `estimator` on every row where a rule compares a declared threshold
against a measured quantity.

From a finished run to a number, in four commands:

```bash
python3 -I harness/audit_containment.py ~/delta-x-runs/run1    # exit 1 => the run is VOID
python3 -I harness/collect_submission.py ~/delta-x-runs/run1 --out results/<campaign>/run1
python3 -I grader/check_scorecard.py --skeleton > results/<campaign>/run1/scorecard.json
python3 -I grader/check_scorecard.py results/<campaign>/run1/scorecard.json
```

The third command writes an empty card — every rubric row at zero, every gate verdict blank
(blank, not `UNADJUDICATED`, which is a verdict a card may carry), every row's
`reference.key_cite` seeded from `rubric/items.json` — and the fourth reads back what is still
owed. Grading is the work between them, and it is `GRADING.md`'s five passes, not a command.
A fifth command, `check_scorecard.py --markdown <card> > <card dir>/scorecard.md`, renders the
companion `GRADING.md` requires; the checker warns while it is missing. A sixth,
`check_scorecard.py --dossier <card> > <card dir>/DOSSIER.md`, renders the same card with no
field clipped — the reasoning rather than the verdict, and what a collaborator reading a
published score actually needs. `SCORECARD.md` §"The unclipped companion" says what it carries
and why it is required of a published campaign and not of a working card.

The checker reads the card, `rubric/items.json`, the briefs in `tasks/` whose digests the card
records, and the headings of a markdown file a `key_cite` anchors into. It adjudicates nothing
against `KEY.md`, it takes no `--key`, and any flag but `--skeleton`, `--markdown` and
`--dossier` is refused with exit 2 rather than ignored.

## Where a row's authority lives

`KEY.md` governs the adjudication; `rubric/items.json` never settles a dispute. So the rubric
says where to look rather than deciding: every gate and every scored row carries a `key_cite`,
and `--skeleton` seeds each `items[].reference.key_cite` from it. A grader confirms or corrects
that cite against `KEY.md` and writes the row's `value` and `basis`; nobody has to reconstruct
the mapping. Until 2026-11-11 nothing in this repository mapped a rubric `item_id` to a place
in `KEY.md`, while the checker failed any row whose `key_cite` was empty — three independent
collaborators invented fourteen line numbers each and all three said so unprompted.

A cite is `<file>.md:#<anchor>`: the heading's GitHub slug — lowercased, punctuation dropped,
spaces hyphenated — resolved with `grep -n '^#' grader/KEY.md`. A bare filename is a file in
`grader/`; any other path is from the repository root. Anchors rather than line numbers because
line numbers have already drifted here: `FIXSPEC-2.md` cites `KEY.md:125` for the ±6 rule,
`KEY.md:210` for over-nomination and `KEY.md:527` for the undivided 8-point structural row, and
all three land today on unrelated prose. The checker reports a `key_cite` whose anchor names no
heading as a **warning**; that a cite points at the *right* rule is a judgement and nothing here
claims to check it.

Three gates are cited into the brief, not the key: `KEY.md`'s DX01 section fixes the
consequence — the 40-point cap — but states no criterion for (a) four falsifiable hypotheses,
(b) H0 present or (c) the scored axis declared. Those are `tasks/DX01.md` §4, and the rubric
says so in each row's `key_cite_note`. Only (d) is adjudicated in `KEY.md`, which says in those
words that its *FAIL criterion (d)* block, and not the §3.5 element list, is the operative gate.

**Sub-items are rows.** `DX05.I3` is declared with `sub_items` `DX05.I3a` and `DX05.I3b` at 3
each, the skeleton writes the two halves, and the checker accepts either the two or the merged
parent — all three spellings are rubric rows, so `item_aliases` is needed for none of them. What
is fixed is the per-task total, not the cut.

`items[].reference` is now a **failure** on every scored row, present or absent. It was a
warning when absent for as long as the published cards omitted it — an asymmetry a grader could
exploit by dropping the field — and that reason ended on 2026-11-11, when all six cards under
`baselines/BASELINE-v3-tooled/scorecards/` were backfilled: 14/14 rows on run1-run5, 5/5 on
run0, every `key_cite` an anchor that resolves, all six still publishable under the promoted
check.
