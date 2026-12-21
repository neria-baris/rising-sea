"""Verifier calibration CLI.

  python -I training/verifier/calibrate.py [--n 20] [--backend-override claude:haiku] [--escalate-override NAME]
                                      [--max-spend 5.0] [--out results/calibration.json]

Builds proposals for N train records from: the record's own reference (should pass), another record's reference,
the old notion, and an empty / circular definition (the last three should fail). Writes the JSON report and
exits 1 when a gate in config["gates"] fails.
"""
import argparse
import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "training"), str(ROOT)]
import schema  # noqa: E402

sys.path.insert(0, str(HERE.parent))
from verifier import Verifier, backends  # noqa: E402

KINDS = ["reference", "other_reference", "old_notion", "empty", "circular"]
DISTRACTORS = KINDS[1:]


def make_proposal(record, kind, other):
    if kind == "reference":
        d = record.reference
    elif kind == "other_reference":
        d = other.reference
    elif kind == "old_notion":
        d = record.old_notion
    elif kind == "empty":
        d = ""
    else:
        d = "%s is an object that is %s." % (record.term, record.term)
    raw = "<analysis>calibration</analysis><definition>%s</definition>" % d
    return schema.parse_proposal(raw, record.id, "calibration:" + kind, 0)


def gate_check(rates, gates):
    """rates: {"reference": share, "distractors": share}. Returns (ok, reasons)."""
    reasons = []
    if rates["reference"] < gates["calib_reference_pass"]:
        reasons.append("reference pass %.2f < %.2f" % (rates["reference"], gates["calib_reference_pass"]))
    if rates["distractors"] > gates["calib_distractor_pass"]:
        reasons.append("distractor pass %.2f > %.2f" % (rates["distractors"], gates["calib_distractor_pass"]))
    return not reasons, reasons


def run(records, verifier, gates):
    per = {k: {"n": 0, "passed": 0, "reward_sum": 0.0, "escalations": 0, "cost": 0.0} for k in KINDS}
    rows = []
    for i, r in enumerate(records):
        other = records[(i + 1) % len(records)]
        for kind in KINDS:
            if kind == "old_notion" and not r.old_notion:
                continue
            v = verifier.verify(r, make_proposal(r, kind, other))
            p = per[kind]
            p["n"] += 1
            p["passed"] += int(v.passed)
            p["reward_sum"] += v.reward
            p["escalations"] += v.escalations
            p["cost"] += v.cost
            rows.append({"record_id": r.id, "kind": kind, "reward": round(v.reward, 3), "passed": v.passed,
                         "v1": v.stages.get("v1", {}).get("reasons"), "v2": v.stages.get("v2", {}).get("score"),
                         "v3": v.stages.get("v3", {}).get("score"), "drift": v.stages.get("v3", {}).get("drift")})
    for p in per.values():
        p["pass_rate"] = p["passed"] / p["n"] if p["n"] else None
        p["mean_reward"] = p["reward_sum"] / p["n"] if p["n"] else None
    dn = sum(per[k]["n"] for k in DISTRACTORS)
    rates = {"reference": per["reference"]["pass_rate"] or 0.0,
             "distractors": sum(per[k]["passed"] for k in DISTRACTORS) / dn if dn else 0.0}
    ok, reasons = gate_check(rates, gates)
    return {"n_records": len(records), "per_kind": per, "rates": rates, "gates": gates, "gate_ok": ok,
            "gate_failures": reasons, "rows": rows, "cost_usd": sum(p["cost"] for p in per.values())}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--records", default=str(ROOT / "data" / "records.jsonl"))
    ap.add_argument("--backend-override", help="use this backend (e.g. claude:haiku) for V2, escalation and V3")
    ap.add_argument("--escalate-override", help="separate backend for escalation only")
    ap.add_argument("--max-spend", type=float, default=5.0, help="USD cap for Claude judges in this run")
    ap.add_argument("--out", default=str(ROOT / "results" / "calibration.json"))
    a = ap.parse_args(argv)
    cfg = copy.deepcopy(schema.CONFIG)
    judges = {}
    if a.backend_override:
        for k in ("v2_backend", "escalate_backend", "v3_backend"):
            cfg["verifier"][k] = a.backend_override
    if a.escalate_override:
        cfg["verifier"]["escalate_backend"] = a.escalate_override
    for name in {cfg["verifier"][k] for k in ("v2_backend", "escalate_backend", "v3_backend")}:
        j = backends.make_judge(name, cfg)
        if isinstance(j, backends.ClaudeJudge):
            j.max_total = a.max_spend
        judges[name] = j
    recs = [r for r in schema.read_jsonl(a.records, schema.Record) if r.split == "train"][:a.n]
    if len(recs) < 2:
        sys.exit("need at least 2 train records")
    out = run(recs, Verifier(cfg, judges), cfg["gates"])
    out["backends"] = {k: cfg["verifier"][k] for k in ("v2_backend", "escalate_backend", "v3_backend")}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("n_records", "rates", "gate_ok", "gate_failures", "cost_usd")}, indent=1))
    for k, p in out["per_kind"].items():
        print("%-16s n=%-3d pass=%s mean_reward=%s" % (k, p["n"], p["pass_rate"], p["mean_reward"]))
    return 0 if out["gate_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
