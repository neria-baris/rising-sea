# `training/verifier/backends.py`

- Source: [training/verifier/backends.py](../../../../../training/verifier/backends.py)
- Kind: python
- Lines: 246

## Module docstring

> Judge backends (schema.Judge): FakeJudge, ClaudeJudge, JevJudge, OpenAIJudge. Standard library only.

## Imports

### Internal (repo files)

- `import schema` -> [training/schema.py](../schema.py.md) (line 20, via sys.path edit)

### External (third-party)

- `claude_worker` (lines 110)

### Standard library

- `json` (lines 6)
- `math` (lines 7)
- `os` (lines 8)
- `pathlib` (lines 14)
- `re` (lines 9)
- `sys` (lines 10)
- `threading` (lines 11)
- `typing` (lines 15)
- `urllib` (lines 12, 13)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- line 19: `[str(ROOT / 'training'), str(ROOT)]` -> `.`, `training`
- line 109: `WORKER_DIR` -> not statically determinable

## Imported by

- [training/tests/test_verifier.py](../tests/test_verifier.py.md) (line 10, import)
- [training/verifier/verifier.py](verifier.py.md) (line 23, import)
- [training/verifier/verifier.py](verifier.py.md) (line 26, import)

## Top-level constants

- `HERE`
- `PROMPTS`
- `ROOT`
- `WORKER_DIR`

## Classes and functions

- **class `JudgeError(RuntimeError)`** [L26-27]
- **function `parse_json_obj`** [L30-45]: `def parse_json_obj(text: str) -> dict` - First JSON object in a model reply (tolerates code fences and prose around it).
- **function `_clip`** [L48-52]: `def _clip(x) -> float`
- **class `_Base`** [L55-64]
- **method `_Base.__init__`** [L56-59]: `def __init__(self)`
- **method `_Base._add`** [L61-64]: `def _add(self, cost)`
- **class `FakeJudge(_Base)`** [L67-92] - Scripted judge for tests. decide_fn(question, options) -> (label, conf) or a list consumed in order;
- **method `FakeJudge.__init__`** [L71-73]: `def __init__(self, decide=None, grade=None, cost_per_call=0.0)`
- **method `FakeJudge._next`** [L76-81]: `def _next(src, *args)` decorators: @staticmethod
- **method `FakeJudge.decide`** [L83-87]: `def decide(self, question, options)`
- **method `FakeJudge.grade`** [L89-92]: `def grade(self, prompt)`
- **class `ClaudeJudge(_Base)`** [L95-131] - Claude CLI via shared claude_worker, no tools. Confidence is verbalized in the JSON reply.
- **method `ClaudeJudge.__init__`** [L98-101]: `def __init__(self, model='sonnet', budget=0.25, max_total=None, timeout=300, runner: Optional[Callable] = None)`
- **method `ClaudeJudge._run`** [L103-118]: `def _run(self, prompt)`
- **method `ClaudeJudge.decide`** [L120-128]: `def decide(self, question, options)`
- **method `ClaudeJudge.grade`** [L130-131]: `def grade(self, prompt)`
- **function `_post_json`** [L134-144]: `def _post_json(url, headers, body, timeout)`
- **class `JevJudge(_Base)`** [L147-187] - TypeSafe Jev decision judge (System One API).
- **method `JevJudge.__init__`** [L160-163]: `def __init__(self, key_env='JEV_API_KEY', model='jev-1.13.0', base_url='https://api.typesafe.ai', usd_per_call=0.0, timeout=60)`
- **method `JevJudge._key`** [L165-169]: `def _key(self)`
- **method `JevJudge.decide`** [L171-184]: `def decide(self, question, options)`
- **method `JevJudge.grade`** [L186-187]: `def grade(self, prompt)`
- **class `OpenAIJudge(_Base)`** [L190-233] - OpenAI-compatible chat endpoint (e.g. vLLM serving an open JEV student). Confidence from the logprob of the
- **method `OpenAIJudge.__init__`** [L194-196]: `def __init__(self, model, base_url_env='OPENAI_BASE_URL', key_env='OPENAI_API_KEY', timeout=120)`
- **method `OpenAIJudge._call`** [L198-208]: `def _call(self, messages, **extra)`
- **method `OpenAIJudge.decide`** [L210-229]: `def decide(self, question, options)`
- **method `OpenAIJudge.grade`** [L231-233]: `def grade(self, prompt)`
- **function `make_judge`** [L236-246]: `def make_judge(name: str, config=None) -> 'schema.Judge'` - Map a config backend name ("jev", "claude:sonnet", "openai:<model>") to a backend instance.

