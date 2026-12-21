"""Cascade verifier: V1 code checks, V2 decision judge with escalation (JEV pattern), V3 role judge.

  Verifier(config=schema.CONFIG, judges=None).verify(record, proposal) -> schema.Verdict

`judges` maps backend names ("jev", "claude:sonnet", ...) to Judge objects; names not given are built by
backends.make_judge. Stops at the first failing stage; reward in 0..1.
"""
import difflib
import hashlib
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, List

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "training"), str(ROOT)]
import build  # noqa: E402
import schema  # noqa: E402

try:
    from . import backends
except ImportError:  # run as a plain module
    sys.path.insert(0, str(HERE))
    import backends

PROMPTS = HERE / "prompts"
YES_NO = ["yes", "no"]
V1_DEFAULTS = {"min_chars": 40, "max_chars": 3000, "old_notion_ratio": 0.85, "min_new_words": 8,
               "check_forbidden": False, "v3_min_v2": 0.5, "workers": 4}


def _read(name):
    return (PROMPTS / name).read_text(encoding="utf-8")


def prompt_hash(name="v3_role.md"):
    return hashlib.sha256((PROMPTS / name).read_bytes()).hexdigest()


def _words(s):
    return re.findall(r"\w+", build.fold(s))


def term_forms(term):
    """'homomorphisme formellement lisse (algebre formellement lisse sur A)' -> the name and each variant."""
    parts = re.split(r"[()\[\],;]", term or "")
    return [p.strip() for p in parts + [term or ""] if len(p.strip()) >= 3]


def v1_check(record, proposal, cfg) -> dict:
    """Pure code checks. Returns {"ok": bool, "reasons": [...]}."""
    reasons = []
    d = proposal.definition or ""
    if not proposal.parse_ok or not d.strip():
        return {"ok": False, "reasons": ["parse_failed_or_empty"]}
    if cfg["check_forbidden"]:
        hits = build.leaks(d, list(record.forbidden_terms) + [record.term])
        if hits:
            reasons.append("forbidden_terms:" + ",".join(hits))
    if len(d) < cfg["min_chars"]:
        reasons.append("too_short")
    if len(d) > cfg["max_chars"]:
        reasons.append("too_long")
    if record.old_notion:
        ratio = difflib.SequenceMatcher(None, build.fold(d), build.fold(record.old_notion)).ratio()
        if ratio >= cfg["old_notion_ratio"]:
            reasons.append("restates_old_notion:%.2f" % ratio)
    # circular or empty: after removing the term's own name, almost nothing is left
    rest = build.fold(d)
    for f in sorted(term_forms(record.term), key=len, reverse=True):
        rest = rest.replace(build.fold(f), " ")
    if len(_words(rest)) < cfg["min_new_words"]:
        reasons.append("circular_or_empty")
    return {"ok": not reasons, "reasons": reasons}


