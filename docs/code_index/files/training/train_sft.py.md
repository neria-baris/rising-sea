# `training/train_sft.py`

- Source: [training/train_sft.py](../../../../training/train_sft.py)
- Kind: python
- Lines: 93

## Module docstring

> Rejection-sampling SFT. Samples from the base policy, keeps the best verified sample per train record, then runs
> a LoRA SFT on Tinker.

## Imports

### Internal (repo files)

- `import schema` -> [training/schema.py](schema.py.md) (line 15, via same directory)
- `import policy` -> [training/policy.py](policy.py.md) (line 16, via same directory)

### External (third-party)

- none

### Standard library

- `argparse` (lines 7)
- `json` (lines 8)
- `pathlib` (lines 11)
- `random` (lines 9)
- `sys` (lines 10)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 14: `[str(ROOT / 'training'), str(ROOT)]` -> `.`, `training`

## Imported by

- [scripts/train_all.sh](../scripts/train_all.sh.md) (line 6, invoke)
- [training/tests/test_training.py](tests/test_training.py.md) (line 14, import)

## Top-level constants

- `ROOT`

## Classes and functions

- **function `canonical`** [L19-20]: `def canonical(p) -> str`
- **function `rejection_sample`** [L23-42]: `def rejection_sample(records, pol, verifier, n, workers=4)` - -> (rows for sft.jsonl, stats). One row per record that has at least one passing sample.
- **function `main`** [L45-89]: `def main(argv=None)`

