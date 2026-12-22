# `survey.py`

- Source: [survey.py](../../../survey.py)
- Kind: python
- Lines: 318

## Module docstring

> Survey pipeline: read primary texts of Grothendieck's school and reverse-engineer how new definitions were made.

## Imports

### Internal (repo files)

- `from harness.harness import extract_json` -> [harness/harness.py](harness/harness.py.md) (line 26, via same directory)

### External (third-party)

- `claude_worker` (lines 25)

### Standard library

- `argparse` (lines 15)
- `concurrent` (lines 16)
- `json` (lines 17)
- `pathlib` (lines 21)
- `re` (lines 18)
- `sys` (lines 19)
- `unicodedata` (lines 20)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 24: `[str(HERE), 'X:\\shared-tools\\agents']` -> `.`

## Imported by

- [scripts/survey_works.sh](scripts/survey_works.sh.md) (line 9, invoke)
- [scripts/survey_works.sh](scripts/survey_works.sh.md) (line 10, invoke)
- [scripts/survey_works.sh](scripts/survey_works.sh.md) (line 11, invoke)
- [scripts/survey_works.sh](scripts/survey_works.sh.md) (line 12, invoke)
- [training/arxiv_set.py](training/arxiv_set.py.md) (line 196, import)
- [training/build.py](training/build.py.md) (line 22, import)

## Top-level constants

- `CENTRAL_CAP`
- `GROUP_UNITS`
- `HEAD`
- `HERE`
- `MARKS`
- `UNIT_PAGES`

## Classes and functions

- **function `normalize`** [L32-36]: `def normalize(text)`
- **function `squash`** [L39-40]: `def squash(s)`
- **function `prep`** [L46-71]: `def prep(work, srcs)` - Split one or more extracted texts (one work, e.g. the parts of EGA IV) into units of <= UNIT_PAGES pages,
- **function `ask`** [L74-82]: `def ask(prompt, model, budget, label, work, effort='low')`
- **function `tpl`** [L85-86]: `def tpl(name)`
- **function `extract`** [L89-111]: `def extract(a)`
- **function `load_events`** [L114-118]: `def load_events(work)`
- **function `period`** [L121-136]: `def period(a)` - Stage A1: the work's period and later lenses on it, to ground inferred triggers and sharpen moves.
- **function `period_text`** [L139-141]: `def period_text(work)`
- **function `unit_text`** [L144-145]: `def unit_text(stem, work)`
- **function `group_of`** [L152-156]: `def group_of(stem, work)` - Dossier group of a unit: its exposé label, or label~k when the exposé has more than GROUP_UNITS units.
- **function `units_of`** [L159-161]: `def units_of(group, work)`
- **function `dossier`** [L164-203]: `def dossier(a)` - Stage A2: for each exposé/chapter, reconstruct model example, target, gap, diagnosis and payoff of its
- **function `moves`** [L206-220]: `def moves(a)`
- **function `context_for`** [L223-229]: `def context_for(event_id, work, width=1500)`
- **function `quote_context`** [L232-235]: `def quote_context(quote, group, work, width=800)`
- **function `critic`** [L238-267]: `def critic(a)`
- **function `merge`** [L270-282]: `def merge(a)`
- **function `cost`** [L285-294]: `def cost(a)`
- **function `main`** [L297-314]: `def main()`

