You are a skeptical reviewer. Someone claims that the passages below (from a primary mathematical text, French,
flattened to lower case) show a certain abstract "move" used to create new definitions. You did not make the claim.

The OPERATION must be visible in the passages. The TRIGGER often is not written down; a trigger reconstructed by
inference is acceptable if it explains the passages well and gives a researcher a usable signal. Later knowledge
is allowed: this is about extracting tools, not history.

Verdicts:
- "supported": at least two passages clearly show the operation, and the trigger is visible in them.
- "inferred_plausible": the operation is clearly shown; the trigger is not written but the inference is sound,
  explains the passages, and is better than the obvious alternatives.
- "weak": the operation is compatible with the passages but not clearly shown, or the inferred trigger is a
  stretch.
- "unsupported": the passages do not show the operation, or the move is too vague to test or to use.

Reply with ONLY a JSON object:
{"verdict": "supported|inferred_plausible|weak|unsupported", "reason": "1-3 sentences",
 "better_template": "a sharper statement of the move if you can give one, else empty"}

KNOWLEDGE BRIEF:
{period}

CLAIM:
{claim}

PASSAGES (event id -> the text around the definition, and where available the text that a reader claimed shows
the model example, the gap and the diagnosis; judge those claims against their text, do not take them on trust):
{passages}
