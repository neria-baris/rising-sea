# Task: write the missing dossiers by reading the source texts

You are a historian of mathematics. You reconstruct HOW new definitions were found in primary texts of Grothendieck's
school (EGA IV, SGA 3, SGA 4; in French). The automatic pipeline did this for most of the corpus, but 57 groups of
passages are missing: the requests for them were stopped by a model safety filter. For each missing group, read the
passages, answer the questions below for each central definition, and save one JSON file.

Project root: `X:\Downloads\projects\rising-sea`. All paths below are relative to it. Work on one group at a time and
finish it (file saved, check passed) before starting the next. Start with the group I name; if I name none, take the
first one in the table whose dossier file does not exist yet.

If your own tool refuses a passage, do not reword or disguise it to get it through. Skip the group and tell me.

## 1. What to read for a group

A group is a run of at most 5 consecutive text units (about 8 pages each) of one work. The table at the end gives, for
each group, its WORK, its GROUP name and its unit range. Read in this order:

1. `corpus/WORK/period.json`: the knowledge brief (what was known then, what drove the work, later lenses).
2. `corpus/WORK/events/UNIT.json`, for every unit in the range: the definitions already extracted. Each event has
   `id`, `term`, `page`, `quote`, `definition`, `motivation`, `old_notion`, `simplifies`, `role`.
   - Keep only events with `"quote_verified": true`.
   - Those with `"role": "central"` each need a dossier. Take them in unit order, then in file order, and stop at 20.
   - The other events are context only.
3. `corpus/WORK/units/UNIT.txt`, for every unit in the range: the source text. `[page N]` marks the start of PDF page N.
   - Read the first unit's opening pages carefully: they usually say what the chapter or exposé is for.
   - For each central definition, find its `quote` in the unit that its `id` names (`UNIT#number`). Read at least one
     page before it and one page after it.
   - Before it, look for the example, the problem, or the hypothesis that turned out too strong. After it, look for the
     first propositions that use the new notion: they show the payoff.
   - If the text refers to a result elsewhere in the range, go and read it.

The text comes from OCR. Formulas and accents are often damaged (`f : X-^Y` means `f : X -> Y`). Work out the meaning,
but never correct the text inside a quote.

## 2. What to answer for each central definition

Do not restate the definition. Reconstruct the situation the author was in and the considerations that led to it.

- `model_example`: which concrete classical case was in view, and what did the notion look like there?
- `target`: what was the author trying to prove, construct or classify at this point?
- `gap`: what was missing or failing with the notions available before? (a hypothesis too strong, a construction that
  depends on a choice, a notion that does not glue or does not survive base change, a functor that is not
  representable, an analogy with no counterpart yet...)
- `diagnosis`: how could the author have SEEN what to do? Name the signal in the text (a hypothesis used in only one
  step, a family of equivalent conditions, a recurring construction, a counterexample...) and the question which, asked
  at that point, would have produced the definition.
- `move`: the operation applied, in one domain-neutral sentence.
- `payoff`: which proof step or result becomes possible or short with the new definition; cite where.
- `guiding_question`: the general question a researcher in ANY field could ask to find a definition of this kind.
- `modern_lens`: a later insight that explains the move more sharply, or an empty string.

The text often does not say why a definition was made. Then infer it, using all the mathematics you know, including
later developments, and mark it as inferred. A silent text is not a reason to leave a question unanswered.

## 3. Evidence

`model_example`, `target`, `gap`, `diagnosis` and `payoff` are objects with these fields:

- `answer`: the answer, in English.
- `basis`: `stated` if the text says it, `shown` if the text visibly does it without saying it, `inferred` if you
  reconstructed it.
- `quote`: a VERBATIM excerpt of 40-250 characters from the group's unit files that supports the answer, copied exactly,
  OCR errors included. Line breaks may become spaces. Do not cross a `[page N]` line or join separate passages with
  "...". For `inferred`, quote the passage the inference starts from, or leave it empty if there is none.
- `argument`: only for `inferred`: the mathematical argument from what the text shows, plus period knowledge, to the
  answer. Name what you rely on.

## 4. Output

Save to `corpus/WORK/dossiers/GROUP.json` (UTF-8). Keep the `~` in the file name, for example
`corpus/ega4_2/dossiers/ega4_2_IV~1.json`. Never overwrite an existing file. The file holds only this JSON object:

```json
{"exposé_problem": "what this part of the work sets out to do, one or two sentences",
 "dossiers": [
  {"event_id": "ega4_2_IV_02#1",
   "term": "copied from the event",
   "model_example": {"answer": "", "basis": "", "quote": "", "argument": ""},
   "target": {"answer": "", "basis": "", "quote": ""},
   "gap": {"answer": "", "basis": "", "quote": "", "argument": ""},
   "diagnosis": {"answer": "", "basis": "", "quote": "", "argument": ""},
   "move": "",
   "payoff": {"answer": "", "basis": "", "quote": ""},
   "guiding_question": "",
   "modern_lens": ""}]}
```

