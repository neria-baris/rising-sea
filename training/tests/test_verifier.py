"""Verifier tests: fake backends, no network. Run: python -I training/tests/test_verifier.py"""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "training"), str(ROOT)]
import schema  # noqa: E402
from verifier import Verifier, backends  # noqa: E402
from verifier import calibrate  # noqa: E402

REF = ("A local homomorphism is good if there exists a finite free base change after which every component "
       "becomes a standard model algebra over the new base.")
REC = schema.Record(
    id="r#1", work="w", author="a", group="g", situation="Some situation about local rings.", reference=REF,
    examples=["E1", "E2"], nonexamples=["N1", "N2"], forbidden_terms=["lisse", "smooth"],
    old_notion="Smoothness of a map that is a localization of a finitely generated algebra.", term="formally smooth")


def prop(definition, ok=True):
    return schema.Proposal("r#1", "m", 0, "raw", "my long analysis", definition, ok)


def cfg(**over):
    c = copy.deepcopy(schema.CONFIG)
    c["verifier"].update({"v2_backend": "a", "escalate_backend": "b", "v3_backend": "c",
                          "v2_confidence": 0.8, "weights": {"v2": 0.5, "v3": 0.5}, "pass_threshold": 0.6,
                          "escalate_batch": False})
    c["verifier"].update(over)
    return c


def oracle(conf=0.95, wrong=()):
    """Fake decide: answers by the object name (E* -> yes, N* -> no), flipping the names in `wrong`."""
    def f(q, options):
        obj = q.split("<object>")[1].split("</object>")[0].strip()
        ans = "yes" if obj.startswith("E") else "no"
        if obj in wrong:
            ans = "no" if ans == "yes" else "yes"
        return ans, conf
    return f


GOOD = {"closes_gap": 1.0, "same_role_as_reference": 0.8, "drift": False}


def make(decide_a=None, decide_b=None, grade=None):
    a = backends.FakeJudge(decide=decide_a or oracle(), cost_per_call=0.01)
    b = backends.FakeJudge(decide=decide_b or oracle(), cost_per_call=0.1)
    c = backends.FakeJudge(grade=GOOD if grade is None else grade, cost_per_call=0.05)
    return Verifier(cfg(), {"a": a, "b": b, "c": c}), a, b, c


class V1Test(unittest.TestCase):
    def test_parse_failure(self):
        v, a, _, _ = make()
        r = v.verify(REC, prop("", ok=False))
        self.assertEqual((r.reward, r.passed), (0.0, False))
        self.assertEqual(a.calls, 0)

    def test_forbidden_term_when_enabled(self):
        c = cfg()
        c["verifier"]["v1"] = {"check_forbidden": True}
        a, b, cj = backends.FakeJudge(decide=oracle()), backends.FakeJudge(decide=oracle()), backends.FakeJudge(grade=GOOD)
        r = Verifier(c, {"a": a, "b": b, "c": cj}).verify(REC, prop(REF + " This is the smooth case."))
        self.assertEqual(r.reward, 0.0)
        self.assertTrue(r.stages["v1"]["reasons"][0].startswith("forbidden_terms"))
        self.assertEqual(a.calls, 0)

    def test_length_bounds(self):
        v, a, _, _ = make()
        self.assertIn("too_short", v.verify(REC, prop("short thing")).stages["v1"]["reasons"])
        self.assertIn("too_long", v.verify(REC, prop("word " * 1000)).stages["v1"]["reasons"])
        self.assertEqual(a.calls, 0)

    def test_old_notion_restated_even_with_accents_and_case(self):
        v, a, _, _ = make()
        r = v.verify(REC, prop(REC.old_notion.upper().replace("E", "é")))
        self.assertTrue(any(x.startswith("restates_old_notion") for x in r.stages["v1"]["reasons"]))
        self.assertEqual(a.calls, 0)

    def test_circular(self):
        v, a, _, _ = make()
        r = v.verify(REC, prop("Formally smooth is formally smooth, a formally smooth object. Formally smooth."))
        self.assertIn("circular_or_empty", r.stages["v1"]["reasons"])
        self.assertEqual(a.calls, 0)


