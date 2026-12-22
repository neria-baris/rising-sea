"""Policies (D) and the shared helpers of training and evaluation (F, G).

TinkerPolicy samples from Qwen on Tinker (base model or a saved LoRA checkpoint), ClaudePolicy is the ceiling
baseline, FakePolicy is for tests and --dry-run. TinkerTrainer wraps the Tinker training client. The tinker SDK is
imported lazily, only inside Tinker classes. Python 3.9, standard library only otherwise.
"""
import concurrent.futures as cf
import importlib.util
import os
import random
import re
import sys
import tempfile
import time
import zlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "training"), str(ROOT)]
import schema  # noqa: E402

PROMPT_FILE = ROOT / "training" / "prompts" / "policy.md"
EOS_TEXT = "<|im_end|>"          # end of an assistant turn in the Qwen chat template (unconfirmed for Qwen3.5)


# ---------------------------------------------------------------- prompt, selection, advantages
def render_prompt(record) -> str:
    """Policy prompt for one record. Only the situation goes in: never the reference, term or forbidden terms."""
    return PROMPT_FILE.read_text(encoding="utf-8").replace("{situation}", record.situation.strip())


def select_best(items):
    """items: [(Proposal, Verdict)]. Best passing parsed sample (highest reward, then shortest raw), else None."""
    ok = [(p, v) for p, v in items if p.parse_ok and v.passed]
    return min(ok, key=lambda pv: (-pv[1].reward, len(pv[0].raw))) if ok else None


def group_advantages(rewards: List[float], eps: float = 1e-6) -> Optional[List[float]]:
    """(r - mean) / (std + eps), population std. None when all rewards are equal (zero variance: no signal)."""
    m = sum(rewards) / len(rewards)
    std = (sum((r - m) ** 2 for r in rewards) / len(rewards)) ** 0.5
    if std < 1e-9:
        return None
    return [(r - m) / (std + eps) for r in rewards]


def pass_at_k(n: int, c: int, k: int) -> float:
    """Unbiased pass@k from n samples with c passing."""
    k = min(k, n)
    if n - c < k:
        return 1.0
    prod = 1.0
    for i in range(n - c + 1, n + 1):
        prod *= 1 - k / i
    return 1.0 - prod


def resolve_base_model(cfg: dict, override: Optional[str] = None) -> str:
    return override or os.environ.get("RS_BASE_MODEL") or cfg["policy"]["base_model"]


def out_dirs(dry_run: bool, out_dir=None) -> Tuple[Path, Path]:
    """(data_dir, results_dir). Dry runs write under results/dry-run so real files are never touched."""
    if out_dir:
        return Path(out_dir), Path(out_dir)
    if dry_run:
        d = ROOT / "results" / "dry-run"
        return d, d
    return ROOT / "data", ROOT / "results"


def load_records(path, split: Optional[str] = None, limit: Optional[int] = None, skip_flagged=False):
    recs = schema.read_jsonl(path, schema.Record)
    if split:
        recs = [r for r in recs if r.split == split]
    if skip_flagged:
        recs = [r for r in recs if not (r.flags.get("recalled") or r.flags.get("underspecified"))]
    return recs[:limit] if limit else recs


# ---------------------------------------------------------------- fakes
@dataclass
class Sample:
    text: str
    tokens: List[int] = field(default_factory=list)
    logprobs: List[float] = field(default_factory=list)
    prompt_tokens: List[int] = field(default_factory=list)


def _fake_ids(text: str) -> List[int]:
    return [zlib.crc32(w.encode()) % 50000 for w in text.split()]


