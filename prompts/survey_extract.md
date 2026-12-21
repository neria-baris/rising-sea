You are reading a few pages of a primary mathematical text from Grothendieck's school (French). Your job is to
record every place where a NEW DEFINITION is introduced (formal "Définition", or a notion defined in running text
with "on dit que", "nous appellerons", "on appelle", "on pose", etc.). Skip notations that are pure abbreviations.

For each definition, record what the text itself shows, not what you remember about the subject:
- "term": the notion defined, as named in the text.
- "page": the number from the nearest preceding "[page N]" marker.
- "quote": a VERBATIM excerpt of 80-250 characters from the definition itself, copied exactly from the text below
  (same spelling and accents). It is checked by code; a paraphrase will be discarded.
- "definition": the definition in one or two precise sentences (English).
- "motivation": what in the surrounding text prepares or motivates it (a problem, an example, an analogy,
  a failure of an older notion). Write "not stated" if the text gives nothing.
- "old_notion": the older or more concrete notion it generalizes, replaces or relativizes, if the text shows one.
- "simplifies": results or arguments that the text says, or visibly shows, become simpler or possible with it.
- "role": "central" if the exposé is built around this notion or it is used again and again later in the text;
  "auxiliary" if it is a local technical device.
- "operation_guess": in a few words, the abstract operation that turned old_notion into this definition
  (for example "property of a morphism stable under base change", "replace a space by a category of covers").

Reply with ONLY a JSON object: {"events": [ ... ]}. If there are no definitions, reply {"events": []}.

TEXT:
{unit}
