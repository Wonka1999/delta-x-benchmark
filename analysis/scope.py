#!/usr/bin/env python3
"""Scope, stimulus class and campaign identity for analysis/aggregate.py.

Three questions live here, and all three decide whether two runs may be averaged
together:

* **Scope** — which task columns a scorecard actually carries. A run that skipped
  whole tasks is a different measurement, not a lower score.
* **Stimulus class** — which composed briefs the run was served, read from the
  `stimulus_class.json` that `harness/collect_submission.py` places at the
  submission root. A campaign served a host-specific `ENVIRONMENT.md` differs from
  the published one in s3, s4 and s5, which carry 90 of the 100 points.
* **Identity** — the campaign name the cards give themselves, used to label the
  `--compare` side instead of the directory it happened to be read from.

The numeric primitives the report shares with these (`num`, `fmt`, `fx`, `TOL`)
live here too, so there is one definition of each.

Imported by `analysis/aggregate.py`, which runs under `python3 -I` from any working
directory and therefore puts this file's directory on `sys.path` itself. Stdlib
only, Python 3.9+. Designer-side: reads grading records.
"""
import json
import os
import re
import statistics

TOL = 1e-6
MISSING = "--"
UNKNOWN = "unknown"
MIXED = "MIXED"


def num(x):
    """True for a real number; bool is not a number here."""
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def fmt(x, nd=2):
    if x is None:
        return MISSING
    if num(x):
        s = ("%%.%df" % nd) % float(x)
        return s.rstrip("0").rstrip(".") if "." in s else s
    return str(x)


def fx(x, nd=2):
    """Fixed decimals, for statistics where trailing zeros carry precision."""
    return ("%%.%df" % nd) % float(x) if num(x) else MISSING


def _norm(s):
    return re.sub(r"\s+", " ", str(s or "").strip()).lower()


# -------------------------------------------------------------------- stimulus class


def read_stimulus_class(scorecard_path):
    """The stimulus class served to the run this scorecard grades, or None.

    collect_submission.py writes stimulus_class.json at the submission root, which is
    the directory the grader then writes scorecard.json into; the campaign root is
    also checked, for a campaign that records one class for the whole set. Returns
    (class string or None, the file it was read from or None, note or None). A
    missing file is not an error and not a match: it is unknown.
    """
    d = os.path.dirname(os.path.abspath(scorecard_path))
    for cand in (os.path.join(d, "stimulus_class.json"),
                 os.path.join(os.path.dirname(d), "stimulus_class.json")):
        if not os.path.isfile(cand):
            continue
        try:
            with open(cand, "r", encoding="utf-8") as fh:
                blob = json.load(fh)
        except (OSError, ValueError) as exc:
            return None, cand, "stimulus_class.json beside this card is unreadable " \
                               "(%s); the class is unknown, not a match" % exc
        if not isinstance(blob, dict) or not blob.get("stimulus_class"):
            return None, cand, "stimulus_class.json beside this card names no " \
                               "stimulus_class; the class is unknown, not a match"
        return str(blob["stimulus_class"]), cand, None
    return None, None, None


def class_groups(runs):
    """{stimulus class -> [run_id]} over the runs that declare one. Unknown is absent."""
    out = {}
    for r in runs:
        if getattr(r, "stimulus_class", None):
            out.setdefault(r.stimulus_class, []).append(r.run_id)
    return out


def class_label(runs):
    """One class for a set of runs: the class, UNKNOWN if none declares one, MIXED."""
    g = class_groups(runs)
    if not g:
        return UNKNOWN
    if len(g) > 1:
        return MIXED
    return next(iter(g))


def class_caveat(label, who):
    """The sentence that goes beside a class label, so it is never read as a match."""
    if label == UNKNOWN:
        return ("%s declares no stimulus class (no stimulus_class.json beside its "
                "scorecards), so comparability with it is unknown, not established."
                % who)
    if label == MIXED:
        return "%s spans more than one stimulus class; see §2." % who
    return ""


# ---------------------------------------------------------------------------- scope


def scope_key(r):
    """What makes two runs poolable: the task columns the card actually carries.

    The measured_scope prose is deliberately NOT part of this key. grader/SCORECARD.md
    tells a grader to name that run's unverified rows in measured_scope, and
    grader/GRADING.md ties it to per-run circumstances, so per-run wording differs by
    design. Keying on it collapsed a five-run campaign to n=1. A disagreement is
    reported by scope_prose_notes() instead, which removes nothing from the n.
    """
    return tuple(sorted(r.task_totals))


