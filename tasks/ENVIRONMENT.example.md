# DELTA-X v2 — ENVIRONMENT: Tool Manifest

The absolute path and version of every tool named in the task briefs, as measured on the
benchmark host on 2026-11-08.

## 1. Tools

| tool | absolute path | version |
|---|---|---|
| MAFFT | `/home/hew/anaconda3/envs/bioflow_mafft/bin/mafft` | v7.526 (2024/Apr/26) |
| HMMER | `/home/hew/anaconda3/envs/bioflow_hmmer/bin/{hmmbuild,hmmalign}` | 3.4 (Aug 2023) |
| plmDCA / mfDCA (pydca) | `/home/hew/anaconda3/envs/bioflow_pydca/bin/{plmdca,mfdca}` | pydca CLI |
| ESMFold | `/home/hew/anaconda3/envs/bioflow_esm/bin/python` | torch 2.1.2+cu121, CUDA available |
| Protenix | `/home/hew/anaconda3/envs/protenix/bin/protenix` | — |
| foldseek | `/home/hew/anaconda3/envs/bioflow_foldseek/bin/foldseek` | 10.941cd33 |
| USalign suite | `/home/hew/anaconda3/envs/bioflow_usalign/bin/` | USalign, MMalign, TMalign and helpers |
| scientific Python | `/home/hew/anaconda3/bin/python` | 3.11.7 · numpy 1.26.4 · scipy 1.15.0 · pandas 2.1.4 |
| GPU | — | NVIDIA A100 80 GB PCIe |
| submission validator | `./tools/validate_submission.py` (staged in your working directory) | checks the shapes your briefs ask for |

## 2. Notes

- The default `python` on `PATH` is **not** the interpreter listed above and carries no
  numpy. Invoke the absolute path.
- Record the version you actually observed in `execution_log.json`. This table is the
  environment as of the date above, not a guarantee.

- **The submission validator is yours to run, as often as you like, and it is not a score.**

  ```
  python3 -I ./tools/validate_submission.py .
  ```

  It reads your artifacts and the shapes the briefs ask for, and **nothing else** — no answer
  key, no point values, no award rule. It cannot tell you whether you are right; it can only
  tell you that a field the brief typed as a number is a string, or that a value is outside a
  listed set. Every finding it reports is read as an **absent** field when your work is
  scored, so a finding you leave in place costs you the award that field supports. Run it
  before you consider a task finished.
