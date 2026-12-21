"""Rising-sea harness: search for new definitions by applying abstraction moves, gate them, judge them, keep survivors.

  python -I harness.py lock SPEC.json                 approve a spec: record its hash (only a human does this)
  (the catalog comes from survey.py; review catalog.next.md and copy it over catalog.md yourself)
  python -I harness.py run SPEC.json [--rounds 3] [--k 3] [--informal] [--seed N]
                                  [--gen-model sonnet] [--judge-model opus] [--budget 2]

Agents run through X:\\shared-tools\\agents\\claude_worker.py (headless claude -p, budget cap, no tools by default).
State lives in files: runs/<spec id>/round_NN/*.json and library/<spec id>.jsonl.
"""
import argparse
import hashlib
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), r"X:\shared-tools\agents"]  # python -I drops the script's own folder
import claude_worker  # noqa: E402
import lean_gate  # noqa: E402

LEAN_RULES = """## Lean rules
The "lean" field is one complete Lean 4 file (a JSON string) that:
- starts with `import Mathlib` and puts everything in `namespace RS` ... `end RS`;
- defines the candidate as a def/structure/class named exactly as "name";
- proves at least one `theorem example_1 ...` stating that a spec example is an instance (non-vacuity);
- proves at least one `theorem nonexample_1 ...` stating that something is NOT an instance (non-triviality);
- may prove `theorem known_1 ...` etc.: spec known_results restated and proved under the new definition;
- uses no sorry, admit or axiom, and none of the spec's forbidden_identifiers."""
INFORMAL_RULES = 'Informal mode: set "lean" to "".'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_spec(path):
    lock = Path(str(path) + ".sha256")
    if not lock.exists():
        sys.exit(f"spec not approved: run `harness.py lock {path}` after reviewing it")
    if lock.read_text().strip() != sha(path):
        sys.exit(f"spec {path} changed since it was locked; review it and lock again")
    return json.loads(Path(path).read_text(encoding="utf-8"))


def parse_moves(catalog_text):
    return [m.strip() for m in re.split(r"(?m)^(?=## M\d+:)", catalog_text) if m.startswith("## M")]


def extract_json(text):
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("no JSON object in reply")
    return json.loads(text[start:end + 1])


def ask(prompt, model, budget, label, run_dir):
    r = claude_worker.run(prompt, cwd=str(HERE), model=model, effort="medium", budget=budget, tools="",  # no tools: the judge cannot peek at the run files
                          timeout=1800, log=str(run_dir / f"{label}.events.txt"))
    with open(run_dir / "usage.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"label": label, "model": model, "cost": r["cost_usd_estimate"], "exit": r["exit"],
                            "seconds": r["seconds"]}) + "\n")
    if r["exit"] != 0:
        raise RuntimeError(f"{label}: worker failed ({r['subtype']}): {r['stderr_tail']}")
    return r["result"]


