"""GRPO on Tinker with the verifier as the reward. Starts from the SFT checkpoint when results/sft.json exists.

  python training/train_grpo.py [--dry-run] [--limit N] [--steps N] [--init-state tinker://...] [--no-sft]
Each step: sample group_size completions for batch_prompts train records, reward = verifier reward -
length_penalty * completion tokens, advantage = (r - group mean) / (group std + eps), groups whose verifier rewards
are all equal are skipped (no signal), then one importance_sampling train step.
Writes results/grpo_log.jsonl (one line per step) and results/grpo.json (checkpoint ids).
"""
import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "training"), str(ROOT)]
import schema  # noqa: E402
import policy as P  # noqa: E402


def run_step(step, batch, pol, trainer, verifier, gc, workers=4):
    """One GRPO step on a list of records. Returns the log row."""
    G = gc["group_size"]
    prompts = [P.render_prompt(r) for r in batch]
    groups = pol.sample_full(prompts, G)
    pairs = [(r, schema.parse_proposal(s.text, r.id, pol.name, i)) for r, g in zip(batch, groups) for i, s in enumerate(g)]
    verdicts = P.score_all(verifier, pairs, workers)
    items, skipped, rewards, vrewards, passes, ntok = [], 0, [], [], [], []
    for j, g in enumerate(groups):
        vs = verdicts[j * G:(j + 1) * G]
        vr = [v.reward for v in vs]
        rw = [v.reward - gc["length_penalty"] * len(s.tokens) for v, s in zip(vs, g)]
        rewards += rw
        vrewards += vr
        passes += [v.passed for v in vs]
        ntok += [len(s.tokens) for s in g]
        adv = None if max(vr) - min(vr) < 1e-9 else P.group_advantages(rw)
        if adv is None:
            skipped += 1
            continue
        for s, a in zip(g, adv):
            if s.tokens and len(s.logprobs) == len(s.tokens):
                items.append((s.prompt_tokens, s.tokens, s.logprobs, a))
    metrics = trainer.rl_step(items, gc["lr"]) if items else {}
    n = max(1, len(rewards))
    return {"step": step, "mean_reward": sum(rewards) / n, "mean_verifier_reward": sum(vrewards) / n,
            "pass_rate": sum(passes) / n, "groups": len(groups), "skipped_groups": skipped,
            "trained_samples": len(items), "mean_tokens": sum(ntok) / n,
            "verifier_cost": sum(v.cost for v in verdicts), "train_step_done": bool(items),
            "train_metrics": {k: v for k, v in metrics.items() if isinstance(v, (int, float))}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="fake policy + fake verifier, no network, 5 records, 3 steps")
    ap.add_argument("--limit", type=int, help="use only the first N train records")
    ap.add_argument("--steps", type=int)
    ap.add_argument("--records", default=str(ROOT / "data" / "records.jsonl"))
    ap.add_argument("--out-dir")
    ap.add_argument("--base-model")
    ap.add_argument("--init-state", help="tinker:// state checkpoint to start from (default: results/sft.json)")
    ap.add_argument("--no-sft", action="store_true", help="start from the base model, ignoring results/sft.json")
    ap.add_argument("--save-every", type=int, default=20)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    cfg = schema.CONFIG
    gc = cfg["grpo"]
    limit = a.limit or (5 if a.dry_run else None)
    steps = a.steps or (3 if a.dry_run else gc["steps"])
    _, res_dir = P.out_dirs(a.dry_run, a.out_dir)
    base = P.resolve_base_model(cfg, a.base_model)
    records = P.load_records(a.records, "train", limit, skip_flagged=True)
    if not records:
        raise SystemExit("no train records")

    init = a.init_state
    if not init and not a.no_sft and (res_dir / "sft.json").exists():
        init = json.loads((res_dir / "sft.json").read_text(encoding="utf-8")).get("state_path")
    print("start from:", init or "base model")
    trainer = P.make_trainer(a.dry_run, base, cfg["policy"]["lora_rank"], init)
    verifier = P.make_verifier(a.dry_run)

    res_dir.mkdir(parents=True, exist_ok=True)
    log_path, rng, order, pos, ckpts = res_dir / "grpo_log.jsonl", random.Random(0), [], 0, []
    log_path.write_text("", encoding="utf-8")

    def save(name, step):
        c = trainer.save(name)
        ckpts.append({"step": step, **c})
        (res_dir / "grpo.json").write_text(json.dumps({"base_model": base, "dry_run": a.dry_run, "init_state": init,
                                                       "final": ckpts[-1], "checkpoints": ckpts}, indent=1), encoding="utf-8")

    for step in range(1, steps + 1):
        batch = []
        while len(batch) < min(gc["batch_prompts"], len(records)):
            if pos >= len(order):
                order, pos = records[:], 0
                rng.shuffle(order)
            batch.append(order[pos])
            pos += 1
        row = run_step(step, batch, trainer.sampling_policy(), trainer, verifier, gc, a.workers)
        with open(log_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
        print("step %d reward %.3f pass %.2f skipped %d/%d" % (step, row["mean_reward"], row["pass_rate"],
                                                               row["skipped_groups"], row["groups"]))
        if step % a.save_every == 0 and step != steps:
            save("grpo-step%d" % step, step)
    save("grpo-final", steps)
    print("saved", ckpts[-1]["sampler_path"])


if __name__ == "__main__":
    main()
