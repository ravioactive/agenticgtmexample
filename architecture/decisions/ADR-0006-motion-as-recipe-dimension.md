# ADR-0006 — Motion as a recipe dimension; self-serve and sales-assisted as separate deliverables

Status: Accepted · Date: 2026-06-21 · Deciders: Arun (review)
Related: omissions-tracker #11, `config-examples/smb-recipe-library.yaml`, ADR-0002 (recipe-driven)

## Context

SMB GTM is rarely one motion. The same lifecycle event (e.g. trial conversion) is assembled differently
for a **self-serve** subscriber (no human in the loop; product signals dominate) versus a **sales-assisted**
account (rep/owner, buying committee, call notes matter). The research (Verna/Reforge PLG-vs-PLS) confirms
motion materially changes what context is useful. Modeling one recipe with conditional branches would hide
this in logic; modeling motion as config keeps it explicit and auditable.

## Decision

Treat **motion as a first-class recipe dimension** (`recipe.motion`: `self_serve` | `sales_assisted` |
`agnostic`), and author **self-serve and sales-assisted as separate deliverables/recipes**, each typically
`extends` a motion-agnostic base recipe (using the per-deliverable granularity from ADR-0002). The catalog
`binding.map` resolves motion via the deliverable key (e.g. `convert: { default, self_serve, sales_assisted }`).
Motion comes from the request (3A hint or caller context); absent a motion, the `default` recipe is used.

Worked instance shipped: `trial_conversion_brief` (agnostic base) with `self_serve_conversion_brief` and
`sales_assisted_conversion_brief` extending it. The self-serve recipe drops rep/committee context and
leans on product signals; the sales-assisted recipe adds buying committee, champion, assigned rep, and a
larger budget.

## Consequences

- Two clean, separately-evaluable deliverables per motion-sensitive event, instead of hidden branches.
- `extends` keeps them DRY against the base; a base change propagates to both.
- Other motion-sensitive events (expansion especially) can fork the same way when needed; events where
  motion does not change assembly stay single-recipe.
- Slightly more catalog to maintain; mitigated by `extends` and owned by the GTM Context Engineer.
- 3A (or caller context) must supply motion; when absent, `default` is used (no failure).

## Runtime motion resolution (resolves red-team F2)

`motion` is a **first-class `RequestContext` field** (`self_serve` | `sales_assisted` | `unknown`) with a
classification confidence, produced the same way as `lifecycle_event` (3A classifier or supplied by the
calling surface), parallel to ADR-0004. The Binder resolves it via `binding.map[event][motion]`. If motion
is `unknown` or below the catalog's confidence threshold, the Binder falls back to the `default`
deliverable and flags `motion_confidence=low` on the package and in the audit record. The Assembler never
silently guesses a motion.

## `extends` merge semantics (resolves red-team F3)

A recipe with `extends` is a partial override resolved against its parent (recursively) before validation
and packing:

1. **Scalars** (`grain`, `motion`, `deliverable`, `jtbd_ref`, `pack`, `required_floor`, `learning`,
   `output_schema_ref`): child value overrides parent; absent => inherited.
2. **`signal_types`**: child is **unioned** with parent.
3. **`elements`**: start from parent's elements; remove any id in child `omit_elements`; for each child
   `element_overrides` entry, merge its fields onto the inherited element of the same id, or add it as a
   new element if the id is not inherited (an added element must carry the full required element fields).
   `disposition: omit` in an override is equivalent to listing the id in `omit_elements`.
4. The **resolved** recipe must satisfy the schema (full elements, pack, required_floor) and the budget
   invariant. The example library's motion children are authored in override form to prove the mechanism
   removes duplication, not just permits it.
