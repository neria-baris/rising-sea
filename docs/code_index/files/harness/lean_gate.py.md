# `harness/lean_gate.py`

- Source: [harness/lean_gate.py](../../../../harness/lean_gate.py)
- Kind: python
- Lines: 106

## Module docstring

> Hard checks on one candidate definition written in Lean 4 + Mathlib.

## Imports

### Internal (repo files)

- none

### External (third-party)

- none

### Standard library

- `argparse` (lines 96)
- `json` (lines 10)
- `pathlib` (lines 15)
- `re` (lines 11)
- `shutil` (lines 12)
- `subprocess` (lines 13)
- `sys` (lines 14)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [harness/harness.py](harness.py.md) (line 22, import)

## Top-level constants

- `DECL`
- `HERE`

## Classes and functions

- **function `lean_available`** [L21-23]: `def lean_available(lean_dir)`
- **function `static_checks`** [L26-44]: `def static_checks(spec, code, name)`
- **function `known_stats`** [L47-56]: `def known_stats(code)` - Count known_* theorems and the length of their proofs (text after ':=' up to the next declaration).
- **function `check`** [L59-92]: `def check(spec, code, name, lean_dir=HERE / 'RisingSea', timeout=900)`

