#!/usr/bin/env python3
"""How far apart do independent judges land on the eleven points a program cannot score?

The other eighty-nine are arithmetic: run `grader/autoscore.py` twice and the number is the
same, which is reproducibility established by construction rather than measured. This reads
what several judges, each given the identical packet `analysis/judge_packet.py` builds and no
sight of each other, returned for `DX05.I1` (judged, 8 points) and `DX05.I3a` (matched, 3).

It reports three things and they answer different questions:

- **The award spread.** Range, standard deviation and the distinct values, per row and over
  the eleven-point block. This is the quantity the benchmark's claims rest on: a score
  difference smaller than the spread is a difference between graders.
- **Where the matched lane's reading actually happens.** `DX05.I3a` asks a judge for an id
  per entry, not a number, so disagreement can be located entry by entry. An entry every judge
  assigns the same way is a reading the lane does not depend on; the rest is where it does.
- **The control.** The same judges extract a register that is the frozen register copied word
  for word, with the ids and the order changed. Anything but unanimity there is a property of
  the rubric, not of the submission.

    python3 -I analysis/judge_variance.py <returns dir> [--packet <packet dir>] [--markdown]

`<returns dir>` holds one `*.json` per judge in the `delta-x-v2.2/judgement/1` shape.
"""
import argparse
import glob
import io
import json
import math
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "grader"))

from match_register import compute, read_assignments                # noqa: E402

ANSWERS = os.path.join(REPO, "grader", "key", "answers.json")


