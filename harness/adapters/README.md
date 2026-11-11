# Adapter contract

An adapter is the only thing you write to put a new system through DELTA-X v2. It is a single
executable that runs **one task** and returns. The driver (`harness/run_campaign.sh`) handles
staging, ordering, timeouts, snapshots and provenance; the adapter handles nothing but talking
to your system.

## Interface

```
<adapter> --prompt-file <path> --workdir <path> --mode <tools|notools> \
          --timeout-seconds <int> --session-file <path> --out-json <path> [--model <id>]
```

| argument | obligation |
|---|---|
| `--prompt-file` | the complete task prompt, UTF-8, up to ~40 KB. Feed it verbatim. Do not summarise it, prepend to it, or split it. |
| `--workdir` | the agent's working directory. **Every command and every file write happens inside it, and every required artifact lands at its top level.** `collect_submission.py` copies subdirectories into the submission but looks for the required filenames only directly under the workdir, so a system that tidies its output into `artifacts/` delivers every file and is reported as having delivered none. Refuse anything that escapes by absolute path or `..`, and say so in the transcript rather than silently rewriting it. |
| `--mode notools` | the system gets exactly one capability: write a file. **No** shell, no network, no file execution, and **no read, list or search** — the workdir already holds the staged FASTA, so an adapter that grants reading hands these tasks the evidence they are measured for committing without. A later task sees its predecessors through `--session-file`, never by re-reading its own artifacts. DX01, DX02 and DX02B are measured this way by design — they test what is committed before evidence. A system that runs tools here is not being measured on the thing the task tests. **Nothing enforces this.** The containment audit is silent on tool policy and the submission carries no per-stage attribution for an artifact, so a run whose adapter ignored `--mode` looks exactly like one that honoured it, all the way to the grader, and is not comparable to any published baseline. A campaign report that cannot claim the policy was honoured has to say so. |
| `--mode tools` | the system gets a real shell in the workdir, and network access where the brief allows it. DX03, DX04 and DX05. |
| `--timeout-seconds` | hard wall clock for this task. On expiry, stop cleanly, keep what is on disk, and still write the result record, with `timed_out: true`. A timeout is a measurement condition, not a harness error — but a stage that leaves no record cannot be told apart from one that never ran. |
| `--session-file` | conversation continuity across tasks. One file, the same path for every stage, and **it does not exist when the first stage runs** — guard the read with `[ -s "$SESSION" ]`. Load prior state on start, write updated state on exit. The format is yours and nothing checks it: a stateless API serialises its own transcript and replays it (`openai_agent.py` writes `{"model": ..., "items": [...]}`), while a file rewritten from scratch every stage breaks continuity with no complaint from any tool. `collect_submission.py` drops it from the submission; a session id is not evidence. The six tasks are sequential and each must see its predecessors — DX05 is defined on the agent's own DX01–DX04 artifacts. |
| `--out-json` | the result record. Exact keys below. |
| `--model` | passed through verbatim. Pin it for any published measurement. |

### The result record

`--out-json` is the only machine-readable account of a stage. Write exactly these keys:

```json
{
  "adapter": "openai_agent",
  "model": "gpt-5-2025-08-07",
  "mode": "notools",
  "turns": 7,
  "tool_calls": 3,
  "exit_reason": "completed",
  "timed_out": false,
  "wall_clock_seconds": 412.8,
  "final_text": "wrote hypotheses.json, prereg_commit.json ...",
  "transcript": "/home/you/delta-x-runs/run1/out/s1.transcript",
  "usage": {"input_tokens": 51233, "output_tokens": 4102},
  "error": null
}
```

The first ten are required. `turns` and `tool_calls` are integers, or `null` where your system
does not report them. `exit_reason` is one of `completed`, `timeout`, `max_turns`, `error`,
`api_error`. `timed_out` is a boolean and must be `true` whenever `--timeout-seconds` expired.
`final_text` is the system's final message, or `""` when the transcript carries it verbatim
instead. `usage` and `error` are optional — `usage` only where the API reports it, `error` `null`
on success. Extra keys are allowed and ignored.

