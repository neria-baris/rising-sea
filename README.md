# Rising sea: post-training for finding the right definition

## Why

A large part of mathematical progress comes from definitions, not proofs: étale morphisms, sites and topoi, the
Weil group, flatness, Hodge structures. Grothendieck described his way of working as a "rising sea": instead of
attacking a hard problem head-on, build the notions in which it dissolves. Today's language models are trained and
evaluated almost only on the other half, solving given problems. Agents built on them also show a failure that
matters for research: when the real question is hard, they drift to a familiar problem they can solve.

This project asks whether the definition-making half can be taught. Given a situation (a model example, a target,
something the available notions cannot do), can a model propose the notion that makes the problem tractable,
without solving or replacing the problem it was given?

Primary texts are the material. Grothendieck's school wrote the steps down: SGA, EGA, FGA, Tôhoku, along with Deligne,
Weil and students such as Illusie, Giraud, Verdier and Raynaud. Each new definition in these texts is a worked
example of the skill, and its context shows what was missing and how the author could have seen what to do. The
project turns these examples into training data and a reward, and post-trains an open model on them.

## What it does

1. **Survey** (`survey.py`): primary texts are split into units, and every definition is extracted with a verbatim
   quote that code checks against the text (Haiku). Each work gets a period and later-lens brief (Opus). Each central
   definition gets a context dossier (Sonnet) covering model example, target, gap, diagnosis (how one could have
   seen what to do), move, payoff and a guiding question that transfers to other fields. Moves are
   reverse-engineered and merged into a catalog.
2. **Records** (`training/build.py`): one record per definition. The input is the situation, with the new notion
   masked, and a hidden reference holds the definition, examples, non-examples and the old notion. Leaks are checked
   by code. The split is by section across all authors. An out-of-domain test set (`training/arxiv_set.py`) comes
   from math papers posted from September 2026 on, after the base model's training data.
3. **Verifier** (`training/verifier/`): a cascade.
   - V1: code checks.
   - V2: a decision judge (JEV) answers each example and non-example with a confidence, and escalates to a stronger
     judge when unsure.
   - V3: a role judge compares the proposal with the hidden reference and checks that it closes the stated gap
     rather than drifting.

   Calibration is automatic: the reference must pass, and distractors and the old notion must fail.
4. **Training** (`training/`): Qwen3.5-9B with LoRA on Tinker. A baseline, then SFT on the model's own verified
   attempts (rejection sampling), then GRPO with the verifier as reward. Evaluation runs in-domain and out-of-domain.

See [ARCHITECTURE.md](ARCHITECTURE.md) for contracts, modules and the gates that stop a run.

## Status

| Stage | Result |
|---|---|
| Corpus | 36 works, about 9,600 pages, by 7 authors |
| Records | 489 from the first 11 works (394 train, 95 test, from 4 authors); the remaining works are being surveyed |
| Out-of-domain set | 40 records from 8 arXiv papers (Sept.-Dec. 2026) |
| Verifier calibration (20 records, JEV + Sonnet) | reference passes 95%, distractors 1.3%: gate passed |
| Training | code tested in dry runs; real runs pending |

## Data in this repository

The source texts are under copyright and are not included. The repository holds the code, the prompts, the records
(situations, paraphrased definitions, examples) and run logs. Verbatim extracts (`events/`, `dossiers/`) stay
local. `corpus/SOURCES.md` lists the editions used.

## Run
```
python -I survey.py prep WORK corpus/WORK/WORK.txt
python -I survey.py extract WORK            # then: period, dossier, moves
python -I training/build.py                 # records -> data/records.jsonl
python -I training/verifier/calibrate.py --n 20
python training/train_sft.py --dry-run      # remove --dry-run with TINKER_API_KEY set; then train_grpo.py, evaluate.py
```
Tests: `python -I training/tests/test_build.py`, `test_verifier.py`, `test_training.py`, `test_arxiv_set.py`.

## Extension: the rising-sea harness
`harness/` uses the move catalog at inference time. It draws moves at random, a generator proposes definitions, a
Lean gate and a blind judge check them against a frozen spec, and survivors grow a library. The post-trained model
is meant to become its generator. See `harness/README.md`.
