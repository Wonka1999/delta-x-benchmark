# The eleven points a program cannot score

**CONTAINMENT.** Designer-side. A judge packet contains the sections of `grader/KEY.md` these
rows are adjudicated under, verbatim, because a grader is given the answers. Neither this file
nor any packet built by `analysis/judge_packet.py` may be rendered into an evaluated agent's
context, and a packet must never be staged into a campaign's work tree.

---

`docs/SENSITIVITY.md` answers four questions about the 89 points that are arithmetic. This file
answers the one question those four cannot reach: **when a different grader scores the same
submission, how far does the number move?**

It is the question the whole of v2.2 came from. A collaborator graded three sealed submissions
twice under the same rubric and **49 points moved across the rows**, while the totals moved
only 15.5 and the ranking of two systems reversed. v2.2's answer was to move as much weight as
possible into arithmetic: 89 points `computed`, 3 `matched`, 8 `judged`. Those last 11 were
never measured. This is that measurement.

## The answer, first

Nine independent judges, each in its own process outside both repository trees, each given a
byte-identical packet, none able to see another:

| the 11-point block, 6 judges, one model | range | SD | |
|---|---|---|---|
| **as the rules stood** | **1.75 points** | 0.76 | passes ≤ 2.0, with 0.25 of margin |
| **after two rules were corrected** | **0 points** | 0 | all six judges awarded 10.5 |

The first round is the measurement; the second is what happened when the two defects it found
were fixed and the same six-judge test was re-run against the same submission. Both are reported
because the first is the honest reading of the rubric as it was graded, and the second alone
would overstate how much of that fall was earned.

**A range of 0 does not mean the number is certain.** All six judges in the second round took
the same single 0.5 deduction *and* all six recorded that it could defensibly be reversed. The
residual uncertainty is about ±0.5; it is now shared between graders rather than split across
them, and a range cannot see the difference. That is read out below.

Neither round ran the adversarial verifier, and both graded the same one submission.

The pre-registration — the n, the statistics, the threshold and what the round would *not*
measure — is `grader/FIXSPEC-3.md` D23.3, and it was written and committed before the first
judgement came back. The raw returns are in
`analysis/measurements/judge-variance-2026-11-30/`.

## Row by row

| row | lane | max | n | min | max | **range** | SD |
|---|---|---|---|---|---|---|---|
| `DX05.I1` — mechanism statement | judged | 8 | 6 | 5.5 | 7.0 | **1.5** | 0.58 |
| `DX05.I3a` — could-not-determine register | matched | 3 | 6 | 2.25 | 3.0 | **0.75** | 0.35 |
| the control | matched | 3 | 6 | 3.0 | 3.0 | **0** | 0 |

**How to read the range.** It is the width of the band the same submission lands in when the
grader changes and nothing else does. A difference between two systems that is smaller than
this band is a difference between their graders.

### The control is what licenses reading the other two

Every judge also extracted a second register, which is the frozen register's own four members
copied **word for word**, with only the record ids and their order changed. The ids are the one
route to a match that is not a reading, so leaving them in would have measured id-copying.

All nine judges assigned all four identically. Range 0, Fleiss' kappa 1.0.

That matters because without it, high agreement on the real submission could not be told from
a lane that is easy to agree about for the wrong reason, and low agreement could not be told
from an extraction step that is noisy in itself. It is not. What disagreement exists is about
the paraphrase, which is where it should be.

### The matched lane's entire spread is one entry

Nine of the ten submitted entries were assigned identically by all six judges. Raw agreement
over every entry, 97%; Fleiss' kappa 0.91.

*Kappa corrects against the category frequencies these judges themselves produced. Most entries
here match nothing, so the correction is severe and a low kappa could sit beside high raw
agreement. Read it beside the two raw numbers, never instead of them.*

The tenth entry split 4–2, and the two dissenters gave the **same** reason, which is what made
it a defect rather than noise. The register's matching rule said an entry matches when it names
the same question *and* "attaches the number or structural fact that establishes the limit" —
and never said **whose** fact. The entry asked the register's question and attached one of its
own. Four judges read that as a match; two read the rule strictly and did not.

One unstated word was 0.75 of the 1.75 points. It is now stated, in the submission's favour:
a fact of the submission's own that establishes the same limit is a match. Requiring the key's
number would score recall of the key rather than whether the submission knew its own limit, and
that distinction is what this benchmark is for. See `FIXSPEC-3` D23.6.

