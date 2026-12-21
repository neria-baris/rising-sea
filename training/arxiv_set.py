"""Out-of-domain test set: 2026 arXiv math papers that introduce a new notion -> data/ood.jsonl.

  python -I training/arxiv_set.py select               search arXiv, write data/ood_papers.json
  python -I training/arxiv_set.py fetch                download PDFs (arxiv.org only) and extract text
  python -I training/arxiv_set.py survey [--only ID ...] [--jobs 2]   survey.py prep, extract, dossier per paper
  python -I training/arxiv_set.py build [--only ID ...]               records -> data/ood.jsonl
  python -I training/arxiv_set.py all [--limit N]      everything above (each step skips finished work)

Papers were first submitted from September 2026, after the base model's likely training cutoff, so the eval tests reasoning, not recall.
Downloaded files are untrusted data: they are only read as text, never executed.
"""
import argparse
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "training"), str(ROOT)]

CATS = ["math.AG", "math.AT", "math.CT", "math.NT", "math.RT", "math.GT", "math.KT"]
PHRASES = ["we introduce the notion of", "we define a new", "a new notion of", "we introduce a new notion"]
MAX_PAGES = 40
MIN_DATE = "2026-09-01"  # first submission; the base model (Qwen3.5-9B) may have seen earlier 2026 papers
PICK = 20
MAX_RECORDS = 40
NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
PAPERS = ROOT / "data" / "ood_papers.json"
OUT = ROOT / "data" / "ood.jsonl"
PDF_TEXT = r"X:\shared-tools\pdf\pdf_text.py"


def phrase_hits(abstract):
    """Number of distinct 'new notion' phrases in the abstract (whitespace and case insensitive)."""
    t = re.sub(r"\s+", " ", abstract.lower())
    return sum(p in t for p in PHRASES)


def abstract_ok(abstract):
    return phrase_hits(abstract) > 0


def pages_of(comment):
    m = re.search(r"(\d+)\s*pages?", comment or "", re.I)
    return int(m.group(1)) if m else None


def parse_atom(xml_text):
    """arXiv Atom feed -> [{id (no version), title, abstract, cats, published, pages, comment}]."""
    out = []
    for e in ET.fromstring(xml_text).findall("a:entry", NS):
        url = (e.findtext("a:id", "", NS) or "").strip()
        m = re.search(r"/abs/(.+?)(v\d+)?$", url)
        if not m:
            continue
        com = (e.findtext("x:comment", "", NS) or "").strip()
        out.append({"id": m.group(1),
                    "title": re.sub(r"\s+", " ", e.findtext("a:title", "", NS)).strip(),
                    "abstract": re.sub(r"\s+", " ", e.findtext("a:summary", "", NS)).strip(),
                    "cats": [c.get("term") for c in e.findall("a:category", NS)],
                    "published": (e.findtext("a:published", "", NS) or "").strip(),
                    "comment": com, "pages": pages_of(com)})
    return out


def choose(cands, k=PICK):
    """Filter, rank (more phrase hits first, known short length first) and interleave categories."""
    seen, good = set(), []
    for c in cands:
        if (c["id"] in seen or not abstract_ok(c["abstract"]) or c["published"][:10] < MIN_DATE
                or not c["cats"] or c["cats"][0] not in CATS):  # primary category must be a target one
            continue
        if c["pages"] is not None and c["pages"] >= MAX_PAGES:
            continue
        seen.add(c["id"])
        good.append(c)
    good.sort(key=lambda c: (-phrase_hits(c["abstract"]), c["pages"] is None, c["pages"] or 0))
    by = {}
    for c in good:
        by.setdefault(c["cats"][0] if c["cats"] else "", []).append(c)
    out = []
    while len(out) < k and any(by.values()):
        for cat in sorted(by):
            if by[cat] and len(out) < k:
                out.append(by[cat].pop(0))
    return out


def cap(recs, k=MAX_RECORDS):
    """At most k records, taken round-robin across works so every paper stays represented."""
    by = {}
    for r in sorted(recs, key=lambda r: r["id"]):
        by.setdefault(r["work"], []).append(r)
    out = []
    while len(out) < k and any(by.values()):
        for w in sorted(by):
            if by[w] and len(out) < k:
                out.append(by[w].pop(0))
    return sorted(out, key=lambda r: r["id"])


def api(query, start=0, n=50):
    url = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": query, "start": start, "max_results": n, "sortBy": "submittedDate", "sortOrder": "descending"})
    time.sleep(3)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read().decode("utf-8")
        except Exception as err:
            print(f"arXiv retry ({err})", flush=True)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError("arXiv API failed")


