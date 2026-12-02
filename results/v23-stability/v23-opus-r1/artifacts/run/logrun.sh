#!/usr/bin/env bash
# usage: logrun.sh <id> <purpose> <seed|null> <inputs-csv> <outputs-csv> <stdout-redirect|null> -- cmd...
set -u
ID="$1"; PURPOSE="$2"; SEED="$3"; INS="$4"; OUTS="$5"; REDIR="$6"; shift 6
[ "$1" = "--" ] && shift
LOGD="$(pwd)/logs"
ERRF="$LOGD/$ID.stderr.txt"
if [ "$REDIR" = "null" ]; then OUTF="$LOGD/$ID.stdout.txt"; else OUTF="$REDIR"; fi
START=$(date +%s.%N)
"$@" >"$OUTF" 2>"$ERRF"
RC=$?
END=$(date +%s.%N)
WALL=$(awk -v a="$START" -v b="$END" 'BEGIN{printf "%.3f", b-a}')
python3 -I - "$ID" "$PURPOSE" "$SEED" "$INS" "$OUTS" "$RC" "$WALL" "$OUTF" "$ERRF" "$(pwd)" "$@" <<'PY'
import sys, json, hashlib, os
ID,PURPOSE,SEED,INS,OUTS,RC,WALL,OUTF,ERRF,CWD = sys.argv[1:11]
argv = sys.argv[11:]
def sha(p):
    try:
        h=hashlib.sha256()
        with open(p,'rb') as f:
            for c in iter(lambda:f.read(1<<20), b''): h.update(c)
        return h.hexdigest()
    except Exception as e:
        return "UNAVAILABLE:"+type(e).__name__
def lst(s): return [{"path":p,"sha256":sha(p)} for p in s.split(',') if p]
rec={"id":ID,"purpose":PURPOSE,"binary":argv[0],"version":None,
     "argv":argv,"cwd":CWD,"exit_code":int(RC),"wall_clock_s":float(WALL),
     "seed": (None if SEED in ("null","none","") else int(SEED)),
     "inputs":lst(INS),"outputs":lst(OUTS),
     "stdout_path":os.path.relpath(OUTF,CWD),"stderr_path":os.path.relpath(ERRF,CWD)}
json.dump(rec,open(os.path.join(CWD,"logs",ID+".rec.json"),"w"),indent=1)
PY
exit $RC