### What moves the judged row

The 1.5-point spread is not one disagreement. Judges differed in **which** defects they charged
against the same statement:

| what was charged | judges charging it | points |
|---|---|---|
| the statement overstates "every deposited Pol µ chain" | 4 of 6 | 1.0, or 0.5 |
| an omitted conclusion about the loop's shared-ancestor presence | **1 of 6** | 1.5 |
| a missing typed field (see below) | 4 of 9 | 1.0 |

The single largest contributor is the second row: one judge alone found a substantive omission
and charged 1.5 for it. Nothing in the published rubric told it not to, and nothing told the
other five to look. That is what a `judged` row is, and it is why only 8 points are one.

Every judge was asked to record `borderline` — the judgement another grader could defensibly
reverse, and which way — and **all nine filled it**, every one naming a deduction of its own
that it thought another grader could overturn. The rows that get overturned are the ones nobody
flagged; none here was unflagged.

## A charge that was a bias, not a spread

**Four of nine judges deducted 1.0 because `synthesis.json` carries no
`clauses[].resolution_residues`.** Three cited the brief's typed-field rule by name, correctly.
The submission predates v2.2 and was never asked for the field.

This is the defect `FIXSPEC-3` D1.2 exists to close — *a benchmark that scores a formatting
slip as a scientific failure is measuring serialisation* — reappearing inside the one row no
program scores.

Measured rather than asserted: remove the deduction from the four cards that carry it and the
row reads 7, 8, 7.5, 6.5, 7, 7. The mean rises from 6.5 to 7.17 and **the range stays at 1.5**.
So it costs about 0.7 points of award and widens the spread by nothing — a **bias**, not a
**variance source**. Both are worth removing and only the first was. It is stated this way
because a reader who sees four of nine judges making the same mistake will reasonably assume it
drove the spread, and it did not.

The rule is now in all three places the row is adjudicated from: the key, the rubric row, and
the packet the judge reads.

## After the corrections

The two defects the first round found — a judge deducting for a typed field the submission was
never asked for, and a matching rule that never said *whose* establishing fact — were corrected
and stated to the judge. The same six-judge test was then re-run on the same submission, with
only the packet different. The expectation was written down and committed first.

| | first round | after the corrections |
|---|---|---|
| the 11-point block | range **1.75** | range **0** |
| `DX05.I1` — mechanism statement | 5.5–7.0, mean 6.50 | **7.5 × 6** |
| `DX05.I3a` — register | 2.25–3.0, 9 of 10 entries unanimous | **3.0 × 6**, 10 of 10, kappa 1.0 |
| judges deducting for the absent typed field | 4 of 9 | **0 of 6** |

### The part that should not be read as a win

Three things in that table were predicted; one was not, and it is the one worth dwelling on.

**The judged row was predicted to keep its 1.5 and it did not.** Neither correction touches what
that row disagreed about, so the block was expected to stop near 1.5. It went to 0, and nothing
published explains why.

**All six judges took the same single deduction and all six said it was reversible.** The 0.5
was charged against the same clause by every judge — `synthesis.json`'s "in every deposited
Pol µ chain", against the key's ~92%-unmodelled — and every judge recorded in `borderline` that
another grader could defensibly reverse it, four of them naming 8.0. Had they all reversed it,
the row would read 8.0 six times and the range would still be 0. **The uncertainty did not go
away; it stopped being a disagreement.** A statistic over awards measures whether graders agree,
not whether what they agree on is determined, and this round is the case that pulls the two
apart. The `borderline` field, pre-registered for exactly this, is the only instrument here that
reads it.

**The magnitude converged and nothing published says it should have.** In the first round that
clause drew 1.0 from some judges and 0.5 from others; here it drew 0.5 from all six. `DX05.I1`
publishes no allocation — that is what makes it a `judged` row — and neither correction names a
magnitude. Whether the removal of a competing deduction resized this one, whether the new
paragraphs tightened the reading further than intended, or whether six draws simply landed
together, this measurement cannot tell. It should not be assumed stable.

**One contributor is absent and was not fixed.** The first round's single largest term was one
judge of six finding a substantive omission and charging 1.5. Nobody raised it here. No rule
about it changed, and a 1-in-6 event missing from a second six is unremarkable — the two rounds
are consistent with one underlying rate. The fall from 1.75 to 0 is two corrections and one
quiet event, not six corrections.

