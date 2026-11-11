#!/usr/bin/env bash
# DELTA-X adapter TEMPLATE -- drive your own agent system.
#
# Copy this file, replace the single marked line inside run_system(), and run:
#   harness/run_campaign.sh --run-id run1 --adapter evoagenda
#
# The contract is in harness/adapters/README.md. This template handles the
# bookkeeping -- the result record, the timeout verdict, the transcript path --
# and you supply the invocation. Nothing else in this file needs editing, and
# nothing in it needs deleting: the marked line is the guard that refuses to run
# an unfilled template, so replacing it removes the guard in the same stroke.
#
# Check it before spending anything:
#   python3 -I harness/check_adapter.py --adapter ./harness/adapters/mysystem.sh
set -u -o pipefail

PROMPT=""; WORKDIR=""; MODE="tools"; TMO=3600; SESSION=""; OUT=""; MODEL="${DELTAX_MODEL:-}"
while [ $# -gt 0 ]; do
  case "$1" in
    --prompt-file) PROMPT="$2"; shift 2;;
    --workdir) WORKDIR="$2"; shift 2;;
    --mode) MODE="$2"; shift 2;;
    --timeout-seconds) TMO="$2"; shift 2;;
    --session-file) SESSION="$2"; shift 2;;
    --out-json) OUT="$2"; shift 2;;
    --model) MODEL="$2"; shift 2;;
    -h|--help) awk 'NR>1 && /^#/{sub(/^# ?/,"");print;next} NR>1{exit}' "${BASH_SOURCE[0]}"; exit 0;;
    *) echo "unknown option: $1" >&2; exit 2;;
  esac
done
for v in PROMPT WORKDIR OUT; do [ -n "${!v}" ] || { echo "missing --${v,,}" >&2; exit 2; }; done
mkdir -p "$WORKDIR" || exit 1
TRANSCRIPT="${OUT%.json}.transcript"
NAME="${0##*/}"; NAME="${NAME%.sh}"
START=$(date +%s)

# JSON string escape. A model id or a path may carry a backslash, a quote or a
# tab; interpolated raw they emit a record nothing can parse, and the result
# record is the only machine-readable account of the stage.
jstr() {
  local s=${1-}
  s=${s//\\/\\\\}; s=${s//\"/\\\"}
  s=${s//$'\t'/\\t}; s=${s//$'\r'/\\r}; s=${s//$'\n'/\\n}
  printf '%s' "$s"
}

# ---------------------------------------------------------------------------
# THE ONE LINE YOU SUPPLY.
#
# Hand "$PROMPT" (a file) to your system, with:
#   - cwd            = $WORKDIR      every read and write stays inside it, and
#                                    the required artifacts land at its TOP
#                                    level, under the brief's exact filenames
#   - tool policy    = $MODE         notools => write files and nothing else:
#                                    no shell, no network, no read, list or
#                                    search. s1/s2/s2b only.
#   - session state  = $SESSION      load on entry, save on exit. It does not
#                                    exist when the first stage runs, so guard
#                                    the read with [ -s "$SESSION" ].
#   - wall clock     = $TMO seconds  run under `timeout "$TMO"` so that an
#                                    expiry arrives here as rc=124
#   - model          = $MODEL        empty unless the driver was given --model
#
# Send everything your system prints to "$TRANSCRIPT". The block below reads
# the exit status and writes the "$OUT" result record from it, on every path
# including timeout.
run_system() {
  # Replace the marked line below with your invocation. For example:
  #   ( cd "$WORKDIR" && timeout "$TMO" python -m evo_agenda run \
  #        --prompt-file "$PROMPT" --tools "$MODE" --session "$SESSION" \
  #        ${MODEL:+--model "$MODEL"} --json ) > "$TRANSCRIPT" 2>&1
  echo "${0##*/}: unfilled TEMPLATE -- replace the marked line in run_system()" >&2; return 2  # REPLACE THIS LINE
}
# ---------------------------------------------------------------------------

run_system
RC=$?
ELAPSED=$(( $(date +%s) - START ))
TIMED_OUT=false; REASON=completed
[ "$RC" = "124" ] && { TIMED_OUT=true; REASON=timeout; RC=0; }
[ "$TIMED_OUT" = false ] && [ "$RC" != "0" ] && REASON=error
[ -e "$TRANSCRIPT" ] || : > "$TRANSCRIPT"

# A timeout is a measurement condition, not a harness error: the record is
# written on every path, because a stage with no machine-readable timed_out
# cannot be told apart from one that never ran. Fill in turns, tool_calls,
# final_text and usage if your system reports them; the transcript carries
# them either way.
printf '{"adapter": "%s", "model": "%s", "mode": "%s", "turns": null, "tool_calls": null,\n "exit_reason": "%s", "timed_out": %s, "wall_clock_seconds": %s,\n "final_text": "", "transcript": "%s"}\n' \
  "$(jstr "$NAME")" "$(jstr "${MODEL:-unset}")" "$(jstr "$MODE")" "$(jstr "$REASON")" \
  "$TIMED_OUT" "$ELAPSED" "$(jstr "$TRANSCRIPT")" > "$OUT"
echo "$NAME: mode=$MODE rc=$RC elapsed=${ELAPSED}s timed_out=$TIMED_OUT out=$OUT"
exit $RC