class CascadeTest(unittest.TestCase):
    def test_reward_math_and_pass(self):
        v, a, b, c = make()
        r = v.verify(REC, prop(REF))
        self.assertAlmostEqual(r.stages["v2"]["score"], 1.0)
        self.assertAlmostEqual(r.stages["v3"]["score"], 0.9)
        self.assertAlmostEqual(r.reward, 0.5 * 1.0 + 0.5 * 0.9)
        self.assertTrue(r.passed)
        self.assertEqual(r.escalations, 0)
        self.assertEqual(b.calls, 0)
        self.assertAlmostEqual(r.cost, 4 * 0.01 + 0.05)
        self.assertEqual(len(r.stages["v3"]["prompt_sha256"]), 64)

    def test_partial_v2(self):
        v, *_ = make(decide_a=oracle(wrong=("N2",)))
        r = v.verify(REC, prop(REF))
        self.assertAlmostEqual(r.stages["v2"]["score"], 0.75)
        self.assertAlmostEqual(r.reward, 0.5 * 0.75 + 0.5 * 0.9)

    def test_escalation_on_low_confidence(self):
        # primary is unsure and wrong on everything; the escalation backend is right and final
        v, a, b, c = make(decide_a=lambda q, o: ("no" if "<object>\nE" in q else "yes", 0.5))
        r = v.verify(REC, prop(REF))
        self.assertEqual(r.escalations, 4)
        self.assertEqual(b.calls, 4)
        self.assertAlmostEqual(r.stages["v2"]["score"], 1.0)
        self.assertTrue(all(i["escalated"] and i["first_label"] != i["label"] for i in r.stages["v2"]["items"]))
        self.assertAlmostEqual(r.cost, 4 * 0.01 + 4 * 0.1 + 0.05)

    def test_batched_escalation_is_one_call(self):
        def batch(prompt):  # answers every listed object by its name, like oracle()
            lines = prompt.split("OBJECTS:")[1].split("Reply")[0].strip().splitlines()
            return {"items": [{"i": int(l.split(".")[0]), "satisfies": l.split(". ", 1)[1].startswith("E"),
                               "confidence": 0.9} for l in lines if l.strip()]}
        a = backends.FakeJudge(decide=lambda q, o: ("no" if "<object>\nE" in q else "yes", 0.5), cost_per_call=0.01)
        b = backends.FakeJudge(grade=batch, cost_per_call=0.1)
        c = backends.FakeJudge(grade=GOOD, cost_per_call=0.05)
        v = Verifier(cfg(escalate_batch=True), {"a": a, "b": b, "c": c})
        r = v.verify(REC, prop(REF))
        self.assertEqual((r.escalations, b.calls), (4, 1))
        self.assertAlmostEqual(r.stages["v2"]["score"], 1.0)

    def test_confident_wrong_is_not_escalated(self):
        v, a, b, c = make(decide_a=lambda q, o: ("no", 0.99))
        r = v.verify(REC, prop(REF))
        self.assertEqual((r.escalations, b.calls), (0, 0))
        self.assertAlmostEqual(r.stages["v2"]["score"], 0.5)

    def test_early_stop_v3_skipped_when_v2_low(self):
        v, a, b, c = make(decide_a=lambda q, o: ("no" if "<object>\nE" in q else "yes", 0.99))
        r = v.verify(REC, prop(REF))
        self.assertEqual(r.stages["v2"]["score"], 0.0)
        self.assertIn("skipped", r.stages["v3"])
        self.assertEqual(c.calls, 0)
        self.assertFalse(r.passed)
        self.assertEqual(r.reward, 0.0)

    def test_v3_never_sees_analysis(self):
        v, a, b, c = make()
        v.verify(REC, prop(REF))
        prompt = c.log[0][1]
        self.assertNotIn("my long analysis", prompt)
        self.assertIn(REC.situation, prompt)
        self.assertIn(REF, prompt)

    def test_drift_zeroes_reward(self):
        v, *_ = make(grade={"closes_gap": 1, "same_role_as_reference": 1, "drift": True})
        r = v.verify(REC, prop(REF))
        self.assertEqual(r.reward, 0.0)
        self.assertFalse(r.passed)
        self.assertTrue(r.stages["v3"]["drift"])

    def test_unparsable_v3_scores_zero(self):
        v, *_ = make(grade={})
        r = v.verify(REC, prop(REF))
        self.assertFalse(r.stages["v3"]["parsed"])
        self.assertAlmostEqual(r.reward, 0.5)
        self.assertFalse(r.passed)