class FakePolicy:
    """Deterministic offline policy: definitions are random words of the situation; 10% of outputs break the format."""

    def __init__(self, name: str = "fake", seed: int = 0):
        self.name, self.seed, self.calls = name, seed, 0

    def sample_full(self, prompts: List[str], n: int) -> List[List[Sample]]:
        out = []
        for p in prompts:
            words = re.findall(r"[A-Za-z]{4,}", p.split("Situation:")[-1]) or ["object"]
            row = []
            for i in range(n):
                rng = random.Random("%s|%s|%d|%d" % (self.seed, p, i, self.calls))
                self.calls += 1
                if rng.random() < 0.1:
                    text = "no format here " + " ".join(rng.choices(words, k=5))
                else:
                    text = "<analysis>%s</analysis><definition>**Fake notion.** %s</definition>" % (
                        " ".join(rng.sample(words, min(len(words), 8))), " ".join(rng.choices(words, k=rng.randint(6, 30))))
                toks = _fake_ids(text)
                row.append(Sample(text, toks, [-1.0] * len(toks), _fake_ids(p)))
            out.append(row)
        return out

    def generate(self, prompts: List[str], n: int) -> List[List[str]]:
        return [[s.text for s in row] for row in self.sample_full(prompts, n)]


class FakeVerifier:
    """Same interface as verifier.Verifier. Reward = word overlap of the definition with the reference."""

    def __init__(self, config=None, judges=None):
        self.calls = 0

    def verify(self, record, proposal) -> "schema.Verdict":
        self.calls += 1
        if not proposal.parse_ok:
            return schema.Verdict(record.id, proposal.sample_idx, 0.0, False, {"fake": "unparsed"}, 0, 0.0)
        a = set(re.findall(r"[a-z]{4,}", proposal.definition.lower()))
        b = set(re.findall(r"[a-z]{4,}", record.reference.lower()))
        reward = min(1.0, 0.15 + 2.5 * len(a & b) / max(1, len(a | b)))
        return schema.Verdict(record.id, proposal.sample_idx, reward, reward >= 0.3, {"fake": reward}, 0, 0.001)


class FakeTrainer:
    """Same interface as TinkerTrainer, no network."""

    def __init__(self, *a, **k):
        self.steps, self.seed = 0, 0

    def sft_step(self, batch, lr):
        self.steps += 1
        return 2.0 / (1 + self.steps)

    def rl_step(self, items, lr):
        self.steps += 1
        self.seed += 1
        return {"n_datums": len(items)}

    def sampling_policy(self):
        return FakePolicy("fake-rl", seed=self.seed)

    def save(self, name):
        return {"state_path": "fake://weights/" + name, "sampler_path": "fake://sampler_weights/" + name}


# ---------------------------------------------------------------- verifier access
def make_verifier(dry_run: bool):
    if dry_run:
        return FakeVerifier()
    from verifier import Verifier  # the real one, written by module C
    return Verifier(config=schema.CONFIG, judges=None)


RETRY_WAITS = [30, 120, 600] + [1200] * 16  # seconds; about 5.5 hours, enough for a Claude usage limit to reset


def score(verifier, record, proposal) -> "schema.Verdict":
    """Verify one proposal. Unparsed ones get reward 0 without calling the verifier, and so do ones the judge's safety
    filter refuses. Any other error is an outage: wait and retry, then raise, so it never becomes a false reward 0."""
    if not proposal.parse_ok:
        return schema.Verdict(record.id, proposal.sample_idx, 0.0, False, {"error": "unparsed"})
    for wait in RETRY_WAITS + [None]:
        try:
            return verifier.verify(record, proposal)
        except Exception as e:
            err = "%s: %s" % (type(e).__name__, str(e)[-300:])
            if "safeguards flagged" in str(e) or "can't help with this" in str(e):
                print("verifier refused %s: %s" % (record.id, err), flush=True)
                return schema.Verdict(record.id, proposal.sample_idx, 0.0, False, {"error": err})
            if wait is None:
                raise
            print("verifier error, retry in %d s: %s" % (wait, err), flush=True)
            time.sleep(wait)


def score_all(verifier, pairs, workers: int = 4) -> List["schema.Verdict"]:
    """pairs: [(record, proposal)] -> verdicts in the same order."""
    if workers <= 1 or len(pairs) <= 1:
        return [score(verifier, r, p) for r, p in pairs]
    with cf.ThreadPoolExecutor(workers) as ex:
        return list(ex.map(lambda rp: score(verifier, *rp), pairs))


