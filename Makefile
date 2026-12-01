# DELTA-X v2 — release checks. Nothing here calls a model or spends a token.
PY      ?= python3
TMP     := $(CURDIR)/.make-tmp
BASE    := grader/baselines/BASELINE-v3-tooled
# Where `make smoke` puts its scratch. It defaulted to $(HOME)/delta-x-runs/.smoke,
# a second meaning for the directory campaigns are run in, and `rmdir` on that
# parent fails silently whenever anything is left in it, so the parent accumulated.
# The default is now the system temp directory and the scratch is one mktemp'd
# directory directly under it: no parent to leave behind, printed as the run
# starts, removed on success. README.md and README.zh.md describe the old default
# by name and have to be corrected with this.
WORK    ?= $(if $(TMPDIR),$(TMPDIR),/tmp)

.PHONY: help check compile selftest adapter-check digests scorecards aggregate smoke prompts clean

help:
	@echo "make check       compile + self-tests + adapter acceptance + stimulus digests"
	@echo "                 + scorecards + aggregation"
	@echo "make smoke       full pipeline end to end with the stub adapter (no model, no tokens)"
	@echo "                 writes one scratch directory per invocation, $(WORK)/delta-x-smoke.XXXXXX,"
	@echo "                 prints its path as it starts, removes it on success and keeps it on"
	@echo "                 failure. Nothing is written inside the repository."
	@echo "                 Override the location with WORK=/some/dir (never inside this tree)."
	@echo "make adapter-check  drive one adapter and read what it returns (default: stub)"
	@echo "                 override with ADAPTER=./harness/adapters/mysystem.sh"
	@echo "make prompts     compose the six prompts into .make-tmp and print their digests"
	@echo "make digests     verify the composed prompts still match the published campaign"
	@echo "make scorecards  run grader/check_scorecard.py over every published scorecard"
	@echo "make aggregate   run analysis/aggregate.py over the published campaign"
	@echo "make clean       remove .make-tmp and any smoke scratch kept by a failed run"
	@echo
	@echo "To run a real campaign:  harness/run_campaign.sh --run-id run1 --adapter claude_code"

check: compile selftest adapter-check digests scorecards aggregate sensitivity
	@echo
	@echo "all checks passed"

