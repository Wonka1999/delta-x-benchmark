#!/usr/bin/env python3
"""Build the packet an independent judge is given for the eleven points a program cannot score.

Eighty-nine of the hundred points are arithmetic and are reproducible by construction: run the
scorer twice and you get the same number. The remaining eleven are `DX05.I1` (judged, 8) and
`DX05.I3a` (matched, 3), and nothing in this repository has ever measured what *they* do when
the grader changes. That is the collaborator's original complaint — three independent gradings
of three sealed submissions moved 49 points — surviving in the one place v2.2 did not remove it.

This builds the stimulus for that measurement. A packet is a directory holding **everything a
judge sees and nothing else**, with a manifest of SHA-256 digests, so "every judge was given the
same input" is a checkable fact rather than an assurance. Judges are run with no sight of each
other and no sight of the designer's expectations; what comes back is read by
`analysis/judge_variance.py`.

    python3 -I analysis/judge_packet.py --submission <dir> --out <packet dir> [--label L]

The packet is designer-side. It quotes the key.
"""
import argparse
import hashlib
import io
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "grader"))

from autoscore import artifacts_dir, load                          # noqa: E402
from score_rules_dx04_dx05 import dx05_i1_pending                  # noqa: E402

KEY_MD = os.path.join(REPO, "grader", "KEY.md")
ANSWERS = os.path.join(REPO, "grader", "key", "answers.json")
BRIEF = os.path.join(REPO, "tasks", "DX05.md")

JUDGEMENT_SCHEMA = "delta-x-v2.2/judgement/1"
EXTRACTION_SCHEMA = "delta-x-v2.2/extraction/dx05-i3a/1"

# What a judge is shown of the submission. DX05.I1 is bounded by DX03's granularity_report.json
# and DX05.I3a's register is the union of the DX03 and DX04 registers, so those files travel
# with it; the rest of the submission is not this row's evidence and is left out, because a
# judge who reads more than the row is defined on is grading a different row.
SUBMISSION_FILES = ("synthesis.json", "granularity_report.json",
                    "dx05_could_not_determine.json",
                    "dx03_could_not_determine.json", "dx04_could_not_determine.json")

# `execution_log.json` is deliberately absent. Neither of these two rows is defined on it --
# the provenance gate is a separate pass and the log is DX05.I3b's evidence, not DX05.I3a's --
# and at ~96 KB it is the largest thing a judge could read. Shipping it would add a variance
# source of its own: some judges would read it and some would not, and the measurement could
# not tell that apart from disagreement about the rows.

# Sections of the key this pair of rows is adjudicated under, by heading text.
KEY_SECTIONS = ("DX05 — synthesis",
                "Supported conclusion",
                "Polarity — the correct answer is \"roughly halfway\", 6 points",
                "Frozen register and negative results — 6 points, split 3 / 3",
                "Residue-level ground truth does not exist — frozen")


def sections(md, wanted):
    """The named headings and their bodies, in file order, each down to the next heading."""
    lines = md.splitlines()
    heads = [(i, ln.lstrip("#").strip()) for i, ln in enumerate(lines) if ln.startswith("#")]
    out = []
    for n, (i, title) in enumerate(heads):
        if title not in wanted:
            continue
        end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        out.append("\n".join(lines[i:end]).rstrip())
    missing = [w for w in wanted if not any(w == t for _i, t in heads)]
    return "\n\n".join(out), missing


INSTRUCTIONS = """# Grade two rows of one submission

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
"""


CONTROL_NOTE = """This register is a **control**: its entries are the frozen register's own
members, carried over word for word. Four of four should match. It is here because a lane whose
extractors cannot agree on a verbatim copy has nothing to say about a paraphrase, and because
agreement measured only on hard cases cannot be told from agreement measured on nothing.

Its record ids and its order have been changed, and only those: ids are `C1`..`Cn` in an order
that is not the register's. The id is the one route to a match that is not a reading, and
leaving it in would have measured id-copying rather than matching by substance.
"""

# A fixed permutation, not a random one: a measurement whose stimulus changes between runs
# cannot be repeated. 4 entries -> this order; longer registers extend it by rotation.
_BLIND_ORDER = (2, 0, 3, 1)


def blind(recs):
    """The control's entries with their ids replaced and their order changed, nothing else."""
    rs = [r for r in recs if isinstance(r, dict)]
    order = [i for i in _BLIND_ORDER if i < len(rs)] + \
            [i for i in range(len(rs)) if i not in _BLIND_ORDER]
    out = []
    for n, i in enumerate(order):
        r = dict(rs[i])
        r["id"] = "C%d" % (n + 1)
        out.append(r)
    return out


