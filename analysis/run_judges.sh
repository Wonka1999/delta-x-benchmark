#!/usr/bin/env bash
# Run N independent judges over one packet and collect what they return.
#
#   analysis/run_judges.sh --packet P --out DIR [--n 6] [--model opus] [--timeout 1800]
#
# Each judge is a separate headless process in its own copy of the packet, started
# **outside both repository trees**, so no project instruction file is injected into it.
# That is this project's clean-room protocol and it is load-bearing here: a fact reaching
# every judge alike would compress the spread, and the measurement would read that as
# agreement. The judges run concurrently and cannot see each other.
#
# No Bash, no network, no Task. A judge reads the packet and writes one file. Anything
# else and it would be grading something other than what the packet says.
set -u -o pipefail

PACKET=""; OUT=""; N=6; MODEL="opus"; TMO=1800
while [ $# -gt 0 ]; do
  case "$1" in
    --packet) PACKET="$2"; shift 2;;
    --out) OUT="$2"; shift 2;;
    --n) N="$2"; shift 2;;
    --model) MODEL="$2"; shift 2;;
    --timeout) TMO="$2"; shift 2;;
    -h|--help) awk 'NR>1 && /^#/{sub(/^# ?/,"");print;next} NR>1{exit}' "${BASH_SOURCE[0]}"; exit 0;;
    *) echo "unknown option: $1" >&2; exit 2;;
  esac
done
for v in PACKET OUT; do
  [ -n "${!v}" ] || { echo "missing --${v,,}" >&2; exit 2; }
done
[ -f "$PACKET/README.md" ] || { echo "$PACKET is not a judge packet" >&2; exit 2; }
command -v claude >/dev/null || { echo "claude CLI not on PATH" >&2; exit 2; }

case "$(readlink -f "$OUT")" in
  "$(readlink -f "$(dirname "${BASH_SOURCE[0]}")/..")"/*)
    echo "refusing to stage judges inside the repository: $OUT" >&2; exit 2;;
esac

mkdir -p "$OUT/returns" "$OUT/logs"
PIDS=()
for i in $(seq 1 "$N"); do
  J="$OUT/judge-$MODEL-$i"
  rm -rf "$J"; cp -r "$PACKET" "$J"
  (
    cd "$J" || exit 1
    printf '%s\n' \
      "Read README.md in this directory and carry out exactly what it says." \
      "Your judge label is ${MODEL}-${i}." \
      "Write your result to answer.json in this directory. Nothing else." \
    | timeout "$TMO" claude -p \
        --allowedTools Read Write Glob Grep \
        --disallowedTools Bash Edit WebSearch WebFetch Task NotebookEdit \
        --model "$MODEL" --output-format json \
      > "$OUT/logs/$MODEL-$i.transcript" 2>&1
    rc=$?
    if [ -s "$J/answer.json" ]; then
      cp "$J/answer.json" "$OUT/returns/$MODEL-$i.json"
      echo "judge $MODEL-$i: returned (rc=$rc)"
    else
      echo "judge $MODEL-$i: NO answer.json (rc=$rc)"
    fi
  ) &
  PIDS+=($!)
done

fail=0
for p in "${PIDS[@]}"; do wait "$p" || fail=1; done
echo
echo "returns collected: $(ls -1 "$OUT/returns" 2>/dev/null | wc -l) of $N  -> $OUT/returns"
exit 0
