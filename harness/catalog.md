# Catalog of abstraction moves (seed)

Seed version written by hand. `python -I harness.py survey` asks the surveyor agent to rebuild it from the
writings of Grothendieck and his school. Each move starts with `## M<n>:`; the harness samples moves by that header.

## M1: Relative point of view
Replace an object X by a morphism X -> S and study properties of the morphism, stable under base change.
Example: schemes over a base S instead of varieties over a field (EGA I).

## M2: Functor of points
Replace an object X by the functor T |-> Hom(T, X); define new objects as functors with good properties.
Example: moduli problems and representable functors (FGA).

## M3: Structure on pairs instead of points
Replace a notion attached to points (neighbourhoods of x) by one attached to pairs (x, y) or to the diagonal.
Example: separatedness as closedness of the diagonal (EGA I).

## M4: Sheafify / local-to-global
Make the notion local on a site, then ask for gluing (sheaf condition, descent data).
Example: étale cohomology from the étale site (SGA 4).

## M5: Change the topology (Grothendieck topology)
Keep the objects, change what counts as a covering.
Example: étale, fppf, fpqc topologies on schemes (SGA 3, SGA 4).

## M6: Pass to the category of all such objects
Study all objects of a kind at once and their morphisms; seek a universal object or a limit.
Example: the category of abelian sheaves, enough injectives (Tôhoku).

## M7: Linearize
Replace a set-valued notion by a module-, sheaf- or derived-category-valued one.
Example: K-groups and Riemann-Roch-Grothendieck (SGA 6).

## M8: Descent
Define a notion on a cover, plus compatibility on overlaps, and descend it.
Example: faithfully flat descent (SGA 1, exposé VIII).

## M9: Filters and systems instead of single elements
Replace a single bound/neighbourhood by a filter, pro-object or inductive system of them.
Example: pro-objects and the étale fundamental group (SGA 1).

## M10: Six operations
Ask which of f^*, f_*, f_!, f^!, tensor, Hom the new notion supports and what adjunctions hold.
Example: the formalism of SGA 4 and SGA 5.

## M11: Weaken the base structure
Drop one axiom (finiteness, a field, a metric) and keep the formal shape of the definition.
Example: arbitrary commutative rings instead of fields as the coordinate rings of schemes (EGA I).

## M12: Make it representable
Look for an object that represents the property, so the property becomes a map into it.
Example: classifying spaces, Picard schemes (FGA).

## M13: Twisted forms / torsors
Classify objects that become isomorphic to a model locally.
Example: torsors under a group scheme and H^1 (SGA 1, Giraud).

## M14: Yoga of motives / universal cohomology
Seek a universal theory through which all theories of a kind factor.
Example: motives (Grothendieck's letters, Demazure's notes).

## M15: Dévissage
Reduce to simple pieces by filtrations or exact sequences and prove the notion is stable under extensions.
Example: coherent sheaves via dévissage (EGA III).
