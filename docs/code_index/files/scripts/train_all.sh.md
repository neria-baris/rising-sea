# `scripts/train_all.sh`

- Source: [scripts/train_all.sh](../../../../scripts/train_all.sh)
- Kind: shell
- Lines: 7
- Purpose: Full training run: rejection-sampling SFT, GRPO from the SFT checkpoint, then evaluation. Logs to results/train_log.txt.

## Functions

- none

## Invoked repo scripts

- `scripts/env.sh` -> [scripts/env.sh](env.sh.md) (line 3)
- `training/train_sft.py` -> [training/train_sft.py](../training/train_sft.py.md) (line 6)
- `training/train_grpo.py` -> [training/train_grpo.py](../training/train_grpo.py.md) (line 6)
- `training/evaluate.py` -> [training/evaluate.py](../training/evaluate.py.md) (line 7)

## Invoked by

- none
