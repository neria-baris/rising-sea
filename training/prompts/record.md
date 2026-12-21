You turn one reconstructed definition event from a mathematical text into a training record for the task
"given a mathematical situation, propose the definition that resolves it".

DOSSIER (model example, target, gap, diagnosis, payoff, guiding question):
{dossier}

ORIGINAL DEFINITION (paraphrase, then the verbatim start of the passage, which may be cut off):
{definition}

Write one JSON object and nothing else:
{{
  "situation": "<120-250 words, present tense, written as a research problem: what is known, the model example, what one is trying to prove or build, and what is missing. It MUST NOT state or paraphrase the definition and MUST NOT contain the defined term or any forbidden term. If you must refer to the missing notion, call it 'a notion P'.>",
  "forbidden_terms": ["<the defined term, its French and English forms, and words that would give it away; 2-8 items, each 1-3 words>"],
  "reference": "<the full definition stated precisely in English, 1-4 sentences; if the verbatim start is cut off, complete it from the paraphrase and your knowledge of the source; never state a condition that every object satisfies>",
  "examples": ["<3-4 concrete objects that satisfy the definition, one line each>"],
  "nonexamples": ["<2-3 informative near misses that do not satisfy it, one line each>"],
  "old_notion": "<the older or stronger notion it replaces, one line, or empty>"
}}
