# `training/build.py`

- Source: [training/build.py](../../../../training/build.py)
- Kind: python
- Lines: 131

## Module docstring

> Build training records from survey dossiers: one record per central definition.

## Imports

### Internal (repo files)

- `import survey` -> [survey.py](../survey.py.md) (line 22, via sys.path edit)

### External (third-party)

- none

### Standard library

- `argparse` (lines 10)
- `concurrent` (lines 11)
- `hashlib` (lines 12)
- `json` (lines 13)
- `math` (lines 14)
- `pathlib` (lines 18)
- `re` (lines 15)
- `sys` (lines 16)
- `unicodedata` (lines 17)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 21: `[str(HERE)]` -> `.`

## Imported by

- [training/arxiv_set.py](arxiv_set.py.md) (line 195, import)
- [training/tests/test_build.py](tests/test_build.py.md) (line 6, import)
- [training/verifier/verifier.py](verifier/verifier.py.md) (line 19, import)

## Top-level constants

- `HERE`
- `MIN_GROUPS`
- `TEST_SHARE`
- `TPL`
- `WORKS`

## Classes and functions

- **function `author`** [L30-31]: `def author(work)`
- **function `fold`** [L34-36]: `def fold(s)` - Lowercase and strip accents, so 'Étale' and 'etale' match.
- **function `leaks`** [L39-42]: `def leaks(situation, terms)` - Forbidden terms (3+ characters) that occur in the situation as whole words, accent- and case-insensitive.
- **function `split_key`** [L48-49]: `def split_key(rec, units_by_group)`
- **function `split`** [L52-59]: `def split(groups_by_author, share=TEST_SHARE)` - Deterministic test units (groups or record ids): per author, the ceil(share * n) with the smallest hash
- **function `build_one`** [L62-82]: `def build_one(work, group, ds, event)`
- **function `main`** [L85-127]: `def main()`

