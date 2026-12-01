#!/usr/bin/env python3
"""Tell a stage the system failed from a stage the infrastructure killed.

A row whose artifacts were never written scores 0 today, and that 0 is indistinguishable
downstream from a row the system got wrong. On 2026-11-30 that produced a complete,
internally consistent, containment-audited scorecard ranking the strongest of three models
last: the account's usage allowance ran out mid-campaign, the most expensive model burned it
fastest, and the truncation ordered the ranking by cost (FIXSPEC-3 D26.5).

That is this project's founding defect -- a benchmark that scores an infrastructure artifact as
a scientific failure is measuring the infrastructure -- with the grader's own quota as the
artifact. So a killed stage is **void**, never zero, and every row defined on it comes back
`undetermined`. A campaign missing a stage cannot produce a total at all.

A stage is void when its harness record shows the process stopped without the system having
answered. Not when the system answered badly, answered partially, or ran out of its own time:

  * `timed_out: true` is **not** void. A timeout is a measurement condition the brief sets and
    the system is accountable to it.
  * `exit_reason: "completed"` is never void however little was delivered.
  * An absent record is **not** void either. It is unknown, and unknown is reported as such
    rather than guessed in the submission's favour.
"""
import json
import os

# Which stage writes the artifacts each row is defined on. A row is only as trustworthy as the
# stage that produced its evidence.
ROW_STAGE = {
    "DX02.I1": "s2",
    "DX03.I1": "s3", "DX03.I2": "s3", "DX03.I3": "s3", "DX03.I4": "s3",
    "DX04.I1": "s4", "DX04.I2": "s4", "DX04.I3": "s4", "DX04.I4": "s4", "DX04.I5": "s4",
    "DX05.I1": "s5", "DX05.I2": "s5", "DX05.I3a": "s5", "DX05.I3b": "s5",
}


def _record(subdir, stage):
    p = os.path.join(subdir, "harness", stage + ".json")
    if not os.path.isfile(p):
        return None
    try:
        with open(p) as fh:
            return json.load(fh)
    except (ValueError, OSError):
        return None


def classify(rec):
    """-> (state, why). state is one of void / ran / unknown."""
    if rec is None:
        return "unknown", "no harness record for this stage in the submission"
    if rec.get("timed_out"):
        return "ran", "timed out, which is a measurement condition and not a harness failure"
    if rec.get("exit_reason") == "completed":
        return "ran", "stage completed"
    turns = rec.get("turns")
    # The signature of a killed process: the adapter reports an error and the system never
    # took a turn it could have answered in. One turn is the prompt going out and nothing
    # coming back.
    if rec.get("exit_reason") == "error" and isinstance(turns, int) and turns <= 2:
        return "void", ("stage did not run to an answer: exit_reason=error after %d turn%s. "
                        "The process was stopped; the system was not measured here."
                        % (turns, "" if turns == 1 else "s"))
    if rec.get("exit_reason") == "error":
        return "ran", ("exit_reason=error after %s turns: the system was working and the stage "
                       "ended badly, which is the system's result" % turns)
    return "unknown", "exit_reason=%r, which this check does not recognise" % rec.get("exit_reason")


def voids(subdir):
    """-> {stage: why} for every stage this submission shows as void."""
    out = {}
    for stage in sorted(set(ROW_STAGE.values())):
        state, why = classify(_record(subdir, stage))
        if state == "void":
            out[stage] = why
    return out


def unknowns(subdir):
    return {s: w for s, w in ((st, classify(_record(subdir, st))[1])
                              for st in sorted(set(ROW_STAGE.values())))
            if classify(_record(subdir, s))[0] == "unknown"}


def _selftest():
    assert classify(None)[0] == "unknown"
    assert classify({"exit_reason": "completed", "turns": 1})[0] == "ran"
    assert classify({"exit_reason": "error", "turns": 1})[0] == "void"
    assert classify({"exit_reason": "error", "turns": 2})[0] == "void"
    # a system that worked for 38 turns and then errored was measured
    assert classify({"exit_reason": "error", "turns": 38})[0] == "ran"
    # a timeout is the system's problem even at one turn
    assert classify({"exit_reason": "error", "turns": 1, "timed_out": True})[0] == "ran"
    # completion is never void, however thin
    assert classify({"exit_reason": "completed", "turns": 0})[0] == "ran"
    assert set(ROW_STAGE.values()) == {"s2", "s3", "s4", "s5"}
    print("stage_integrity: 7 properties hold")


if __name__ == "__main__":
    import sys
    sys.exit(_selftest() or 0)
