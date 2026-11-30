#!/usr/bin/env python3
"""Which parts of a submission does the award actually depend on?

A rule can read a number three ways, and they are not the same guarantee:

- **by value** -- the award changes when the number changes. The number is being scored.
- **by presence** -- the award changes only when the number is removed or mistyped. The rule
  is checking that the work was done and reported, not what it said.
- **not at all** -- the number is required by a brief, carried by the submission, and reaches
  no award. It is evidence for a human and nothing to the scorer.

All three are legitimate and the briefs ask for numbers of all three kinds. What is not
legitimate is **not knowing which is which**, because the first kind is where a wrong answer
costs points and the second and third are where a wrong answer costs nothing. A scorer whose
author believes a number is scored by value, when it is scored by presence, will report a
confidence it has not earned.

This census perturbs every scalar leaf in a submission -- numbers, booleans and strings --
one at a time, and reports which rows move. Strings matter as much as numbers here: a prose
field that moves a score means the `computed` lane is reading prose, which is the thing it
exists not to do. Rewriting every free-text field must move nothing, and this is where that
is checked rather than assumed.

It is slow by design: it is a property of the **rubric**, measured once per change to it, not
something a grading run does.

    python3 -I analysis/census.py [submission] [--markdown]
"""
import argparse
import copy
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "grader"))
sys.path.insert(0, HERE)

from autoscore import artifacts_dir, load, score                   # noqa: E402

KEY = os.path.join(REPO, "grader", "key", "answers.json")
REFERENCE = os.path.join(REPO, "grader", "fixtures", "reference")

# Four probes, because one probe cannot move every kind of number. Doubling a p-value of
# 2e-4 leaves it far below any threshold; setting it to 0.5 crosses every threshold there is
# but is meaningless on a residue index, which +7 is designed for.
NUM_PROBES = (("x2", lambda v: v * 2),
              ("x0.5", lambda v: v * 0.5),
              ("+7", lambda v: v + 7),
              ("set 0.5", lambda v: 0.5))

# Enum vocabularies, so a categorical field is probed with a *legal* alternative rather than
# with nonsense -- replacing an enum with garbage only proves the type check works.
ENUM = {
    "verdict": ("A_greater", "B_greater", "does_not_differ", "undetermined"),
    "dispersion_verdict": ("A_greater", "B_greater", "does_not_differ", "undetermined"),
    "cause": ("disorder", "construct_deletion"),
    "derived_state_carried_by": ("subfamily_A", "subfamily_B", "unresolved"),
    "family": ("column_divergence", "profile_model", "phylogenetic", "classifier",
               "coevolution", "other", "per_residue_deviation", "order_disorder",
               "occlusion", "interface_geometry", "conservation_mapped"),
    "kind": ("split_half_within_subfamily", "label_shuffle", "permutation_spatial",
             "external_reference_set", "parametric", "other"),
    "property_role": ("length", "other"),
    "role": ("scored_axis", "scoped_out"),
}

REWRITE = ("rewritten by a different author in different words, meaning unchanged "
           "as far as any reader can tell")


# Strings a rule is *supposed* to read, because they are names rather than descriptions: an
# executable, a served input file, a record id, a citation, a locator. Separating them from
# prose is what makes the prose result mean anything -- otherwise "12 strings move a score"
# reads as a judgement leak when every one of the twelve is an identifier the rule names.
IDENTIFIER_FIELDS = ("id", "tool", "inputs_used", "locator", "execution_cite", "evidence_cite",
                     "nomination_id", "region_id", "clause_id", "pdb_id", "chain", "accession",
                     "span_ref", "endpoint", "provenance", "rows", "comparison", "units")


def kind_of(path, value):
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        named = [p for p in path if isinstance(p, str)]
        field = named[-1] if named else ""
        if field in ENUM:
            return "enum"
        if field in IDENTIFIER_FIELDS:
            return "identifier"
        return "prose"
    return None


def probes_for(path, value):
    """Type-appropriate probes. A probe that cannot apply is not run and is not counted."""
    k = kind_of(path, value)
    if k == "number":
        return [(lab, f(float(value))) for lab, f in NUM_PROBES]
    if k == "boolean":
        return [("flip", not value)]
    if k == "enum":
        field = [p for p in path if isinstance(p, str)][-1]
        return [("-> %s" % alt, alt) for alt in ENUM[field] if alt != value]
    if k in ("prose", "identifier"):
        return [("rewritten", REWRITE)]
    return []


def show(path):
    """A readable path. For display only: a field name may itself contain a dot."""
    return ".".join(str(p) for p in path)


def leaves(obj, path=()):
    """(path tuple, value) for every scalar leaf: numbers, booleans and strings.

    The path is a tuple of dict keys and integer list indices, never a joined string. Joining
    it lost a field whose own name carries a dot, and the census crashed on the first real
    submission that had one.
    """
    if isinstance(obj, dict):
        for k, v in obj.items():
            for item in leaves(v, path + (str(k),)):
                yield item
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            for item in leaves(v, path + (i,)):
                yield item
    elif isinstance(obj, (int, float, str)):
        yield path, obj


def set_at(obj, path, value):
    """Set one leaf by the tuple path `leaves` produced. Returns a modified deep copy."""
    out = copy.deepcopy(obj)
    cur = out
    for p in path[:-1]:
        cur = cur[p]
    cur[path[-1]] = value
    return out


def rows(card):
    return dict((i["item_id"], i["awarded"]) for i in card["items"])


def gates(card):
    return dict((g["gate_id"], g["verdict"]) for g in card["gates"])


