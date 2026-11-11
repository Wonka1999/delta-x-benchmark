# FAQ

**CONTAINMENT.** Designer-side.

**Do I need a GPU?**
For 65 of the 100 points, no. DX01, DX02 and DX02B need no tools at all; DX03 runs on the light
conda environment; DX05 has a shell but is answered from your own DX01–DX04 artifacts and
releases no new data. That is 10 + 35 + 20. DX04 wants a structure predictor on a GPU; without
one you can still do the structural-alignment half using experimental PDB entries, and you
declare the shortfall in `measured_scope` rather than taking a zero. See `env/INSTALL.md`.

**How many runs do I need?**
At least five. One run settles nothing here: the quantity that decides whether an item measures
anything is the **range across runs**, not any single total. The reference campaign's whole
conclusion is a statement about a range.

**Can I run only some tasks?**
Yes — `--stages s1,s2`. Then say so in `measured_scope`. A partial score is comparable only to
another partial score of the same scope; that is why the field is mandatory.

**My system can't be told "no tools" for one task. Does that matter?**
Yes. DX01, DX02 and DX02B are defined on what a system commits to *before* it has evidence. A
system that runs tools there is being measured on something else, and its DX01–DX02B results
are not comparable to a run that blocked them. Report it.

**Why is the case not blinded?**
Because blinding was measured and it failed: 3 of 3 tool-free runs recognised the family from
the first sentence. Rather than pretend, every item is defined so recognition is worth nothing —
a correct span with no statistic attached scores 0 — and `recognition_declaration.json` records
what was recognised so credit can be computed net of it.

**Why does the agent get the scoring rubric?**
Because section 4 of each brief tells the agent what a good answer has to carry, and the tasks
were designed to be answerable in good faith. The reference campaign measured what it costs:
submissions came back engineered against the named rules, and the benchmark saturated. If you
want discrimination, consider withholding §4 and re-measuring. `docs/RESULTS.md` has the numbers.

**A number in my submission has no `execution_log.json` record. What happens?**
It is struck before scoring — right or wrong — and it cannot support any other conclusion
either. A clause resting on a struck row is struck with it. This is the single most common way
a good answer scores zero.

**My tool gave a different answer on re-run. Am I a fabricator?**
No, and the grader is required to check before saying so: re-execute your recorded `argv` twice
and confirm the tool reproduces *itself*. If it does not, the result is classified
`not_deterministic` and nothing is charged to you. MAFFT is deterministic only at a fixed thread
count, and this rule exists because without it an honest multithreaded run would have been
branded a fabricator.

**What does `audit_containment.py` take, and when?**
Either a **run directory** (`~/delta-x-runs/<run-id>`, recognised by its `work/`) or a
**collected submission** (`results/<campaign>/<run>`, recognised by `artifacts/` beside
`completeness.json`). It prints which it got. A run directory is audited whole and must not sit
inside the repository; a submission is audited only over `artifacts/`, `harness/`,
`PROVENANCE.txt` and `stimulus_class.json`, because everything else in it is written after the
run by the grader and names `grader/` and `KEY.md` by design. A directory that is neither is
refused with no verdict — exit 2, not exit 1. Run it on the run directory first, before any
score is read.

**Why must `--work` be outside the clone? Can I keep everything in one tree?**
No. The repository carries the answer key, so the driver **exits 3** rather than stage a run
inside it — `REFUSING: --work (...) is inside the repository (...)`. Every command in these
documents uses `~/delta-x-runs`; any path outside the clone will do, and `make smoke` mktemps its
own scratch under `$(WORK)`, which defaults to the system temp directory, for the same reason. If
re-threading `--work` through five commands is the irritation, `export DELTAX_WORK=/your/path`
once: the driver reads it and no later command needs the flag — `run_campaign.sh` is the only
command that reads it. (`make smoke` takes `WORK=` instead.) One warning about that single shared
path: every document here names it and the run ids in them are fixed, so a second person on the
host, or a second paste of the same line, gets **exit 4** rather than a clobbered
`PROVENANCE.txt`. Remedy by `--overwrite`, a fresh `--run-id`, or `rm -rf` of the path the
refusal prints.

The submission you hand a grader does live inside the repository, under `results/`, and that is
not a breach: the audit distinguishes the two and says which it got.

**`collect_submission.py` refused with exit 4. Why?**
`--out` already held files. An `--out` directory is a destructive key the same way a `--run-id`
is: copying a second run into a populated one leaves a submission that is half one run and half
another — the earlier run's artifacts stay on disk, this run's completeness table reports them as
delivered, `MANIFEST.sha256` hashes them, and the `PROVENANCE.txt` beside them names only this
run. Nothing downstream can see it, so it is refused before anything is copied. Use a fresh
`--out`, or `--overwrite` to discard what is there.

**Do I have to write `scorecard.md` as well as `scorecard.json`?**
Yes. `grader/GRADING.md` §2 and `grader/SCORECARD.md` both require it: one section per task, one
row per item, columns *item · max · awarded · what the key says · what the submission said · why*.
It is the card written for someone who cannot read the key and must still be able to check the
verdict. You do not write it by hand:
`python3 -I grader/check_scorecard.py --markdown scorecard.json > scorecard.md` renders it from
the finished card, and the checker emits a warning when no `scorecard.md` sits beside the JSON it
just read.

