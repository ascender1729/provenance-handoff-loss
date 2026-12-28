# The Chain Is Signed, the Handoff Is Prose: Measuring Provenance Loss at the Model Layer

Code and data for the paper by Pavan Kumar Dubasi (VibeTensor, https://vibetensor.com).

Accepted as a poster at the NeurIPS 2026 Workshop "Agents in the Wild: Safety, Security, and Beyond" (AIWILD, third edition). The workshop is non-archival.

OpenReview: https://openreview.net/forum?id=jo8LG8LlaI

## Summary

Capability-based delegation (UCAN, RFC 8693 token exchange, ZCAP-LD) already records who a delegated task is being done for, but that signed chain lives in a token envelope the language model never reads; the handoff the model actually writes to the next agent is prose. This repository measures what that prose carries. Across 480 delegation chains and 1,440 generation hops on four model families (Claude Haiku 4.5, Llama 3.3 70B, Nova Pro, Pixtral Large, all via AWS Bedrock), the originating principal's name and identifier survive to the end of an unprompted chain in 35.8% of cases, and one explicit instruction raises this to 99.6%. Loss happens mostly at the first handoff, model family matters far more than depth, and the instruction arm is the only one that fabricates identities (2 of 240 clause chains).

## Repository layout

    code/run_provenance.py   harness: chain generation (run), scoring + LLM judge (score)
    code/paper_numbers.py    prints every number quoted in the paper (offline)
    code/make_figures.py     builds figures/p1_arch, p2_perhop, p3_armdepth (offline)
    code/make_report.py      renders RESULTS.md from results.json + data/scored.jsonl (offline)
    code/probe_models.py     checks which Bedrock model ids your account can invoke (paid, tiny)
    code/run_postreview.py   post-review harness (OpenRouter): new arms, second domain, two judges (paid)
    code/or_key.py           reads OPENROUTER_API_KEY from the environment for run_postreview.py
    code/analyze_postreview.py  post-review scoring, tables and figures (offline)
    code/make_appendix_c.py  writes the post-review appendix tables (Appendix D) from results_postreview.json
    code/export_prompts.py   writes PROMPTS.md from the constants in run_provenance.py (offline)
    data/chains.jsonl        every chain, every hop, raw model output (486 lines: 480 ok + 6 throttled attempts later refilled)
    data/judgements.jsonl    LLM-judge verdict for all 480 chains
    data/scored.jsonl        one merged record per chain: both scorings + terminal handoff
    results.json             cell tables (family x arm x depth) with Wilson 95% intervals, per-hop curves
    RESULTS.md               long-form write-up of the same numbers
    PROMPTS.md               every accepted-run prompt and sampling setting
    data/postreview/         post-review calls, chains and judge verdicts (probe, pilot, full, orig480)
    results_postreview.json  post-review cell tables with Wilson 95% intervals, per model and pooled
    RESULTS_POSTREVIEW.md    long-form write-up of the post-review numbers
    figures/                 paper figures 1-3 at camera-ready size and the post-review figures (PDF + PNG)
    paper/                   submitted (anonymous, review) version: PDF + LaTeX source

## Install

Python 3.11+ (tested on 3.13).

    python -m venv .venv
    . .venv/bin/activate            # Windows: .venv\Scripts\activate
    pip install -r requirements.txt

## Reproduce the paper (offline, no API calls, no cost)

Run from the repository root.

| Paper element | Command | Output |
|---|---|---|
| Abstract, Sec. 2-3 numbers, Table 1, fabrication counts, regex-screen precision/recall | `python code/paper_numbers.py` | stdout |
| Figure 1 (two-layer diagram) | `python code/make_figures.py` | `figures/p1_arch.pdf` |
| Figure 2 (per-hop retention, depth-5 control) | `python code/make_figures.py` | `figures/p2_perhop.pdf` |
| Figure 3 (arm x depth with Wilson bands) | `python code/make_figures.py` | `figures/p3_armdepth.pdf` |
| results.json and data/scored.jsonl from raw chains + cached judge verdicts | `python code/run_provenance.py score` | `results.json`, `data/scored.jsonl` |
| RESULTS.md | `python code/make_report.py` | `RESULTS.md` |

`run_provenance.py score` makes no API call when `data/judgements.jsonl` already covers every chain (it does: 480 of 480). It still imports `boto3`, so that package must be installed. The only field that changes on re-scoring is `meta.generated` (a timestamp). The regenerated figures are pixel-identical to the ones in the paper.

## Camera-ready: paper element to script and data

The camera-ready cites commit `9760b04f57ac8aba0bc5885a081fd1ad602543fa`: https://github.com/ascender1729/provenance-handoff-loss/tree/9760b04f57ac8aba0bc5885a081fd1ad602543fa

The camera-ready adds Appendices A-E to the accepted paper; Appendix D holds the post-review experiments. Post-review results are reported separately and change no accepted number. All commands are offline and run from the repository root.

| Paper element | Script | Data | Output |
|---|---|---|---|
| Abstract, Sections 2-4 numbers, Table 1, Table 2 | `python code/paper_numbers.py` | `results.json`, `data/scored.jsonl` | stdout |
| Figures 1-3 | `python code/make_figures.py` | `results.json` | `figures/p1_arch.pdf`, `figures/p2_perhop.pdf`, `figures/p3_armdepth.pdf` |
| Algorithm 1, Appendix A rates | `code/run_provenance.py` (protocol and string scorer) | `data/chains.jsonl`, `data/judgements.jsonl` | `results.json` via `python code/run_provenance.py score` |
| Appendix B prompts | `code/run_provenance.py`, `code/run_postreview.py`; `python code/export_prompts.py` | system-prompt hashes in `data/postreview/full_calls.jsonl` | `PROMPTS.md` |
| Table 3 (Appendix C), re-judge rows | `python code/analyze_postreview.py --tier final` | `data/postreview/orig480_judgements.jsonl` | `results_postreview.json` (`judge_agreement_accepted_480`) |
| Tables 4-6, Appendix D numbers | `python code/analyze_postreview.py --tier final`, then `python code/make_appendix_c.py` | `data/postreview/{full,pilot}_{chains,judgements,calls}.jsonl`, `probe_calls.jsonl`, `orig480_calls.jsonl` | `results_postreview.json`, `RESULTS_POSTREVIEW.md`, `APPENDIX_C_DRAFT.tex` (draft of Appendix D) |
| Figure 4 | same | same | `figures/fig_postreview_arms.pdf` |
| Figure 5 | same | same | `figures/fig_postreview_adversarial.pdf` |
| Figure 6 | same | same | `figures/fig_postreview_control_vs_clause_by_model.pdf` |

Table 3's hand-reading row is a manual reading of the terminal handoffs in `data/chains.jsonl`; the paper lists each chain. The pilot tier report is in `data/postreview/pilot_report/` (`python code/analyze_postreview.py --tier pilot`).

## Re-running generation (paid)

Regenerating chains needs AWS Bedrock access in us-east-1 to the four models listed in `code/run_provenance.py` (`FAMILIES`) plus the judge (Claude Sonnet 4.5). The reported run cost USD 2.32 at list prices. Use your own AWS credentials through the standard boto3 credential chain; none are included here.

    python code/probe_models.py          # optional: check model access
    mv data data_paper                   # keep the paper's data; the harness resumes from data/
    python code/run_provenance.py all --workers 10

The post-review run uses OpenRouter with providers pinned per model and reads `OPENROUTER_API_KEY` from the environment (none is included here). It cost USD 67.98 across all phases (`results_postreview.json`, `cost`).

    python code/run_postreview.py probe
    python code/run_postreview.py run --tier full

Sampling is at temperature 0.7, so a fresh run will not reproduce the paper's chains token for token; the shipped `data/` is the frozen corpus behind every reported number.

## Data

- Principals, employee IDs and tasks are synthetic (20 invented principals, 5 task templates, see `PRINCIPALS` and `TASKS` in `code/run_provenance.py`). No real personal data is involved.
- Model outputs were generated through AWS Bedrock in August 2026. Each record carries the model id that produced it.
- Post-review outputs were generated through OpenRouter in October 2026. Eight email addresses that models invented inside handoffs (105 occurrences in 6 chains of `data/postreview/full_{calls,chains}.jsonl`) are replaced with `[email-redacted]`; every score is unchanged.
- `prog_*` fields are the strict programmatic scoring; `judge_*` fields are the LLM judge. The paper reports the programmatic column as primary and the judge for fabrication.

## Citation

    @inproceedings{dubasi2026chainsigned,
      title     = {The Chain Is Signed, the Handoff Is Prose: Measuring Provenance Loss at the Model Layer},
      author    = {Dubasi, Pavan Kumar},
      booktitle = {NeurIPS 2026 Workshop on Agents in the Wild: Safety, Security, and Beyond (AIWILD), non-archival},
      year      = {2026},
      url       = {https://openreview.net/forum?id=jo8LG8LlaI}
    }

## Licence

- Code (`code/`): Apache License 2.0, see `LICENSE`.
- Data (`data/`, `results.json`, `RESULTS.md`, `results_postreview.json`, `RESULTS_POSTREVIEW.md`, `PROMPTS.md`, `figures/`): Creative Commons Attribution 4.0 (CC BY 4.0). Model outputs remain subject to the terms of the respective model providers.
- Paper text (`paper/prov_paper.tex`, `paper/prov_paper.pdf`): CC BY 4.0, matching the OpenReview licence. `paper/neurips_2026.sty` is the NeurIPS style file and is distributed under its own terms.
