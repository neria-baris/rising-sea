"""Survey pipeline: read primary texts of Grothendieck's school and reverse-engineer how new definitions were made.

  python -I survey.py prep WORK TEXT.txt [...]    normalize accents, drop running heads, split into units
  python -I survey.py extract WORK [--only UNIT_PREFIX] [--jobs 4]   stage A (haiku): definition events per unit
  python -I survey.py period WORK                 stage A1 (opus): knowledge brief: period, bibliography, later lenses
  python -I survey.py dossier WORK [--jobs 3]     stage A2 (sonnet): context dossier per exposé for its central definitions
  python -I survey.py moves WORK                  stage B (sonnet): reverse-engineer triggers and moves from dossiers
  python -I survey.py critic WORK                 stage C (sonnet, fresh): is each move supported by the passages?
  python -I survey.py merge WORK [WORK ...]       stage D (opus): catalog.next.md from supported moves
  python -I survey.py cost WORK                   total cost so far

Files: corpus/<WORK>/units/*.txt, events/*.json, moves.json, critic.json, usage.jsonl.
Quotes are checked against the source text by code (stage A), not by a model.
"""
import argparse
import concurrent.futures as cf
import json
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), r"X:\shared-tools\agents"]
import claude_worker  # noqa: E402
from harness.harness import extract_json  # noqa: E402

MARKS = {"´": "\u0301", "`": "\u0300", "ˆ": "\u0302", "¨": "\u0308", "¸": "\u0327"}
UNIT_PAGES = 8


def normalize(text):
    for m, comb in MARKS.items():
        text = re.sub(r"([A-Z])" + re.escape(m), lambda x: x.group(1) + comb, text)  # E´ (capitals: mark after)
        text = re.sub(re.escape(m) + r"\s?([a-zı])", lambda x: x.group(1).replace("ı", "i") + comb, text)  # ´e
    return unicodedata.normalize("NFC", text).replace("ﬁ", "fi").replace("ﬀ", "ff").replace("ﬂ", "fl")


def squash(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip().lower()


HEAD = re.compile(r"^(?:EXPOSÉ|Exposé|EXPOSE|CHAPITRE|Chapitre)\s+([IVX]+|\d+)\b(?!\.)")


def prep(work, srcs):
    """Split one or more extracted texts (one work, e.g. the parts of EGA IV) into units of <= UNIT_PAGES pages,
    starting a new unit whenever the exposé/chapter heading changes."""
    out = HERE / "corpus" / work / "units"
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for fi, src in enumerate(srcs, 1):
        text = normalize(Path(src).read_text(encoding="utf-8"))
        raw = re.split(r"===== PDF_PAGE (\d+) =====\n", text)[1:]
        units, cur, label = [], [], "part"
        for no, body in ((int(raw[i]), raw[i + 1]) for i in range(0, len(raw), 2)):
            lines = [l for l in body.splitlines() if not re.match(r"^\s*(EXPOSÉ [IVX]+\.|\d+\s*$)", l)]  # running heads
            head = next((m for m in map(HEAD.match, lines) if m), None)
            if head and head.group(1) != label:
                if cur:
                    units.append((label, cur))
                cur, label = [], head.group(1)
            cur.append(f"[page {no}]\n" + "\n".join(lines))
        units.append((label, cur))
        tag = f"{fi}" if len(srcs) > 1 else ""
        for label, pgs in units:
            for k in range(0, len(pgs), UNIT_PAGES):
                name = f"{work}_{tag}{label}_{k // UNIT_PAGES + 1:02d}.txt"
                (out / name).write_text("\n".join(pgs[k:k + UNIT_PAGES]), encoding="utf-8")
                n += 1
    print(f"{n} units in {out}")


def ask(prompt, model, budget, label, work, effort="low"):
    d = HERE / "corpus" / work
    r = claude_worker.run(prompt, cwd=str(HERE), model=model, effort=effort, budget=budget, tools="", timeout=1800)
    with open(d / "usage.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"label": label, "model": model, "cost": r["cost_usd_estimate"], "exit": r["exit"],
                            "seconds": r["seconds"], "usage": r["usage"]}) + "\n")
    if r["exit"] != 0:
        raise RuntimeError(f"{label}: worker failed ({r['subtype']}): {r['stderr_tail']} {str(r.get('result'))[:300]}")
    return extract_json(r["result"])