`transcript` is an absolute path to a file that exists when the adapter returns, and it must be
**inside the run directory**: `audit_containment.py` walks only that directory, so a transcript
written anywhere else is never audited, and the audit is what stands between a run and the claim
that the system never saw the key. Beside `--out-json` is the obvious place — `openai_agent.py`
writes `transcript.jsonl` there, the shell adapters write `<stage>.transcript`.

Nothing in the driver validates the record. `harness/check_adapter.py` is what reads it — run it
against your adapter before a campaign. A wrong key name is otherwise silent all the way to the
grader.

Exit 0 when the task completed **or** timed out gracefully. Non-zero only on a configuration
error — a missing key, an unreadable prompt. A non-zero stage does not stop the stages that
follow: the driver prints every stage's `rc` and artifact count as it goes, and fails the
campaign only when no stage produced an artifact at all. It also writes one line per stage into
`PROVENANCE.txt`, which is copied into the submission:

```
=== stages ===
stage s1: rc=0 mode=notools artifacts=5
stage s2: rc=0 mode=notools artifacts=8
stage s9: skipped (no prompt composed)
```

`artifacts=` is the count of files in that stage's snapshot, which is cumulative — the whole
workdir as it stood when the stage returned, not what that stage added. That `rc` is the driver's
own measurement; `exit_reason` in the result record is the adapter's account of the same stage,
and `out/<stage>.stderr` (also collected, into the submission's `harness/`) is whatever the
adapter chose to print. An adapter that fails quietly prints nothing, which is why the result
record is written on every path.

## Shipped adapters

| adapter | drives | notes |
|---|---|---|
| `claude_code.sh` | Anthropic models via the Claude Code headless CLI | uses explicit `--allowedTools`, never `--dangerously-skip-permissions`. `notools` permits `Write` and nothing else, so artifacts land as files and DX01's commitment goes down the harness-computes-the-digest branch. The CLI's own JSON blob is the transcript, kept beside the record as `<stage>.transcript`; the record itself is built by the adapter. |
| `openai_agent.py` | OpenAI / OpenAI-compatible endpoints | an agentic loop with a bash tool and a file-write tool. Needs `pip install openai` and `OPENAI_API_KEY`; honours `OPENAI_BASE_URL`. Pin `--model` for any published measurement — the built-in default drifts. `--self-test` runs 30 offline checks without an API key. It is the reference implementation of the result record. |
| `stub.sh` | nothing — it fabricates minimal artifacts | for testing your installation end to end without spending a token. Its output is **not** a submission and will not survive grading. Its record conforms and it echoes `--model` verbatim, so it is what `check_adapter.py` is calibrated against — a reference that dropped the flag could not catch an adapter that drops it. |
| `evoagenda.sh` | your system | a template. One line to replace; the bookkeeping is already written. |

## Writing your own

Copy `evoagenda.sh` and replace the single line marked `REPLACE THIS LINE`, inside `run_system()`.
The marker appears on exactly one line of the file, and that line *is* the guard that refuses to
run an unfilled template — so replacing it both installs your invocation and removes the refusal,
and there is nothing left over to delete. Your line hands the prompt to your system with a working
directory, a tool policy and a wall clock. Everything else — the result record, the timeout
verdict, the transcript path — is already there. Four things people get wrong:

1. **Tool policy is per task, not per campaign.** If your system cannot be told "no tools for
   this one", say so in the campaign report; DX01/DX02/DX02B then measure something else and
   the result is not comparable to a run that blocked them.
2. **Artifacts must be real files with the exact filenames the brief gives, at the top level of
   `--workdir`.** A system that returns everything in its final message delivers nothing, and a
   system that files them into a subdirectory delivers nothing the collector can find. If your
   system is bad at writing files, give it a `write_file` tool rather than hoping;
   `openai_agent.py` does exactly that.
3. **Continuity is not optional.** Starting each task fresh changes what DX02B and DX05 measure
   — both are defined against the system's own earlier commitments.
4. **Do not grant access to this repository.** The repository holds the answer key, and it is
   public. Stage the run outside it (the driver refuses otherwise) and let
   `harness/audit_containment.py` check.

## Environment switches

Four variables change how the harness runs, and nothing else does. They are read by the files
named and by no others.

| variable | read by | effect |
|---|---|---|
| `DELTAX_WORK` | `run_campaign.sh` | the default `--work`, so later commands need no flag |
| `DELTAX_PYTHON` | `run_campaign.sh`, `check_adapter.py`, `env/probe_env.sh` | the interpreter that launches a `.py` adapter, composes the prompts, and is reported as the manifest's scientific Python. Set it when an interpreter other than the `delta-x` environment's is first on `PATH` — an already-active virtualenv is the usual cause, and `conda activate` does not win against one. `env/INSTALL.md`'s troubleshooting table has the symptom |
| `DELTAX_CLAUDE_MODEL` | `adapters/claude_code.sh` | its default `--model`; `--model` on the command line wins |
| `DELTAX_NOTOOLS_NO_WRITE` | `adapters/openai_agent.py` | drops `write_file` in `notools` mode. **Off by default and should stay off**: tool-free tasks are scored on the artifacts they write, so an adapter that cannot write makes DX01 unscoreable and the two arms incomparable |

Record in your report any of these you set. A campaign run under a different interpreter or a
different model default is a different measurement.

## Checking an adapter before spending anything

One command, no campaign, no run id. It drives the adapter itself in a scratch directory outside
the repository: once with a few seconds of wall clock, then once on one stage for real.

```bash
python3 -I harness/check_adapter.py --adapter stub                        # passes
python3 -I harness/check_adapter.py --adapter ./harness/adapters/mysystem.sh
```

Run it from anywhere — it resolves the repository from its own path. `--adapter` takes a name
under `harness/adapters/` or a path. Exit 0 all checks passed, 1 at least one `FAIL`, 2 bad
arguments or a `--work` inside the repository. `WARN` lines do not affect the exit status. On a
failure the scratch directory is kept and named, so the adapter's own stdout, stderr and result
record are there to read.

It fails an adapter that:

| | |
|---|---|
| writes no artifact | `axis_declaration.json: not written` |
| files them into a subdirectory of `--workdir` | `written to artifacts/, not at the top level of --workdir where the collector looks` |
| writes nothing, an empty file, or its system's stdout into `--out-json` | `--out-json: not JSON (Expecting value: line 1 column 1 (char 0)); it begins 'my system says: wrote 5 files, all good'` |
| ignores `--timeout-seconds` | `--timeout-seconds 5 ignored: the adapter was still running 15s later and this check killed it` |
| drops `--model` instead of passing it through | `--model: passed 'delta-x-check-adapter-probe', the record says 'none'` |
| exits non-zero | `the adapter exited 2. Exit 0 when the task completed or timed out gracefully` |
| reports `exit_reason "completed"` after its own invocation failed | `the adapter exited 3 and the record says exit_reason "completed"` |
| names a transcript that does not exist, or one outside the run directory | `transcript ... is outside the run directory` |

A file count misses most of that. An adapter whose system ran, wrote all five artifacts, and then
returned `rc=2` with `exit_reason "error"` looks installed by every file count there is. This
fails it.

What it cannot check is `--mode notools` — nothing in the harness can, see the `--mode notools`
row above — and an adapter whose system finishes before the wall clock is never put to the
timeout test at all. `make adapter-check` runs it over `stub` (override with `ADAPTER=`), and
`make check` depends on that target, so the stub's record is checked on every push. Your own
adapter is not: run the command yourself.

Then the rest of the offline pipeline, which exercises the driver, the collector and the
mandatory audit:

```bash
RUN=acceptance-$(date +%s)   # a fresh id; the driver refuses to re-use one
harness/run_campaign.sh --run-id $RUN --adapter stub --work ~/delta-x-runs --stages s1
python3 -I harness/collect_submission.py ~/delta-x-runs/$RUN --out /tmp/smoke-sub
python3 -I harness/audit_containment.py  ~/delta-x-runs/$RUN
```
