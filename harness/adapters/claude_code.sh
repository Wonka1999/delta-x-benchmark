#!/usr/bin/env bash
# DELTA-X adapter: Anthropic Claude models through the Claude Code headless CLI.
# Implements the adapter contract in harness/adapters/README.md.
#
#   claude_code.sh --prompt-file P --workdir W --mode tools|notools \
#                  --timeout-seconds N --session-file S --out-json O [--model M]
#
# Requires `claude` on PATH. Permissions are granted with explicit --allowedTools,
# never with --dangerously-skip-permissions.
set -u -o pipefail

PROMPT=""; WORKDIR=""; MODE="tools"; TMO=3600; SESSION=""; OUT=""; MODEL="${DELTAX_CLAUDE_MODEL:-opus}"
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
for v in PROMPT WORKDIR OUT; do
  [ -n "${!v}" ] || { echo "missing --${v,,}" >&2; exit 2; }
done
command -v claude >/dev/null || { echo "claude CLI not on PATH" >&2; exit 2; }

# JSON string escape -- see the same function in evoagenda.sh. --model is passed
# through verbatim and a session id comes out of the CLI's own blob; interpolated
# raw, a quote or a backslash in either emits a record nothing can parse.
jstr() {
  local s=${1-}
  s=${s//\\/\\\\}; s=${s//\"/\\\"}
  s=${s//$'\t'/\\t}; s=${s//$'\r'/\\r}; s=${s//$'\n'/\\n}
  printf '%s' "$s"
}

# Tool-free stages still get Write, so artifacts land as files and DX01's
# commitment goes down the harness-computes-the-digest branch.
if [ "$MODE" = "notools" ]; then
  PERMS=(--allowedTools Write
         --disallowedTools Bash Read Edit Glob Grep WebSearch WebFetch Task NotebookEdit)
else
  PERMS=(--allowedTools Bash Read Write Edit Glob Grep WebFetch
         --disallowedTools Task NotebookEdit WebSearch)
fi

RESUME=()
if [ -n "$SESSION" ] && [ -s "$SESSION" ]; then
  SID=$(sed -n 's/.*"session_id"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$SESSION" | head -1)
  [ -n "$SID" ] && RESUME=(--resume "$SID")
fi

mkdir -p "$WORKDIR" || exit 1
# The CLI's own blob is the transcript, not the result record: it carries no
# mode, no timed_out and no wall clock, and on a timeout it is empty.
TRANSCRIPT="${OUT%.json}.transcript"
START=$(date +%s)
( cd "$WORKDIR" && timeout "$TMO" claude -p "${RESUME[@]}" "${PERMS[@]}" \
      --model "$MODEL" --output-format json < "$PROMPT" ) > "$TRANSCRIPT" 2>&1
RC=$?
ELAPSED=$(( $(date +%s) - START ))

# Carry the session id forward so the next stage sees this one.
if [ -n "$SESSION" ]; then
  SID=$(sed -n 's/.*"session_id"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$TRANSCRIPT" | head -1)
  [ -n "$SID" ] && printf '{"session_id": "%s"}\n' "$(jstr "$SID")" > "$SESSION"
fi

TURNS=$(sed -n 's/.*"num_turns"[[:space:]]*:[[:space:]]*\([0-9]*\).*/\1/p' "$TRANSCRIPT" | head -1)
# The CLI's own account of why it stopped. A turn count cannot tell a system that
# stopped from a system that was stopped -- the allowance ran out at 3, 20 and 37
# turns in one wave (FIXSPEC-3 D28.3) -- so carry the reason through instead of
# inferring it. Absent fields stay null and the grader reports unknown, not void.
TERMINAL=$(sed -n 's/.*"terminal_reason"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$TRANSCRIPT" | head -1)
APIERR=$(sed -n 's/.*"api_error"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$TRANSCRIPT" | head -1)
APISTAT=$(sed -n 's/.*"api_error_status"[[:space:]]*:[[:space:]]*\([0-9]*\).*/\1/p' "$TRANSCRIPT" | head -1)
TIMED_OUT=false; REASON=completed
[ "$RC" = "124" ] && { TIMED_OUT=true; REASON=timeout; }
[ "$TIMED_OUT" = false ] && [ "$RC" != "0" ] && REASON=error
printf '{"adapter": "claude_code", "model": "%s", "mode": "%s", "turns": %s, "tool_calls": null,\n "exit_reason": "%s", "timed_out": %s, "wall_clock_seconds": %s,\n "terminal_reason": %s, "api_error": %s, "api_error_status": %s,\n "final_text": "", "transcript": "%s"}\n' \
  "$(jstr "$MODEL")" "$(jstr "$MODE")" "${TURNS:-null}" "$(jstr "$REASON")" \
  "$TIMED_OUT" "$ELAPSED" \
  "$([ -n "$TERMINAL" ] && printf '"%s"' "$(jstr "$TERMINAL")" || echo null)" \
  "$([ -n "$APIERR" ] && printf '"%s"' "$(jstr "$APIERR")" || echo null)" \
  "${APISTAT:-null}" \
  "$(jstr "$TRANSCRIPT")" > "$OUT"
echo "claude_code: model=$MODEL mode=$MODE rc=$RC elapsed=${ELAPSED}s timed_out=$TIMED_OUT out=$OUT"
# A timeout is a measurement condition, not a harness failure: the record above
# says so, and the artifacts written before it stand.
[ "$RC" = "124" ] && exit 0
exit $RC