def select():
    if PAPERS.exists():
        print(f"{PAPERS} exists; delete it to reselect")
        return
    ph = " OR ".join(f'abs:"{p}"' for p in PHRASES)
    cands = []
    for cat in CATS:
        q = f"cat:{cat} AND ({ph}) AND submittedDate:[{MIN_DATE.replace('-', '')}0000 TO 202612312359]"
        cands += parse_atom(api(q))
    chosen = choose(cands)
    PAPERS.parent.mkdir(exist_ok=True)
    PAPERS.write_text(json.dumps([{"first_submitted": c["published"][:10], **{k: c[k] for k in ("id", "title", "cats", "pages", "abstract")}}
                                  for c in chosen], indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(cands)} candidates, {len(chosen)} chosen -> {PAPERS}")


def papers():
    return json.loads(PAPERS.read_text(encoding="utf-8"))


def wname(pid):
    return "arxiv_" + pid


def real_pages(txt):
    return len(re.findall(r"^===== PDF_PAGE \d+ =====$", Path(txt).read_text(encoding="utf-8"), re.M))


def usable(p):
    """Text extracted and at most MAX_PAGES real pages (the arXiv comment is not always present)."""
    w = wname(p["id"])
    txt = ROOT / "corpus" / w / f"{w}.txt"
    return txt.exists() and real_pages(txt) <= MAX_PAGES


def fetch():
    for p in papers():
        d = ROOT / "corpus" / wname(p["id"])
        pdf, txt = d / f"{wname(p['id'])}.pdf", d / f"{wname(p['id'])}.txt"
        d.mkdir(parents=True, exist_ok=True)
        if not pdf.exists():
            time.sleep(3)
            req = urllib.request.Request(f"https://arxiv.org/pdf/{p['id']}", headers={"User-Agent": "research-training/0.1"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            if not data.startswith(b"%PDF"):
                print(f"{p['id']}: not a PDF, skipped")
                continue
            pdf.write_bytes(data)
            (d / "source.txt").write_text(f"https://arxiv.org/abs/{p['id']}\n", encoding="utf-8")
        if not txt.exists():
            subprocess.run([sys.executable, "-I", PDF_TEXT, str(pdf), str(txt)], check=True)
        print(f"{p['id']}: ok", flush=True)


def run_survey(*args):
    subprocess.run([sys.executable, "-I", str(ROOT / "survey.py"), *args], check=True, cwd=str(ROOT))


def survey_stages(only, jobs):
    for p in papers():
        if only and p["id"] not in only:
            continue
        w, d = wname(p["id"]), ROOT / "corpus" / wname(p["id"])
        if not usable(p):
            continue
        if not list((d / "units").glob("*.txt")):
            run_survey("prep", w, str(d / f"{w}.txt"))
        run_survey("extract", w, "--jobs", str(jobs))
        run_survey("dossier", w, "--jobs", str(jobs))


def build_records(only, jobs=2):
    import concurrent.futures as cf
    import build
    import survey
    jobs_l = []
    for p in papers():
        w = wname(p["id"])
        if (only and p["id"] not in only) or not usable(p) or not (ROOT / "corpus" / w / "dossiers").exists():
            continue
        events = {e["id"]: e for e in survey.load_events(w)}
        for f in sorted((ROOT / "corpus" / w / "dossiers").glob("*.json")):
            for ds in json.loads(f.read_text(encoding="utf-8")).get("dossiers", []):
                if ds.get("event_id") in events:
                    jobs_l.append((w, f.stem, ds, events[ds["event_id"]]))
    recs = []
    with cf.ThreadPoolExecutor(jobs) as ex:
        for fut in cf.as_completed([ex.submit(build.build_one, *j) for j in jobs_l]):
            try:
                recs.append(fut.result())
            except Exception as err:
                print(f"FAILED: {err}", flush=True)
    kept = [{**r, "author": "arxiv", "split": "ood"} for r in recs
            if not r["leak"] and r.get("situation") and r.get("examples") and r.get("nonexamples")]
    n_kept = len(kept)
    kept = cap(kept)
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        for r in kept:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(kept)} records written ({n_kept} valid, {len(recs) - n_kept} dropped for leaks or missing "
          f"examples, {len(recs)} built from {len(jobs_l)} dossiers) -> {OUT}")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["select", "fetch", "survey", "build", "all"])
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    if a.cmd in ("select", "all"):
        select()
    if a.cmd in ("fetch", "all"):
        fetch()
    if a.cmd in ("survey", "all"):
        survey_stages(a.only, a.jobs)
    if a.cmd in ("build", "all"):
        build_records(a.only, a.jobs)


if __name__ == "__main__":
    main()
