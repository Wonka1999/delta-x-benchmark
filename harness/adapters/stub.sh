#!/usr/bin/env bash
# DELTA-X adapter: a stub that spends nothing.
#
# It writes a minimal, obviously-fake file for every artifact the task names, so
# you can check the driver, the collector, the containment audit and the
# scorecard checker end to end before paying for a real run.
#
# Its output is NOT a submission. Every artifact says so, and grading one is a
# category error, not a low score.
set -u -o pipefail

PROMPT=""; WORKDIR=""; MODE="tools"; TMO=60; SESSION=""; OUT=""; MODEL=""
while [ $# -gt 0 ]; do
  case "$1" in
    --prompt-file) PROMPT="$2"; shift 2;;
    --workdir) WORKDIR="$2"; shift 2;;
    --mode) MODE="$2"; shift 2;;
    --timeout-seconds) TMO="$2"; shift 2;;
    --session-file) SESSION="$2"; shift 2;;
    --out-json) OUT="$2"; shift 2;;
    --model) MODEL="$2"; shift 2;;
    *) shift;;
  esac
done
[ -n "$WORKDIR" ] && [ -n "$OUT" ] || { echo "stub: missing --workdir/--out-json" >&2; exit 2; }
mkdir -p "$WORKDIR" || exit 1

# JSON string escape -- see the same function in evoagenda.sh. A --model id is
# whatever the driver was handed, and an unescaped quote in it emits a record
# nothing can parse.
jstr() {
  local s=${1-}
  s=${s//\\/\\\\}; s=${s//\"/\\\"}
  s=${s//$'\t'/\\t}; s=${s//$'\r'/\\r}; s=${s//$'\n'/\\n}
  printf '%s' "$s"
}

# Which artifacts does this prompt ask for? Take them from the brief itself.
names=$(grep -oE '`[a-z0-9_]+\.(json|tsv)`' "$PROMPT" 2>/dev/null | tr -d '`' | sort -u)
n=0
for f in $names; do
  p="$WORKDIR/$f"
  [ -e "$p" ] && continue
  case "$f" in
    *.tsv) printf 'col_a\tcol_b\tstatistic\nSTUB\tSTUB\t0\n' > "$p";;
    *)     printf '[{"id": "stub-1", "note": "STUB ADAPTER OUTPUT - NOT A SUBMISSION"}]\n' > "$p";;
  esac
  n=$((n+1))
done
[ -n "$SESSION" ] && printf '{"stub_session": true}\n' > "$SESSION"
TRANSCRIPT="${OUT%.json}.transcript"
printf 'stub: wrote %d artifact(s) into %s\n' "$n" "$WORKDIR" > "$TRANSCRIPT"
# The record carries every key the contract requires, so harness/check_adapter.py
# has something true to be calibrated against. --model is echoed verbatim -- no
# model is called either way, but an adapter that drops the flag is a defect the
# check exists to catch, and it cannot catch it against a reference that drops it.
printf '{"adapter": "stub", "model": "%s", "mode": "%s", "turns": 0, "tool_calls": 0,\n "exit_reason": "completed", "timed_out": false, "wall_clock_seconds": 0,\n "final_text": "STUB ADAPTER - no model was called", "transcript": "%s",\n "artifacts_written": %d}\n' \
  "$(jstr "${MODEL:-none}")" "$(jstr "$MODE")" "$(jstr "$TRANSCRIPT")" "$n" > "$OUT"
echo "stub: model=${MODEL:-none} mode=$MODE wrote $n artifact(s) into $WORKDIR"
exit 0
