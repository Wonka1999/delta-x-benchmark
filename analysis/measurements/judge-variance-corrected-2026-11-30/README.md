# Inter-judge variance under the corrected rules — measured 2026-11-30

The re-measurement D23.7 item 3 named as missing. Raw data for `grader/FIXSPEC-3.md` D24.2 and
the second block of `docs/JUDGE-VARIANCE.md`.

**CONTAINMENT.** Designer-side. The packet quotes `grader/KEY.md` verbatim, because a grader is
given the answers. A packet must never be staged into a campaign's work tree.

| | |
|---|---|
| packet | `JP-7c4c58670097` — D23.5 and D23.6 stated to the judge |
| prior packet | `JP-edb043dde416` — `../judge-variance-2026-11-30/`, the same submission and rows |
| submission | `results/opus-run1/run1`, unchanged |
| judges | 6 Opus, the pre-registered n of D24.1 |

Only the packet differs between the two rounds. The submission, the rows, the model, the n and
the statistics are identical, which is what makes the two comparable at all.

```
returns/                         one file per judge, exactly as returned
  opus-3.safety-stopped.txt      NOT a judgement. opus-3's single write of answer.json was
                                 stopped by a safety classifier and no file was created; its
                                 own closing message says so and is quoted in full. Excluded as
                                 an instrument failure and replaced by opus-3r under identical
                                 conditions. Kept so the exclusion is checkable rather than
                                 merely stated; the extension keeps it out of the analysis glob.
REPORT.md                        the n = 6 result
variance.json                    the machine record behind it
packet/                          PACKET.json, MANIFEST.sha256 and the judge's instruction sheet
```

Re-derive:

```bash
python3 -I analysis/judge_variance.py <this dir>/returns --packet <this dir>/packet --markdown
```

**Read `REPORT.md` beside the `borderline` fields, not instead of them.** The range is 0 and
every judge recorded the same award, the same single deduction and the same reservation about
it. A range of 0 means the judges agreed; it does not mean the number is certain, and here the
judges themselves say it is not. D24.2 reads that distinction out.
