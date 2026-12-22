# `training/tests/test_build.py`

- Source: [training/tests/test_build.py](../../../../../training/tests/test_build.py)
- Kind: python
- Lines: 48

## Module docstring

(none)

## Imports

### Internal (repo files)

- `import build` -> [training/build.py](../build.py.md) (line 6, via sys.path edit)

### External (third-party)

- none

### Standard library

- `pathlib` (lines 3)
- `sys` (lines 1)
- `unittest` (lines 2)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 5: `[str(Path(__file__).resolve().parents[1])]` -> `training`

## Imported by

- none

## Top-level constants

- none

## Classes and functions

- **class `LeakTest(unittest.TestCase)`** [L9-18]
- **test `LeakTest.test_accent_and_case_insensitive`** [L10-11]: `def test_accent_and_case_insensitive(self)`
- **test `LeakTest.test_whole_words_only`** [L13-15]: `def test_whole_words_only(self)`
- **test `LeakTest.test_short_terms_ignored`** [L17-18]: `def test_short_terms_ignored(self)`
- **class `SplitTest(unittest.TestCase)`** [L21-31]
- **test `SplitTest.test_every_author_has_a_test_group`** [L22-27]: `def test_every_author_has_a_test_group(self)`
- **test `SplitTest.test_deterministic`** [L29-31]: `def test_deterministic(self)`
- **class `AuthorTest(unittest.TestCase)`** [L34-44]
- **test `AuthorTest.test_authors`** [L35-39]: `def test_authors(self)`
- **test `AuthorTest.test_single_group_author_split_by_record`** [L41-44]: `def test_single_group_author_split_by_record(self)`