# ---------------------------------------------------------------- Tinker
def _wait(f):
    """Tinker calls return futures; `.result()` blocks (the docs say: await it, or call .result())."""
    return f.result() if hasattr(f, "result") else f


def _ensure_key():
    """Tinker reads TINKER_API_KEY. The config names the env var to take it from. The key is never printed."""
    name = schema.CONFIG["env"]["tinker_key"]
    val = os.environ.get(name)
    if not val:
        raise SystemExit("environment variable %s is not set (Tinker API key)" % name)
    os.environ.setdefault("TINKER_API_KEY", val)


def _get_tokenizer(base_model: str):
    try:  # cookbook helper (unconfirmed signature); falls back to transformers
        from tinker_cookbook.tokenizer_utils import get_tokenizer
        return get_tokenizer(base_model)
    except Exception:
        from transformers import AutoTokenizer
        return AutoTokenizer.from_pretrained(base_model)


def _call_or_value(x):
    return x() if callable(x) else x


class TinkerPolicy:
    """Samples from Qwen on Tinker. model_path = a tinker:// sampler checkpoint; None = the base model."""

    def __init__(self, base_model: str, model_path: Optional[str] = None, name: Optional[str] = None,
                 client=None, tokenizer=None, max_tokens: Optional[int] = None, temperature: Optional[float] = None):
        pol = schema.CONFIG["policy"]
        self.base_model, self.model_path = base_model, model_path
        self.name = name or ("tinker:" + (model_path or base_model))
        self.max_tokens = max_tokens or pol["max_tokens"]
        self.temperature = pol["temperature"] if temperature is None else temperature
        if client is None:
            import tinker  # lazy: only this class needs the SDK
            _ensure_key()
            svc = tinker.ServiceClient()
            client = _wait(svc.create_sampling_client(model_path=model_path) if model_path
                           else svc.create_sampling_client(base_model=base_model))
        self.client = client
        self.tokenizer = tokenizer or _get_tokenizer(base_model)

    def encode_prompt(self, prompt: str) -> List[int]:
        text = self.tokenizer.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                                                  add_generation_prompt=True, enable_thinking=False)
        return list(self.tokenizer.encode(text, add_special_tokens=False))

    def sample_full(self, prompts: List[str], n: int) -> List[List[Sample]]:
        from tinker import types
        params = types.SamplingParams(max_tokens=self.max_tokens, temperature=self.temperature)
        futs = []
        for p in prompts:  # submit everything first, then collect: the requests run concurrently
            pt = self.encode_prompt(p)
            futs.append((pt, self.client.sample(prompt=types.ModelInput.from_ints(pt), num_samples=n, sampling_params=params)))
        out = []
        for pt, f in futs:
            row = []
            for s in _wait(f).sequences:
                toks = list(_call_or_value(s.tokens))
                lps = _call_or_value(s.logprobs) if hasattr(s, "logprobs") else None
                row.append(Sample(self.tokenizer.decode(toks, skip_special_tokens=True), toks, list(lps or []), pt))
            out.append(row)
        return out

    def generate(self, prompts: List[str], n: int) -> List[List[str]]:
        return [[s.text for s in row] for row in self.sample_full(prompts, n)]


