# `training/arxiv_set.py`

- Source: [training/arxiv_set.py](../../../../training/arxiv_set.py)
- Kind: python
- Lines: 244

## Module docstring

> Out-of-domain test set: 2026 arXiv math papers that introduce a new notion -> data/ood.jsonl.

## Imports

### Internal (repo files)

- `import build` -> [training/build.py](build.py.md) (line 195, via same directory) (inside a function)
- `import survey` -> [survey.py](../survey.py.md) (line 196, via sys.path edit) (inside a function)

### External (third-party)

- none

### Standard library

- `argparse` (lines 12)
- `concurrent` (lines 194)
- `json` (lines 13)
- `pathlib` (lines 21)
- `re` (lines 14)
- `subprocess` (lines 15)
- `sys` (lines 16)
- `time` (lines 17)
- `urllib` (lines 18, 19)
- `xml` (lines 20)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 24: `[str(ROOT / 'training'), str(ROOT)]` -> `.`, `training`

## Imported by

- [training/tests/test_arxiv_set.py](tests/test_arxiv_set.py.md) (line 7, import)

## Top-level constants

- `CATS`
- `MAX_PAGES`
- `MAX_RECORDS`
- `MIN_DATE`
- `NS`
- `OUT`
- `PAPERS`
- `PDF_TEXT`
- `PHRASES`
- `PICK`
- `ROOT`

## Classes and functions

- **function `phrase_hits`** [L38-41]: `def phrase_hits(abstract)` - Number of distinct 'new notion' phrases in the abstract (whitespace and case insensitive).
- **function `abstract_ok`** [L44-45]: `def abstract_ok(abstract)`
- **function `pages_of`** [L48-50]: `def pages_of(comment)`
- **function `parse_atom`** [L53-68]: `def parse_atom(xml_text)` - arXiv Atom feed -> [{id (no version), title, abstract, cats, published, pages, comment}].
- **function `choose`** [L71-91]: `def choose(cands, k=PICK)` - Filter, rank (more phrase hits first, known short length first) and interleave categories.
- **function `cap`** [L94-104]: `def cap(recs, k=MAX_RECORDS)` - At most k records, taken round-robin across works so every paper stays represented.
- **function `api`** [L107-118]: `def api(query, start=0, n=50)`
- **function `select`** [L121-134]: `def select()`
- **function `papers`** [L137-138]: `def papers()`
- **function `wname`** [L141-142]: `def wname(pid)`
- **function `real_pages`** [L145-146]: `def real_pages(txt)`
- **function `usable`** [L149-153]: `def usable(p)` - Text extracted and at most MAX_PAGES real pages (the arXiv comment is not always present).
- **function `fetch`** [L156-173]: `def fetch()`
- **function `run_survey`** [L176-177]: `def run_survey(*args)`
- **function `survey_stages`** [L180-190]: `def survey_stages(only, jobs)`
- **function `build_records`** [L193-223]: `def build_records(only, jobs=2)`
- **function `main`** [L226-240]: `def main()`

