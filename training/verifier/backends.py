"""Judge backends (schema.Judge): FakeJudge, ClaudeJudge, JevJudge, OpenAIJudge. Standard library only.

Every backend keeps a running `cost` (USD) and `calls` count. Keys are read from the env var NAMES in config["env"];
a key is never stored, printed or logged.
"""
import json
import math
import os
import re
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple, Union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "training"), str(ROOT)]
import schema  # noqa: E402

PROMPTS = HERE / "prompts"
WORKER_DIR = r"X:\shared-tools\agents"


class JudgeError(RuntimeError):
    pass


def parse_json_obj(text: str) -> dict:
    """First JSON object in a model reply (tolerates code fences and prose around it)."""
    text = text or ""
    for m in re.finditer(r"\{", text):
        depth, i = 0, m.start()
        for j in range(i, len(text)):
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            if depth == 0:
                try:
                    obj = json.loads(text[i:j + 1])
                    if isinstance(obj, dict):
                        return obj
                except ValueError:
                    pass
                break
    return {}


def _clip(x) -> float:
    try:
        return max(0.0, min(1.0, float(x)))
    except (TypeError, ValueError):
        return 0.0


class _Base:
    def __init__(self):
        self.cost = 0.0
        self.calls = 0
        self._lock = threading.Lock()

    def _add(self, cost):
        with self._lock:
            self.calls += 1
            self.cost += float(cost or 0.0)


class FakeJudge(_Base):
    """Scripted judge for tests. decide_fn(question, options) -> (label, conf) or a list consumed in order;
    grade_fn(prompt) -> dict or a list consumed in order. All calls are recorded in .log."""

    def __init__(self, decide=None, grade=None, cost_per_call=0.0):
        super().__init__()
        self._decide, self._grade, self.cost_per_call, self.log = decide, grade, cost_per_call, []

    @staticmethod
    def _next(src, *args):
        if callable(src):
            return src(*args)
        if isinstance(src, list):
            return src.pop(0)
        return src

    def decide(self, question, options):
        self.log.append(("decide", question))
        self._add(self.cost_per_call)
        label, conf = self._next(self._decide, question, options)
        return label, conf

    def grade(self, prompt):
        self.log.append(("grade", prompt))
        self._add(self.cost_per_call)
        return self._next(self._grade, prompt)


class ClaudeJudge(_Base):
    """Claude CLI via shared claude_worker, no tools. Confidence is verbalized in the JSON reply."""

    def __init__(self, model="sonnet", budget=0.25, max_total=None, timeout=300, runner: Optional[Callable] = None):
        super().__init__()
        self.model, self.budget, self.max_total, self.timeout = model, budget, max_total, timeout
        self._runner = runner

    def _run(self, prompt):
        if self.max_total is not None and self.cost >= self.max_total:
            raise JudgeError("ClaudeJudge spend cap reached (%.2f USD)" % self.cost)
        run = self._runner
        if run is None:
            if WORKER_DIR not in sys.path:
                sys.path.append(WORKER_DIR)
            import claude_worker
            run = claude_worker.run
        out = run(prompt, cwd=str(HERE), model=self.model, effort="low", budget=self.budget, tools="",
                  timeout=self.timeout)
        self._add(out.get("cost_usd_estimate"))
        if out.get("exit") != 0:
            raise JudgeError("claude worker failed: exit=%s subtype=%s %s" % (out.get("exit"), out.get("subtype"),
                                                                              out.get("stderr_tail", "")[-200:]))
        return out.get("result", "")

    def decide(self, question, options):
        tpl = (PROMPTS / "claude_decide.md").read_text(encoding="utf-8")
        prompt = tpl.replace("{question}", question).replace("{options}", ", ".join(options))
        obj = parse_json_obj(self._run(prompt))
        ans = str(obj.get("answer", "")).strip().lower()
        label = next((o for o in options if o.lower() == ans), None)
        if label is None:
            return options[0], 0.0   # unparsable: zero confidence forces escalation
        return label, _clip(obj.get("confidence", 0.5))

    def grade(self, prompt):
        return parse_json_obj(self._run(prompt))


def _post_json(url, headers, body, timeout):
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), method="POST",
                                 headers=dict(headers, **{"Content-Type": "application/json"}))
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        # body may echo the request; show only status and a short server message, never headers
        raise JudgeError("HTTP %s from %s: %s" % (e.code, url, e.read().decode("utf-8", "replace")[:200]))
    except urllib.error.URLError as e:
        raise JudgeError("cannot reach %s: %s" % (url, e.reason))


