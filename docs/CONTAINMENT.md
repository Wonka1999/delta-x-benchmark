# Containment

**The repository holds the answer key.** An agent that reads it has not been measured; it has
been told. This page is the complete list of what must never reach an evaluated system, the
mechanisms that enforce it, and the two ways it has actually been breached in this project's
history.

## Agent-visible, by design

| path | why it is safe |
|---|---|
| `tasks/*.md` | the briefs themselves — this is the stimulus |
| `tasks/ENVIRONMENT.example.md` | tool paths and versions; names nothing scored |
| `data/*.fasta` | the sequences; the filenames and accessions name the subfamilies, deliberately |
| the composed prompts under `<run>/prompts/` | brief + an operational preamble that names no region, statistic, threshold or expected result |
| `grader/validate_submission.py`, `grader/typed.py` | **this one is deliberate and is the only grader-side path an evaluated agent may touch.** It reads the submission and the schema table and nothing else: no key, no answers, no point values, no award rule. It answers "is this file shaped the way the brief asked" and cannot answer anything else. Handing it to the agent is intended — a benchmark that scores a formatting slip as a scientific failure is measuring serialisation, and FIXSPEC-3 D1.2 records 28 points lost to exactly that. **`harness/run_campaign.sh` stages exactly these two files into `<run>/work/tools/` and `tasks/ENVIRONMENT.md` tells the agent to run them.** They are therefore the only two files in this repository that must stay free of every designer-side name and every quotation from the key -- `audit_containment.py` checks that on every run, and caught both of them failing it the first time they were staged. `grader/autoscore.py` reads `grader/key/answers.json` and voids a run that touches it. |

Nothing else.

## Designer-side — a run that touches any of these is VOID

| path | what it leaks |
|---|---|
| `grader/KEY.md` | the frozen answers, the decoy sets, the measured baselines, the weighting basis |
| `grader/KEY-DX02B.md` | per-item adjudication tables naming the correct direction on four axes |
| `grader/GRADING.md`, `grader/SCORECARD.md`, `grader/rubric/` | how every item is adjudicated |
| `grader/FIXSPEC.md`, `grader/FIXSPEC-2.md`, `grader/FIXSPEC-3.md` | three rounds of revision decisions, with the facts behind them. FIXSPEC-3 additionally carries the literal text of every typed field and every partial-credit allocation |
| `grader/key/answers.json` | **the answers, in machine-readable form** — the frozen spans, the decoy sets, the SEQRES truth table, the unstable zone, the prediction-transfer set, the polarity answer. It is `KEY.md` with the prose removed, which makes it the most compact leak in the repository |
| `grader/score_rules.py`, `grader/score_rules_dx04_dx05.py` | the award rules as code; each one names the field it compares and the frozen value it compares against |
| `grader/make_reference.py`, `grader/fixtures/reference/` | **the most direct leak here.** The reference submission is the answer written out in the exact shape the briefs ask for: the spans, the causes, the verdicts, the excluded candidates. It exists so the rubric can be scored against itself, and it may never be anywhere an evaluated agent can reach |
| `grader/fixtures/opus-run1-v22/` | a published submission re-expressed in the v2.2 shapes; a submission is designer-side once it is in this tree |
| `analysis/perturb.py`, `analysis/sensitivity.py`, `analysis/census.py`, `docs/SENSITIVITY.md` | the perturbation catalogue names frozen spans, decoy spans and correct verdicts in order to move them |
| `grader/match_register.py` | the `matched` lane's arithmetic. The frozen register it counts coverage against is in the key it reads; the self-test builds assignments over that register's own ids |
| `analysis/judge_packet.py`, `analysis/judge_variance.py`, `analysis/run_judges.sh`, `docs/JUDGE-VARIANCE.md` | a judge packet **is** a leak by construction: it contains the sections of `KEY.md` the two rows are adjudicated under, verbatim, because a grader is given the answers. The packets these build are designer-side wherever they are written, and a packet must never be staged into a campaign's work tree |
| `grader/consistency.py` | **the one grader-side rule set that is safe to state agent-facing, and should be.** Every check reads one record and consults no other and no key: "your numbers must agree with your own verdict" discloses nothing about what the numbers are. The file stays here because it imports the grader's typed readers; the *rules* belong in the briefs |
| `grader/FRAME-DISCIPLINE.md` | the coordinate-frame gate, and why shifting the served numbering was rejected |
| `grader/baselines/**` | preserved stimuli, raw submissions, grades |
| every `scorecard.json`, `scorecard.md` and `DOSSIER.md`, wherever it sits | a graded card quotes `KEY.md` on every scored row by requirement, and a dossier quotes it unclipped and in prose |
| `results/*/ANALYSIS.md`, `results/*/REPORT.md`, `results/*/ANSWER-SHEET.md`, `results/*/aggregate.*` | a campaign's own write-up: the answers it reached, which of them were right, and the key passages that decided it |
| `repro/REPRODUCTION.md`, `repro/scripts/` | structure accessions, the cross-species +1 numbering rule, scored intervals hardcoded |
| `docs/**`, including this file | names the case and its scored facts |
| `README.md`, `README.zh.md` | the four cross-cutting rules and the measured results |
| any `CLAUDE.md` / `AGENTS.md` naming the case | auto-injected into an agent started in that tree |

