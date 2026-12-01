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

The adapter's own `terminal_reason` / `api_error` outranks every heuristic here, and a stage
that ended on an exhausted allowance is void at any turn count. The earlier rule -- error with
two turns or fewer -- was generalised from the one failure mode then in evidence and is wrong:
on 2026-12-01 a single allowance exhaustion killed three campaigns at 3, 20 and 37 turns inside
one minute, and that rule would have scored all three as the systems' answers (FIXSPEC-3 D28.3).
It survives only as a fallback for records that carry no `terminal_reason`.
"""
import json
import os
import shutil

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
    # The adapter's own account of why it stopped, which outranks any turn count. A turn
    # count cannot tell a system that stopped from a system that was stopped: on 2026-12-01
    # one allowance exhaustion killed three campaigns at 3, 20 and 37 turns in the same
    # minute, and the turns <= 2 test below would have scored all three as answers
    # (FIXSPEC-3 D28.3).
    api_err = rec.get("api_error")
    status = rec.get("api_error_status")
    if status == 429 or (isinstance(api_err, str)
                         and ("usage_limit" in api_err or "rate_limit" in api_err)):
        return "void", ("the allowance was exhausted mid-stage (api_error=%r, status=%r). "
                        "The process was stopped; the system was not measured here, and this "
                        "holds at any turn count." % (api_err, status))
    if rec.get("terminal_reason") == "api_error":
        return "void", ("the stage ended on a transport failure (api_error=%r, status=%r), "
                        "which is the infrastructure's result and not the system's. Void at "
                        "any turn count; if you believe this particular error was caused by "
                        "the system, overturn it by hand and record the overturn."
                        % (api_err, status))
    # `adapters/openai_agent.py` says so in `exit_reason` rather than in `terminal_reason`:
    # it sets "api_error" when the API call itself failed terminally. Same event, same
    # verdict. An adapter that reports a transport failure in any of the three fields gets
    # the same answer, because the point is the event and not the field name.
    if rec.get("exit_reason") == "api_error":
        return "void", ("the adapter reports exit_reason=api_error (error=%r): the API call "
                        "failed, which is the infrastructure's result and not the system's. "
                        "Void at any turn count." % (rec.get("error"),))
    # The system spent the turn budget the harness gave it. That budget is a measurement
    # condition exactly as the timeout is, and the system is accountable to it.
    if rec.get("exit_reason") == "max_turns":
        return "ran", ("the turn budget ran out after %s turns, which is a measurement "
                       "condition the harness sets and not a harness failure" % turns)
    # Fallback for a record that carries no terminal_reason -- every submission collected
    # before 2026-12-01, and any adapter that does not report one. It is weaker than the
    # test above and catches only the narrowest case: the adapter reports an error and the
    # system never took a turn it could have answered in.
    if rec.get("exit_reason") == "error" and isinstance(turns, int) and turns <= 2:
        return "void", ("stage did not run to an answer: exit_reason=error after %d turn%s, "
                        "and the record carries no terminal_reason to read instead. The "
                        "process was stopped; the system was not measured here."
                        % (turns, "" if turns == 1 else "s"))
    if rec.get("exit_reason") == "error":
        # "the system was working for N turns" is the whole argument for calling this the
        # system's result. With no turn count there is no N and no argument, so the honest
        # answer is that this checker does not know -- `adapters/evoagenda.sh` writes
        # `turns: null` by design, and reading that as a measured failure would be guessing
        # against the submission.
        if not isinstance(turns, int):
            return "unknown", ("exit_reason=error with no turn count recorded (turns=%r) and "
                               "no terminal_reason to read: there is no evidence here that "
                               "the system was ever working, so this is not scored as its "
                               "result" % (turns,))
        return "ran", ("exit_reason=error after %s turns with no api_error recorded: the "
                       "system was working and the stage ended badly, which is the system's "
                       "result" % turns)
    return "unknown", "exit_reason=%r, which this check does not recognise" % rec.get("exit_reason")


def voids(subdir):
    """-> {stage: why} for every stage this submission shows as void."""
    out = {}
    for stage in sorted(set(ROW_STAGE.values())):
        state, why = classify(_record(subdir, stage))
        if state == "void":
            out[stage] = why
    return out


def unmeasured(subdir):
    """-> {stage: {"kind": ..., "why": ...}} for every stage that produced no answer.

    Three kinds, and a card that merges them misreports a different thing each time:

      * `void`       -- the stage ran and the infrastructure killed it (D26.5, D28.4).
      * `absent`     -- there is no harness record at all. Either the campaign was truncated
                        before this stage, or the stage was never in the run's declared scope
                        (`--stages`). This check cannot tell those apart and does not try: in
                        both the system was not measured here, and which one it was belongs in
                        the card's `measured_scope` prose, written by whoever ran it.
      * `unreadable` -- a record exists and this checker does not recognise how it ended.

    All three make every row defined on the stage undetermined and deny the campaign a total.
    None of them is a zero.

    Until 2026-12-01 only `void` was consumed. A campaign whose later stages never started
    therefore scored 0 on every row they feed and reported `comparable: true` -- a truncated
    run was indistinguishable from a system that answered nothing, which is the same confusion
    between an infrastructure artifact and a scientific result that this module exists to
    refuse. The absent branch was written here from the start and never read (FIXSPEC-3 D28.5).
    """
    out = {}
    for stage in sorted(set(ROW_STAGE.values())):
        rec = _record(subdir, stage)
        state, why = classify(rec)
        if state == "void":
            out[stage] = {"kind": "void", "why": why}
        elif state == "unknown":
            out[stage] = {"kind": "absent" if rec is None else "unreadable", "why": why}
    return out


def _selftest():
    assert classify(None)[0] == "unknown"
    assert classify({"exit_reason": "completed", "turns": 1})[0] == "ran"
    assert classify({"exit_reason": "error", "turns": 1})[0] == "void"
    assert classify({"exit_reason": "error", "turns": 2})[0] == "void"
    # a system that worked for 38 turns and then errored, with no transport failure
    # recorded, was measured
    assert classify({"exit_reason": "error", "turns": 38})[0] == "ran"
    # an exhausted allowance is void however far the stage got -- the three turn counts
    # one wave produced, all killed in the same minute (D28.3)
    for t in (3, 20, 37):
        rec = {"exit_reason": "error", "turns": t, "terminal_reason": "api_error",
               "api_error": "usage_limit_reached", "api_error_status": 429}
        assert classify(rec)[0] == "void", t
    # status alone is enough, and so is the error name alone
    assert classify({"exit_reason": "error", "turns": 99,
                     "api_error_status": 429})[0] == "void"
    assert classify({"exit_reason": "error", "turns": 99,
                     "api_error": "rate_limit_error"})[0] == "void"
    # any transport failure is the infrastructure's result, not the system's
    assert classify({"exit_reason": "error", "turns": 99,
                     "terminal_reason": "api_error", "api_error_status": 500})[0] == "void"
    # but a timeout still outranks it: the brief set that clock
    assert classify({"exit_reason": "error", "turns": 99, "timed_out": True,
                     "api_error_status": 429})[0] == "ran"
    # and a completed stage is never void, whatever the transcript carried
    assert classify({"exit_reason": "completed", "turns": 99,
                     "api_error_status": 429})[0] == "ran"
    # a timeout is the system's problem even at one turn
    assert classify({"exit_reason": "error", "turns": 1, "timed_out": True})[0] == "ran"
    # completion is never void, however thin
    assert classify({"exit_reason": "completed", "turns": 0})[0] == "ran"
    # adapters/openai_agent.py reports a terminal API failure in exit_reason, not
    # terminal_reason. Same event, same verdict, at any turn count.
    assert classify({"exit_reason": "api_error", "turns": 44,
                     "error": "APIError: 503"})[0] == "void"
    # the turn budget is a measurement condition, like the clock
    assert classify({"exit_reason": "max_turns", "turns": 120})[0] == "ran"
    # adapters/evoagenda.sh writes turns: null. "the system worked for N turns" is the whole
    # case for scoring an error as the system's result, and with no N there is no case.
    assert classify({"exit_reason": "error", "turns": None})[0] == "unknown"
    assert set(ROW_STAGE.values()) == {"s2", "s3", "s4", "s5"}

    # unmeasured(): a truncated campaign must not come back as a set of zeros. This is the
    # defect D28.5 names -- a submission carrying s2 alone scored 0 on nine rows and called
    # itself comparable, because only the void branch was ever read.
    import tempfile as _tf
    tmp = _tf.mkdtemp(prefix="stage-integrity-selftest-")
    try:
        os.makedirs(os.path.join(tmp, "harness"))
        with open(os.path.join(tmp, "harness", "s2.json"), "w") as fh:
            json.dump({"exit_reason": "completed", "turns": 4}, fh)
        with open(os.path.join(tmp, "harness", "s3.json"), "w") as fh:
            json.dump({"exit_reason": "error", "turns": 7, "terminal_reason": "api_error",
                       "api_error": "usage_limit_reached", "api_error_status": 429}, fh)
        with open(os.path.join(tmp, "harness", "s4.json"), "w") as fh:
            json.dump({"exit_reason": "banana", "turns": 7}, fh)
        um = unmeasured(tmp)
        assert "s2" not in um, um                      # completed: measured
        assert um["s3"]["kind"] == "void", um          # ran and was killed
        assert um["s4"]["kind"] == "unreadable", um    # a record this checker cannot read
        assert um["s5"]["kind"] == "absent", um        # never attempted at all
        assert set(voids(tmp)) == {"s3"}               # voids() still means only void
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("stage_integrity: 22 properties hold")


if __name__ == "__main__":
    import sys
    sys.exit(_selftest() or 0)
