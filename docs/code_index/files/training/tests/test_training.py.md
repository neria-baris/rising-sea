# `training/tests/test_training.py`

- Source: [training/tests/test_training.py](../../../../../training/tests/test_training.py)
- Kind: python
- Lines: 143

## Module docstring

> Tests for policy.py, train_sft.py, train_grpo.py, evaluate.py. Fakes only, no network.
> Run: python -I training/tests/test_training.py

## Imports

### Internal (repo files)

- `import schema` -> [training/schema.py](../schema.py.md) (line 12, via sys.path edit)
- `import policy` -> [training/policy.py](../policy.py.md) (line 13, via sys.path edit)
- `import train_sft` -> [training/train_sft.py](../train_sft.py.md) (line 14, via sys.path edit)
- `import train_grpo` -> [training/train_grpo.py](../train_grpo.py.md) (line 15, via sys.path edit)
- `import evaluate` -> [training/evaluate.py](../evaluate.py.md) (line 16, via sys.path edit)

### External (third-party)

- none

### Standard library

- `json` (lines 3)
- `pathlib` (lines 7)
- `sys` (lines 4)
- `tempfile` (lines 5)
- `unittest` (lines 6, 8)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 11: `[str(ROOT / 'training'), str(ROOT)]` -> `.`, `training`

## Imported by

- none

## Top-level constants

- `ROOT`

## Classes and functions

- **function `rec`** [L19-23]: `def rec(i='r1', **kw)`
- **function `prop`** [L26-27]: `def prop(i, raw='<analysis>a</analysis><definition>d</definition>')`
- **function `verdict`** [L30-31]: `def verdict(i, reward, passed)`
- **class `Parsing(unittest.TestCase)`** [L34-48]
- **test `Parsing.test_ok_and_broken`** [L35-40]: `def test_ok_and_broken(self)`
- **test `Parsing.test_prompt_has_only_situation`** [L42-48]: `def test_prompt_has_only_situation(self)`
- **class `Math(unittest.TestCase)`** [L51-71]
- **test `Math.test_advantages`** [L52-56]: `def test_advantages(self)`
- **test `Math.test_zero_variance`** [L58-59]: `def test_zero_variance(self)`
- **test `Math.test_pass_at_k`** [L61-64]: `def test_pass_at_k(self)`
- **test `Math.test_select_best`** [L66-71]: `def test_select_best(self)`
- **class `Outage(unittest.TestCase)`** [L74-88]
- **test `Outage.test_retry_refusal_and_raise`** [L75-88]: `def test_retry_refusal_and_raise(self)`
- **class `GrpoStep(unittest.TestCase)`** [L91-112]
- **test `GrpoStep.test_skips_zero_variance_groups`** [L92-112]: `def test_skips_zero_variance_groups(self)`
- **class `DryRun(unittest.TestCase)`** [L115-139]
- **test `DryRun.test_end_to_end`** [L116-136]: `def test_end_to_end(self)`
- **test `DryRun.test_policy_does_not_need_tinker`** [L138-139]: `def test_policy_does_not_need_tinker(self)`

