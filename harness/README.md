# Rising-sea harness (extension)

Searches for new definitions instead of attacking a question head-on. Abstraction moves taken from Grothendieck's
school are applied to a domain, the candidate definitions pass hard Lean checks, a separate judge scores them
against a frozen spec, and the survivors go into a library that the next round builds on.

## Roles
- **Surveyor / regulator (outside the loop):** `../survey.py` reads the primary texts (corpus/) with cheap parallel
  agents, extracts every new definition with a verbatim quote checked by code, reverse-engineers the moves,
  has a separate critic check each move against the passages, and merges the result into `catalog.next.md`.
  A human reviews it and copies it over `catalog.md`, writes the spec, and approves it with `harness.py lock`.
- **Generator:** gets the spec, the library and 2 moves the harness drew at random; proposes k definitions.
  It must not solve or change the question; objections go into `spec_objection` and are only reported.
- **Lean gate (`lean_gate.py`):** compiles, no sorry/axiom, no forbidden identifiers, `example_*` (non-vacuous),
  `nonexample_*` (non-trivial), allowed axioms only; counts `known_*` re-proofs (rough compression signal).
- **Judge:** a different model, no tools, sees neither the generator's reasoning nor the moves used; scores the
  spec's frozen criteria and flags drift.

## Run
Run from this folder (`harness/`).
```
python -I harness.py lock specs/calibration_uniform.json
python -I harness.py run specs/calibration_uniform.json --rounds 3            # with Lean
python -I harness.py run specs/calibration_uniform.json --rounds 1 --informal # judge only
```
Results: `runs/<spec>/round_NN/` (one JSON per candidate, `usage.jsonl` with cost), `library/<spec>.jsonl`.

The first spec is a backtest: uniform structures are held out (forbidden identifiers, kept out of the catalog).
Success = the harness rediscovers an equivalent notion (the judge's `matches_known_concept`).

## Lean setup (not installed yet)
Install elan, then in this folder:
```
lake new RisingSea math
cd RisingSea
lake exe cache get
```
`lean_gate.py` expects `RisingSea/lakefile.*` and writes candidates to `RisingSea/Candidates/`.