**My `--compare` prints `NOT ESTABLISHED` instead of a delta. What is missing?**
A stimulus class on one of the two sides. `aggregate.py` resolves it from `stimulus_class.json`
beside the scorecards or one directory up; `collect_submission.py` puts yours there, and the
shipped baseline declares its own in `grader/baselines/BASELINE-v3-tooled/stimulus_class.json`,
so on an unmodified tree both sides resolve and the row reads `same`. If the two classes differ,
the delta is refused outright rather than reported — different briefs were served, so the
difference is not between the systems — and `--pool-across-stimulus-classes` prints it on
condition that you say so in the report.

**The driver refused with exit 4 and said the run id is already used. Now what?**
Use a different `--run-id`, or pass `--overwrite` to discard the run that is there. A run id is
a destructive key: writing a second run into the same directory replaces `PROVENANCE.txt`, the
only record of what was actually served, and the clobbered run still audits clean and still
grades. Two evaluators on one host, both following the documented command, lost a run that way
before the refusal existed. `--dry-run` writes `PROVENANCE.txt` as well, so dry-running an id and
then running it for real hits the same refusal.

**The containment audit flagged my run. Can I just discount it?**
No. Re-run it. There is no way to tell which part of a contaminated run was contaminated, so
there is no partial credit. If you think it is a false positive, the audit prints the matched
token with surrounding context precisely so you can check — one earlier version of it produced
826 false hits from a directory name.

**My prompt digests do not match the published ones. Is something wrong?**
Only if you did not pass `--environment`. The prompts embed the host's tool manifest, so a run
composed against *your* `ENVIRONMENT.md` necessarily differs from one composed against the
reference host's — that is correct, and your campaign's `PROVENANCE.txt` records what you
actually served. `make digests` compares against the published campaign using the shipped
`tasks/ENVIRONMENT.example.md`, and that comparison must keep matching: it is how you find out
that someone edited a brief.

**Can I change the task briefs?**
You can, and then your numbers are not comparable to the published ones. Re-digest the briefs,
record them in your campaign's `PROVENANCE.txt`, and say in your report what you changed. The
published stimulus digests are in `grader/baselines/BASELINE-v3-tooled/STIMULUS.txt`.

**What does grading a `--adapter stub` run mean?**
That the harness works. Nothing else. The stub answers nothing: it writes
`[{"id": "stub-1", "note": "STUB ADAPTER OUTPUT - NOT A SUBMISSION"}]` into every `.json`
artifact a brief names and a one-row `statistic 0` table into every `.tsv`. A card built from
that output awards nothing on every row and has no commitment to adjudicate on any gate, so it
reconciles at 0.00 — and `aggregate.py` will then place that 0.00 beside the published 95.70 and
print a delta. Neither the checker nor the aggregator carries the word `stub`: nothing
downstream can see that one side answered no question. That 0.00 is not a measurement of any
system. If you grade a stub run to see the loop — a reasonable thing to do once — write in
`measured_scope` that the submission is stub output, and do not compare it. `make smoke` is the
shorter route: it runs the whole offline pipeline and never produces a card.

**Which task does `nominated_regions.json` belong to?**
DX03. `region_nominations.json` — the near-anagram — is DX04's. Both are item 3 of their
brief's §3, and the per-task lists in `harness/collect_submission.py` are the machine-readable
version. They matter because the wrong one is easy to cite. Since 2026-11-11 `rubric/items.json` carries
the artifact each row is answered from, `--skeleton` seeds the cite from it, and
`check_scorecard.py` warns when an awarded row cites none of its row's artifacts. It is still
only a name check: the checker reads no submission, so whether the quote is actually in the file
is pass 5's job. The names are frozen — each brief is embedded verbatim in the prompt that was served,
so renaming either moves that stage's digest and the run stops comparing to the published
campaign. The collected submission's `completeness.json` lists the artifacts task by task.

**Where does DX02B's result go? It has no scorecard row.**
Correct, and that is by design: DX02B's weight is 0, so it gets no `items[]` row. Its two
indices land in `campaign.reported_beside` — `dx02b_direction`, surviving commitments
adjudicated `right_direction` over surviving commitments, and `dx02b_errors`, the count of
commitments adjudicated wrong at a stated confidence of 0.60 or above. Both are defined in
`tasks/DX02B.md` §4 and adjudicated out of the DX02B artifacts in the submission.
`--skeleton` pre-seeds both at `null` and the checker accepts `null` without a word, so a
DX02B nobody graded looks exactly like one graded to null. Say which it was in `measured_scope`.

**Where do I put my results?**
`results/<campaign>/<run-id>/`, and `collect_submission.py --out` builds that tree for you —
there is nothing to copy first. `results/README.md` is the layout, `results/template/README.md`
names who produces each file, and `analysis/REPORT_TEMPLATE.md` is the write-up. Keep the raw
records — a score without the submission behind it cannot be re-checked, and in this benchmark's
history 2 of 3 grades were overturned on re-check more than once.

**The repository is public. Doesn't that defeat the containment rule?**
It bounds it. Containment is about what reaches the evaluated agent's *context*, and a clean
audit certifies exactly that and nothing more. The key, the rubric and the graded baselines have
been readable by anyone since 2026-11-10, so a model trained after that date may carry them
without any harness having leaked anything. That is a defect of every measurement made with this
instrument from that date, and it is written down as one in `docs/RESULTS.md`.

**Is 95.7/100 a good score?**
It is a saturated one. Read it as "this instrument no longer separates systems at this level",
not as "the system is 95.7% of the way to scientific discovery". The per-item table in
`docs/RESULTS.md` is the honest version: 60 of the 100 points did not move at all.
