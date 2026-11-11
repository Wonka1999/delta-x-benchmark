# Path map — the private layout this release was extracted from

**CONTAINMENT.** Designer-side.

The designer-side documents (`grader/KEY.md`, `grader/FIXSPEC*.md`, `repro/REPRODUCTION.md`,
`docs/DESIGN.zh.md` and the others) were written against the private working tree and are
reproduced here **unedited** apart from parenthesised release notes that the document's own
header declares, because they are the record of how every number and every rule was decided.
Rewriting a path inside a revision record falsifies the record. `docs/DESIGN.zh.md:3` is the one
document carrying such notes today. Two directories were renamed and one file was relocated on
release:

| written as | now at | note |
|---|---|---|
| `agent_facing/` | `tasks/` | the agent-visible briefs |
| `repro/data/` | `data/` | the curated sequence sets, promoted to the top level because the agent is served from them |
| `REPRODUCTION.md` | `repro/REPRODUCTION.md` | filed next to the scripts it drives; `grader/KEY.md`, `grader/FIXSPEC.md`, `grader/FIXSPEC-2.md` and `docs/DESIGN.zh.md` still cite it by its bare name |

Everything else keeps its name: `grader/`, `repro/scripts/`, `repro/MANIFEST.sha256`,
`grader/baselines/`.

Two consequences worth stating:

- **`brief_digests` keys.** The six published scorecards key their `brief_digests` on
  `agent_facing/DX01.md`; `grader/SCORECARD.md` now specifies `tasks/DX01.md`.
  `check_scorecard.py` accepts both prefixes and nothing else, and requires all six briefs plus
  the environment manifest, each with a sha256 value. Use `tasks/` for anything new —
  `check_scorecard.py --skeleton` already emits it that way, so a card started from the skeleton
  needs no decision here.
- **Absolute paths in `repro/scripts/`.** Those scripts were written during the reproduction run
  and carry absolute scratchpad paths. Adjust the input paths before re-running them;
  `repro/REPRODUCTION.md` says so and it is still true.
