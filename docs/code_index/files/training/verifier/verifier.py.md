# `training/verifier/verifier.py`

- Source: [training/verifier/verifier.py](../../../../../training/verifier/verifier.py)
- Kind: python
- Lines: 172

## Module docstring

> Cascade verifier: V1 code checks, V2 decision judge with escalation (JEV pattern), V3 role judge.

## Imports

### Internal (repo files)

- `import build` -> [training/build.py](../build.py.md) (line 19, via sys.path edit)
- `import schema` -> [training/schema.py](../schema.py.md) (line 20, via sys.path edit)
- `from . import backends` -> [training/verifier/backends.py](backends.py.md) (line 23, via relative)
- `import backends` -> [training/verifier/backends.py](backends.py.md) (line 26, via same directory)

### External (third-party)

- none

### Standard library

- `concurrent` (lines 12)
- `difflib` (lines 8)
- `hashlib` (lines 9)
- `pathlib` (lines 13)
- `re` (lines 10)
- `sys` (lines 11)
- `typing` (lines 14)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 18: `[str(ROOT / 'training'), str(ROOT)]` -> `.`, `training`
- line 25: `str(HERE)` -> `training/verifier`

## Imported by

- [training/verifier/__init__.py](__init__.py.md) (line 1, import)
- [training/verifier/calibrate.py](calibrate.py.md) (line 22, import)

## Top-level constants

- `HERE`
- `PROMPTS`
- `ROOT`
- `V1_DEFAULTS`
- `YES_NO`

## Classes and functions

- **function `_read`** [L34-35]: `def _read(name)`
- **function `prompt_hash`** [L38-39]: `def prompt_hash(name='v3_role.md')`
- **function `_words`** [L42-43]: `def _words(s)`
- **function `term_forms`** [L46-49]: `def term_forms(term)` - 'homomorphisme formellement lisse (algebre formellement lisse sur A)' -> the name and each variant.
- **function `v1_check`** [L52-76]: `def v1_check(record, proposal, cfg) -> dict` - Pure code checks. Returns {"ok": bool, "reasons": [...]}.
- **class `Verifier`** [L79-172]
- **method `Verifier.__init__`** [L80-86]: `def __init__(self, config=None, judges=None)`
- **method `Verifier.judge`** [L88-93]: `def judge(self, name)`
- **method `Verifier._cost`** [L95-97]: `def _cost(self)`
- **method `Verifier._v2_item`** [L99-107]: `def _v2_item(self, definition, obj, expected)`
- **method `Verifier._v2_batched`** [L109-132]: `def _v2_batched(self, definition, jobs)` - First pass on the decision judge item by item; all low-confidence items then go to the escalation
- **method `Verifier.verify`** [L134-172]: `def verify(self, record, proposal)`