class TinkerTrainer:
    """LoRA training client on Tinker. init_state_path = a tinker:// state checkpoint to continue from (weights only)."""

    def __init__(self, base_model: str, rank: int, init_state_path: Optional[str] = None):
        import tinker  # lazy
        from tinker import types
        _ensure_key()
        self.base_model, self._types = base_model, types
        svc = tinker.ServiceClient()
        self.tc = _wait(svc.create_training_client_from_state(init_state_path) if init_state_path
                        else svc.create_lora_training_client(base_model=base_model, rank=rank))
        self.tokenizer = self.tc.get_tokenizer()

    def _prompt_tokens(self, prompt: str) -> List[int]:
        text = self.tokenizer.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                                                  add_generation_prompt=True, enable_thinking=False)
        return list(self.tokenizer.encode(text, add_special_tokens=False))

    def sft_step(self, batch: List[Tuple[str, str]], lr: float) -> float:
        """batch: [(prompt, completion)]. One forward_backward + optim_step; returns the loss per completion token."""
        T = self._types
        data, n_tok = [], 0
        for prompt, completion in batch:
            pt = self._prompt_tokens(prompt)
            ct = list(self.tokenizer.encode(completion + EOS_TEXT, add_special_tokens=False))
            full = pt + ct
            n_tok += len(ct)
            data.append(T.Datum(model_input=T.ModelInput.from_ints(full[:-1]),
                                loss_fn_inputs={"target_tokens": full[1:], "weights": [0.0] * (len(pt) - 1) + [1.0] * len(ct)}))
        f1 = self.tc.forward_backward(data, loss_fn="cross_entropy")
        f2 = self.tc.optim_step(T.AdamParams(learning_rate=lr))   # submitted before waiting, as in the quickstart
        r = _wait(f1)
        _wait(f2)
        return float(r.metrics["loss:sum"]) / max(1, n_tok)

    def rl_step(self, items: List[Tuple[List[int], List[int], List[float], float]], lr: float) -> dict:
        """items: [(prompt_tokens, sampled_tokens, sampling_logprobs, advantage)]. importance_sampling loss."""
        T = self._types
        data = []
        for pt, toks, lps, adv in items:
            full = pt + toks
            n_prefix = len(pt) - 1
            data.append(T.Datum(model_input=T.ModelInput.from_ints(full[:-1]),
                                loss_fn_inputs={"target_tokens": full[1:], "logprobs": [0.0] * n_prefix + list(lps),
                                                "advantages": [0.0] * n_prefix + [adv] * len(toks)}))
        f1 = self.tc.forward_backward(data, loss_fn="importance_sampling")
        f2 = self.tc.optim_step(T.AdamParams(learning_rate=lr))
        r = _wait(f1)
        _wait(f2)
        return dict(getattr(r, "metrics", {}) or {})

    def sampling_policy(self) -> TinkerPolicy:
        """Sampler with the current weights (on-policy sampling for GRPO)."""
        client = _wait(self.tc.save_weights_and_get_sampling_client())
        return TinkerPolicy(self.base_model, name="tinker:current", client=client, tokenizer=self.tokenizer)

    def save(self, name: str) -> Dict[str, str]:
        st = _wait(self.tc.save_state(name))
        sp = _wait(self.tc.save_weights_for_sampler(name))
        return {"state_path": st.path, "sampler_path": sp.path}


def make_trainer(dry_run: bool, base_model: str, rank: int, init_state_path: Optional[str] = None):
    return FakeTrainer() if dry_run else TinkerTrainer(base_model, rank, init_state_path)


# ---------------------------------------------------------------- Claude (paid ceiling baseline)
def _claude_worker():
    path = Path(os.environ.get("CLAUDE_WORKER", r"X:\shared-tools\agents\claude_worker.py"))
    spec = importlib.util.spec_from_file_location("claude_worker", str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ClaudePolicy:
    """Ceiling baseline through the Claude CLI worker (no tools). Costs money: tracks cost_usd_estimate in .cost."""

    def __init__(self, model: str = "sonnet", effort: str = "low", budget: float = 0.25, workers: int = 4):
        self.name, self.model, self.effort, self.budget, self.workers = "claude:" + model, model, effort, budget, workers
        self.cost = 0.0
        self._run = _claude_worker().run
        self._cwd = tempfile.mkdtemp(prefix="claude_policy_")

    def _one(self, prompt: str) -> str:
        r = self._run(prompt, cwd=self._cwd, model=self.model, effort=self.effort, budget=self.budget, tools="")
        self.cost += float(r.get("cost_usd_estimate") or 0.0)
        return r.get("result") or ""

    def generate(self, prompts: List[str], n: int) -> List[List[str]]:
        jobs = [p for p in prompts for _ in range(n)]
        with cf.ThreadPoolExecutor(self.workers) as ex:
            flat = list(ex.map(self._one, jobs))
        return [flat[i * n:(i + 1) * n] for i in range(len(prompts))]

