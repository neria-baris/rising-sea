# `harness/harness.py`

- Source: [harness/harness.py](../../../../harness/harness.py)
- Kind: python
- Lines: 173

## Module docstring

> Rising-sea harness: search for new definitions by applying abstraction moves, gate them, judge them, keep survivors.

## Imports

### Internal (repo files)

- `import lean_gate` -> [harness/lean_gate.py](lean_gate.py.md) (line 22, via same directory)

### External (third-party)

- `claude_worker` (lines 21)

### Standard library

- `argparse` (lines 11)
- `hashlib` (lines 12)
- `json` (lines 13)
- `pathlib` (lines 17)
- `random` (lines 14)
- `re` (lines 15)
- `sys` (lines 16)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 20: `[str(HERE), 'X:\\shared-tools\\agents']` -> `harness`

## Imported by

- [survey.py](../survey.py.md) (line 26, import)

## Top-level constants

- `HERE`
- `INFORMAL_RULES`
- `LEAN_RULES`

## Classes and functions

- **function `sha`** [L35-36]: `def sha(path)`
- **function `load_spec`** [L39-45]: `def load_spec(path)`
- **function `parse_moves`** [L48-49]: `def parse_moves(catalog_text)`
- **function `extract_json`** [L52-56]: `def extract_json(text)`
- **function `ask`** [L59-67]: `def ask(prompt, model, budget, label, run_dir)`
- **function `library_summary`** [L70-75]: `def library_summary(lib_path)`
- **function `accepted`** [L78-80]: `def accepted(rule, scores)`
- **function `run`** [L83-144]: `def run(a)`
- **function `main`** [L147-169]: `def main()`

