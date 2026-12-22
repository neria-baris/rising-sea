# `training/policy.py`

- Source: [training/policy.py](../../../../training/policy.py)
- Kind: python
- Lines: 367

## Module docstring

> Policies (D) and the shared helpers of training and evaluation (F, G).

## Imports

### Internal (repo files)

- `import schema` -> [training/schema.py](schema.py.md) (line 22, via same directory)
- `from verifier import Verifier` -> [training/verifier/__init__.py](verifier/__init__.py.md) (line 166, via same directory) (inside a function)

### External (third-party)

- `tinker` (lines 239, 253, 277, 278)
- `tinker_cookbook` (lines 217)
- `transformers` (lines 220)

### Standard library

- `concurrent` (lines 7)
- `dataclasses` (lines 16)
- `importlib` (lines 8)
- `os` (lines 9)
- `pathlib` (lines 17)
- `random` (lines 10)
- `re` (lines 11)
- `sys` (lines 12)
- `tempfile` (lines 13)
- `time` (lines 14)
- `typing` (lines 18)
- `zlib` (lines 15)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- `spec_from_file_location` line 342: `dynamic: str(path)`

### sys.path additions

- line 21: `[str(ROOT / 'training'), str(ROOT)]` -> `.`, `training`

## Imported by

- [training/evaluate.py](evaluate.py.md) (line 16, import)
- [training/tests/test_training.py](tests/test_training.py.md) (line 13, import)
- [training/train_grpo.py](train_grpo.py.md) (line 18, import)
- [training/train_sft.py](train_sft.py.md) (line 16, import)

## Top-level constants

- `EOS_TEXT`
- `PROMPT_FILE`
- `RETRY_WAITS`
- `ROOT`

## Classes and functions

