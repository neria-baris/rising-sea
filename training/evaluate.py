"""Evaluate policies {base, sft, grpo, claude:sonnet} on splits {test, ood}: mean reward, pass@1, pass@4, verifier cost.

  python training/evaluate.py [--dry-run] [--limit N] [--policies base,sft,grpo,claude:sonnet]
Default policies are base,sft,grpo: claude:sonnet costs money, so it only runs when listed. A policy whose checkpoint
file (results/sft.json, results/grpo.json) is missing is skipped and noted. Writes results/eval.json, results/report.md
and results/reward_curve.svg (dry run: results/dry-run/).
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "training"), str(ROOT)]
import schema  # noqa: E402
import policy as P  # noqa: E402


def build_policy(spec, dry_run, base_model, res_dir):
    """-> (policy or None, note). Real policies are only constructed here, so a dry run never touches the network."""
    if dry_run:
        return P.FakePolicy(spec, seed=sum(map(ord, spec))), ""
    if spec == "base":
        return P.TinkerPolicy(base_model, name="base"), ""
    if spec.startswith("claude:"):
        return P.ClaudePolicy(spec.split(":", 1)[1]), ""
    f = res_dir / (spec + ".json")
    if spec in ("sft", "grpo") and f.exists():
        ck = json.loads(f.read_text(encoding="utf-8"))
        path = (ck.get("final") or ck)["sampler_path"]
        return P.TinkerPolicy(ck.get("base_model", base_model), model_path=path, name=spec), ""
    return None, "no checkpoint file " + str(f)


def evaluate_policy(pol, records, verifier, n, workers=4):
    """-> (metrics, per_record) where per_record[i] = {"record_id", "proposals", "verdicts"}."""
    outs = pol.generate([P.render_prompt(r) for r in records], n)
    pairs = [(r, schema.parse_proposal(raw, r.id, pol.name, i)) for r, row in zip(records, outs) for i, raw in enumerate(row)]
    verdicts = P.score_all(verifier, pairs, workers)
    per, rewards, passed1, passed4 = [], [], [], []
    for j, r in enumerate(records):
        ps = [p for _, p in pairs[j * n:(j + 1) * n]]
        vs = verdicts[j * n:(j + 1) * n]
        per.append({"record_id": r.id, "proposals": ps, "verdicts": vs})
        c = sum(v.passed for v in vs)
        rewards += [v.reward for v in vs]
        passed1.append(c / n)
        passed4.append(P.pass_at_k(n, c, 4))
    m = len(records)
    metrics = {"records": m, "samples_per_record": n, "mean_reward": sum(rewards) / max(1, len(rewards)),
               "pass@1": sum(passed1) / max(1, m), "pass@4": sum(passed4) / max(1, m),
               "parse_rate": sum(p.parse_ok for rec in per for p in rec["proposals"]) / max(1, len(rewards)),
               "verifier_cost": sum(v.cost for v in verdicts), "policy_cost": float(getattr(pol, "cost", 0.0))}
    return metrics, per


def reward_curve_svg(rows) -> str:
    """Hand-written SVG line chart: mean reward and pass rate per GRPO step."""
    W, H, L, R, T, B = 640, 360, 56, 20, 30, 44
    xs = [r["step"] for r in rows] or [1]
    x0, x1 = min(xs), max(xs)
    px = lambda x: L + (W - L - R) * ((x - x0) / (x1 - x0) if x1 > x0 else 0.5)
    py = lambda y: T + (H - T - B) * (1 - max(0.0, min(1.0, y)))
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="sans-serif" font-size="12">' % (W, H, W, H),
           '<rect width="100%" height="100%" fill="white"/>',
           '<text x="%d" y="18" font-size="14">GRPO training: reward and pass rate per step</text>' % L]
    for i in range(6):
        y = i / 5
        out.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="#ddd"/><text x="%d" y="%.1f" text-anchor="end">%.1f</text>' % (L, W - R, py(y), py(y), L - 6, py(y) + 4, y))
    for x in sorted(set([x0, x1] + xs[::max(1, len(xs) // 6)])):
        out.append('<text x="%.1f" y="%d" text-anchor="middle">%d</text>' % (px(x), H - B + 16, x))
    out.append('<text x="%d" y="%d" text-anchor="middle">step</text>' % ((L + W - R) // 2, H - 8))
    for key, color, label, ly in (("mean_verifier_reward", "#1f77b4", "mean verifier reward", 24), ("pass_rate", "#d95f02", "pass rate", 42)):
        pts = " ".join("%.1f,%.1f" % (px(r["step"]), py(r.get(key, 0.0))) for r in rows)
        if pts:
            out.append('<polyline fill="none" stroke="%s" stroke-width="2" points="%s"/>' % (color, pts))
        out.append('<line x1="%d" x2="%d" y1="%d" y2="%d" stroke="%s" stroke-width="2"/><text x="%d" y="%d">%s</text>' % (W - 190, W - 170, ly, ly, color, W - 164, ly + 4, label))
    out.append('<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="#888"/>' % (L, T, W - L - R, H - T - B))
    out.append("</svg>")
    return "\n".join(out)


def _best(rec):
    i = max(range(len(rec["verdicts"])), key=lambda k: rec["verdicts"][k].reward)
    return rec["proposals"][i], rec["verdicts"][i]


def pick_examples(base, trained, records, k=3):
    """Records where the trained policy beats base the most (fallback: first records)."""
    gain = [(_best(t)[1].reward - _best(b)[1].reward, i) for i, (b, t) in enumerate(zip(base, trained))]
    idx = [i for _, i in sorted(gain, key=lambda g: -g[0])[:k]]
    return [{"record_id": records[i].id, "situation": records[i].situation, "reference": records[i].reference,
             "base": _proposal_view(*_best(base[i])), "trained": _proposal_view(*_best(trained[i]))} for i in idx]


def _proposal_view(p, v):
    return {"definition": p.definition or p.raw[:400], "analysis": p.analysis, "reward": v.reward, "passed": v.passed,
            "stages": v.stages}


def make_report(results, examples, notes, curve_exists, dry_run) -> str:
    L = ["# Evaluation report" + (" (DRY RUN, fake policies and verifier)" if dry_run else ""), ""]
    for split, pols in results.items():
        L += ["## Split: %s" % split, "", "| policy | records | mean reward | pass@1 | pass@4 | parse rate | verifier cost ($) | policy cost ($) |",
              "|---|---|---|---|---|---|---|---|"]
        for name, m in pols.items():
            L.append("| %s | %d | %.3f | %.3f | %.3f | %.2f | %.3f | %.3f |" % (
                name, m["records"], m["mean_reward"], m["pass@1"], m["pass@4"], m["parse_rate"], m["verifier_cost"], m["policy_cost"]))
        L.append("")
    if notes:
        L += ["Skipped: " + "; ".join(notes), ""]
    if curve_exists:
        L += ["## GRPO reward curve", "", "![reward curve](reward_curve.svg)", ""]
    for split, exs in examples.items():
        for e in exs:
            L += ["### Example (%s): %s" % (split, e["record_id"]), "", "**Situation.** " + e["situation"], "",
                  "**Reference.** " + e["reference"], ""]
            for key, title in (("base", "Base proposal"), ("trained", "Trained proposal")):
                x = e[key]
                L += ["**%s** (reward %.2f, %s)" % (title, x["reward"], "pass" if x["passed"] else "fail"), "",
                      "> " + x["definition"].replace("\n", "\n> "), "", "Verdict stages: `%s`" % json.dumps(x["stages"], ensure_ascii=False)[:600], ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="fake policies + fake verifier, no network, 5 records per split")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--policies", default="base,sft,grpo")
    ap.add_argument("--records", default=str(ROOT / "data" / "records.jsonl"))
    ap.add_argument("--ood", default=str(ROOT / "data" / "ood.jsonl"))
    ap.add_argument("--out-dir")
    ap.add_argument("--base-model")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    cfg = schema.CONFIG
    limit = a.limit or (5 if a.dry_run else None)
    _, res_dir = P.out_dirs(a.dry_run, a.out_dir)
    base = P.resolve_base_model(cfg, a.base_model)
    n = cfg["policy"]["samples_per_prompt"]
    verifier = P.make_verifier(a.dry_run)

    splits = {"test": P.load_records(a.records, "test", limit)}
    if Path(a.ood).exists():
        splits["ood"] = P.load_records(a.ood, None, limit)
    pols, notes = {}, []
    for spec in [s.strip() for s in a.policies.split(",") if s.strip()]:
        pol, note = build_policy(spec, a.dry_run, base, res_dir)
        if pol is None:
            notes.append("%s (%s)" % (spec, note))
        else:
            pols[spec] = pol

    results, per_all, examples = {}, {}, {}
    for split, recs in splits.items():
        results[split], per_all[split] = {}, {}
        for name, pol in pols.items():
            results[split][name], per_all[split][name] = evaluate_policy(pol, recs, verifier, n, a.workers)
            print("%s/%s: reward %.3f pass@1 %.3f pass@4 %.3f" % (split, name, results[split][name]["mean_reward"],
                                                                  results[split][name]["pass@1"], results[split][name]["pass@4"]))
        trained = next((t for t in ("grpo", "sft") if t in pols), None)
        if "base" in pols and trained:
            examples[split] = pick_examples(per_all[split]["base"], per_all[split][trained], recs)

    res_dir.mkdir(parents=True, exist_ok=True)
    log = res_dir / "grpo_log.jsonl"
    rows = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x.strip()] if log.exists() else []
    if rows:
        (res_dir / "reward_curve.svg").write_text(reward_curve_svg(rows), encoding="utf-8")
    (res_dir / "eval.json").write_text(json.dumps({"dry_run": a.dry_run, "base_model": base, "results": results,
                                                   "skipped": notes, "examples": examples}, indent=1, ensure_ascii=False), encoding="utf-8")
    (res_dir / "report.md").write_text(make_report(results, examples, notes, bool(rows), a.dry_run), encoding="utf-8")
    print("wrote", res_dir / "report.md")


if __name__ == "__main__":
    main()