`event_id` must be the event's `id`, copied exactly; otherwise the record builder ignores the dossier. Escape
backslashes in JSON (`\\`). For the level of detail expected, see a finished example:
`corpus/ega4_1/dossiers/ega4_1_IV.json`.

## 5. Check

Save this script outside the project as `check_dossier.py`, then run
`python -I check_dossier.py X:\Downloads\projects\rising-sea WORK GROUP`. It lists missing definitions and quotes that
are not in the text, and writes the `quote_verified` fields that the pipeline expects.

```python
import json, sys
from pathlib import Path
root, work, group = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
sys.path.insert(0, str(root))
import survey as s
sys.stdout.reconfigure(encoding="utf-8")
path = root / "corpus" / work / "dossiers" / f"{group}.json"
data = json.loads(path.read_text(encoding="utf-8"))
text = s.squash("\n".join(u.read_text(encoding="utf-8") for u in s.units_of(group, work)))
want = [e["id"] for e in s.load_events(work)
        if s.group_of(e["id"].split("#")[0], work) == group and e.get("role") == "central"][:s.CENTRAL_CAP]
have = [d.get("event_id") for d in data["dossiers"]]
bad = [f"missing dossier: {i}" for i in want if i not in have] + [f"unexpected event_id: {i}" for i in have if i not in want]
for d in data["dossiers"]:
    bad += [f"{d.get('event_id')} {k}: empty" for k in ("term", "move", "guiding_question") if not d.get(k)]
    for k in ("model_example", "target", "gap", "diagnosis", "payoff"):
        f = d.get(k) or {}
        if not f.get("answer") or f.get("basis") not in ("stated", "shown", "inferred"):
            bad.append(f"{d.get('event_id')} {k}: answer or basis missing")
        if f.get("quote"):
            f["quote_verified"] = s.squash(f["quote"])[:120] in text
            if not f["quote_verified"]:
                bad.append(f"{d.get('event_id')} {k}: quote not found in the text")
        elif f.get("basis") in ("stated", "shown"):
            bad.append(f"{d.get('event_id')} {k}: quote missing")
path.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
print("\n".join(bad) or f"OK: {len(have)} dossiers")
```

Fix every reported line by going back to the text, not by weakening the answer, and run it again until it prints `OK`.
Then report the group name, the number of dossiers, and any answer you are unsure of.

## 6. The missing groups

"Definitions" is the number of dossiers to write.

