"""Build training records from survey dossiers: one record per central definition.

  python -I training/build.py [WORK ...]      (default: every surveyed work but the OOD set)

A record holds the situation (input, with the new notion masked) and a hidden reference: the definition, examples,
non-examples and the old notion. Records whose situation leaks a forbidden term are retried once with a stronger
model and dropped if they still leak. The split is by dossier group, stratified by author, so every author has
sections in both train and test. Output: data/records.jsonl, one JSON object per line.
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(HERE)]
import survey  # noqa: E402

WORKS = sorted(d.name for d in (HERE / "corpus").iterdir()
               if (d / "dossiers").is_dir() and not d.name.startswith("arxiv_"))  # every surveyed work but the OOD set
TEST_SHARE = 0.15
TPL = (HERE / "training" / "prompts" / "record.md").read_text(encoding="utf-8")


def author(work):
    return next((a for a in ("deligne", "illusie", "weil", "giraud", "verdier", "raynaud") if work.startswith(a)), "grothendieck")


def fold(s):
    """Lowercase and strip accents, so 'Étale' and 'etale' match."""
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))


def leaks(situation, terms):
    """Forbidden terms (3+ characters) that occur in the situation as whole words, accent- and case-insensitive."""
    text = fold(situation)
    return [t for t in terms if len(t.strip()) >= 3 and re.search(r"(?<!\w)" + re.escape(fold(t.strip())) + r"(?!\w)", text)]


MIN_GROUPS = 3  # an author with fewer dossier groups is split by record, so it still has train and test records


def split_key(rec, units_by_group):
    return rec["group"] if units_by_group[rec["author"]] else rec["id"]


def split(groups_by_author, share=TEST_SHARE):
    """Deterministic test units (groups or record ids): per author, the ceil(share * n) with the smallest hash
    (at least one)."""
    test = set()
    for gs in groups_by_author.values():
        ranked = sorted(gs, key=lambda g: hashlib.sha1(g.encode()).hexdigest())
        test |= set(ranked[:max(1, math.ceil(share * len(ranked)))])
    return test


def build_one(work, group, ds, event):
    cache = HERE / "corpus" / work / "records" / f"{ds['event_id'].replace('#', '_')}.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    dossier = {k: (ds.get(k) or {}).get("answer") if isinstance(ds.get(k), dict) else ds.get(k)
               for k in ("term", "model_example", "target", "gap", "diagnosis", "payoff", "guiding_question")}
    prompt = TPL.replace("{dossier}", json.dumps(dossier, ensure_ascii=False, indent=1)).replace(
        "{definition}", f"{event.get('definition') or ''}\n(verbatim start: {event.get('quote') or ''})")
    rec, found = None, []
    for model in ("haiku", "sonnet"):  # one retry with a stronger model when the situation leaks
        p = prompt if not found else prompt + f"\n\nYour previous situation leaked these terms: {found}. Avoid them."
        rec = survey.ask(p, model, 0.5, f"record_{ds['event_id']}", work)
        found = leaks(rec.get("situation", ""), rec.get("forbidden_terms", []) + [ds.get("term", "")])
        if not found:
            break
    rec = {"id": ds["event_id"], "work": work, "author": author(work), "group": group, "page": event.get("page"),
           "term": ds.get("term"), "move": ds.get("move"), "guiding_question": ds.get("guiding_question"),
           **rec, "leak": found}
    cache.parent.mkdir(exist_ok=True)
    cache.write_text(json.dumps(rec, indent=1, ensure_ascii=False), encoding="utf-8")
    return rec


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("works", nargs="*", default=WORKS)
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    jobs = []
    for w in a.works:
        events = {e["id"]: e for e in survey.load_events(w)}
        for f in sorted((HERE / "corpus" / w / "dossiers").glob("*.json")):
            for ds in json.loads(f.read_text(encoding="utf-8")).get("dossiers", []):
                if ds.get("event_id") in events:
                    jobs.append((w, f.stem, ds, events[ds["event_id"]]))
    recs = []
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for fut in cf.as_completed([ex.submit(build_one, *j) for j in jobs]):
            try:
                recs.append(fut.result())
            except Exception as err:  # the record is retried on the next run
                print(f"FAILED: {err}", flush=True)
    kept = [r for r in recs if not r["leak"] and r.get("situation") and r.get("examples") and r.get("nonexamples")]
    for r in kept:
        r["author"] = author(r["work"])  # cached records may carry an older author label
    groups = {}
    for r in kept:
        groups.setdefault(r["author"], set()).add(r["group"])
    by_group = {a: len(gs) >= MIN_GROUPS for a, gs in groups.items()}
    units = {}
    for r in kept:
        units.setdefault(r["author"], set()).add(split_key(r, by_group))
    test = split(units)
    out = HERE / "data" / "records.jsonl"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        for r in sorted(kept, key=lambda r: r["id"]):
            fh.write(json.dumps({**r, "split": "test" if split_key(r, by_group) in test else "train"}, ensure_ascii=False) + "\n")
    stats = {}
    for r in kept:
        s = stats.setdefault(r["author"], {"train": 0, "test": 0})
        s["test" if split_key(r, by_group) in test else "train"] += 1
    print(f"{len(kept)} records kept of {len(recs)} built ({len(jobs)} dossiers); dropped for leaks: "
          f"{sum(1 for r in recs if r['leak'])}")
    print(json.dumps(stats))


if __name__ == "__main__":
    main()