def library_summary(lib_path):
    if not lib_path.exists():
        return "(empty)"
    rows = [json.loads(l) for l in lib_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    return "\n".join(f"- {r['name']} (round {r['round']}, moves {', '.join(r['moves_used'])}): {r['informal']}"
                     for r in rows) or "(empty)"


def accepted(rule, scores):
    env = dict(scores, total=sum(scores.values()))
    return bool(eval(rule, {"__builtins__": {}}, env))  # rule comes from the human-locked spec


def run(a):
    spec = load_spec(a.spec)
    spec_text = json.dumps(spec, indent=2, ensure_ascii=False)
    moves = parse_moves((HERE / "catalog.md").read_text(encoding="utf-8"))
    rng = random.Random(a.seed)
    lib_path = HERE / "library" / f"{spec['id']}.jsonl"
    lib_path.parent.mkdir(exist_ok=True)
    gen_tpl = (HERE / "prompts" / "generator.md").read_text(encoding="utf-8")
    judge_tpl = (HERE / "prompts" / "judge.md").read_text(encoding="utf-8")
    start = 1 + sum(1 for _ in (HERE / "runs" / spec["id"]).glob("round_*")) if (HERE / "runs" / spec["id"]).exists() else 1

    for rnd in range(start, start + a.rounds):
        run_dir = HERE / "runs" / spec["id"] / f"round_{rnd:02d}"
        run_dir.mkdir(parents=True, exist_ok=True)
        chosen = rng.sample(moves, k=min(a.moves, len(moves)))
        print(f"round {rnd}: moves {[m.split(':')[0][3:] for m in chosen]}", flush=True)
        gen_prompt = gen_tpl.format(spec=spec_text, library=library_summary(lib_path), moves="\n\n".join(chosen),
                                    k=a.k, lean_field='""' if a.informal else '"<Lean file>"',
                                    lean_rules=INFORMAL_RULES if a.informal else LEAN_RULES)
        gen = extract_json(ask(gen_prompt, a.gen_model, a.budget, "generator", run_dir))
        (run_dir / "generator.json").write_text(json.dumps(gen, indent=2, ensure_ascii=False), encoding="utf-8")
        if gen.get("spec_objection"):
            print(f"  generator objects to the spec (not acted on): {gen['spec_objection']}")

        for c in gen.get("candidates", []):
            name = re.sub(r"\W", "", c.get("name", "")) or "Unnamed"
            if a.informal:
                gate = {"passed": None, "problems": ["informal mode: no Lean checks"]}
            else:
                gate = lean_gate.check(spec, c.get("lean", ""), name)
                if not gate["passed"]:  # one repair attempt, generator sees only the Lean problems
                    fix = ask(f"{LEAN_RULES}\n\nThis Lean file for the definition {name} failed the gate:\n"
                              f"{json.dumps(gate['problems'], ensure_ascii=False)}\n\nFile:\n{c.get('lean', '')}\n\n"
                              "Reply with ONLY the corrected Lean file. Do not change what the definition means.",
                              a.gen_model, a.budget, f"repair_{name}", run_dir)
                    c["lean"] = re.sub(r"^```\w*\n|```\s*$", "", fix.strip())
                    gate = lean_gate.check(spec, c["lean"], name)
                if not gate["passed"]:
                    verdict = {"accepted": False, "reason": "Lean gate failed"}
                    (run_dir / f"{name}.json").write_text(json.dumps({"candidate": c, "gate": gate, "verdict": verdict},
                                                                     indent=2, ensure_ascii=False), encoding="utf-8")
                    print(f"  {name}: rejected by Lean gate")
                    continue
            blind = {k: c.get(k) for k in ("name", "informal", "examples_covered", "nonexamples_excluded", "lean")}
            judge = extract_json(ask(judge_tpl.format(spec=spec_text, library=library_summary(lib_path),
                                                      candidate=json.dumps(blind, indent=2, ensure_ascii=False),
                                                      gate=json.dumps(gate, ensure_ascii=False)),
                                     a.judge_model, a.budget, f"judge_{name}", run_dir))
            scores = {k: float(judge["scores"].get(k, 0)) for k in spec["judge_criteria"]}
            ok = accepted(spec["accept_rule"], scores) and not judge.get("drift")
            (run_dir / f"{name}.json").write_text(json.dumps({"candidate": c, "gate": gate, "judge": judge,
                                                             "verdict": {"accepted": ok}},
                                                            indent=2, ensure_ascii=False), encoding="utf-8")
            known = judge.get("matches_known_concept") or ""
            print(f"  {name}: {'ACCEPTED' if ok else 'rejected'} {scores}"
                  f"{' DRIFT' if judge.get('drift') else ''}{' ~ ' + known if known else ''}")
            if ok:
                with open(lib_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"name": name, "round": rnd, "moves_used": c.get("moves_used", []),
                                        "informal": c.get("informal", ""), "lean": c.get("lean", ""),
                                        "scores": scores, "matches_known_concept": known},
                                       ensure_ascii=False) + "\n")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("lock")
    p.add_argument("spec")
    p = sub.add_parser("run")
    p.add_argument("spec")
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--k", type=int, default=3, help="candidates per round")
    p.add_argument("--moves", type=int, default=2, help="moves sampled per round")
    p.add_argument("--informal", action="store_true", help="skip Lean; the judge alone decides")
    p.add_argument("--seed", type=int)
    p.add_argument("--gen-model", default="sonnet")
    p.add_argument("--judge-model", default="opus")
    p.add_argument("--budget", type=float, default=2.0, help="USD cap per agent call")
    a = ap.parse_args()

    if a.cmd == "lock":
        Path(a.spec + ".sha256").write_text(sha(a.spec) + "\n")
        print(f"locked {a.spec}")
    else:
        run(a)


if __name__ == "__main__":
    main()