class Verifier:
    def __init__(self, config=None, judges=None):
        self.config = config or schema.CONFIG
        vc = self.config["verifier"]
        self.vc = vc
        self.cfg = dict(V1_DEFAULTS, **vc.get("v1", {}))
        self._given = dict(judges or {})
        self._built = {}

    def judge(self, name):
        if name in self._given:
            return self._given[name]
        if name not in self._built:
            self._built[name] = backends.make_judge(name, self.config)
        return self._built[name]

    def _cost(self):
        names = {self.vc["v2_backend"], self.vc["escalate_backend"], self.vc["v3_backend"]}
        return sum(getattr(self.judge(n), "cost", 0.0) for n in names)

    def _v2_item(self, definition, obj, expected):
        q = _read("v2_decide.md").replace("{definition}", definition).replace("{object}", obj)
        label, conf = self.judge(self.vc["v2_backend"]).decide(q, YES_NO)
        item = {"expected": expected, "label": label, "confidence": round(conf, 3), "escalated": False}
        if conf < self.vc["v2_confidence"]:
            label, conf2 = self.judge(self.vc["escalate_backend"]).decide(q, YES_NO)
            item.update(escalated=True, first_label=item["label"], label=label, escalated_confidence=round(conf2, 3))
        item["correct"] = item["label"] == expected
        return item

    def _v2_batched(self, definition, jobs):
        """First pass on the decision judge item by item; all low-confidence items then go to the escalation
        judge in one grading call (one call per proposal instead of one per item)."""
        def first(j):
            q = _read("v2_decide.md").replace("{definition}", definition).replace("{object}", j[0])
            label, conf = self.judge(self.vc["v2_backend"]).decide(q, YES_NO)
            return {"expected": j[1], "label": label, "confidence": round(conf, 3), "escalated": False}
        with ThreadPoolExecutor(max_workers=max(1, self.cfg["workers"])) as ex:
            items = list(ex.map(first, jobs))
        unsure = [k for k, it in enumerate(items) if it["confidence"] < self.vc["v2_confidence"]]
        if unsure:
            listing = "\n".join(f"{n}. {jobs[k][0]}" for n, k in enumerate(unsure))
            g = self.judge(self.vc["escalate_backend"]).grade(
                _read("v2_batch.md").replace("{definition}", definition).replace("{objects}", listing))
            answers = {a.get("i"): a for a in (g.get("items") or []) if isinstance(a, dict)} if isinstance(g, dict) else {}
            for n, k in enumerate(unsure):
                a = answers.get(n)
                if a is not None and isinstance(a.get("satisfies"), bool):
                    it = items[k]
                    it.update(escalated=True, first_label=it["label"], label="yes" if a["satisfies"] else "no",
                              escalated_confidence=round(backends._clip(a.get("confidence", 0.5)), 3))
        for it in items:
            it["correct"] = it["label"] == it["expected"]
        return items

    def verify(self, record, proposal):
        v = schema.Verdict(record.id, proposal.sample_idx, 0.0, False)
        c0 = self._cost()
        v1 = v1_check(record, proposal, self.cfg)
        v.stages["v1"] = v1
        if not v1["ok"]:
            return v
        d = proposal.definition
        # V2
        jobs = [(o, "yes") for o in record.examples] + [(o, "no") for o in record.nonexamples]
        if self.vc.get("escalate_batch"):
            items = self._v2_batched(d, jobs)
        else:
            with ThreadPoolExecutor(max_workers=max(1, self.cfg["workers"])) as ex:
                items = list(ex.map(lambda j: self._v2_item(d, j[0], j[1]), jobs))
        v2 = sum(i["correct"] for i in items) / len(items) if items else 0.0
        v.escalations = sum(i["escalated"] for i in items)
        v.stages["v2"] = {"score": v2, "n": len(items), "escalations": v.escalations, "items": items}
        # V3 sees only situation, reference and the definition (never the analysis)
        v3 = None
        drift = False
        if v2 >= self.cfg["v3_min_v2"]:
            prompt = (_read("v3_role.md").replace("{situation}", record.situation)
                      .replace("{reference}", record.reference).replace("{definition}", d))
            g = self.judge(self.vc["v3_backend"]).grade(prompt)
            ok = isinstance(g, dict) and "closes_gap" in g and "same_role_as_reference" in g
            cg, sr = (backends._clip(g.get("closes_gap")), backends._clip(g.get("same_role_as_reference"))) if ok else (0.0, 0.0)
            drift = bool(g.get("drift")) if ok else False
            v3 = (cg + sr) / 2
            v.stages["v3"] = {"score": v3, "closes_gap": cg, "same_role_as_reference": sr, "drift": drift,
                              "parsed": ok, "prompt_sha256": prompt_hash("v3_role.md")}
        else:
            v.stages["v3"] = {"skipped": "v2<%s" % self.cfg["v3_min_v2"], "prompt_sha256": prompt_hash("v3_role.md")}
        w = self.vc["weights"]
        v.reward = 0.0 if drift else min(1.0, max(0.0, w["v2"] * v2 + w["v3"] * (v3 or 0.0)))
        v.passed = v.reward >= self.vc["pass_threshold"]
        v.cost = self._cost() - c0
        v.stages["cost"] = v.cost
        return v
