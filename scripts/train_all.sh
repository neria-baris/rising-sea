#!/bin/sh
# Full training run: rejection-sampling SFT, GRPO from the SFT checkpoint, then evaluation. Logs to results/train_log.txt.
. scripts/env.sh
export HF_HUB_DISABLE_SYMLINKS_WARNING=1
LOG=results/train_log.txt
{ date; $PY -u -I training/train_sft.py --workers 8 && date && $PY -u -I training/train_grpo.py --workers 8 && date &&
  $PY -u -I training/evaluate.py --policies base,sft,grpo --workers 8 && date; } 2>&1 | grep --line-buffered -v "Warning\|warnings.warn" >> $LOG
