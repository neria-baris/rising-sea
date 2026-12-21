# Architecture

Goal: post-train an open model to propose the right definition for a mathematical situation. The pipeline builds
records from primary texts, scores proposals with a cascaded verifier, and trains with rejection-sampling SFT and
then GRPO. Automatic gates stop the run when a stage does not meet its threshold.

```
 corpus/ (texts, local)                                   data/ood.jsonl  <- [B] arxiv_set.py (2026 papers)
     | survey.py: extract -> period -> dossier -> moves
     v
 corpus/<w>/dossiers --[A] training/build.py--> data/records.jsonl (train / test, mixed across authors)
                                                |
                     [E] training/filters.py <--+--> drops recalled / underspecified records
                                                |
       [D] training/policy.py  -- proposals -->  [C] training/verifier/  -- Verdict(reward) -->
            (Tinker Qwen3.5-9B, Claude)           V1 code, V2 JEV + escalation, V3 role judge
                     |                                   |
                     v                                   v
       [F] training/train_sft.py (rejection sampling)   [F] training/train_grpo.py (reward = verifier)
                     \___________________ _______________/
                                         v
                          [G] training/evaluate.py -> results/, report.md
                                         |
                          [H] harness/ uses the trained model as generator (extension)
```

## Contracts (training/schema.py; every module codes against it)
- **Record:** `id, work, author, group, page, term, situation, forbidden_terms, reference, examples[],
  nonexamples[], old_notion, move, guiding_question, split ("train"|"test"|"ood"), flags{}`.
- **Proposal:** `record_id, model, sample_idx, raw, analysis, definition, parse_ok`.
- **Verdict:** `record_id, sample_idx, reward (0..1), passed, stages{v1, v2, v3}, escalations, cost`.
- **Backends:** `Judge.decide(question, options) -> (label, confidence)`, `Judge.grade(prompt) -> dict`,
  `Policy.generate(prompts, n) -> list[list[str]]`. Each has a fake implementation for tests.
- **Config:** `training/config.json` sets models, thresholds and the names of the env vars (`TINKER_API_KEY`,
  `JEV_API_KEY`, optional `OPENAI_BASE_URL` for an open judge). Keys are never stored in the repo.
- **Files:** JSONL everywhere (`data/`, `results/`), one module per directory, no module writes another's files.

## Modules
| | Module | Input -> output | Needs |
|---|---|---|---|
| A | `training/build.py` | dossiers -> records.jsonl | Claude CLI |
| B | `training/arxiv_set.py` | math papers from late 2026 that introduce definitions -> data/ood.jsonl | arXiv, Claude CLI |
| C | `training/verifier/` | (Record, Proposal) -> Verdict; `calibrate.py`: the reference passes, distractors and the old notion fail | JEV API, Claude CLI |
| D | `training/policy.py` | prompts -> samples; output parser for `<analysis>` / `<definition>` | Tinker, Claude CLI |
| E | `training/filters.py` | records -> flags: recall (base model reproduces the reference), underspecified (strong model fails) | C, D |
| F | `training/train_sft.py`, `training/train_grpo.py` | train records -> LoRA checkpoints, reward curves | C, D, Tinker |
| G | `training/evaluate.py` | checkpoints x {test, ood} -> results table, plots, report.md | C, D |
| H | `harness/` generator backend | trained model as the harness generator | D |

## Automatic gates (the run stops when one fails)
1. Records: at least 90% of records pass the leak check, and each author has records in both train and test.
2. Verifier calibration: the reference passes at least 85% of the time, and distractors (another record's definition,
   the old notion, an empty or circular definition) pass at most 15%.
3. SFT: in-domain test reward above baseline.
4. GRPO: training reward rises, and test reward does not fall below SFT.
