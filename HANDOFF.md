# Handoff

## Done

- Pipeline code: survey (`survey.py`), record builder (`training/build.py`), cascaded verifier
  (`training/verifier/`), Tinker policy, SFT, GRPO and evaluation (`training/*.py`). All tests pass.
- Data: 489 records (394 train, 95 test), 40 OOD records.
- Verifier calibration (JEV + Haiku escalation and V3, batched): reference pass 90%, distractors 0%. Gate passed.
  Result: `results/calibration_haiku.json`.
- Small Tinker run (8 records): sampling, verifier, 2 SFT steps and a saved checkpoint all worked
  (`results/small/`).
- Public repo: github.com/neria-baris/rising-sea (one commit, 7100fa0).

## Not yet committed

Verifier changes (`training/verifier/verifier.py`, `prompts/v2_batch.md`, `training/config.json`, tests),
`scripts/env.sh`, `scripts/train_all.sh`, results, and the survey outputs of the new works.

Note: this folder is a scratch workspace that is deleted with the session. Commit and push, or copy it out, first.

## Remaining compute

| Step | Command | Estimated cost |
|---|---|---|
| 1. Finish the survey (works with 0 dossier groups stopped on the usage limit; rerun skips finished work) | `sh scripts/survey_works.sh <work ...>` | about $60-80 Claude |
| 2. Rebuild records | `python -I training/build.py` | a few dollars Claude |
| 3. Full SFT (rejection sampling, 4 samples per train record) | `sh scripts/train_all.sh` (runs 3-5) | about $15 verifier, a few dollars Tinker |
| 4. GRPO (60 steps x 16 prompts x 4) | (in `train_all.sh`) | about $15 verifier, a few dollars Tinker |
| 5. Evaluation (base, SFT, GRPO on test and OOD) | (in `train_all.sh`) | a few dollars |
| 6. Update README status with results | manual | - |

Keys: `scripts/env.sh` reads `TINKER_API_KEY` and `JEV_API_KEY` from user environment variables.
Python venv: `C:/Users/pc2/.venvs/rising-sea`.

Known issue: some dossier groups are refused by the model's safety filter and are skipped; they yield no records.
