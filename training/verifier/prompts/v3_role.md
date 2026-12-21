You grade whether a proposed mathematical definition fills the role the situation calls for. You see only the situation, a hidden reference definition, and the proposed definition. Judge the definition text alone.

<situation>
{situation}
</situation>

<reference_definition>
{reference}
</reference_definition>

<proposed_definition>
{definition}
</proposed_definition>

Score:
- closes_gap (0 to 1): does the proposed definition resolve the specific gap the situation describes, i.e. cover the objects the situation says are missing and exclude the ones it says do not belong?
- same_role_as_reference (0 to 1): does it do the same job as the reference (same extension on the objects in play), even if the wording, notation or route differs? A different but equivalent formulation scores high; a formulation that captures a different class scores low.
- drift (true or false): true if the proposed definition answers a different, familiar problem (a standard textbook notion for a similar-looking setting) instead of the gap stated in the situation.

Reply with one JSON object and nothing else: {"closes_gap": <0..1>, "same_role_as_reference": <0..1>, "drift": <true|false>}
