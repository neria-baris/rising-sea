# `training/train_grpo.py`

- Source: [training/train_grpo.py](../../../../training/train_grpo.py)
- Kind: python
- Lines: 113

## Module docstring

> GRPO on Tinker with the verifier as the reward. Starts from the SFT checkpoint when results/sft.json exists.

## Imports

### Internal (repo files)

- `import schema` -> [training/schema.py](schema.py.md) (line 17, via same directory)
- `import policy` -> [training/policy.py](policy.py.md) (line 18, via same directory)

### External (third-party)

- none

### Standard library

- `argparse` (lines 9)
- `json` (lines 10)
- `pathlib` (lines 13)
- `random` (lines 11)
- `sys` (lines 12)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 16: `[str(ROOT / 'training'), str(ROOT)]` -> `.`, `training`

## Imported by

- [scripts/train_all.sh](../scripts/train_all.sh.md) (line 6, invoke)
- [training/tests/test_training.py](tests/test_training.py.md) (line 15, import)

## Top-level constants

- `ROOT`

## Classes and functions

- **function `run_step`** [L21-50]: `def run_step(step, batch, pol, trainer, verifier, gc, workers=4)` - One GRPO step on a list of records. Returns the log row.
- **function `main`** [L53-109]: `def main(argv=None)`

