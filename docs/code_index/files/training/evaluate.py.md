# `training/evaluate.py`

- Source: [training/evaluate.py](../../../../training/evaluate.py)
- Kind: python
- Lines: 177

## Module docstring

> Evaluate policies {base, sft, grpo, claude:sonnet} on splits {test, ood}: mean reward, pass@1, pass@4, verifier cost.

## Imports

### Internal (repo files)

- `import schema` -> [training/schema.py](schema.py.md) (line 15, via same directory)
- `import policy` -> [training/policy.py](policy.py.md) (line 16, via same directory)

### External (third-party)

- none

### Standard library

- `argparse` (lines 8)
- `json` (lines 9)
- `pathlib` (lines 11)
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

- [scripts/train_all.sh](../scripts/train_all.sh.md) (line 7, invoke)
- [training/tests/test_training.py](tests/test_training.py.md) (line 16, import)

## Top-level constants

- `ROOT`

## Classes and functions

- **function `build_policy`** [L19-32]: `def build_policy(spec, dry_run, base_model, res_dir)` - -> (policy or None, note). Real policies are only constructed here, so a dry run never touches the network.
- **function `evaluate_policy`** [L35-54]: `def evaluate_policy(pol, records, verifier, n, workers=4)` - -> (metrics, per_record) where per_record[i] = {"record_id", "proposals", "verdicts"}.
- **function `reward_curve_svg`** [L57-80]: `def reward_curve_svg(rows) -> str` - Hand-written SVG line chart: mean reward and pass rate per GRPO step.
- **function `_best`** [L83-85]: `def _best(rec)`
- **function `pick_examples`** [L88-93]: `def pick_examples(base, trained, records, k=3)` - Records where the trained policy beats base the most (fallback: first records).
- **function `_proposal_view`** [L96-98]: `def _proposal_view(p, v)`
- **function `make_report`** [L101-122]: `def make_report(results, examples, notes, curve_exists, dry_run) -> str`
- **function `main`** [L125-173]: `def main(argv=None)`

