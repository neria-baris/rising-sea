# `training/tests/test_arxiv_set.py`

- Source: [training/tests/test_arxiv_set.py](../../../../../training/tests/test_arxiv_set.py)
- Kind: python
- Lines: 57

## Module docstring

> Tests for the pure parts of training/arxiv_set.py:  python -I training/tests/test_arxiv_set.py

## Imports

### Internal (repo files)

- `import arxiv_set` -> [training/arxiv_set.py](../arxiv_set.py.md) (line 7, via sys.path edit)

### External (third-party)

- none

### Standard library

- `pathlib` (lines 4)
- `sys` (lines 2)
- `unittest` (lines 3)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 6: `[str(Path(__file__).resolve().parent.parent)]` -> `training`

## Imported by

- none

## Top-level constants

- `FEED`

## Classes and functions

- **class `T(unittest.TestCase)`** [L19-53]
- **test `T.test_parse`** [L20-29]: `def test_parse(self)`
- **test `T.test_filter`** [L31-34]: `def test_filter(self)`
- **test `T.test_pages`** [L36-38]: `def test_pages(self)`
- **test `T.test_choose`** [L40-47]: `def test_choose(self)`
- **test `T.test_cap`** [L49-53]: `def test_cap(self)`