| WORK | GROUP | Units | Definitions |
|---|---|---|---|
| ega4_2 | `ega4_2_IV~1` | `ega4_2_IV_01` to `ega4_2_IV_05` | 10 |
| ega4_2 | `ega4_2_IV~2` | `ega4_2_IV_06` to `ega4_2_IV_10` | 10 |
| ega4_2 | `ega4_2_IV~3` | `ega4_2_IV_11` to `ega4_2_IV_15` | 12 |
| ega4_2 | `ega4_2_IV~4` | `ega4_2_IV_16` to `ega4_2_IV_20` | 5 |
| ega4_2 | `ega4_2_IV~5` | `ega4_2_IV_21` to `ega4_2_IV_25` | 8 |
| ega4_2 | `ega4_2_IV~6` | `ega4_2_IV_26` to `ega4_2_IV_29` | 4 |
| ega4_3 | `ega4_3_IV~1` | `ega4_3_IV_01` to `ega4_3_IV_05` | 1 |
| ega4_3 | `ega4_3_IV~2` | `ega4_3_IV_06` to `ega4_3_IV_10` | 4 |
| ega4_3 | `ega4_3_IV~3` | `ega4_3_IV_11` to `ega4_3_IV_15` | 11 |
| ega4_3 | `ega4_3_IV~4` | `ega4_3_IV_16` to `ega4_3_IV_20` | 2 |
| ega4_3 | `ega4_3_IV~5` | `ega4_3_IV_21` to `ega4_3_IV_25` | 7 |
| ega4_3 | `ega4_3_IV~6` | `ega4_3_IV_26` to `ega4_3_IV_30` | 2 |
| ega4_3 | `ega4_3_IV~7` | `ega4_3_IV_31` to `ega4_3_IV_32` | 1 |
| sga3_1 | `sga3_1_II~1` | `sga3_1_II_01` to `sga3_1_II_05` | 12 |
| sga3_1 | `sga3_1_IV~1` | `sga3_1_IV_01` to `sga3_1_IV_05` | 20 |
| sga3_1 | `sga3_1_I~1` | `sga3_1_I_01` to `sga3_1_I_05` | 20 |
| sga3_1 | `sga3_1_I~2` | `sga3_1_I_06` | 2 |
| sga3_1 | `sga3_1_V~1` | `sga3_1_V_01` to `sga3_1_V_05` | 6 |
| sga3_1 | `sga3_1_V~2` | `sga3_1_V_06` to `sga3_1_V_10` | 8 |
| sga3_1 | `sga3_1_V~3` | `sga3_1_V_11` to `sga3_1_V_15` | 2 |
| sga3_1 | `sga3_1_V~4` | `sga3_1_V_16` to `sga3_1_V_20` | 9 |
| sga3_1 | `sga3_1_V~5` | `sga3_1_V_21` to `sga3_1_V_25` | 11 |
| sga3_1 | `sga3_1_V~6` | `sga3_1_V_26` to `sga3_1_V_30` | 15 |
| sga3_1 | `sga3_1_V~7` | `sga3_1_V_31` to `sga3_1_V_35` | 17 |
| sga3_1 | `sga3_1_V~8` | `sga3_1_V_36` to `sga3_1_V_40` | 20 |
| sga3_1 | `sga3_1_V~9` | `sga3_1_V_41` to `sga3_1_V_45` | 7 |
| sga3_1 | `sga3_1_part` | `sga3_1_part_01` to `sga3_1_part_02` | 2 |
| sga3_2 | `sga3_2_XII~1` | `sga3_2_XII_01` to `sga3_2_XII_05` | 13 |
| sga3_2 | `sga3_2_XII~2` | `sga3_2_XII_06` | 2 |
| sga3_2 | `sga3_2_XIV` | `sga3_2_XIV_01` to `sga3_2_XIV_05` | 11 |
| sga3_2 | `sga3_2_XVI` | `sga3_2_XVI_01` to `sga3_2_XVI_03` | 2 |
| sga3_2 | `sga3_2_XVIII` | `sga3_2_XVIII_01` to `sga3_2_XVIII_03` | 6 |
| sga3_2 | `sga3_2_XVII~1` | `sga3_2_XVII_01` to `sga3_2_XVII_05` | 4 |
| sga3_2 | `sga3_2_XVII~2` | `sga3_2_XVII_06` to `sga3_2_XVII_07` | 2 |
| sga3_2 | `sga3_2_XV~1` | `sga3_2_XV_01` to `sga3_2_XV_05` | 4 |
| sga3_2 | `sga3_2_XV~2` | `sga3_2_XV_06` to `sga3_2_XV_09` | 6 |
| sga3_2 | `sga3_2_X~1` | `sga3_2_X_01` to `sga3_2_X_05` | 14 |
| sga3_2 | `sga3_2_X~2` | `sga3_2_X_06` | 2 |
| sga3_3 | `sga3_3_XIX` | `sga3_3_XIX_01` to `sga3_3_XIX_04` | 11 |
| sga3_3 | `sga3_3_XX` | `sga3_3_XX_01` to `sga3_3_XX_05` | 8 |
| sga3_3 | `sga3_3_XXIII` | `sga3_3_XXIII_01` to `sga3_3_XXIII_05` | 8 |
| sga3_3 | `sga3_3_XXII~1` | `sga3_3_XXII_01` to `sga3_3_XXII_05` | 12 |
| sga3_3 | `sga3_3_XXII~2` | `sga3_3_XXII_06` to `sga3_3_XXII_09` | 6 |
| sga3_3 | `sga3_3_XXIV~1` | `sga3_3_XXIV_01` to `sga3_3_XXIV_05` | 13 |
| sga3_3 | `sga3_3_XXI~1` | `sga3_3_XXI_01` to `sga3_3_XXI_05` | 14 |
| sga3_3 | `sga3_3_XXI~2` | `sga3_3_XXI_06` | 4 |
| sga3_3 | `sga3_3_XXV` | `sga3_3_XXV_01` to `sga3_3_XXV_02` | 1 |
| sga3_3 | `sga3_3_XXVI~1` | `sga3_3_XXVI_01` to `sga3_3_XXVI_05` | 10 |
| sga3_3 | `sga3_3_XXVI~2` | `sga3_3_XXVI_06` to `sga3_3_XXVI_07` | 4 |
| sga4_2 | `sga4_2_VII` | `sga4_2_VII_01` to `sga4_2_VII_02` | 4 |
| sga4_2 | `sga4_2_VIII` | `sga4_2_VIII_01` to `sga4_2_VIII_03` | 10 |
| sga4_2 | `sga4_2_VI~1` | `sga4_2_VI_01` to `sga4_2_VI_05` | 19 |
| sga4_2 | `sga4_2_VI~2` | `sga4_2_VI_06` to `sga4_2_VI_10` | 16 |
| sga4_2 | `sga4_2_VI~3` | `sga4_2_VI_11` to `sga4_2_VI_12` | 3 |
| sga4_2 | `sga4_2_V~1` | `sga4_2_V_01` to `sga4_2_V_05` | 17 |
| sga4_2 | `sga4_2_V~2` | `sga4_2_V_06` to `sga4_2_V_10` | 16 |
| sga4_2 | `sga4_2_V~3` | `sga4_2_V_11` to `sga4_2_V_13` | 8 |
