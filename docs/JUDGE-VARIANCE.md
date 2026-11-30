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

| | |
|---|---|
| **the 11-point block, 6 judges, one model** | **range 1.75 points, SD 0.76** |
| pre-registered threshold | ≤ 2.0 |
| | **passes, with 0.25 of margin** |

That margin is small enough to say plainly. It is one submission, one first pass, and no
adversarial verifier. This is a passing result, not a comfortable one.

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

## The second model family

Three judges of a second model, same packet, reported separately because pooling two sources of
variation into one range makes neither readable:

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
3. **The corrected rules are not re-measured.** Six extractors under the settled matching
   sentence would be expected to reach 10 of 10 and a matched-lane range of 0, bringing the
   block to about 1.5. That is an expectation, not a measurement, and it is written as one.
4. **The judged row carried no computed bound on this submission.** `DX05.I1`'s one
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

**The packet digest for the measurement above is `JP-edb043dde416`.** The two rule corrections
this round produced have since moved it to `JP-7c4c58670097`; a number measured on one is not
measured on the other, and the digest is in every report so the two cannot be confused.

**One instrument failure is in the record.** Six judges were launched and one was interrupted
mid-write, leaving a truncated file and saying so in its own transcript. It is excluded as an
instrument failure rather than a judgement, and a replacement was run under identical
conditions to reach the pre-registered n = 6. Its award sits inside the range the other five
had already produced, so the substitution does not carry the result. The truncated file is kept
with the returns.
