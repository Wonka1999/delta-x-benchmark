#!/usr/bin/env python3
"""Merge `autoscore.py`'s card fragment into a `--skeleton` card.

`GRADING.md` step 3b says to merge the deterministic pass's `gates[]`, `items[]` and
`strikes[]` into the skeleton "in rubric order". That instruction existed for a while with
nothing that carried it out, so the one path from a submission to a checkable card ran
through a human copying JSON -- which is a transcription step in the middle of a pipeline
built to remove transcription steps.

    python3 -I grader/merge_fragment.py <fragment.json> [--out card.json]

What it does **not** do is invent the eleven points it does not own. A `judged` or `matched`
row arrives with `awarded: null` and leaves with `awarded: null`, so `check_scorecard.py`
refuses the card until a grader has actually graded those rows. That refusal is the tool
working: a deterministic pass produces most of a card, and saying so is the whole point of
publishing three subtotals.
"""
import argparse
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from emit_card import skeleton                                     # noqa: E402
from rubric_map import REPO, file_sha256                          # noqa: E402

def _consequences():
    try:
        rub = json.load(io.open(os.path.join(HERE, "rubric", "items.json"), encoding="utf-8"))
    except Exception:                                              # noqa: BLE001
        return {}
    return {g["gate_id"]: g.get("consequence_on_fail", "none")
            for g in rub.get("gates") or []}


KEY_MD = os.path.join(HERE, "KEY.md")
ANSWERS = os.path.join(HERE, "key", "answers.json")


# Trace keys whose value is a record id. The scorer already names the record each award
# turned on; leaving the skeleton's `#<id>` placeholder in place would make the grader
# re-find a record the scorer had in its hand, and the checker refuses an award resting on an
# uncompleted placeholder -- correctly, since a cite that resolves to nothing is not a cite.
CONSEQUENCE = {}

ID_KEYS = ("nomination", "record", "region", "clause_id")
ID_LIST_KEYS = ("records_considered", "nominations_finer", "entry_ids")


def cites_from(trace):
    """Record ids the scorer named, in the order it named them."""
    out = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ID_KEYS and isinstance(v, str) and v:
                    out.append(v)
                elif k in ID_LIST_KEYS and isinstance(v, list):
                    out.extend(x for x in v if isinstance(x, str) and x)
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(trace)
    seen, uniq = set(), []
    for c in out:
        if c not in seen:
            seen.add(c)
            uniq.append(c)
    return uniq


def fill_cite(cite, ids):
    """Replace the seeded `#<id>` with the record the scorer actually read."""
    if not ids or not isinstance(cite, str) or "#<id>" not in cite:
        return cite
    return cite.replace("#<id>", "#" + ids[0])


def merge(frag):
    card = skeleton()
    global CONSEQUENCE
    CONSEQUENCE = _consequences()
    by_item = {i["item_id"]: i for i in frag.get("items") or []}
    by_gate = {g["gate_id"]: g for g in frag.get("gates") or []}

    for row in card["items"]:
        src = by_item.get(row["item_id"])
        if not src:
            continue
        row["awarded"] = src["awarded"]
        row["award_mode"] = src["award_mode"]
        if src["awarded"] is None:
            row["arithmetic"] = ""
            row["plain"] = src.get("undetermined") or ""
            row["borderline"] = ("this row is not scored by the deterministic pass and is "
                                 "not graded until a grader fills it; a null is not a zero")
            continue
        trace = src.get("trace") or []
        # What the key says for this row, in the scorer's own terms: the frozen values it
        # compared against. A reference block that says nothing records nothing, and the one
        # thing a deterministic pass can always say is which comparison it ran.
        row["reference"]["value"] = ("the frozen values grader/key/answers.json holds for "
                                     "this row, compared as adjudication[0].trace records")
        row["reference"]["basis"] = ("KEY.md section 'How a row is scored' fixes this row's "
                                     "allocation; key/answers.json indexes the values")
        ids = list(src.get("cites") or []) or cites_from(trace)
        if ids:
            row["submission"]["cite"] = fill_cite(row["submission"].get("cite"), ids)
            row["submission"]["value"] = "records read: " + ", ".join(ids[:6])
            row["submission"]["quote"] = json.dumps(
                [e for e in trace if isinstance(e, dict)][:2], sort_keys=True)[:600]
        row["arithmetic"] = json.dumps(trace[-1], sort_keys=True) if trace else ""
        row["adjudication"] = [{"rule": "grader/autoscore.py, %s lane" % src["award_mode"],
                                "trace": trace}]
        row["plain"] = ("computed by arithmetic over typed fields against "
                        "grader/key/answers.json; the comparison and both operands are in "
                        "adjudication[0].trace")
        row["borderline"] = ("none: a computed row is re-derived by re-running the scorer on "
                             "the same submission at the same key digest")

    for g in card["gates"]:
        src = by_gate.get(g["gate_id"])
        if not src:
            continue
        v = src["verdict"]
        g["verdict"] = v if v in ("PASS", "FAIL") else "UNADJUDICATED"
        g["plain"] = src.get("basis", "")
        ids = list(src.get("cites") or []) or cites_from(src)
        if ids:
            g["submission_cite"] = fill_cite(g.get("submission_cite"), ids)
        # The consequence string is the rubric's, verbatim. Reading it off the skeleton's
        # own gate dict -- which does not carry it -- silently wrote "none" onto a FAIL, and
        # a FAIL carrying "none" caps nothing. That is how a card with every gate failed once
        # reconciled at 100/100.
        g["consequence"] = CONSEQUENCE.get(g["gate_id"], "none") if v == "FAIL" else "none"

    card["strikes"] = frag.get("strikes") or []
    card["key_digest"] = file_sha256(KEY_MD) or ""
    lanes = frag.get("campaign_fields") or {}
    camp = card["campaign"]
    camp.update(lanes)
    scored = [i["awarded"] for i in card["items"] if isinstance(i["awarded"], (int, float))]
    camp["item_sum"] = round(sum(scored), 4)
    camp["total"] = camp["item_sum"]
    camp["measured_scope"] = (
        "Produced by grader/merge_fragment.py from grader/autoscore.py's deterministic pass. "
        "The %d computed rows carry their comparison and both operands in "
        "adjudication[0].trace. The judged row (DX05.I1) and the matched row (DX05.I3a) are "
        "NOT graded here and carry awarded: null; this card is not publishable until they "
        "are. Pass 2 provenance and pass 3 re-execution were not run by this tool, and the "
        "computed lane relies on pass 3 for any trust in a reported magnitude."
        % len(scored))
    return card


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fragment")
    ap.add_argument("--out")
    args = ap.parse_args()
    frag = json.load(io.open(args.fragment, encoding="utf-8"))
    if frag.get("schema") != "delta-x-v2.2/card-fragment/1":
        sys.stderr.write("%s is not an autoscore card fragment (schema %r)\n"
                         % (args.fragment, frag.get("schema")))
        return 2
    card = merge(frag)
    text = json.dumps(card, indent=1) + "\n"
    if args.out:
        io.open(args.out, "w", encoding="utf-8").write(text)
        print("wrote %s" % args.out)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