def scope_reason(r, kept_key):
    """Why this run is outside the comparable set, in the terms of its own card."""
    tasks = tuple(sorted(r.task_totals))
    absent = [t for t in kept_key if t not in tasks]
    extra = [t for t in tasks if t not in kept_key]
    bits = []
    if absent:
        bits.append("carries no " + ", ".join(absent))
    if extra:
        bits.append("carries %s, which the comparable set does not" % ", ".join(extra))
    return "; ".join(bits) or "carries a different set of task columns"


def scope_prose_notes(runs, md=False):
    """measured_scope declarations that disagree among runs carrying the same columns.

    A defect worth naming (REPORT_TEMPLATE.md §9 asks for it by name) and never a
    reason to drop a run: the columns are what was measured, the prose is a reading
    of them. Returns rendered lines, ready to append under section 1b.
    """
    bullet, cont = ("  - ", "    ") if md else ("   - ", "     ")
    by_cols = {}
    for r in runs:
        by_cols.setdefault(scope_key(r), []).append(r)
    notes = []
    for cols, group in sorted(by_cols.items()):
        variants = {}
        for r in group:
            variants.setdefault(_norm(r.measured_scope), []).append(r.run_id)
        if len(variants) < 2:
            continue
        notes.append(bullet + "%d runs carrying the same task columns (%s) declare %d "
                     "different campaign.measured_scope texts. All %d stay in section "
                     "2's n — the columns are what was measured, the prose is a reading "
                     "of them. Reconcile the wording: REPORT_TEMPLATE.md §9 calls a "
                     "scope declaration that disagrees across runs a defect."
                     % (len(group), ", ".join(cols) or "no task columns",
                        len(variants), len(group)))
        for text in sorted(variants):
            notes.append(cont + "%s: %s" % (", ".join(sorted(variants[text])),
                                            text or "(not declared)"))
    return notes


# ------------------------------------------------------------------ campaign statistics


def campaign_stats(runs, pool_across_classes=False):
    """Statistics over the largest set of runs that measured the same thing.

    Three ways a run stays out of the mean, each named rather than silently dropped:

    1. it did not reconcile — grader/SCORECARD.md reports such a run ungraded, not as
       a score, so it is not averaged into anything;
    2. it carries different task columns — a different measurement, not a lower score;
    3. the set spans more than one stimulus class — not a pool at all, and refused
       unless the caller passes pool_across_classes.

    Ties between equally large scope groups go to the wider scope, then to the lowest
    sort key. Returns None only when no run has a recomputable total.
    """
    considered = [r for r in runs if num(r.total)]
    if not considered:
        return None
    ungraded = [(r.run_id, "did not reconcile; reported ungraded, not as a score "
                           "(see §1a)") for r in considered if not r.reconciles]
    scored = [r for r in considered if r.reconciles]
    st = {"n": 0, "mean": None, "median": None, "min": None, "max": None,
          "range": None, "sd": None, "tasks": [], "kept": [], "excluded": [],
          "ungraded": ungraded, "considered": len(considered),
          "classes": class_groups(scored), "class": UNKNOWN, "pool_refused": False}
    if not scored:
        return st

    groups = {}
    for r in scored:
        groups.setdefault(scope_key(r), []).append(r)
    key, kept = sorted(groups.items(),
                       key=lambda kv: (-len(kv[1]), -len(kv[0]), kv[0]))[0]
    st["tasks"] = list(key)
    st["excluded"] = [(r.run_id, scope_reason(r, key)) for r in scored if r not in kept]

    st["classes"] = class_groups(kept)
    st["class"] = class_label(kept)
    if st["class"] == MIXED and not pool_across_classes:
        st["pool_refused"] = True
        return st

    tots = [r.total for r in kept]
    st.update({"n": len(tots), "mean": statistics.fmean(tots),
               "median": statistics.median(tots), "min": min(tots), "max": max(tots),
               "range": max(tots) - min(tots),
               "sd": statistics.stdev(tots) if len(tots) > 1 else None,
               "kept": [r.run_id for r in kept]})
    return st


def campaign_identity(runs):
    """The campaign these cards say they belong to, or None if they do not agree.

    submission_id is "<campaign>/<run>" (grader/SCORECARD.md), so the part before the
    last slash is the set's own name for itself; disagreement has no identity to report
    and the caller falls back to the path it was given.
    """
    names = {r.run_id.rsplit("/", 1)[0] for r in runs if r.ok and "/" in r.run_id}
    return names.pop() if len(names) == 1 else None


