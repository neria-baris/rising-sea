# `training/schema.py`

- Source: [training/schema.py](../../../../training/schema.py)
- Kind: python
- Lines: 98

## Module docstring

> Shared contracts of the pipeline. Every module codes against these types and interfaces; see ARCHITECTURE.md.

## Imports

### Internal (repo files)

- none

### External (third-party)

- none

### Standard library

- `dataclasses` (lines 5, 8)
- `json` (lines 6)
- `pathlib` (lines 9)
- `re` (lines 7)
- `typing` (lines 10)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [training/evaluate.py](evaluate.py.md) (line 15, import)
- [training/policy.py](policy.py.md) (line 22, import)
- [training/tests/test_training.py](tests/test_training.py.md) (line 12, import)
- [training/tests/test_verifier.py](tests/test_verifier.py.md) (line 9, import)
- [training/train_grpo.py](train_grpo.py.md) (line 17, import)
- [training/train_sft.py](train_sft.py.md) (line 15, import)
- [training/verifier/backends.py](verifier/backends.py.md) (line 20, import)
- [training/verifier/calibrate.py](verifier/calibrate.py.md) (line 19, import)
- [training/verifier/verifier.py](verifier/verifier.py.md) (line 20, import)

## Top-level constants

- `CONFIG`
- `ROOT`
- `T`

## Classes and functions

- **class `Record`** [L17-33] decorators: @dataclass
- **class `Proposal`** [L37-44] decorators: @dataclass
- **class `Verdict`** [L48-55] decorators: @dataclass
- **function `parse_proposal`** [L58-63]: `def parse_proposal(raw: str, record_id: str, model: str, sample_idx: int) -> Proposal` - Parse the policy output format <analysis>...</analysis><definition>...</definition>.
- **class `Judge(Protocol)`** [L66-71]
- **method `Judge.decide`** [L67-68]: `def decide(self, question: str, options: List[str]) -> Tuple[str, float]` - Pick one of options; return (label, confidence in 0..1).
- **method `Judge.grade`** [L70-71]: `def grade(self, prompt: str) -> dict` - Free-form grading call that returns a JSON object.
- **class `Policy(Protocol)`** [L74-78]
- **method `Policy.generate`** [L77-78]: `def generate(self, prompts: List[str], n: int) -> List[List[str]]` - n raw completions for each prompt.
- **function `read_jsonl`** [L84-91]: `def read_jsonl(path, cls: Type[T]) -> List[T]`
- **function `write_jsonl`** [L94-98]: `def write_jsonl(path, items: Iterable) -> None`