- **function `render_prompt`** [L29-31]: `def render_prompt(record) -> str` - Policy prompt for one record. Only the situation goes in: never the reference, term or forbidden terms.
- **function `select_best`** [L34-37]: `def select_best(items)` - items: [(Proposal, Verdict)]. Best passing parsed sample (highest reward, then shortest raw), else None.
- **function `group_advantages`** [L40-46]: `def group_advantages(rewards: List[float], eps: float = 1e-06) -> Optional[List[float]]` - (r - mean) / (std + eps), population std. None when all rewards are equal (zero variance: no signal).
- **function `pass_at_k`** [L49-57]: `def pass_at_k(n: int, c: int, k: int) -> float` - Unbiased pass@k from n samples with c passing.
- **function `resolve_base_model`** [L60-61]: `def resolve_base_model(cfg: dict, override: Optional[str] = None) -> str`
- **function `out_dirs`** [L64-71]: `def out_dirs(dry_run: bool, out_dir=None) -> Tuple[Path, Path]` - (data_dir, results_dir). Dry runs write under results/dry-run so real files are never touched.
- **function `load_records`** [L74-80]: `def load_records(path, split: Optional[str] = None, limit: Optional[int] = None, skip_flagged=False)`
- **class `Sample`** [L85-89] decorators: @dataclass
- **function `_fake_ids`** [L92-93]: `def _fake_ids(text: str) -> List[int]`
- **class `FakePolicy`** [L96-121] - Deterministic offline policy: definitions are random words of the situation; 10% of outputs break the format.
- **method `FakePolicy.__init__`** [L99-100]: `def __init__(self, name: str = 'fake', seed: int = 0)`
- **method `FakePolicy.sample_full`** [L102-118]: `def sample_full(self, prompts: List[str], n: int) -> List[List[Sample]]`
- **method `FakePolicy.generate`** [L120-121]: `def generate(self, prompts: List[str], n: int) -> List[List[str]]`
- **class `FakeVerifier`** [L124-137] - Same interface as verifier.Verifier. Reward = word overlap of the definition with the reference.
- **method `FakeVerifier.__init__`** [L127-128]: `def __init__(self, config=None, judges=None)`
- **method `FakeVerifier.verify`** [L130-137]: `def verify(self, record, proposal) -> 'schema.Verdict'`
- **class `FakeTrainer`** [L140-159] - Same interface as TinkerTrainer, no network.
- **method `FakeTrainer.__init__`** [L143-144]: `def __init__(self, *a, **k)`
- **method `FakeTrainer.sft_step`** [L146-148]: `def sft_step(self, batch, lr)`
- **method `FakeTrainer.rl_step`** [L150-153]: `def rl_step(self, items, lr)`
- **method `FakeTrainer.sampling_policy`** [L155-156]: `def sampling_policy(self)`
- **method `FakeTrainer.save`** [L158-159]: `def save(self, name)`
- **function `make_verifier`** [L163-167]: `def make_verifier(dry_run: bool)`
- **function `score`** [L173-189]: `def score(verifier, record, proposal) -> 'schema.Verdict'` - Verify one proposal. Unparsed ones get reward 0 without calling the verifier, and so do ones the judge's safety
- **function `score_all`** [L192-197]: `def score_all(verifier, pairs, workers: int = 4) -> List['schema.Verdict']` - pairs: [(record, proposal)] -> verdicts in the same order.
- **function `_wait`** [L201-203]: `def _wait(f)` - Tinker calls return futures; `.result()` blocks (the docs say: await it, or call .result()).
- **function `_ensure_key`** [L206-212]: `def _ensure_key()` - Tinker reads TINKER_API_KEY. The config names the env var to take it from. The key is never printed.
- **function `_get_tokenizer`** [L215-221]: `def _get_tokenizer(base_model: str)`
- **function `_call_or_value`** [L224-225]: `def _call_or_value(x)`
- **class `TinkerPolicy`** [L228-270] - Samples from Qwen on Tinker. model_path = a tinker:// sampler checkpoint; None = the base model.
- **method `TinkerPolicy.__init__`** [L231-245]: `def __init__(self, base_model: str, model_path: Optional[str] = None, name: Optional[str] = None, client=None, tokenizer=None, max_tokens: Optional[int] = None, temperature: Optional[float] = None)`
- **method `TinkerPolicy.encode_prompt`** [L247-250]: `def encode_prompt(self, prompt: str) -> List[int]`
- **method `TinkerPolicy.sample_full`** [L252-267]: `def sample_full(self, prompts: List[str], n: int) -> List[List[Sample]]`
- **method `TinkerPolicy.generate`** [L269-270]: `def generate(self, prompts: List[str], n: int) -> List[List[str]]`
- **class `TinkerTrainer`** [L273-332] - LoRA training client on Tinker. init_state_path = a tinker:// state checkpoint to continue from (weights only).
- **method `TinkerTrainer.__init__`** [L276-284]: `def __init__(self, base_model: str, rank: int, init_state_path: Optional[str] = None)`
- **method `TinkerTrainer._prompt_tokens`** [L286-289]: `def _prompt_tokens(self, prompt: str) -> List[int]`
- **method `TinkerTrainer.sft_step`** [L291-306]: `def sft_step(self, batch: List[Tuple[str, str]], lr: float) -> float` - batch: [(prompt, completion)]. One forward_backward + optim_step; returns the loss per completion token.
- **method `TinkerTrainer.rl_step`** [L308-322]: `def rl_step(self, items: List[Tuple[List[int], List[int], List[float], float]], lr: float) -> dict` - items: [(prompt_tokens, sampled_tokens, sampling_logprobs, advantage)]. importance_sampling loss.
- **method `TinkerTrainer.sampling_policy`** [L324-327]: `def sampling_policy(self) -> TinkerPolicy` - Sampler with the current weights (on-policy sampling for GRPO).
- **method `TinkerTrainer.save`** [L329-332]: `def save(self, name: str) -> Dict[str, str]`
- **function `make_trainer`** [L335-336]: `def make_trainer(dry_run: bool, base_model: str, rank: int, init_state_path: Optional[str] = None)`
- **function `_claude_worker`** [L340-345]: `def _claude_worker()`
- **class `ClaudePolicy`** [L348-366] - Ceiling baseline through the Claude CLI worker (no tools). Costs money: tracks cost_usd_estimate in .cost.
- **method `ClaudePolicy.__init__`** [L351-355]: `def __init__(self, model: str = 'sonnet', effort: str = 'low', budget: float = 0.25, workers: int = 4)`
- **method `ClaudePolicy._one`** [L357-360]: `def _one(self, prompt: str) -> str`
- **method `ClaudePolicy.generate`** [L362-366]: `def generate(self, prompts: List[str], n: int) -> List[List[str]]`

