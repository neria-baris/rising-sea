# `training/verifier/calibrate.py`

- Source: [training/verifier/calibrate.py](../../../../../training/verifier/calibrate.py)
- Kind: python
- Lines: 117

## Module docstring

> Verifier calibration CLI.

## Imports

### Internal (repo files)

- `import schema` -> [training/schema.py](../schema.py.md) (line 19, via sys.path edit)
- `from verifier import Verifier, backends` -> [training/verifier/verifier.py](verifier.py.md) (line 22, via same directory)

### External (third-party)

- none

### Standard library

- `argparse` (lines 10)
- `copy` (lines 11)
- `json` (lines 12)
- `pathlib` (lines 14)
- `sys` (lines 13)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 18: `[str(ROOT / 'training'), str(ROOT)]` -> `.`, `training`
- line 21: `str(HERE.parent)` -> `training`

## Imported by

- [training/tests/test_verifier.py](../tests/test_verifier.py.md) (line 11, import)

## Top-level constants

- `DISTRACTORS`
- `HERE`
- `KINDS`
- `ROOT`

## Classes and functions

- **function `make_proposal`** [L28-40]: `def make_proposal(record, kind, other)`
- **function `gate_check`** [L43-50]: `def gate_check(rates, gates)` - rates: {"reference": share, "distractors": share}. Returns (ok, reasons).
- **function `run`** [L53-79]: `def run(records, verifier, gates)`
- **function `main`** [L82-113]: `def main(argv=None)`

