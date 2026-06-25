# ADR-0005 — Metric descriptors and family disambiguation

Status: Accepted · Date: 2026-06-21 · Deciders: Arun (review)
Related: `layers/3E-context-assembler.md` §5A, `contracts/metric-descriptor.schema.json`,
`config-examples/metrics-catalog-example.yaml`, deck failure 01 (contested definitions)

## Context

The Assembler's `semantic_metrics` element returns governed numbers. Two problems make a bare value
unusable to an agent:

1. **No metadata.** The agent gets `0.061` with no definition, owner, formula, or freshness, so it cannot
   cite "the CFO's formula" or know whether the number is safe to act on.
2. **More than one metric per domain.** "Churn" can mean logo churn, gross revenue churn, or NRR;
   "revenue" can mean ARR, MRR, bookings, or recognized revenue. Without a disambiguation mechanism the
   agent (or an upstream LLM writing SQL) silently picks one, which is exactly the contested-definitions
   failure the deck names.

## Decision

Introduce **Metric Descriptors** and **Metric Families** as config-as-code in the Metrics Catalog, and
have the Assembler ship descriptor metadata plus a disambiguation result with every metric.

- A **Metric Descriptor** is a versioned catalog entry: id, definition, `formula_ref` (pointer to a
  governed computation, not free-form SQL), unit, grain, family, aliases, owner, source-precedence ref,
  disambiguation hint, related metrics, caveats, `version`, `status`, `superseded_by`, effective dates.
- A **Metric Family** groups metrics that answer one domain question and declares the **default member**
  and a **disambiguation policy** (`return_default_with_variant_index` | `fail_ambiguous` | `return_all`).
- At runtime the Assembler resolves a requested metric/alias/domain to descriptor(s); on an ambiguous
  family hit it returns the default value, a compact **variant index** of siblings, and sets
  `ambiguous_metric=true`; it stamps every value with descriptor metadata + source + as-of + confidence.

## Consequences

- The agent discovers metric nuance instead of guessing: it can answer with the default and surface
  alternatives, or ask. This directly closes deck failure 01 inside the assembly path.
- **Versionable as code:** new metric/variant = new entry; a definition change bumps the descriptor
  version while the prior version stays resolvable, so as-of/bi-temporal questions return the definition
  that was current then. Recipes reference ids/families (not formulas), so changes propagate without
  editing recipes.
- The `ContextPackage` `semantic_metrics` section gains `resolved`, `descriptor`, `ambiguous_metric`, and
  `variant_index` fields.
- New per-tenant decision: the **default member** and disambiguation policy per family are Finance/RevOps
  calls (open question §14.4); ship opinionated defaults (e.g. `gross_revenue_churn_rate`, `arr`).
- The Element Planner gains a metric-binding step; the Provenance Finalizer stamps descriptor metadata.

## Governance of disambiguation metadata (resolves red-team F8)

The `variant_index` and descriptor metadata are context and can leak. If governance redacts a metric the
caller may not see (e.g. ARR for a rep), the variant index must not reveal that sibling's existence or
definition. Therefore **disambiguation runs after the `PolicyDecision` filter**: the family member set is
filtered to what the caller may access *before* the default is chosen and the variant index is built.
Siblings the caller cannot access never appear in the package. This is stated in
`contracts/context-package.schema.json` (`metricFact.variant_index` is post-redaction).

## Field resolution (resolves red-team F1)

`recipe.fields` for `semantic_metrics` resolve to active Metric Descriptors by **id or alias
(case-insensitive)**. A CI lint (`eval/lint_config_bundle.py`) fails the bundle if any field does not
resolve, so a recipe cannot reference an undefined metric.