def tpl(name):
    return (HERE / "prompts" / f"survey_{name}.md").read_text(encoding="utf-8")


def extract(a):
    d = HERE / "corpus" / a.work
    (d / "events").mkdir(exist_ok=True)
    todo = [u for u in sorted((d / "units").glob("*.txt")) if u.stem.startswith(a.only or "")
            and not (d / "events" / f"{u.stem}.json").exists()]

    def one(u):
        text = u.read_text(encoding="utf-8")
        res = ask(tpl("extract").replace("{unit}", text), a.model, 1.0, f"extract_{u.stem}", a.work)
        src = squash(text)
        for i, e in enumerate(res.get("events", [])):
            e["id"] = f"{u.stem}#{i + 1}"
            e["quote_verified"] = squash(e.get("quote", ""))[:120] in src if e.get("quote") else False
        (d / "events" / f"{u.stem}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
        ev = res.get("events", [])
        return f"{u.stem}: {len(ev)} events, {sum(e['quote_verified'] for e in ev)} quotes verified"

    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for f in cf.as_completed([ex.submit(one, u) for u in todo]):
            try:
                print(f.result(), flush=True)
            except Exception as err:  # keep going; the unit is retried on the next run
                print(f"FAILED: {err}", flush=True)


def load_events(work):
    evs = []
    for f in sorted((HERE / "corpus" / work / "events").glob("*.json")):
        evs += [e for e in json.loads(f.read_text(encoding="utf-8")).get("events", []) if e.get("quote_verified")]
    return evs


def period(a):
    """Stage A1: the work's period and later lenses on it, to ground inferred triggers and sharpen moves."""
    d = HERE / "corpus" / a.work
    units = sorted((d / "units").glob("*.txt"))
    opening = "\n".join(u.read_text(encoding="utf-8") for u in units if "_part_" in u.name or "_front_" in u.name)[:12000] \
        or units[0].read_text(encoding="utf-8")[:12000]
    bib = []
    for u in units:
        t = u.read_text(encoding="utf-8")
        for m in re.finditer(r"(?i)bibliograph|références|references", t):
            bib.append(t[m.start(): m.start() + 3000])
            break
    res = ask(tpl("period").replace("{opening}", opening).replace("{bibliography}", "\n\n".join(bib)[:40000]),
              "opus", 2.0, "period", a.work, effort="high")
    (d / "period.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"period brief: {', '.join(f'{k}: {len(v)}' for k, v in res.items() if isinstance(v, list))}")


def period_text(work):
    p = HERE / "corpus" / work / "period.json"
    return p.read_text(encoding="utf-8") if p.exists() else "(no period brief)"


def unit_text(stem, work):
    return (HERE / "corpus" / work / "units" / f"{stem}.txt").read_text(encoding="utf-8")


GROUP_UNITS = 5   # a long exposé or chapter is split into dossier groups of at most this many units
CENTRAL_CAP = 20  # central definitions per dossier call


def group_of(stem, work):
    """Dossier group of a unit: its exposé label, or label~k when the exposé has more than GROUP_UNITS units."""
    base, idx = stem.rsplit("_", 1)
    n = len(list((HERE / "corpus" / work / "units").glob(f"{base}_*.txt")))
    return base if n <= GROUP_UNITS else f"{base}~{(int(idx) - 1) // GROUP_UNITS + 1}"


def units_of(group, work):
    base = group.split("~")[0]
    return [u for u in sorted((HERE / "corpus" / work / "units").glob(f"{base}_*.txt")) if group_of(u.stem, work) == group]


def dossier(a):
    """Stage A2: for each exposé/chapter, reconstruct model example, target, gap, diagnosis and payoff of its
    central definitions; quotes are checked against the exposé text."""
    d = HERE / "corpus" / a.work
    (d / "dossiers").mkdir(exist_ok=True)
    groups = {}
    for e in load_events(a.work):
        groups.setdefault(group_of(e["id"].split("#")[0], a.work), []).append(e)
    todo = [g for g in sorted(groups) if not (d / "dossiers" / f"{g}.json").exists()]

    def one(g):
        evs = groups[g]
        central = [e for e in evs if e.get("role") == "central"][:CENTRAL_CAP]
        if not central:
            return f"{g}: no central definitions"
        units = units_of(g, a.work)
        full = squash("\n".join(u.read_text(encoding="utf-8") for u in units))
        ctx = "\n\n".join(f"--- {e['id']} ({e['term']}, page {e.get('page')})\n{context_for(e['id'], a.work, 2000)}"
                           for e in central)
        brief = [{k: e.get(k) for k in ("id", "term", "page", "definition", "role")} for e in evs]
        prompt = (tpl("dossier").replace("{period}", period_text(a.work))
                  .replace("{opening}", units[0].read_text(encoding="utf-8")[:9000])
                  .replace("{all_events}", json.dumps(brief, ensure_ascii=False, indent=0)).replace("{central}", ctx))
        res = ask(prompt, "sonnet", 2.0, f"dossier_{g}", a.work, effort="high")
        for ds in res.get("dossiers", []):
            for k in ("model_example", "target", "gap", "diagnosis", "payoff"):
                f = ds.get(k)
                if isinstance(f, dict) and f.get("quote"):
                    f["quote_verified"] = squash(f["quote"])[:120] in full
                    if not f["quote_verified"] and f.get("basis") in ("stated", "shown"):
                        f["basis"] = "inferred (quote not found)"
        (d / "dossiers" / f"{g}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
        return f"{g}: {len(res.get('dossiers', []))} dossiers"

    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for f in cf.as_completed([ex.submit(one, g) for g in todo]):
            try:
                print(f.result(), flush=True)
            except Exception as err:
                print(f"FAILED: {err}", flush=True)


def moves(a):
    evs = load_events(a.work)
    dossiers = []
    for f in sorted((HERE / "corpus" / a.work / "dossiers").glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        dossiers += [{"exposé_problem": r.get("exposé_problem"), **x} for x in r.get("dossiers", [])]
    covered = {x.get("event_id") for x in dossiers}
    brief = [{k: e.get(k) for k in ("id", "term", "page", "definition", "motivation", "old_notion", "simplifies")}
             for e in evs if e["id"] not in covered]
    material = {"dossiers": dossiers, "other_events": brief}
    res = ask(tpl("moves").replace("{period}", period_text(a.work))
              .replace("{events}", json.dumps(material, ensure_ascii=False, indent=0)),
              "sonnet", 3.0, "moves", a.work, effort="high")
    (HERE / "corpus" / a.work / "moves.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(res.get('moves', []))} moves from {len(dossiers)} dossiers and {len(brief)} other events")


def context_for(event_id, work, width=1500):
    unit, _ = event_id.split("#")
    text = (HERE / "corpus" / work / "units" / f"{unit}.txt").read_text(encoding="utf-8")
    ev = next(e for e in load_events(work) if e["id"] == event_id)
    pos = squash(text).find(squash(ev["quote"])[:120])
    flat = squash(text)
    return flat[max(0, pos - width): pos + width] if pos >= 0 else ""


def quote_context(quote, group, work, width=800):
    flat = squash("\n".join(u.read_text(encoding="utf-8") for u in units_of(group, work)))
    pos = flat.find(squash(quote)[:120])
    return flat[max(0, pos - width): pos + width] if pos >= 0 else ""


def critic(a):
    d = HERE / "corpus" / a.work
    mv = json.loads((d / "moves.json").read_text(encoding="utf-8")).get("moves", [])
    dossiers = {}
    for f in sorted((d / "dossiers").glob("*.json")):
        for x in json.loads(f.read_text(encoding="utf-8")).get("dossiers", []):
            dossiers[x.get("event_id")] = (f.stem, x)
    out = []
    for m in mv:
        passages = {}
        for eid in m.get("evidence", [])[:6]:
            p = {"definition": context_for(eid, a.work)}
            if eid in dossiers:  # the passages that show the gap and the diagnosis, where the quotes were verified
                group, x = dossiers[eid]
                for k in ("model_example", "gap", "diagnosis"):
                    f = x.get(k) or {}
                    if f.get("quote_verified") or f.get("basis") == "inferred":
                        p[k] = {"claim": f.get("answer"), "basis": f.get("basis"),
                                "reasoning": f.get("argument") or f.get("reasoning", ""),
                                "text": quote_context(f["quote"], group, a.work) if f.get("quote_verified") else ""}
            passages[eid] = p
        claim = {k: m.get(k) for k in ("name", "trigger", "template")}
        inferred = "inferred" in str(m.get("trigger", "")).lower()  # judging an inference needs broad knowledge
        res = ask(tpl("critic").replace("{period}", period_text(a.work))
                  .replace("{claim}", json.dumps(claim, ensure_ascii=False))
                  .replace("{passages}", json.dumps(passages, ensure_ascii=False, indent=1)),
                  "opus" if inferred else "sonnet", 1.5, f"critic_{m.get('name', '')[:30]}", a.work, effort="high")
        out.append({**m, "critic": res})
        print(f"{m.get('name')}: {res.get('verdict')}", flush=True)
    (d / "critic.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")


def merge(a):
    supported = []
    for w in a.works:
        pages = {e["id"]: e.get("page") for e in load_events(w)}
        for m in json.loads((HERE / "corpus" / w / "critic.json").read_text(encoding="utf-8")):
            if m["critic"].get("verdict") in ("supported", "inferred_plausible", "weak"):
                supported.append({"work": w, "verdict": m["critic"]["verdict"],
                                  **{k: m.get(k) for k in ("name", "trigger", "guiding_question", "template", "how", "modern_lens")},
                                  "evidence": {eid: f"p. {pages.get(eid)}" for eid in m.get("evidence", [])}})
    r = claude_worker.run(tpl("merge").replace("{moves}", json.dumps(supported, ensure_ascii=False, indent=1)),
                          cwd=str(HERE), model="opus", effort="high", budget=3.0, tools="", timeout=1800)
    (HERE / "harness" / "catalog.next.md").write_text(r["result"].strip() + "\n", encoding="utf-8")
    print(f"catalog.next.md written from {len(supported)} supported or weak moves (cost {r['cost_usd_estimate']})")


def cost(a):
    rows = [json.loads(l) for l in (HERE / "corpus" / a.work / "usage.jsonl").read_text(encoding="utf-8").splitlines() if l]
    by = {}
    for r in rows:
        by.setdefault(r["label"].split("_")[0], [0, 0.0])
        by[r["label"].split("_")[0]][0] += 1
        by[r["label"].split("_")[0]][1] += r["cost"] or 0
    for k, (n, c) in by.items():
        print(f"{k}: {n} calls, ${c:.2f}")
    print(f"total: ${sum(c for _, c in by.values()):.2f}")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prep"); p.add_argument("work"); p.add_argument("texts", nargs="+")
    p = sub.add_parser("extract"); p.add_argument("work"); p.add_argument("--only"); p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--model", default="haiku")
    p = sub.add_parser("period"); p.add_argument("work")
    p = sub.add_parser("dossier"); p.add_argument("work"); p.add_argument("--jobs", type=int, default=3)
    p = sub.add_parser("moves"); p.add_argument("work")
    p = sub.add_parser("critic"); p.add_argument("work")
    p = sub.add_parser("merge"); p.add_argument("works", nargs="+")
    p = sub.add_parser("cost"); p.add_argument("work")
    a = ap.parse_args()
    if a.cmd == "prep":
        prep(a.work, a.texts)
    else:
        {"extract": extract, "period": period, "dossier": dossier, "moves": moves, "critic": critic, "merge": merge, "cost": cost}[a.cmd](a)


if __name__ == "__main__":
    main()
