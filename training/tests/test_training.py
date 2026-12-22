"""Tests for policy.py, train_sft.py, train_grpo.py, evaluate.py. Fakes only, no network.
Run: python -I training/tests/test_training.py"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path[:0] = [str(ROOT / "training"), str(ROOT)]
import schema  # noqa: E402
import policy as P  # noqa: E402
import train_sft  # noqa: E402
import train_grpo  # noqa: E402
import evaluate  # noqa: E402


def rec(i="r1", **kw):
    d = dict(id=i, work="w", author="a", group="g", situation="Some situation about rings and modules.",
             reference="A ring is flat when tensoring preserves injections.", examples=[], nonexamples=[])
    d.update(kw)
    return schema.Record(**d)


def prop(i, raw="<analysis>a</analysis><definition>d</definition>"):
    return schema.parse_proposal(raw, "r1", "m", i)


def verdict(i, reward, passed):
    return schema.Verdict("r1", i, reward, passed)


class Parsing(unittest.TestCase):
    def test_ok_and_broken(self):
        p = schema.parse_proposal("<analysis> x </analysis>\n<definition> A thing. </definition>", "r", "m", 0)
        self.assertTrue(p.parse_ok)
        self.assertEqual((p.analysis, p.definition), ("x", "A thing."))
        self.assertFalse(schema.parse_proposal("<analysis>x</analysis>", "r", "m", 0).parse_ok)
        self.assertFalse(schema.parse_proposal("<definition>  </definition>", "r", "m", 0).parse_ok)

    def test_prompt_has_only_situation(self):
        r = rec(forbidden_terms=["flatness"], term="flat module")
        text = P.render_prompt(r)
        self.assertIn(r.situation, text)
        self.assertNotIn(r.reference, text)
        self.assertNotIn("flat module", text)
        self.assertNotIn("{situation}", text)


class Math(unittest.TestCase):
    def test_advantages(self):
        adv = P.group_advantages([0.0, 1.0, 0.0, 1.0])
        self.assertAlmostEqual(sum(adv), 0.0)
        self.assertAlmostEqual(adv[1], 1.0, places=4)       # mean .5, std .5
        self.assertAlmostEqual(adv[0], -1.0, places=4)

    def test_zero_variance(self):
        self.assertIsNone(P.group_advantages([0.3, 0.3, 0.3, 0.3]))

    def test_pass_at_k(self):
        self.assertEqual(P.pass_at_k(4, 0, 4), 0.0)
        self.assertEqual(P.pass_at_k(4, 1, 4), 1.0)
        self.assertAlmostEqual(P.pass_at_k(4, 1, 1), 0.25)

    def test_select_best(self):
        items = [(prop(0), verdict(0, 0.9, False)), (prop(1), verdict(1, 0.7, True)), (prop(2), verdict(2, 0.8, True)),
                 (prop(3, "garbage"), verdict(3, 1.0, True))]
        best = P.select_best(items)
        self.assertEqual(best[1].sample_idx, 2)             # highest passing, parsed
        self.assertIsNone(P.select_best([(prop(0), verdict(0, 0.2, False))]))


class Outage(unittest.TestCase):
    def test_retry_refusal_and_raise(self):
        class V:
            def __init__(self, *errors):
                self.errors = list(errors)
            def verify(self, r, p):
                if self.errors:
                    raise RuntimeError(self.errors.pop(0))
                return schema.Verdict(r.id, p.sample_idx, 0.9, True)
        with mock.patch.object(P, "RETRY_WAITS", [0, 0]):
            self.assertEqual(P.score(V("usage limit", "usage limit"), rec(), prop(0)).reward, 0.9)
            for refusal in ("safeguards flagged this message", "Haiku can't help with this."):
                self.assertIn("error", P.score(V(refusal), rec(), prop(0)).stages)
            with self.assertRaises(RuntimeError):
                P.score(V("down", "down", "down"), rec(), prop(0))


class GrpoStep(unittest.TestCase):
    def test_skips_zero_variance_groups(self):
        class Pol:
            name = "p"
            def sample_full(self, prompts, n):
                return [[P.Sample("<analysis>a</analysis><definition>d%d</definition>" % i, [1, 2], [-1.0, -1.0], [5, 6, 7])
                         for i in range(n)] for _ in prompts]
        class V:   # record "same" gets equal rewards; record "vary" gets different ones
            def verify(self, r, p):
                rw = 0.5 if r.id == "same" else 0.2 * p.sample_idx
                return schema.Verdict(r.id, p.sample_idx, rw, rw > 0.3)
        class T:
            items = None
            def rl_step(self, items, lr):
                T.items = items
                return {}
        gc = {"group_size": 4, "lr": 1e-5, "length_penalty": 0.0005}
        row = train_grpo.run_step(1, [rec("same"), rec("vary")], Pol(), T(), V(), gc, workers=1)
        self.assertEqual((row["groups"], row["skipped_groups"], row["trained_samples"]), (2, 1, 4))
        self.assertAlmostEqual(sum(i[3] for i in T.items), 0.0, places=6)
        self.assertAlmostEqual(row["mean_reward"], 3.2 / 8 - 0.0005 * 2)
        self.assertAlmostEqual(row["mean_verifier_reward"], (2.0 + 1.2) / 8)


class DryRun(unittest.TestCase):
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            out = ["--dry-run", "--out-dir", d, "--limit", "5"]
            sft = train_sft.main(out)
            self.assertTrue((Path(d) / "sft.jsonl").exists())
            self.assertTrue(sft["sampler_path"].startswith("fake://"))
            self.assertGreater(sft["n_examples"], 0)
            rows = [json.loads(x) for x in (Path(d) / "sft.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertTrue(all("<definition>" in r["completion"] for r in rows))
            train_grpo.main(out)
            log = [json.loads(x) for x in (Path(d) / "grpo_log.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual([r["step"] for r in log], [1, 2, 3])
            self.assertIn("skipped_groups", log[0])
            self.assertIn("final", json.loads((Path(d) / "grpo.json").read_text(encoding="utf-8")))
            evaluate.main(out + ["--policies", "base,sft,grpo,claude:sonnet"])
            ev = json.loads((Path(d) / "eval.json").read_text(encoding="utf-8"))
            self.assertEqual(set(ev["results"]["test"]), {"base", "sft", "grpo", "claude:sonnet"})
            m = ev["results"]["test"]["base"]
            self.assertTrue(0 <= m["pass@1"] <= m["pass@4"] <= 1)
            self.assertTrue((Path(d) / "report.md").read_text(encoding="utf-8").startswith("# Evaluation report"))
            self.assertIn("<svg", (Path(d) / "reward_curve.svg").read_text(encoding="utf-8"))

    def test_policy_does_not_need_tinker(self):
        self.assertNotIn("tinker", sys.modules)


if __name__ == "__main__":
    unittest.main()
