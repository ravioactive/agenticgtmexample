# ADR-0010 — Config resolution order and locked fields

Status: Accepted · Date: 2026-06-21 · Deciders: Arun (review)
Related: red-team F11, `contracts/gtm-workflow-catalog.schema.json`, ADR-0006 (extends),
`config-examples/tenant-override-catalog.example.yaml`

## Context

A recipe can be shaped by three mechanisms with no stated precedence (F11): the parent it `extends`
(ADR-0006), the shipped **default catalog**, and a **tenant_override** catalog (`inheritance.deep_merge` +
`locked_fields`). Without a defined order, a tenant override of a recipe that also `extends` a base has an
undefined outcome, and `locked_fields` enforcement is unspecified.

## Decision

A recipe is resolved to its effective form in this **fixed order**:

1. **`extends` resolution** (ADR-0006): the recipe is merged onto its parent chain first, producing a
   complete recipe. This happens within a single catalog.
2. **Default catalog**: that resolved recipe is the default.
3. **Tenant override** (`tier: tenant_override`, `extends_catalog: <default id>`): the tenant catalog
   deep-merges over the default — recipe-by-recipe by `recipe_id`, element-by-element by `id`, scalars
   override, `signal_types` union (same merge algebra as `extends`). Tenants may add recipes and extend
   binding.
4. **`locked_fields` enforced last**: any path listed in the default catalog's `inheritance.locked_fields`
   (e.g. `required_floor`, `elements.freshness_fail_closed`) **cannot** be changed by a tenant override.
   A tenant override that sets a locked path is a **lint failure**, not a silent no-op, so a customer
   cannot quietly weaken a financial recipe's refuse rule or a fail-closed staleness guard.

Precedence summary: `extends parent < default catalog < tenant override`, with `locked_fields` as a hard
ceiling above all tenant changes.

## Consequences

- One unambiguous resolution path; the lint (`eval/lint_config_bundle.py`) resolves and enforces it,
  including a hard failure if a tenant override touches a locked field.
- Tenants get real flexibility (weights, budgets, new recipes, binding) without being able to disable the
  guardrails that make financial/governed answers safe.
- A worked tenant-override example ships (`tenant-override-catalog.example.yaml`) demonstrating allowed
  overrides and documenting what is rejected.
- Full self-serve-vs-Ruvu-run rollout of tenant configs is detailed in Stage 5; this ADR fixes only the
  resolution semantics.