# ------------------------------------------------------------------------- rendering


def render_summary(st, table, md):
    """Section 2's body: the statistics, what the n is counted over, and every
    run left out of it, with the reason."""
    if st is None:
        return ["_no totals could be recomputed_"]
    if st["pool_refused"]:
        return render_pool_refusal(st, md)
    L = []
    if st["n"]:
        L.append(table(["n", "mean", "median", "min", "max", "range", "sd (sample)"],
                       [[st["n"], fx(st["mean"]), fmt(st["median"]), fmt(st["min"]),
                         fmt(st["max"]), fmt(st["range"]),
                         fx(st["sd"]) if st["sd"] is not None else "n/a (n=1)"]], md))
        L.append("")
        L.append("n = %d of the %d run(s) with a recomputable total (section 1). It "
                 "counts the runs pooled into this mean and nothing else; every other "
                 "run is named below. Scope: %s. Stimulus class: %s."
                 % (st["n"], st["considered"], ", ".join(st["tasks"]) or "no task "
                    "columns", st["class"]))
        if st["class"] == MIXED:
            L.append("POOLED ACROSS STIMULUS CLASSES on an explicit flag: %s. The runs "
                     "were served different briefs, so this mean is not a measurement "
                     "of one question. Say so wherever it is published."
                     % "; ".join("%s: %s" % (k, ", ".join(sorted(v)))
                                 for k, v in sorted(st["classes"].items())))
        else:
            cav = class_caveat(st["class"], "This campaign")
            if cav:
                L.append(cav)
    else:
        L.append("_no run reconciled; a campaign of zero graded runs is not a result_")
    L += render_ungraded(st, md)
    L += render_exclusions(st, md)
    return L


def render_pool_refusal(st, md):
    """Refusal to average runs served different briefs."""
    L = ["REFUSING to pool: these runs were served %d different stimulus classes, so "
         "their totals answer different questions. A campaign that serves a "
         "host-specific ENVIRONMENT.md differs from the published composition in s3, "
         "s4 and s5, which carry 90 of the 100 points." % len(st["classes"])]
    for klass in sorted(st["classes"]):
        L.append("  - %s: %s" % (klass, ", ".join(sorted(st["classes"][klass])))
                 if md else
                 "   - %s: %s" % (klass, ", ".join(sorted(st["classes"][klass]))))
    L.append("")
    L.append("Report them as separate campaigns, or pass "
             "--pool-across-stimulus-classes to average them anyway and say in the "
             "report that you did.")
    L += render_ungraded(st, md)
    L += render_exclusions(st, md)
    return L


def render_ungraded(st, md):
    """Runs with a total that nonetheless did not reconcile."""
    if not st or not st["ungraded"]:
        return []
    L = ["", "NOT AVERAGED, because a run that does not reconcile is reported "
             "ungraded and is not a score (grader/SCORECARD.md):"]
    for rid, why in st["ungraded"]:
        L.append("  - %s: %s" % (rid, why) if md else "   - %s: %s" % (rid, why))
    return L


def render_exclusions(st, md, who=None):
    """The runs left out of a summary for scope, with the reason, never silently."""
    if not st or not st["excluded"]:
        return []
    L = ["", "EXCLUDED from %s, because a different measured scope is a different "
         "measurement and not a lower score:" % (who or "this summary")]
    for rid, why in st["excluded"]:
        L.append("  - %s: %s" % (rid, why) if md else "   - %s: %s" % (rid, why))
    return L


def comparison_blocked(a_st, b_st, pool_across_classes):
    """True when the two campaigns are known to have been served different briefs."""
    if pool_across_classes or not (a_st and b_st):
        return False
    a, b = a_st["class"], b_st["class"]
    return a not in (UNKNOWN, MIXED) and b not in (UNKNOWN, MIXED) and a != b


def render_comparison_refusal(a_label, a_st, b_label, b_st):
    return ["REFUSING to compare: %s was measured at stimulus class %s and %s at %s. "
            "The two were served different briefs, so a delta between their totals is "
            "not a difference between the systems. Pass "
            "--pool-across-stimulus-classes to print it anyway and say in the report "
            "that you did."
            % (a_label, a_st["class"], b_label, b_st["class"])]