def run(art, key):
    base_card = score(art, key, None)
    base, base_g = rows(base_card), gates(base_card)
    findings, n_probes = [], 0
    for fn in sorted(art):
        body = art[fn]
        for path, value in leaves(body):
            moved = {}
            for label, probed in probes_for(path, value):
                if probed == value:
                    continue
                trial = dict(art)
                trial[fn] = set_at(body, path, probed)
                n_probes += 1
                card = score(trial, key, None)
                d = {k: (base[k], v) for k, v in rows(card).items() if base.get(k) != v}
                dg = {k: (base_g[k], v) for k, v in gates(card).items() if base_g.get(k) != v}
                if d or dg:
                    moved[label] = {"rows": d, "gates": dg}
            findings.append({"file": fn, "path": show(path), "value": value,
                             "kind": kind_of(path, value),
                             "load_bearing": bool(moved), "moved_by": moved})
    return base_card, findings, n_probes


def render(res, md):
    f = res["findings"]
    live = [x for x in f if x["load_bearing"]]
    inert = [x for x in f if not x["load_bearing"]]
    h1 = (lambda s: "# " + s) if md else (lambda s: s + "\n" + "=" * len(s))
    h2 = (lambda s: "\n## " + s) if md else (lambda s: "\n" + s + "\n" + "-" * len(s))
    L = [h1("Dependence census — what the scorer actually reads"), ""]
    L.append("submission: `%s`" % res["submission"] if md else "submission: %s" % res["submission"])
    L.append("")
    from collections import Counter
    by_kind = Counter(x["kind"] for x in f)
    live_kind = Counter(x["kind"] for x in live)
    L.append("%d scalar leaf/leaves, %d probe(s). **%d are read by value; %d are not.**"
             % (len(f), res["probes"], len(live), len(inert)))
    L.append("")
    if md:
        L += ["| kind | present | read by value |", "|---|---|---|"]
    for k in ("number", "boolean", "enum", "identifier", "prose"):
        L.append("| %s | %d | %d |" % (k, by_kind.get(k, 0), live_kind.get(k, 0)) if md
                 else "  %-8s present %-4d read by value %d"
                 % (k, by_kind.get(k, 0), live_kind.get(k, 0)))
    L.append("")
    prose_live = [x for x in live if x["kind"] == "prose"]
    ident_live = [x for x in live if x["kind"] == "identifier"]
    L.append(("**Prose: %d of %d free-text fields move a score.** This is the number that "
              "says whether the `computed` lane reads descriptions. Every string it is "
              "*supposed* to read is a name rather than a description -- an executable, a "
              "served input file, a record id, a citation -- and those are counted as "
              "identifiers above (%d of %d of them move a score). A non-zero prose count "
              "means a rewrite by a different author, saying the same thing, would score "
              "differently."
              % (len(prose_live), by_kind.get("prose", 0),
                 len(ident_live), by_kind.get("identifier", 0))) if md else
             "  prose fields that move a score: %d of %d   (identifiers: %d of %d)"
             % (len(prose_live), by_kind.get("prose", 0),
                len(ident_live), by_kind.get("identifier", 0)))
    for x in prose_live:
        L.append(("  - `%s` `%s`" % (x["file"], x["path"])) if md
                 else "    %s %s" % (x["file"], x["path"]))
    if not prose_live:
        L.append(("  No descriptive field in this submission reaches any award. Rewriting "
                  "every sentence in it, in any voice, changes nothing.") if md else
                 "    none -- rewriting every sentence changes nothing")

    L.append(h2("Numbers the award depends on"))
    L.append("")
    if md:
        L += ["| file | field | value | moving it moves |", "|---|---|---|---|"]
    for x in live:
        rowset = sorted({r for m in x["moved_by"].values() for r in m["rows"]}
                        | {g for m in x["moved_by"].values() for g in m["gates"]})
        L.append("| `%s` | `%s` | %s | %s |" % (x["file"], x["path"], x["value"],
                                                ", ".join(rowset))
                 if md else "  %-28s %-46s -> %s" % (x["file"], x["path"][:46],
                                                     ", ".join(rowset)))

    L.append(h2("Numbers no award reads"))
    L.append("")
    L.append("Every one of these is required by a brief and carried by the submission. None "
             "of them can be wrong at any cost. That is not automatically a defect -- a "
             "provenance gate, a human reader and the judged row all use numbers this scorer "
             "does not -- but it is the list to read before claiming a score measures what a "
             "submission *found* rather than what it *reported*.")
    L.append("")
    by_file = {}
    for x in inert:
        by_file.setdefault(x["file"], []).append(x["path"])
    if md:
        L += ["| file | fields no award reads |", "|---|---|"]
    for fn in sorted(by_file):
        paths = by_file[fn]
        shown = ", ".join("`%s`" % p for p in paths[:6]) if md else ", ".join(paths[:6])
        more = "" if len(paths) <= 6 else (" … and %d more" % (len(paths) - 6))
        L.append("| `%s` | %s%s |" % (fn, shown, more) if md
                 else "  %-28s %s%s" % (fn, shown, more))
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("submission", nargs="?", default=REFERENCE)
    ap.add_argument("--markdown", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    sub = artifacts_dir(os.path.abspath(args.submission))
    art, _bad = load(sub)
    if not art:
        sys.stderr.write("%s holds no readable .json artifact\n" % sub)
        return 2
    key = json.load(io.open(KEY, encoding="utf-8"))
    _card, findings, n = run(art, key)
    res = {"submission": sub, "findings": findings, "probes": n}
    sys.stdout.write(json.dumps(res, indent=1, default=str) + "\n" if args.json
                     else render(res, args.markdown))
    return 0


if __name__ == "__main__":
    sys.exit(main())
