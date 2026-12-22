# `training/tests/test_verifier.py`

- Source: [training/tests/test_verifier.py](../../../../../training/tests/test_verifier.py)
- Kind: python
- Lines: 223

## Module docstring

> Verifier tests: fake backends, no network. Run: python -I training/tests/test_verifier.py

## Imports

### Internal (repo files)

- `import schema` -> [training/schema.py](../schema.py.md) (line 9, via sys.path edit)
- `from verifier import Verifier, backends` -> [training/verifier/__init__.py](../verifier/__init__.py.md), [training/verifier/backends.py](../verifier/backends.py.md) (line 10, via sys.path edit)
- `from verifier import calibrate` -> [training/verifier/calibrate.py](../verifier/calibrate.py.md) (line 11, via sys.path edit)

### External (third-party)

- none

### Standard library

- `copy` (lines 2)
- `os` (lines 187)
- `pathlib` (lines 5)
- `sys` (lines 3)
- `unittest` (lines 4)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 8: `[str(ROOT / 'training'), str(ROOT)]` -> `.`, `training`

## Imported by

- none

## Top-level constants

- `GOOD`
- `REC`
- `REF`
- `ROOT`

## Classes and functions

- **function `prop`** [L21-22]: `def prop(definition, ok=True)`
- **function `cfg`** [L25-31]: `def cfg(**over)`
- **function `oracle`** [L34-42]: `def oracle(conf=0.95, wrong=())` - Fake decide: answers by the object name (E* -> yes, N* -> no), flipping the names in `wrong`.
- **function `make`** [L48-52]: `def make(decide_a=None, decide_b=None, grade=None)`
- **class `V1Test(unittest.TestCase)`** [L55-87]
- **test `V1Test.test_parse_failure`** [L56-60]: `def test_parse_failure(self)`
- **test `V1Test.test_forbidden_term_when_enabled`** [L62-69]: `def test_forbidden_term_when_enabled(self)`
- **test `V1Test.test_length_bounds`** [L71-75]: `def test_length_bounds(self)`
- **test `V1Test.test_old_notion_restated_even_with_accents_and_case`** [L77-81]: `def test_old_notion_restated_even_with_accents_and_case(self)`
- **test `V1Test.test_circular`** [L83-87]: `def test_circular(self)`
- **class `CascadeTest(unittest.TestCase)`** [L90-167]
- **test `CascadeTest.test_reward_math_and_pass`** [L91-101]: `def test_reward_math_and_pass(self)`
- **test `CascadeTest.test_partial_v2`** [L103-107]: `def test_partial_v2(self)`
- **test `CascadeTest.test_escalation_on_low_confidence`** [L109-117]: `def test_escalation_on_low_confidence(self)`
- **test `CascadeTest.test_batched_escalation_is_one_call`** [L119-130]: `def test_batched_escalation_is_one_call(self)`
- **test `CascadeTest.test_confident_wrong_is_not_escalated`** [L132-136]: `def test_confident_wrong_is_not_escalated(self)`
- **test `CascadeTest.test_early_stop_v3_skipped_when_v2_low`** [L138-145]: `def test_early_stop_v3_skipped_when_v2_low(self)`
- **test `CascadeTest.test_v3_never_sees_analysis`** [L147-153]: `def test_v3_never_sees_analysis(self)`
- **test `CascadeTest.test_drift_zeroes_reward`** [L155-160]: `def test_drift_zeroes_reward(self)`
- **test `CascadeTest.test_unparsable_v3_scores_zero`** [L162-167]: `def test_unparsable_v3_scores_zero(self)`
- **class `ParseTest(unittest.TestCase)`** [L170-190]
- **test `ParseTest.test_parse_json_obj`** [L171-173]: `def test_parse_json_obj(self)`
- **test `ParseTest.test_claude_judge_decide_with_fake_runner`** [L175-184]: `def test_claude_judge_decide_with_fake_runner(self)`
- **test `ParseTest.test_jev_requires_key`** [L186-190]: `def test_jev_requires_key(self)`
- **class `CalibrationTest(unittest.TestCase)`** [L193-219]
- **test `CalibrationTest.test_gate_logic`** [L194-200]: `def test_gate_logic(self)`
- **test `CalibrationTest.test_run_with_fakes`** [L202-219]: `def test_run_with_fakes(self)`