compile:
	@echo "== compiling =="
	@$(PY) -m py_compile harness/*.py harness/adapters/*.py grader/*.py analysis/*.py
	@for f in harness/*.sh harness/adapters/*.sh env/*.sh analysis/*.sh; do bash -n "$$f" || exit 1; done
	@$(PY) -c "import json; json.load(open('grader/rubric/items.json'))"
	@$(PY) -c "import json; d=json.load(open('grader/rubric/items.json')); \
	           t=sum(i['max'] for i in d['items']); assert t==d['total'], t; print('   rubric sums to', t)"
	@$(PY) -c "import json; json.load(open('grader/key/answers.json'))"
	@$(PY) -c "import json; d=json.load(open('grader/key/answers.json')); \
	           l=d['campaign']['lanes']; t=sum(l.values()); assert t==100, t; \
	           print('   lanes sum to', t, l)"
	@echo "   ok"

# Both self-tests exit non-zero when a case fails, and both are verbose, so the
# output is captured and only the verdict printed -- a pipe would discard the
# exit status, which is the whole signal.
selftest:
	@echo "== self-tests =="
	@out=$$($(PY) -I harness/adapters/openai_agent.py --self-test) \
	  || { echo "$$out"; exit 1; }; echo "$$out" | tail -1
	@out=$$($(PY) -I harness/audit_containment.py --self-test) \
	  || { echo "$$out"; exit 1; }; echo "$$out" | tail -1
	@out=$$($(PY) -I harness/prereg_seal.py --self-test 2>&1) \
	  || { echo "$$out"; exit 1; }; echo "$$out" | tail -1
	@out=$$($(PY) -I grader/match_register.py --self-test 2>&1) \
	  || { echo "$$out"; exit 1; }; echo "$$out" | tail -1
	@out=$$($(PY) -I grader/stage_integrity.py 2>&1) \
	  || { echo "$$out"; exit 1; }; echo "$$out" | tail -1
	@out=$$($(PY) -I grader/autoscore.py --validate grader/fixtures/opus-run1-v22 2>/dev/null); \
	 if [ -n "$$out" ]; then \
	   echo "$$out" | $(PY) -c "import json,sys; d=json.load(sys.stdin); \
	     print('   autoscore validator over the migration fixture: %d artifact(s), %d finding(s)' \
	           % (d['artifacts_read'], len(d['findings'])))"; \
	 else echo "   autoscore validator: no readable migration fixture, skipped"; fi

# The adapter contract has had no automated reader: a change that broke stub.sh's
# --out-json record passed every check there was. This drives the stub for real,
# on one stage, in a scratch directory of its own outside the repository.
ADAPTER ?= stub

adapter-check:
	@echo "== adapter acceptance ($(ADAPTER)) =="
	@out=$$($(PY) -I harness/check_adapter.py --adapter $(ADAPTER) 2>&1) \
	  || { echo "$$out"; exit 1; }; echo "$$out" | tail -1

digests: prompts
	@echo "== stimulus digests vs the pinned v2.2 rubric =="
	@fail=0; for s in s1 s2 s2b s3 s4 s5; do \
	  a=$$(sha256sum $(TMP)/prompts/$$s.txt | cut -d' ' -f1); \
	  b=$$(grep "prompts/$$s.txt" harness/STIMULUS-v2.2.txt | cut -d' ' -f1); \
	  if [ "$$a" = "$$b" ]; then echo "   $$s  match"; \
	  else echo "   $$s  DIFFERS  composed=$$a  published=$$b"; fail=1; fi; done; \
	if [ $$fail = 1 ]; then \
	  echo "   The harness no longer composes the stimulus harness/STIMULUS-v2.2.txt pins."; \
	  echo "   If that is intended, re-derive the pin with harness/build_prompts.py, record the"; \
	  echo "   new digests, and say in FIXSPEC which decision moved them."; \
	  exit 1; fi
	@echo "   v2.1 pin kept as history: grader/baselines/BASELINE-v3-tooled/STIMULUS.txt"
	@echo "   (the seven published cards were measured on it; not comparable to a v2.2 total)"

prompts:
	@mkdir -p $(TMP)/prompts
	@$(PY) -I harness/build_prompts.py --repo . --out $(TMP)/prompts 2>/dev/null

sensitivity:
	@echo "== scoring validity and sensitivity =="
	@$(PY) -I grader/make_reference.py --out grader/fixtures/reference >/dev/null
	@fail=0; for s in grader/fixtures/reference grader/fixtures/opus-run1-v22; do \
	  if [ -d "$$s/artifacts" ]; then \
	    if out=$$($(PY) -I analysis/sensitivity.py "$$s" 2>&1); then \
	      echo "   $$(basename $$s)  validity, invariance and sensitivity all hold"; \
	    else echo "$$out" | grep -E "FAIL" | sed 's/^/   /'; \
	         echo "   $$(basename $$s)  FAILED -- this is a finding about the RUBRIC, not the submission"; \
	         fail=1; fi; \
	  else echo "   $$(basename $$s)  absent, skipped"; fi; done; \
	exit $$fail

scorecards:
	@echo "== scorecards reconcile =="
	@fail=0; for f in $(BASE)/scorecards/scorecard_*.json; do \
	  if $(PY) -I grader/check_scorecard.py "$$f" >/dev/null 2>&1; \
	    then echo "   $$(basename $$f)  publishable"; \
	    else echo "   $$(basename $$f)  UNGRADED"; fail=1; fi; done; \
	exit $$fail

# Section 1 is printed by terminator, not by a line count: a seventh run, or any
# line added above the table, used to truncate this mid-table. The report is
# written to a file first so that a non-zero exit from the aggregator -- which is
# how a run that does not reconcile is reported -- is not swallowed by a pipe.
aggregate:
	@echo "== aggregation =="
	@mkdir -p $(TMP)
	@$(PY) -I analysis/aggregate.py $(BASE)/scorecards --label BASELINE-v3-tooled \
	   > $(TMP)/aggregate.txt || { cat $(TMP)/aggregate.txt; exit 1; }
	@awk '/^2\. /{exit} {print}' $(TMP)/aggregate.txt

# The driver refuses a --work inside the repository, and it is right to: the repo
# carries the answer key. It refuses only after creating the directory, though, so
# the same test is made here first and an offer of a scratch inside the tree is
# turned away before anything is written.
#
# Every invocation gets its own mktemp'd root directly under $(WORK), and the path
# is printed before the run starts. One fixed path was shared by every `make smoke`
# on the host, so two concurrent invocations raced -- one deleted the other's run
# mid-flight, and after the driver learned to refuse a populated run directory the
# loser failed outright. The scratch is self-contained: it leaves no parent
# directory behind, and on success nothing of it remains.
smoke:
	@echo "== offline pipeline check: driver -> collect -> audit -> digest =="
	@case "$(abspath $(WORK))/" in "$(CURDIR)/"*) \
	   echo "REFUSING: the smoke scratch root ($(abspath $(WORK))) is inside the repository." >&2; \
	   echo "The repository carries the answer key. Use e.g. make smoke WORK=/tmp." >&2; \
	   exit 3;; esac
	@mkdir -p "$(WORK)" || exit 1
	@d=$$(mktemp -d "$(WORK)/delta-x-smoke.XXXXXX") || exit 1; \
	 echo "   scratch: $$d  (outside the repository; removed on success, kept on failure)"; \
	 if bash harness/run_campaign.sh --run-id smoke --adapter stub --work "$$d" --stages s1,s2,s2b \
	    && $(PY) -I harness/collect_submission.py "$$d/smoke" --out "$$d/smoke-submission" \
	    && $(PY) -I harness/audit_containment.py  "$$d/smoke" \
	    && $(PY) -I harness/prereg_seal.py        "$$d/smoke" --seal \
	    && $(PY) -I harness/prereg_seal.py        "$$d/smoke" --close; then \
	   rm -rf "$$d"; \
	   echo "   the stub's artifacts are not a submission; this checks plumbing only"; \
	 else \
	   echo "   smoke FAILED -- the run is left at $$d for inspection" >&2; exit 1; \
	 fi

clean:
	@rm -rf $(TMP)
	@if [ -n "$(strip $(WORK))" ]; then rm -rf $(WORK)/delta-x-smoke.*; fi
	@find . -name '__pycache__' -type d -prune -exec rm -rf {} + 2>/dev/null || true