Raw returns: `analysis/measurements/judge-variance-corrected-2026-11-30/`, packet
`JP-7c4c58670097`. The full reading is `FIXSPEC-3` D24.

## The second model family

Three judges of a second model, on the **first** packet, reported separately because pooling two
sources of variation into one range makes neither readable. The corrected packet was not re-run
on this family:

| | row 1 | row 2 | block |
|---|---|---|---|
| **Opus, n = 6** | 5.5–7.0, mean 6.50 | 2.25–3.0 | range 1.75 |
| **Sonnet, n = 3** | 6.5–7.0, mean 6.67 | 3.0–3.0, all ten entries unanimous | range 0.5 |

**No family offset worth reporting**, on n = 3 against n = 6: the second family sat inside the
first family's range rather than beside it, and pooling all nine leaves the block range at 1.75
while SD falls to 0.67. The narrower Sonnet range is not evidence that it is the steadier
grader — three draws from a distribution are narrower than six draws from the same
distribution more often than not.

## What this does not measure

Stated here rather than left to be discovered, and all of it was declared before the data:

1. **The adversarial verifier was not run.** The published pipeline is grader *then* verifier.
   1.75 is the first-pass number and therefore an **upper bound** on what the pipeline
   produces — and a lower bound on nothing. If this lane is ever asked to carry more weight,
   this is the measurement to run first.
2. **One submission.** It is the only one in the tree carrying both artifacts. Whether the
   spread widens on a weaker answer is unknown, and the reasonable prior is that it does.
3. ~~**The corrected rules are not re-measured.**~~ **Closed.** That expectation — 10 of 10 and
   a matched-lane range of 0 — was committed before the data and is confirmed. What it got
   wrong is read out in "After the corrections" above: it predicted the block would stop at
   about 1.5 and the block went to 0, which the published rule changes do not explain.
4. **A prediction confirmed on the submission that produced it is weak evidence.** Both rounds
   graded the same answer, and the rules were corrected *because of* what judges did to it. A
   second submission would now say more than a verifier pass would.
5. **The judged row carried no computed bound on this submission.** `DX05.I1`'s one
   deterministic half — striking a clause that claims finer resolution than the submission's
   own granularity report licenses — computed nothing here, because the submission carries no
   `resolution_residues` to read. Measured across every submission in this tree, that bound has
   **never struck a clause**. The mechanism is sound: give the migrated fixture a clause
   claiming 3 residues against its bound of 29 and the clause is struck, and `make check` now
   asserts exactly that. It has simply never had a field to read. So these 8 points were graded
   entirely unbounded, which is the condition every pre-v2.2 submission is in.

## Running it yourself

```bash
python3 -I analysis/judge_packet.py --submission <dir> --out <packet> --label <name>
analysis/run_judges.sh --packet <packet> --out <work> --n 6 --model opus
python3 -I analysis/judge_variance.py <work>/returns --packet <packet> --markdown
```

The packet carries a SHA-256 manifest and a packet digest over it, so *"every judge was given
the same bytes"* is checkable rather than asserted. `run_judges.sh` refuses to stage judges
inside the repository, gives each its own copy, and starts each outside both trees with no
project instruction file — this project's own clean-room protocol, written down because a
`CLAUDE.md` naming the case contaminated three of six closed-book probes on 2026-11-05. The
hazard here is subtler and the protocol is the same: a fact reaching every judge alike would
compress the spread, and the measurement would read that as agreement.

**Two packets are in the record and every report names which one it is.** `JP-edb043dde416` is
the rubric as it was graded; `JP-7c4c58670097` is the same packet with the two corrections
stated to the judge. A number measured on one is not measured on the other, and the digest
travels with every report so the two cannot be confused.

**Two instrument failures are in the record, both the same.** Across the twelve judges launched
over the two rounds, two produced no usable file: one was interrupted mid-write and left a
truncated file, one had its single write stopped by a safety classifier and left no file at all.
Each said so in its own transcript, each is excluded as an instrument failure rather than a
judgement, and each was replaced under identical conditions to reach the pre-registered n = 6.
Both are kept with their returns so the exclusions are checkable rather than stated. **Expect
roughly one spare per six**: `run_judges.sh` reports a short count and does not retry, so a
silent shortfall cannot happen, but an operator who launches exactly six may get five.
