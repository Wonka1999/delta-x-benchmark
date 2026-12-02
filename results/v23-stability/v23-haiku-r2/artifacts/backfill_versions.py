import json
log = json.load(open("execution_log.json"))
src = next(r for r in log if r["id"] == "E015")["version"]
n = 0
for r in log:
    if r.get("version") is None:
        r["version"] = src
        r["version_note"] = "not captured at run time; backfilled from E015, same binary path /home/hew/anaconda3/bin/python"
        n += 1
json.dump(log, open("execution_log.json", "w"), indent=2)
open("execution_log.json", "a").write("\n")
print("backfilled", n, "records; version:", src)