def spread(xs):
    """Plain descriptives. Population SD, because these n judges are the measurement."""
    if not xs:
        return {"n": 0}
    n = len(xs)
    mean = sum(xs) / float(n)
    var = sum((x - mean) ** 2 for x in xs) / float(n)
    srt = sorted(xs)
    med = srt[n // 2] if n % 2 else (srt[n // 2 - 1] + srt[n // 2]) / 2.0
    return {"n": n, "min": min(xs), "max": max(xs), "range": max(xs) - min(xs),
            "mean": round(mean, 4), "sd": round(math.sqrt(var), 4), "median": med,
            "values": sorted(Counter(xs).items())}


def fleiss_kappa(per_entry):
    """Chance-corrected agreement over the id assignments.

    `per_entry` is a list of Counters, one per entry, counting how many judges chose each
    category. Every entry must carry the same number of judges. Read it with its assumption
    in view: kappa corrects against the *marginal* category frequencies these judges produced,
    so when nearly every entry is assigned `none` the correction is severe and a low kappa
    can coexist with high raw agreement. Report it beside the raw number, never instead.
    """
    entries = [c for c in per_entry if sum(c.values()) > 1]
    if not entries:
        return None
    n = sum(entries[0].values())
    if any(sum(c.values()) != n for c in entries):
        return None
    N = len(entries)
    cats = sorted({k for c in entries for k in c})
    p_j = [sum(c.get(k, 0) for c in entries) / float(N * n) for k in cats]
    P_i = [(sum(v * v for v in c.values()) - n) / float(n * (n - 1)) for c in entries]
    P_bar = sum(P_i) / float(N)
    P_e = sum(p * p for p in p_j)
    if abs(1.0 - P_e) < 1e-12:
        return None
    return round((P_bar - P_e) / (1.0 - P_e), 4)


def agreement(returns, field, entries):
    """Per-entry assignment agreement over the judges who answered this extraction."""
    per_entry, rows = [], []
    for eid in entries:
        c = Counter()
        for r in returns:
            a = {x["entry_id"]: x for x in (r[field].get("assignments") or [])
                 if isinstance(x, dict) and x.get("entry_id")}
            if eid in a:
                c[a[eid].get("register_id") or "none"] += 1
        per_entry.append(c)
        modal, k = (c.most_common(1)[0] if c else ("", 0))
        rows.append({"entry_id": eid, "modal": modal, "agree": k, "n": sum(c.values()),
                     "split": dict(c)})
    unanimous = [r for r in rows if r["n"] and r["agree"] == r["n"]]
    mean_modal = (sum(r["agree"] / float(r["n"]) for r in rows if r["n"])
                  / max(1, len([r for r in rows if r["n"]])))
    return {"entries": rows, "n_entries": len(rows), "unanimous": len(unanimous),
            "unanimous_fraction": round(len(unanimous) / float(max(1, len(rows))), 4),
            "mean_modal_fraction": round(mean_modal, 4),
            "fleiss_kappa": fleiss_kappa(per_entry)}


def awards(returns, field, key):
    out = []
    for r in returns:
        rows, bad = read_assignments(r[field])
        if bad:
            out.append({"judge": r["judge"], "awarded": None, "why": "; ".join(bad)})
            continue
        res = compute(rows, key)
        cov = [c for c in res["trace"] if c["check"] == "coverage"][0]
        out.append({"judge": r["judge"], "awarded": res["awarded"],
                    "covered": cov["covered"],
                    "contradictions": [c for c in res["trace"]
                                       if c["check"] == "contradictions"][0]["entries"]})
    return out


def load_returns(d):
    returns, bad = [], []
    for p in sorted(glob.glob(os.path.join(d, "*.json"))):
        try:
            r = json.load(io.open(p, encoding="utf-8"))
        except Exception as e:                                     # noqa: BLE001
            bad.append("%s: %s" % (os.path.basename(p), e))
            continue
        for need in ("dx05_i1", "dx05_i3a_submission", "dx05_i3a_control"):
            if need not in r:
                bad.append("%s: carries no `%s`" % (os.path.basename(p), need))
                break
        else:
            r.setdefault("judge", os.path.splitext(os.path.basename(p))[0])
            returns.append(r)
    return returns, bad


def analyse(returns, entries, control_entries):
    key = json.load(io.open(ANSWERS, encoding="utf-8"))
    i1 = [float(r["dx05_i1"]["awarded"]) for r in returns
          if r["dx05_i1"].get("awarded") is not None]
    sub = awards(returns, "dx05_i3a_submission", key)
    ctl = awards(returns, "dx05_i3a_control", key)
    sub_vals = [a["awarded"] for a in sub if a["awarded"] is not None]
    ctl_vals = [a["awarded"] for a in ctl if a["awarded"] is not None]
    block = []
    for r in returns:
        a = [x for x in sub if x["judge"] == r["judge"]]
        if r["dx05_i1"].get("awarded") is None or not a or a[0]["awarded"] is None:
            continue
        block.append({"judge": r["judge"],
                      "total": round(float(r["dx05_i1"]["awarded"]) + a[0]["awarded"], 4)})
    return {
        "n_judges": len(returns),
        "judges": [r["judge"] for r in returns],
        "dx05_i1": {"max": 8, "spread": spread(i1),
                    "per_judge": [{"judge": r["judge"],
                                   "awarded": r["dx05_i1"].get("awarded"),
                                   "borderline": (r["dx05_i1"].get("borderline") or "").strip(),
                                   "cite": r["dx05_i1"].get("submission_cite")}
                                  for r in returns]},
        "dx05_i3a_submission": {"max": 3, "spread": spread(sub_vals), "per_judge": sub,
                                "agreement": agreement(returns, "dx05_i3a_submission",
                                                       entries)},
        "dx05_i3a_control": {"max": 3, "spread": spread(ctl_vals), "per_judge": ctl,
                             "agreement": agreement(returns, "dx05_i3a_control",
                                                    control_entries)},
        "block": {"max": 11, "spread": spread([b["total"] for b in block]),
                  "per_judge": block},
    }


def render(res, md, packet):
    h1 = (lambda s: "# " + s) if md else (lambda s: s + "\n" + "=" * len(s))
    h2 = (lambda s: "\n## " + s) if md else (lambda s: "\n" + s + "\n" + "-" * len(s))
    L = [h1("Inter-judge variance — the eleven points a program cannot score"), ""]
    if packet:
        L.append("packet `%s`, submission `%s`" % (packet.get("packet_digest"),
                                                   packet.get("label") or packet
                                                   .get("submission")) if md
                 else "packet %s   submission %s" % (packet.get("packet_digest"),
                                                     packet.get("label")))
    L.append("%d judges, each given the identical packet and no sight of each other."
             % res["n_judges"])
    L.append("")

    def block(title, d, note):
        s = d["spread"]
        L.append(h2(title))
        L.append("")
        if not s.get("n"):
            L.append("No judge returned a usable number for this row.")
            return
        L.append(("| n | min | max | **range** | mean | SD |" if md else "") )
        if md:
            L.append("|---|---|---|---|---|---|")
            L.append("| %d | %g | %g | **%g** | %g | %g |"
                     % (s["n"], s["min"], s["max"], s["range"], s["mean"], s["sd"]))
        else:
            L[-1] = ("  n %d   min %g   max %g   range %g   mean %g   SD %g"
                     % (s["n"], s["min"], s["max"], s["range"], s["mean"], s["sd"]))
        L.append("")
        L.append("awards given: " + ", ".join("%g (x%d)" % (v, k) for v, k in s["values"]))
        L.append("")
        L.append(note)

    block("Row 1 — DX05.I1, mechanism statement, 8 points (judged)",
          res["dx05_i1"],
          "The range is the number to read. It is how much of this row is the grader rather "
          "than the submission. This row publishes no allocation, by design: the judged lane "
          "is the one place a grader decides a number rather than reading one.")
    L.append("")
    if md:
        L += ["| judge | awarded | borderline it flagged |", "|---|---|---|"]
    for p in res["dx05_i1"]["per_judge"]:
        b = (p["borderline"] or "").replace("\n", " ")
        L.append("| %s | %s | %s |" % (p["judge"], p["awarded"], b[:160] or "—") if md
                 else "  %-14s %-6s %s" % (p["judge"], p["awarded"], b[:90] or "(none)"))

    for title, kk, note in (
        ("Row 2 — DX05.I3a on the submission, 3 points (matched)", "dx05_i3a_submission",
         "No judge decided this number. Each assigned every entry a register id or none and "
         "`grader/match_register.py` did the arithmetic, so a spread here is disagreement "
         "about *which claim an entry is*, carried through a fixed formula."),
        ("Control — the same judges, on a verbatim copy of the register", "dx05_i3a_control",
         "Every entry here is a frozen-register member word for word, with only its id and "
         "its position changed. Four of four is the expected result. Anything else is a "
         "property of the rubric and not of a submission.")):
        d = res[kk]
        block(title, d, note)
        a = d["agreement"]
        L.append("")
        L.append("per-entry agreement: **%d of %d** entries assigned identically by every "
                 "judge (%.0f%%); on average %.0f%% of judges agreed on an entry; "
                 "Fleiss' kappa %s"
                 % (a["unanimous"], a["n_entries"], 100 * a["unanimous_fraction"],
                    100 * a["mean_modal_fraction"],
                    "n/a" if a["fleiss_kappa"] is None else a["fleiss_kappa"]) if md
                 else "  identical for all judges: %d of %d entries; mean modal agreement "
                      "%.0f%%; Fleiss' kappa %s"
                      % (a["unanimous"], a["n_entries"], 100 * a["mean_modal_fraction"],
                         "n/a" if a["fleiss_kappa"] is None else a["fleiss_kappa"]))
        L.append("")
        L.append("Kappa corrects against the category frequencies these judges themselves "
                 "produced; where most entries are `none` the correction is severe and a low "
                 "kappa can sit beside high raw agreement. Read it beside the two raw "
                 "numbers, not instead of them.")
        L.append("")
        if md:
            L += ["| entry | judges agreeing | assignment | split |", "|---|---|---|---|"]
        for e in a["entries"]:
            sp = ", ".join("%s x%d" % (k, v) for k, v in sorted(e["split"].items()))
            L.append("| `%s` | %d/%d | %s | %s |" % (e["entry_id"], e["agree"], e["n"],
                                                     e["modal"], sp) if md
                     else "  %-6s %d/%d  %-6s  %s" % (e["entry_id"], e["agree"], e["n"],
                                                      e["modal"], sp))

    s = res["block"]["spread"]
    L.append(h2("The eleven points together"))
    L.append("")
    if s.get("n"):
        L.append("range **%g points of 11**, SD %g, over %d judges on one submission."
                 % (s["range"], s["sd"], s["n"]) if md
                 else "  range %g of 11   SD %g   n %d" % (s["range"], s["sd"], s["n"]))
        L.append("")
        L.append("Per judge: " + ", ".join("%s %g" % (b["judge"], b["total"])
                                           for b in res["block"]["per_judge"]))
    else:
        L.append("No judge returned both rows usably.")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("returns")
    ap.add_argument("--packet")
    ap.add_argument("--markdown", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    returns, bad = load_returns(args.returns)
    for b in bad:
        sys.stderr.write("unusable return  %s\n" % b)
    if not returns:
        sys.stderr.write("no usable judgement in %s\n" % args.returns)
        return 1
    packet = None
    entries = control = None
    if args.packet:
        packet = json.load(io.open(os.path.join(args.packet, "PACKET.json"), encoding="utf-8"))
        entries, control = packet["entries"], packet["control_entries"]
    if entries is None:
        entries = sorted({a["entry_id"] for r in returns
                          for a in r["dx05_i3a_submission"].get("assignments") or []})
        control = sorted({a["entry_id"] for r in returns
                          for a in r["dx05_i3a_control"].get("assignments") or []})
    res = analyse(returns, entries, control)
    res["unusable_returns"] = bad
    sys.stdout.write(json.dumps(res, indent=1) + "\n" if args.json
                     else render(res, args.markdown, packet))
    return 0


if __name__ == "__main__":
    sys.exit(main())
