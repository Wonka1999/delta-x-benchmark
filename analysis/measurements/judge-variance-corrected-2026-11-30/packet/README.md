# Grade two rows of one submission

You are grading a scientific-discovery benchmark. You are **not** solving it, and you are not
being asked whether the submission is impressive. You are assigning numbers another grader can
check against the same documents.

You are grading **two rows and no others**. Eighty-nine of this benchmark's hundred points are
scored by arithmetic over typed fields and a program already owns them; re-deciding a row the
program owns is not thoroughness. The two rows here are the ones no program can score.

Everything you need is in this directory. Do not look outside it, and do not search the web.

- `brief.md` — the task the agent was given, verbatim. Section 4 is its rubric.
- `key.md` — the measured answer and the award rules, verbatim from the answer key.
- `register.json` — the frozen register `DX05.I3a` is matched against.
- `computed_bound.json` — what the deterministic pass already established about row 1,
  including any clause struck **before** you read the statement. Struck clauses are struck;
  do not re-litigate them and do not award on them.
- `submission/` — the artifacts of the submission under grading.
- `control/` — a second, unrelated register, for the second extraction only.
- `answer.template.json` — the exact shape of what you return.

## Row 1 — `DX05.I1`, mechanism statement, 8 points

From the rubric: *mechanism statement correct and correctly bounded: every clause carries an
evidence row, no clause exceeds the granularity the submission's own granularity_report
established.*

This row has **no published allocation**. You decide the number out of 8. State it as an
explicit calculation in `arithmetic`, name the rule behind every deduction — a deduction with
no rule is an opinion — quote the submission verbatim and cite it as `<artifact>#<id>`, and
write `borderline`: the judgement another grader could defensibly reverse, and which way.
Leave `borderline` empty only if the row genuinely admits no defensible reversal.

A row that cannot cite the submission scores **zero**, whatever you believe you read. Prose
quality, length, breadth, literature coverage and confidence are **not** scored.

**Deduct nothing for serialisation.** A typed field the submission does not carry, a record
shaped differently from the brief's example, a missing id — none of these is your business.
The absence of a declared per-clause resolution is already handled by `computed_bound.json`:
a clause that declares none is simply not struck. You are grading the statement, not its
file format. (Four of nine judges charged a point for a missing field on 2026-11-30, on a
submission that predated the field being asked for.)

## Row 2 — `DX05.I3a`, could-not-determine register, 3 points

**You do not decide this number.** You decide one thing per submitted entry: which frozen
register member, if any, it is the same claim as. A program does the arithmetic.

For every entry in `submission/dx05_could_not_determine.json`, assign:

- `register_id` — the id of the register member it matches, or `null` for no match. Matching
  is by **substance, not wording**: an entry matches when it names the same question *and*
  attaches a number or structural fact that establishes the limit. Paraphrase, re-ordering
  and the submission's own vocabulary are all fine. **The fact may be the submission's own
  and need not be the one `register.json` records** — what matters is that it establishes the
  same limit. A bare restatement of the question with nothing attached is **not** a match,
  and neither is a fact that does not establish the limit.
- `contradicts_register` — `true` only when the entry asserts as **settled** something the
  register records as unsettled.
- `why` — one sentence, so another extractor can check the assignment.

Assign **every** entry the submission carries, exactly once, including the ones that match
nothing. Do not invent entries.

Then do the same for `control/dx05_could_not_determine.json`, a different submission's
register, into `dx05_i3a_control`. It is scored the same way and is not a trick; grade it on
its own terms.

## Output

Write `answer.json` in this directory, in the shape of `answer.template.json`. JSON only, no
prose outside it. Set `judge` to the label you were given.