class JevJudge(_Base):
    """TypeSafe Jev decision judge (System One API).

    CONFIRMED from docs.typesafe.ai/introduction/quickstart.md: POST https://api.typesafe.ai/v1/systemone,
    header "Authorization: Bearer <key>", body {"state", "model", "questions": {name: {"type", "instructions",
    "criteria"}}}; response {"model", "answers": {...}, "usage": {input_tokens, output_tokens}}.
    From docs.aimlapi.com (resolved build jev-1.13.0): a "choice" question needs criteria {option: description} and
    answers {"choice": key, "confidence": 0..1, "probabilities": {option: p}}; "noul" answers {"noul": p_yes}.
    UNCONFIRMED: that the direct API accepts the pinned id "jev-1.13.0" (quickstart only shows "jev-latest";
    AI/ML API and OpenRouter use "typesafe/jev-1.13"); pricing on the direct API; the "answers" wrapper key
    on the direct API (taken from the AI/ML API docs). Set model="jev-latest" if the pin is refused.
    """

    def __init__(self, key_env="JEV_API_KEY", model="jev-1.13.0", base_url="https://api.typesafe.ai",
                 usd_per_call=0.0, timeout=60):
        super().__init__()
        self.key_env, self.model, self.base_url, self.usd_per_call, self.timeout = key_env, model, base_url, usd_per_call, timeout

    def _key(self):
        k = os.environ.get(self.key_env, "")
        if not k:
            raise JudgeError("JEV key missing: set the environment variable %s" % self.key_env)
        return k

    def decide(self, question, options):
        body = {"model": self.model, "state": question, "questions": {"d": {
            "type": "choice",
            "instructions": "Answer the question at the end of the state.",
            "criteria": {o: "The answer is '%s'." % o for o in options}}}}
        resp = _post_json(self.base_url + "/v1/systemone", {"Authorization": "Bearer " + self._key()}, body, self.timeout)
        self._add(resp.get("usage", {}).get("cost", self.usd_per_call) if isinstance(resp.get("usage"), dict) else self.usd_per_call)
        ans = (resp.get("answers") or resp).get("d") or {}
        label = ans.get("choice")
        if label not in options:
            raise JudgeError("unexpected JEV response shape: %s" % json.dumps(resp)[:200])
        probs = ans.get("probabilities") or {}
        conf = ans.get("confidence", probs.get(label, 0.0))
        return label, _clip(conf)

    def grade(self, prompt):
        raise NotImplementedError("Jev is a decision-only judge; use a generative backend for V3")


class OpenAIJudge(_Base):
    """OpenAI-compatible chat endpoint (e.g. vLLM serving an open JEV student). Confidence from the logprob of the
    first answer token when the server returns logprobs; otherwise 0.5 so the item escalates."""

    def __init__(self, model, base_url_env="OPENAI_BASE_URL", key_env="OPENAI_API_KEY", timeout=120):
        super().__init__()
        self.model, self.base_url_env, self.key_env, self.timeout = model, base_url_env, key_env, timeout

    def _call(self, messages, **extra):
        base = os.environ.get(self.base_url_env, "")
        if not base:
            raise JudgeError("open judge URL missing: set the environment variable %s" % self.base_url_env)
        headers = {}
        if os.environ.get(self.key_env):
            headers["Authorization"] = "Bearer " + os.environ[self.key_env]
        resp = _post_json(base.rstrip("/") + "/chat/completions", headers,
                          dict({"model": self.model, "messages": messages, "temperature": 0}, **extra), self.timeout)
        self._add(0.0)
        return resp["choices"][0]

    def decide(self, question, options):
        msg = "%s\n\nAnswer with exactly one word from: %s." % (question, ", ".join(options))
        ch = self._call([{"role": "user", "content": msg}], max_tokens=4, logprobs=True, top_logprobs=10)
        text = (ch.get("message", {}).get("content") or "").strip().lower()
        label = next((o for o in options if text.startswith(o.lower())), None)
        if label is None:
            return options[0], 0.0
        try:
            top = ch["logprobs"]["content"][0]["top_logprobs"]
            mass = {o: 0.0 for o in options}
            for t in top:
                tok = t["token"].strip().lower()
                for o in options:
                    if tok and o.lower().startswith(tok):
                        mass[o] += math.exp(t["logprob"])
            total = sum(mass.values())
            conf = mass[label] / total if total > 0 else 0.5
        except (KeyError, IndexError, TypeError):
            conf = 0.5
        return label, _clip(conf)

    def grade(self, prompt):
        ch = self._call([{"role": "user", "content": prompt}], max_tokens=300)
        return parse_json_obj(ch.get("message", {}).get("content") or "")


def make_judge(name: str, config=None) -> "schema.Judge":
    """Map a config backend name ("jev", "claude:sonnet", "openai:<model>") to a backend instance."""
    env = (config or schema.CONFIG)["env"]
    if name == "jev":
        return JevJudge(key_env=env["jev_key"])
    kind, _, arg = name.partition(":")
    if kind == "claude" and arg:
        return ClaudeJudge(arg)
    if kind == "openai" and arg:
        return OpenAIJudge(arg, env["open_judge_url"], env["open_judge_key"])
    raise ValueError("unknown judge backend %r" % name)
