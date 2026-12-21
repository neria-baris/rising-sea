"""Rejection-sampling SFT. Samples from the base policy, keeps the best verified sample per train record, then runs
a LoRA SFT on Tinker.

  python training/train_sft.py [--dry-run] [--limit N] [--base-model ID] [--workers 4]
Writes data/sft.jsonl and results/sft.json (dry run: results/dry-run/).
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


def canonical(p) -> str:
    return "<analysis>\n%s\n</analysis>\n<definition>\n%s\n</definition>" % (p.analysis, p.definition)


def rejection_sample(records, pol, verifier, n, workers=4):
    """-> (rows for sft.jsonl, stats). One row per record that has at least one passing sample."""
    prompts = [P.render_prompt(r) for r in records]
    outs = pol.generate(prompts, n)
    pairs = [(r, schema.parse_proposal(raw, r.id, pol.name, i)) for r, row in zip(records, outs) for i, raw in enumerate(row)]
    verdicts = P.score_all(verifier, pairs, workers)
    by_rec = {}
    for (r, p), v in zip(pairs, verdicts):
        by_rec.setdefault(r.id, []).append((p, v))
    rows = []
    for r, prompt in zip(records, prompts):
        best = P.select_best(by_rec.get(r.id, []))
        if best:
            p, v = best
            rows.append({"record_id": r.id, "author": r.author, "prompt": prompt, "completion": canonical(p),
                         "reward": v.reward, "sample_idx": p.sample_idx})
    stats = {"records": len(records), "kept": len(rows), "samples": len(pairs),
             "sample_pass_rate": sum(v.passed for v in verdicts) / max(1, len(verdicts)),
             "verifier_cost": sum(v.cost for v in verdicts)}
    return rows, stats


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="fake policy + fake verifier, no network, 5 records")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--records", default=str(ROOT / "data" / "records.jsonl"))
    ap.add_argument("--out-dir")
    ap.add_argument("--base-model", help="override config policy.base_model (or env RS_BASE_MODEL)")
    ap.add_argument("--workers", type=int, default=4, help="parallel verifier calls")
    a = ap.parse_args(argv)
    cfg = schema.CONFIG
    limit = a.limit or (5 if a.dry_run else None)
    data_dir, res_dir = P.out_dirs(a.dry_run, a.out_dir)
    base = P.resolve_base_model(cfg, a.base_model)

    records = P.load_records(a.records, "train", limit, skip_flagged=True)
    if not records:
        raise SystemExit("no train records")
    pol = P.FakePolicy("base") if a.dry_run else P.TinkerPolicy(base, name="base")
    verifier = P.make_verifier(a.dry_run)
    rows, stats = rejection_sample(records, pol, verifier, cfg["policy"]["samples_per_prompt"], a.workers)
    schema.write_jsonl(data_dir / "sft.jsonl", rows)
    print("rejection sampling: kept %(kept)d of %(records)d records, sample pass rate %(sample_pass_rate).2f" % stats)
    if not rows:
        raise SystemExit("no passing sample for any record: nothing to train on")

    sc = cfg["sft"]
    epochs = 1 if a.dry_run else sc["epochs"]
    trainer = P.make_trainer(a.dry_run, base, cfg["policy"]["lora_rank"])
    rng, losses, step = random.Random(0), [], 0
    for ep in range(epochs):
        order = rows[:]
        rng.shuffle(order)
        for i in range(0, len(order), sc["batch_size"]):
            batch = order[i:i + sc["batch_size"]]
            loss = trainer.sft_step([(b["prompt"], b["completion"]) for b in batch], sc["lr"])
            losses.append({"step": step, "epoch": ep, "loss": loss, "n": len(batch)})
            step += 1
            print("sft step %d loss/token %.4f" % (step, loss))
    ckpt = trainer.save("sft-final")
    out = {"base_model": base, "dry_run": a.dry_run, "n_examples": len(rows), "epochs": epochs, "lr": sc["lr"],
           "batch_size": sc["batch_size"], "rejection_sampling": stats, "losses": losses, **ckpt}
    res_dir.mkdir(parents=True, exist_ok=True)
    (res_dir / "sft.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("saved", ckpt["sampler_path"])
    return out


if __name__ == "__main__":
    main()
