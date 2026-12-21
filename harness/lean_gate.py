"""Hard checks on one candidate definition written in Lean 4 + Mathlib.

Checks: no forbidden identifiers, no sorry/admit/axiom, the file compiles, the required declarations exist
(the definition itself, >= 1 example_*, >= 1 nonexample_*), and every theorem uses only allowed axioms.
Also reports how many known_* results were re-proved under the definition and their total proof length
(a rough compression signal for the judge).

  python -I lean_gate.py SPEC.json CANDIDATE.lean NAME [--lean-dir RisingSea]
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DECL = re.compile(r"^\s*(?:noncomputable\s+)?(theorem|lemma|def|structure|class|abbrev|instance)\s+([^\s:(\[{]+)", re.M)


def lean_available(lean_dir):
    lake_file = (Path(lean_dir) / "lakefile.lean").exists() or (Path(lean_dir) / "lakefile.toml").exists()
    return shutil.which("lake") is not None and lake_file


def static_checks(spec, code, name):
    problems = []
    for ident in spec.get("forbidden_identifiers", []):
        if re.search(r"(?<![\w.])" + re.escape(ident) + r"(?![\w])", code):
            problems.append(f"forbidden identifier: {ident}")
    for bad in ("sorry", "admit"):
        if re.search(r"\b" + bad + r"\b", code):
            problems.append(f"contains {bad}")
    if re.search(r"^\s*axiom\s", code, re.M):
        problems.append("declares an axiom")
    decls = DECL.findall(code)
    names = [n.split(".")[-1] for _, n in decls]
    if name not in names:
        problems.append(f"no declaration named {name}")
    if not any(n.startswith("example_") for n in names):
        problems.append("no example_* theorem (non-vacuity)")
    if not any(n.startswith("nonexample_") for n in names):
        problems.append("no nonexample_* theorem (non-triviality)")
    return problems, decls


def known_stats(code):
    """Count known_* theorems and the length of their proofs (text after ':=' up to the next declaration)."""
    count, length = 0, 0
    for m in re.finditer(r"^\s*(?:theorem|lemma)\s+(\S*known_\S*)(.*?)(?=^\s*(?:theorem|lemma|def|structure|class|abbrev|instance|end|namespace)\s|\Z)",
                         code, re.M | re.S):
        body = m.group(2)
        proof = body.split(":=", 1)[1] if ":=" in body else body
        count += 1
        length += len(re.sub(r"\s+", " ", proof).strip())
    return {"known_proved": count, "known_proof_chars": length}


def check(spec, code, name, lean_dir=HERE / "RisingSea", timeout=900):
    problems, decls = static_checks(spec, code, name)
    result = {"name": name, "passed": False, "problems": problems, **known_stats(code)}
    if problems:
        return result
    if not lean_available(lean_dir):
        result["problems"] = ["Lean/Mathlib project not set up (see README); run with --informal or install it"]
        return result
    theorems = [n for kind, n in decls if kind in ("theorem", "lemma")]
    ns = re.findall(r"^\s*namespace\s+(\S+)", code, re.M)
    prefix = (ns[0] + ".") if ns else ""
    # fully qualified names, so the probes work whether or not the namespace was closed
    probe = code.rstrip() + "\n\n" + "\n".join(f"#print axioms {prefix}{t}" for t in theorems) + "\n"
    path = Path(lean_dir) / "Candidates" / f"{name}.lean"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(probe, encoding="utf-8")
    try:
        p = subprocess.run(["lake", "env", "lean", str(path.relative_to(lean_dir))], cwd=lean_dir,
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        out = (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        result["problems"] = [f"Lean timed out after {timeout}s"]
        return result
    errors = [l for l in out.splitlines() if ": error" in l or l.startswith("error")]
    if p.returncode != 0 or errors:
        result["problems"] = ["Lean errors:\n" + "\n".join(out.splitlines()[:60])]
        return result
    allowed = set(spec.get("allowed_axioms", []))
    for m in re.finditer(r"'([^']+)' depends on axioms: \[([^\]]*)\]", out):
        used = {a.strip() for a in m.group(2).split(",") if a.strip()}
        if used - allowed:
            result["problems"].append(f"{m.group(1)} uses disallowed axioms: {sorted(used - allowed)}")
    result["passed"] = not result["problems"]
    return result


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("candidate")
    ap.add_argument("name")
    ap.add_argument("--lean-dir", default=str(HERE / "RisingSea"))
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    r = check(spec, Path(a.candidate).read_text(encoding="utf-8"), a.name, Path(a.lean_dir))
    print(json.dumps(r, indent=2, ensure_ascii=False))
    sys.exit(0 if r["passed"] else 1)
