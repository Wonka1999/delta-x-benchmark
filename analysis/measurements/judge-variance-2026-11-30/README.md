# Inter-judge variance — measured 2026-11-30

Raw data for `docs/JUDGE-VARIANCE.md` and `grader/FIXSPEC-3.md` D23.4.

**CONTAINMENT.** Designer-side. `packet/README.md` is the instruction sheet a judge was given;
the packet itself carried sections of `grader/KEY.md` verbatim, because a grader is given the
answers, and those are not reproduced here. A packet must never be staged into a campaign's
work tree.

| | |
|---|---|
| packet | `JP-edb043dde416` (`packet/PACKET.json`, `packet/MANIFEST.sha256`) |
| submission | `results/opus-run1/run1` |
| rows | `DX05.I1` judged 8, `DX05.I3a` matched 3 |
| judges | 6 Opus — the pre-registered test — plus 3 Sonnet, reported separately |

Each judge ran as a separate headless process in its own copy of the packet, started outside
both repository trees so no project instruction file was injected, with Read, Write, Glob and
Grep and nothing else. None could see another.

```
returns/                       one file per judge, exactly as returned
  opus-5.truncated.json.txt    NOT a judgement. opus-5 was interrupted mid-write, left a
                               truncated file and said so in its own transcript. Excluded as
                               an instrument failure and replaced by opus-5r under identical
                               conditions. Kept so the exclusion is checkable rather than
                               merely stated; the extension keeps it out of the analysis glob.
REPORT-opus.md                 the pre-registered n = 6 test
REPORT-sonnet.md               the second family, n = 3
REPORT-pooled.md               all nine, for reference only — not the threshold test
variance.json                  the machine record behind all three
```

Re-derive any of them:

```bash
python3 -I analysis/judge_variance.py <this dir>/returns --packet <this dir>/packet --markdown
```

**The packet digest has since moved** to `JP-7c4c58670097`. D23.5 and D23.6 corrected two rules
and the packet now states both to the judge: a judge deducts nothing for serialisation, and a
register entry may attach a fact of its own. A number measured on one packet is not measured on
the other, and every report here carries the digest so the two cannot be confused.

**The corrected packet was measured the same day**, same submission, same rows, same n, same
model — `../judge-variance-corrected-2026-11-30/` and `FIXSPEC-3` D24. This directory remains
the reading of the rubric **as it was graded**, and is not superseded by it.
