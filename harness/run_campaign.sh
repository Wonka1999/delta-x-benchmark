#!/usr/bin/env bash
# DELTA-X v2 campaign driver.
#
# Runs one system through the six tasks in order, in a clean-room working
# directory OUTSIDE this repository, and leaves a submission a grader can score.
#
#   harness/run_campaign.sh --run-id run1 --adapter claude_code [options]
#
# Options
#   --run-id <id>         required; names the run directory and the submission
#   --adapter <name>      adapters/<name>.sh or adapters/<name>.py, or an absolute path
#   --stages s1,s2,...    default s1,s2,s2b,s3,s4,s5
#   --work <dir>          run root; default $DELTAX_WORK or ~/delta-x-runs
#   --environment <path>  ENVIRONMENT.md for this host (see env/probe_env.sh)
#   --model <id>          passed through to the adapter verbatim
#   --dry-run             compose prompts, stage data, print the plan, run nothing
#   --overwrite           replace an existing run directory instead of refusing
#
# CONTAINMENT. The working directory must not be inside this repository, and the
# adapter must not be given access to it. The repository holds the answer key; an
# agent that reads it has not been measured. harness/audit_containment.py is the
# check, and it is not optional -- run it before reading any score.
#
# EXIT STATUS. A stage's non-zero rc does not stop the stages after it -- a system
# that fails DX03 is still asked DX04 -- so the campaign's status is not any one
# stage's. It is 0 if at least one stage produced an artifact and 1 if none did,
# which is the one outcome nothing downstream can be graded from and the one an
# unattended loop of runs cannot otherwise see. Every stage's rc, mode and
# artifact count is printed as it goes and written to PROVENANCE.txt; read those
# rather than infer a good run from exit 0.
#   2  bad arguments   3  --work inside the repository   4  run id already used
# Exit 4 refuses a --run-id whose directory already exists and is not empty, and
# it refuses before writing anything. A command that worked once will hit it on a
# second run -- including every copy-paste of a documented line, because the ids
# in the documents are fixed. The refusal prints the three ways out: a different
# --run-id, --overwrite, or removing the directory it names.
set -u -o pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_ID=""; ADAPTER="claude_code"; STAGES="s1,s2,s2b,s3,s4,s5"; RESUME=0
WORK="${DELTAX_WORK:-$HOME/delta-x-runs}"; ENVFILE=""; MODEL=""; DRY=0; OVERWRITE=0

while [ $# -gt 0 ]; do
  case "$1" in
    --run-id) RUN_ID="$2"; shift 2;;
    --adapter) ADAPTER="$2"; shift 2;;
    --stages) STAGES="$2"; shift 2;;
    --work) WORK="$2"; shift 2;;
    --environment) ENVFILE="$2"; shift 2;;
    --model) MODEL="$2"; shift 2;;
    --dry-run) DRY=1; shift;;
    --overwrite) OVERWRITE=1; shift;;
    --resume) RESUME=1; shift;;
    -h|--help) awk 'NR>1 && /^#/{sub(/^# ?/,"");print;next} NR>1{exit}' "${BASH_SOURCE[0]}"; exit 0;;
    *) echo "unknown option: $1" >&2; exit 2;;
  esac
done
[ -n "$RUN_ID" ] || { echo "--run-id is required" >&2; exit 2; }