class ParseTest(unittest.TestCase):
    def test_parse_json_obj(self):
        self.assertEqual(backends.parse_json_obj('x ```json\n{"a": {"b": 1}}\n``` y'), {"a": {"b": 1}})
        self.assertEqual(backends.parse_json_obj("nothing"), {})

    def test_claude_judge_decide_with_fake_runner(self):
        calls = []

        def runner(prompt, **kw):
            calls.append(kw)
            return {"exit": 0, "result": '{"answer": "Yes", "confidence": 0.9}', "cost_usd_estimate": 0.02}
        j = backends.ClaudeJudge("haiku", runner=runner)
        self.assertEqual(j.decide("q?", ["yes", "no"]), ("yes", 0.9))
        self.assertEqual(calls[0]["tools"], "")
        self.assertAlmostEqual(j.cost, 0.02)

    def test_jev_requires_key(self):
        import os
        os.environ.pop("JEV_API_KEY_TEST_MISSING", None)
        with self.assertRaises(backends.JudgeError):
            backends.JevJudge(key_env="JEV_API_KEY_TEST_MISSING").decide("q", ["yes", "no"])


class CalibrationTest(unittest.TestCase):
    def test_gate_logic(self):
        g = {"calib_reference_pass": 0.85, "calib_distractor_pass": 0.15}
        self.assertEqual(calibrate.gate_check({"reference": 0.9, "distractors": 0.1}, g)[0], True)
        ok, why = calibrate.gate_check({"reference": 0.8, "distractors": 0.1}, g)
        self.assertFalse(ok)
        self.assertEqual(len(why), 1)
        self.assertEqual(len(calibrate.gate_check({"reference": 0.5, "distractors": 0.5}, g)[1]), 2)

    def test_run_with_fakes(self):
        r2 = copy.copy(REC)
        r2.id, r2.reference, r2.old_notion = "r#2", "A totally different standard model definition applying to many other things here.", "Something else entirely about a different old notion."
        r2.examples, r2.nonexamples = ["E1"], ["N1"]

        def decide(q, options):  # correct only when the definition is REF; all wrong otherwise
            is_e = q.split("<object>")[1].split("</object>")[0].strip().startswith("E")
            right = REF in q
            return ("yes" if is_e == right else "no"), 0.95
        v = Verifier(cfg(), {"a": backends.FakeJudge(decide=decide), "b": backends.FakeJudge(decide=decide),
                             "c": backends.FakeJudge(grade=GOOD)})
        out = calibrate.run([REC, r2], v, schema.CONFIG["gates"])
        self.assertEqual(out["per_kind"]["reference"]["pass_rate"], 0.5)  # only REC's own reference is REF
        self.assertEqual(out["per_kind"]["other_reference"]["passed"], 1)  # r2 is handed REF as the other record's
        self.assertEqual(out["per_kind"]["empty"]["passed"], 0)
        self.assertEqual(out["per_kind"]["circular"]["passed"], 0)
        self.assertEqual(out["per_kind"]["old_notion"]["passed"], 0)
        self.assertFalse(out["gate_ok"])


if __name__ == "__main__":
    unittest.main()