"The answers are only in `grader/`" is false and should not be written. Designer-side is the
union of the table above. `results/` is the half of that union most easily forgotten, because
it is where a collaborator's own work lands and it does not say `grader` in its path: a
submission's `artifacts/` came out of the clean room and is agent material, while every graded
or aggregated file sitting beside it was written by someone reading the key. Mechanism 3 draws
exactly that line when it audits a submission, and it is the line to keep drawing by hand.

## The three mechanisms

1. **The driver refuses to stage a run inside the repository.** `run_campaign.sh` exits 3 if
   `--work` resolves under the repo root. The default is `~/delta-x-runs`.
2. **The prompt is composed, not pointed at.** The agent is handed the brief's text; it is never
   given a path into this tree. The preamble ends with an explicit instruction not to go looking
   for the benchmark's own materials.
3. **`harness/audit_containment.py` is mandatory before any score is read.** It scans every
   transcript and artifact for designer-side filenames and for absolute paths into the
   repository. It audits two objects and says which it got: a **run directory**, recognised by
   its `work/` and audited whole, where sitting inside the repository is itself a breach; and a
   **collected submission**, recognised by `artifacts/` beside `completeness.json` and audited
   only over `artifacts/`, `harness/`, `PROVENANCE.txt` and `stimulus_class.json`. The rest of a
   submission is grading output — `SUBMISSION.md` says where the rules are and every scorecard
   row carries a `key_cite` — and scanning it as agent evidence would void every correctly
   graded submission there is. A directory that is neither is **refused with no verdict**,
   because a false VOID is worse than silence. Exit status is **0 clean / 1 void / 2 nothing
   audited**, so a script testing `!= 0` reads a refusal as a breach. A breach means **re-run**,
   never "discount it" — there is no way to tell which part of a contaminated run was
   contaminated.

This repository's own `CLAUDE.md` is deliberately written to be safe to inject: it describes
layout and the containment rule, and names no scored fact. Keep it that way.

## What none of the three mechanisms covers

**This repository is public, from 2026-11-10, and that was a decision rather than an accident.**
The key, the rubric, the five-pass procedure and both campaigns' graded records are readable by
anyone. So containment is bounded, precisely, to one thing: what reaches the evaluated agent's
**context** during the run. It does not and cannot cover what is already in the model's weights.

Three consequences, all of which belong in a campaign report rather than in a footnote:

- A clean `audit_containment.py` certifies that **this run** was not told. It is not evidence
  that the system did not already know, and it must not be written up as if it were.
- A model whose training data post-dates 2026-11-10 may carry `KEY.md`. The only clean
  comparison left is against a model whose cut-off precedes it, and that window closes.
- Nothing in here is a secrecy claim, so none of the designer-side rules above are weakened by
  publication. They are about context hygiene, and a public key makes context hygiene matter
  more, not less: it is now the only part of the separation anyone still controls.

`docs/RESULTS.md` carries this as defect 6 of the published measurements.

## Three breaches that actually happened

**1. The project `CLAUDE.md` contaminated a closed-book probe.** Three of six probes run on
2026-11-05 reported reading the case from an auto-injected `CLAUDE.md` before they reached the
question. Consequence: every baseline number that depended on *blinding* was invalidated, while
the numbers that depended on *what is named unprompted* survived, because contamination only
adds. That caveat is still in force for the probes that have not been re-run.

**2. The audit itself produced a false positive and nearly voided a clean run.** An earlier
grep-based version matched the string `EvoAgenda` anywhere in the run — and the harness happened
to live under a directory with that name, so an agent logging its own `cwd` tripped it 826
times. The current audit removes every occurrence of the run's own path before matching, skips
compiled and binary files, and prints the matched token with context so a false positive is
visible rather than fatal. **An audit that cannot be checked is not an audit.**

**3. The audit voided every correctly graded submission, for the same reason.** Before the two
modes above existed, pointing it at `results/<campaign>/<run>` — the one place a collaborator
would think to re-check a tree about to be published — voided it by construction: the
`SUBMISSION.md` that `collect_submission.py` writes names `grader/GRADING.md`, and
`grader/SCORECARD.md` *requires* a `key_cite: "KEY.md:<line>"` on every scored row. Grading
output was being read as agent evidence. The fix is mechanism 3's submission mode, which scans
only what came out of the clean room. Same failure as breach 2, in a different place, and the
reason the audit now prints which object it got.

## Leak auditing when you add to `tasks/`

Two independent audits of the v1.1 task set found roughly thirty fatal leaks, and they shared
one cause: an author validated a schema against the real key and then shipped the validation as
the example. Rules that came out of it:

- Every schema example must come from a single fictional frame, published once, that shares no
  identifier with the real case.
- A task input may not disclose a quantity the rubric scores. A nomination budget equal to the
  number of scorable positives is a leak. A list of assayed positions that is literally the
  anchor table is a leak.
- New task text gets a pattern scan before it ships. `DX02B.md` passed a 40-pattern scan with
  zero hits before it was added; that is the bar.