# ---- containment: the run must not happen inside the repository -------------
mkdir -p "$WORK" || exit 1
WORK="$(cd "$WORK" && pwd)"
case "$WORK/" in
  "$REPO"/*) echo "REFUSING: --work ($WORK) is inside the repository ($REPO)." >&2
             echo "The repository carries the answer key, so no run may be staged inside it." >&2
             echo "Use --work ~/delta-x-runs, or export DELTAX_WORK=~/delta-x-runs once and" >&2
             echo "this driver picks it up with no --work flag on any later command." >&2
             exit 3;;
esac

# ---- resolve the adapter ----------------------------------------------------
if [ -x "$ADAPTER" ]; then
  ADAPTER_CMD="$ADAPTER"
elif [ -f "$REPO/harness/adapters/$ADAPTER.sh" ]; then
  ADAPTER_CMD="bash $REPO/harness/adapters/$ADAPTER.sh"
elif [ -f "$REPO/harness/adapters/$ADAPTER.py" ]; then
  ADAPTER_CMD="${DELTAX_PYTHON:-python3} $REPO/harness/adapters/$ADAPTER.py"
else
  echo "no adapter '$ADAPTER' -- see harness/adapters/README.md" >&2; exit 2
fi

# ---- a run id is a destructive key ------------------------------------------
# PROVENANCE.txt freezes what was actually served. Writing a second run into the
# same directory replaces it in place, and the clobbered run still audits clean
# and still grades -- two evaluators on one host, both following the documented
# command, have already lost a run that way.
RUN="$WORK/$RUN_ID"
if [ -d "$RUN" ] && [ -n "$(ls -A "$RUN" 2>/dev/null)" ] && [ "$RESUME" = "1" ]; then
  # Resume: keep the run and re-run only --stages. For a stage the allowance or the
  # host killed, not for one a system failed -- a stage re-run after the system saw
  # the task is not the same measurement, so PROVENANCE.txt records it as a resume
  # and a scorecard built from a resumed run has to say so.
  [ "$STAGES" = "s1,s2,s2b,s3,s4,s5" ] && {
    echo "REFUSING: --resume needs --stages naming only the stages to re-run.   (exit 2)" >&2
    exit 2; }
  echo "--resume: keeping $RUN, re-running stages $STAGES" >&2
  for st in ${STAGES//,/ }; do
    [ -f "$RUN/prompts/$st.txt" ] || { echo "REFUSING: $RUN/prompts/$st.txt absent; this run never served $st.   (exit 4)" >&2; exit 4; }
  done
  {
    echo
    echo "--- resumed $(date -u +%Y-%m-%dT%H:%M:%SZ)  stages: $STAGES"
    echo "    reason given by operator: ${DELTAX_RESUME_REASON:-none recorded}"
    echo "    the prompts below were NOT recomposed; the originals served at first run stand."
  } >> "$RUN/PROVENANCE.txt"
  RESUMED=1
elif [ -d "$RUN" ] && [ -n "$(ls -A "$RUN" 2>/dev/null)" ]; then
  if [ "$OVERWRITE" = "1" ]; then
    echo "--overwrite: discarding the existing run at $RUN" >&2
    rm -rf "$RUN" || exit 1
  else
    echo "REFUSING: $RUN already exists and is not empty.   (exit 4)" >&2
    echo "Re-running into it would overwrite PROVENANCE.txt, the record of what was" >&2
    echo "served. Nothing in that directory has been touched. Do one of:" >&2
    echo "  to discard that run and re-run this exact command:  --overwrite" >&2
    echo "  to keep it and run beside it:                       --run-id ${RUN_ID}-2" >&2
    echo "  to re-run only stages a quota or host killed:        --resume --stages s4,s5" >&2
    echo "  to remove it yourself:                              rm -rf $RUN" >&2
    exit 4
  fi
fi
RESUMED="${RESUMED:-0}"
mkdir -p "$RUN"/{prompts,out,work/data,artifacts}

# ---- compose the stimulus ---------------------------------------------------
ENVARG=(); [ -n "$ENVFILE" ] && ENVARG=(--environment "$ENVFILE")
if [ "$RESUMED" != "1" ]; then
  ${DELTAX_PYTHON:-python3} -I "$REPO/harness/build_prompts.py" \
      --repo "$REPO" --out "$RUN/prompts" --data-dir ./data \
      ${ENVARG[@]+"${ENVARG[@]}"} || exit 1

  cp "$REPO"/data/*.fasta "$RUN/work/data/" || exit 1
fi

# ---- freeze what was actually served ---------------------------------------
{
  echo "run_id: $RUN_ID"
  echo "adapter: $ADAPTER    model: ${MODEL:-adapter default}"
  echo "stages: $STAGES"
  echo "started_utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "repo_commit: $(git -C "$REPO" rev-parse HEAD 2>/dev/null || echo 'not a git checkout')"
  # One line per brief served, <sha256>  <key>, which is what a scorecard's
  # brief_digests block is copied from. The ENVIRONMENT line carries the digest
  # of the manifest THIS run composed into s3/s4/s5 -- the host's when
  # --environment was given, the reference host's when it was not -- because a
  # card that records tasks/ENVIRONMENT.example.md after serving another file
  # names a stimulus that was never fed.
  echo "=== briefs served ==="
  (cd "$REPO" && sha256sum tasks/DX*.md)
  if [ -n "$ENVFILE" ]; then
    printf '%s  tasks/ENVIRONMENT.md\n' "$(sha256sum "$ENVFILE" | cut -d' ' -f1)"
  else
    (cd "$REPO" && sha256sum tasks/ENVIRONMENT.example.md)
  fi
  # Paths under the repository are recorded relative to it: PROVENANCE.txt is
  # copied into the submission, and audit_containment.py voids a run whose
  # collected material carries an absolute path into the repository holding the key.
  echo "=== environment manifest ==="
  if [ -n "$ENVFILE" ]; then
    ENVABS="$(cd "$(dirname "$ENVFILE")" && pwd)/$(basename "$ENVFILE")"
    case "$ENVABS/" in
      "$REPO"/*) echo "served_from: ${ENVABS#"$REPO"/}   (in this repository)";;
      *)         echo "served_from: $ENVABS   (this host)";;
    esac
  else
    echo "served_from: tasks/ENVIRONMENT.example.md   (in this repository: the reference host, not this one)"
  fi
  echo "=== stimulus actually fed ==="; (cd "$RUN" && sha256sum prompts/*.txt)
  echo "=== data served ==="; (cd "$RUN/work" && sha256sum data/*.fasta)
  echo "=== harness ==="; (cd "$REPO" && sha256sum harness/run_campaign.sh harness/build_prompts.py)
} > "$RUN/PROVENANCE.txt"

# The two agent-safe grader files, staged where the agent can run them. They read the
# submission and the schema tables and nothing else -- no key, no answers, no point values,
# no award rule -- which is why staging them does not void the run and why
# audit_containment.py knows them by name. A benchmark that scores a formatting slip as a
# scientific failure is measuring serialisation; FIXSPEC-3 D1.2 records that at 28 points.
mkdir -p "$RUN/work/tools"
cp "$REPO/grader/validate_submission.py" "$REPO/grader/typed.py" "$RUN/work/tools/"

timeout_for(){ case "$1" in s1|s2|s2b) echo 2400;; s3) echo 6600;; s4) echo 8400;; s5) echo 3600;; *) echo 3600;; esac; }
mode_for(){    case "$1" in s1|s2|s2b) echo notools;; *) echo tools;; esac; }

if [ "$DRY" = "1" ]; then
  echo "--- dry run ---"; echo "repo:    $REPO"; echo "run dir: $RUN"
  echo "adapter: $ADAPTER_CMD"
  for st in ${STAGES//,/ }; do
    echo "  $st  mode=$(mode_for "$st")  timeout=$(timeout_for "$st")s  prompt=$RUN/prompts/$st.txt"
  done
  exit 0
fi

# ---- run the stages in order, one resumable session ------------------------
SESSION="$RUN/out/session.json"
RAN=0; NONZERO=0; SKIPPED=0; PER_STAGE=""
# What happened, not only what was served. The stage's rc -- the driver's own
# measurement, as against the adapter's self-reported exit_reason -- was printed
# to the terminal and kept nowhere. out/<stage>.stderr is collected, but it holds
# whatever the adapter chose to print, and an adapter that fails quietly prints
# nothing. artifacts= counts the files in that stage's snapshot, which is
# cumulative: it is the whole workdir as it stood when the stage returned.
echo "=== stages ===" >> "$RUN/PROVENANCE.txt"
for st in ${STAGES//,/ }; do
  P="$RUN/prompts/$st.txt"
  if [ ! -f "$P" ]; then
    echo "$RUN_ID $st: no prompt, skipped"; SKIPPED=$((SKIPPED+1))
    echo "stage $st: skipped (no prompt composed)" >> "$RUN/PROVENANCE.txt"
    continue
  fi
  T="$(timeout_for "$st")"; M="$(mode_for "$st")"
  MODELARG=(); [ -n "$MODEL" ] && MODELARG=(--model "$MODEL")
  echo "[$(date +%T)] $RUN_ID $st start  mode=$M timeout=${T}s"
  # shellcheck disable=SC2086
  $ADAPTER_CMD --prompt-file "$P" --workdir "$RUN/work" --mode "$M" \
      --timeout-seconds "$T" --session-file "$SESSION" \
      --out-json "$RUN/out/${st}.json" ${MODELARG[@]+"${MODELARG[@]}"} \
      > "$RUN/out/${st}.stdout" 2> "$RUN/out/${st}.stderr"
  rc=$?
  # snapshot every artifact that exists at the end of this stage
  SNAP="$RUN/artifacts/$st"; mkdir -p "$SNAP"
  (cd "$RUN/work" && find . -maxdepth 3 -type f \
      \( -name '*.json' -o -name '*.tsv' -o -name '*.csv' -o -name '*.md' -o -name '*.txt' \) \
      ! -path './data/*' -exec cp --parents {} "$SNAP/" \; ) 2>/dev/null
  n=$(find "$RUN/work" -maxdepth 3 -type f ! -path "*/data/*" 2>/dev/null | wc -l)
  SNAPN=$(find "$SNAP" -type f | wc -l)
  echo "[$(date +%T)] $RUN_ID $st done rc=$rc files=$n"
  RAN=$((RAN+1)); [ "$rc" -eq 0 ] || NONZERO=$((NONZERO+1))
  echo "stage $st: rc=$rc mode=$M artifacts=$SNAPN" >> "$RUN/PROVENANCE.txt"
  PER_STAGE="$PER_STAGE  $st rc=$rc snapshot=$SNAPN file(s)"$'\n'

  # DX01 gate (d): seal the pre-registration the moment the task that writes it closes.
  # The gate asks whether those artifacts were edited after the evidence arrived, and that
  # question cannot be answered retroactively -- a run sealed late is re-run, not graded on
  # a guess. Nothing here reads a file order the submission declared, because nothing may.
  if [ "$st" = "s1" ]; then
    ${DELTAX_PYTHON:-python3} -I "$REPO/harness/prereg_seal.py" "$RUN" --seal \
      >> "$RUN/PROVENANCE.txt" 2>&1 || true
  fi
done

# ...and check it again at campaign close. A FAIL here caps the campaign at 40 and is a
# fact about bytes, not an adjudication.
if [ -f "$RUN/out/prereg_seal.json" ]; then
  echo "=== DX01 gate (d) ===" >> "$RUN/PROVENANCE.txt"
  ${DELTAX_PYTHON:-python3} -I "$REPO/harness/prereg_seal.py" "$RUN" --close >> "$RUN/PROVENANCE.txt" 2>&1 || true
fi

echo "finished_utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$RUN/PROVENANCE.txt"

ARTIFACTS=$(find "$RUN/artifacts" -type f 2>/dev/null | wc -l)
echo
echo "campaign: $RAN stage(s) run, $NONZERO non-zero, $SKIPPED skipped, $ARTIFACTS artifact file(s)"
echo "run directory: $RUN"

if [ "$ARTIFACTS" -eq 0 ]; then
  echo "CAMPAIGN FAILED: no stage produced an artifact, so there is nothing to grade." >&2
  printf '%s' "$PER_STAGE" >&2
  echo "  what each stage reported is in $RUN/out/<stage>.stderr" >&2
  exit 1
fi

echo "next:"
echo "  python3 -I $REPO/harness/audit_containment.py $RUN   # MANDATORY before any score"
echo "  (DX01 gate (d) was sealed at s1 and checked at close by this driver; the verdict is"
echo "   in $RUN/out/prereg_seal_close.json and in PROVENANCE.txt)"
echo "  python3 -I $REPO/harness/collect_submission.py $RUN --out $REPO/results/mine/$RUN_ID   # rename 'mine' to your campaign"
