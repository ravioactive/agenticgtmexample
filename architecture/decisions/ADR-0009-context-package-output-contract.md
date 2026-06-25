# ADR-0009 — The ContextPackage output contract and package confidence

Status: Accepted · Date: 2026-06-21 · Deciders: Arun (review)
Related: `contracts/context-package.schema.json`, `layers/3E-context-assembler.md` §5/§5A,
red-team findings F5 (missing output schema) and F9 (undefined confidence)

## Context

Recipes set `output_schema_ref` to a `ContextPackage` schema that did not exist, so consuming agents had
no contract to validate against and the eval harness had nothing to assert against (F5). Separately,
"package confidence" was named ("min-bounded weighted mean") but never defined, so a number the agent is
told to trust had no computation behind it (F9).

## Decision

1. **Author the output contract** `contracts/context-package.schema.json` as the single agent-facing
   schema. It has `meta` (assembly_ref, recipe id+version, motion, jtbd_ref, as_of, grain, lineage,
   recipe_confidence, package_confidence, coverage, evictions), `sections` (typed per element id, with the
   §5A `semantic_metrics` shape: requested/resolved/value/descriptor/ambiguous_metric/variant_index), and a
   pinned `provenance_index`. All recipes point `output_schema_ref` at it; the eval harness asserts against
   it.

2. **Define package confidence** as a **min-bounded weighted mean**: the weighted mean of per-fact
   confidence weighted by tokens-in-package, then lower-bounded by the minimum confidence among the
   satisfied pinned+required elements. One untrustworthy required fact therefore caps the package
   confidence, which is the conservative behavior we want for decision-input context.

3. **`variant_index` is post-redaction** (ties to ADR-0005 F8): siblings the caller cannot access are
   excluded before the package is built.

## Consequences

- The "self-describing output against a declared schema" claim is now real and testable.
- `evictions` and `coverage` in `meta` make budget packing (F4) and required-floor accounting auditable.
- Agents can validate structurally and rely on a defined confidence; "challenge any number" is backed by
  `provenance_index` + descriptor + a defined package_confidence.
- The schema must version alongside recipe/metric schema changes; the eval dataset pins to its version.