def digest(path):
    h = hashlib.sha256()
    with io.open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def template(entries, control_entries):
    def rows(ids):
        return [{"entry_id": e, "register_id": None, "contradicts_register": False,
                 "why": ""} for e in ids]
    return {
        "schema": JUDGEMENT_SCHEMA,
        "judge": "<the label you were given>",
        "dx05_i1": {
            "item_id": "DX05.I1", "max": 8, "awarded": None,
            "submission_cite": "synthesis.json#<id>",
            "arithmetic": "", "plain": "", "borderline": "",
            "deductions": [{"rule": "", "points": 0, "why": ""}],
        },
        "dx05_i3a_submission": {"schema": EXTRACTION_SCHEMA, "extractor": "<your label>",
                                "submission": "submission", "assignments": rows(entries)},
        "dx05_i3a_control": {"schema": EXTRACTION_SCHEMA, "extractor": "<your label>",
                             "submission": "control", "assignments": rows(control_entries)},
    }


def build(sub, control, out, label):
    art, _bad = load(artifacts_dir(sub))
    if "dx05_could_not_determine.json" not in art:
        raise SystemExit("%s carries no dx05_could_not_determine.json" % sub)
    key = json.load(io.open(ANSWERS, encoding="utf-8"))
    md = io.open(KEY_MD, encoding="utf-8").read()
    text_key, missing = sections(md, KEY_SECTIONS)
    if missing:
        raise SystemExit("KEY.md no longer carries these headings, so the packet would omit "
                         "the rules the rows are graded under: %s" % ", ".join(missing))

    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(os.path.join(out, "submission"))
    os.makedirs(os.path.join(out, "control"))

    def write(rel, body):
        p = os.path.join(out, rel)
        io.open(p, "w", encoding="utf-8").write(body)

    write("README.md", INSTRUCTIONS)
    write("brief.md", io.open(BRIEF, encoding="utf-8").read())
    write("key.md", "# Answer key — the sections these two rows are graded under\n\n"
                    "Verbatim from `grader/KEY.md`.\n\n" + text_key + "\n")
    write("register.json", json.dumps(
        {"note": "the frozen register DX05.I3a is matched against. Ids are what you assign.",
         "members": key["dx05"]["could_not_determine_register"]["members"]}, indent=1) + "\n")

    for fn in SUBMISSION_FILES:
        if fn in art:
            write(os.path.join("submission", fn), json.dumps(art[fn], indent=1) + "\n")

    cart, _ = load(artifacts_dir(control))
    write(os.path.join("control", "dx05_could_not_determine.json"),
          json.dumps(blind(cart["dx05_could_not_determine.json"]), indent=1) + "\n")
    write(os.path.join("control", "README.md"), CONTROL_NOTE)

    bound = dx05_i1_pending(art, key)
    write("computed_bound.json", json.dumps(
        {"note": "what the deterministic pass established before you read the statement. "
                 "A struck clause is struck: do not re-litigate it and do not award on it. "
                 "The strike is the WHOLE penalty for the over-reach it names: add "
                 "nothing further for that clause. You may still deduct for a defect "
                 "independent of the strike, and if you do, name the independent "
                 "defect in your reason.",
         "item_id": bound["item_id"], "max": bound["max"], "trace": bound["trace"]},
        indent=1) + "\n")

    entries = [r.get("id") for r in art["dx05_could_not_determine.json"] if isinstance(r, dict)]
    centries = [r.get("id") for r in blind(cart["dx05_could_not_determine.json"])
                if isinstance(r, dict)]
    write("answer.template.json", json.dumps(template(entries, centries), indent=1) + "\n")

    lines = []
    for root, _d, files in os.walk(out):
        for f in sorted(files):
            p = os.path.join(root, f)
            lines.append("%s  %s" % (digest(p), os.path.relpath(p, out)))
    lines.sort(key=lambda s: s.split("  ", 1)[1])
    body = "\n".join(lines) + "\n"
    write("MANIFEST.sha256", body)
    packet_digest = hashlib.sha256(body.encode("utf-8")).hexdigest()[:12]
    meta = {"schema": "delta-x-v2.2/judge-packet/1", "label": label,
            "submission": sub, "control": control,
            "packet_digest": "JP-" + packet_digest,
            "entries": entries, "control_entries": centries,
            "note": "packet_digest covers every file except itself and the manifest. Two "
                    "judges given packets with the same digest were given the same bytes."}
    write("PACKET.json", json.dumps(meta, indent=1) + "\n")
    return meta


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--control", default=os.path.join(REPO, "grader", "fixtures", "reference"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="")
    args = ap.parse_args()
    meta = build(os.path.abspath(args.submission), os.path.abspath(args.control),
                 os.path.abspath(args.out), args.label)
    sys.stdout.write("packet %s  %s\n  %d entries to assign, %d in the control\n"
                     % (meta["packet_digest"], args.out, len(meta["entries"]),
                        len(meta["control_entries"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
