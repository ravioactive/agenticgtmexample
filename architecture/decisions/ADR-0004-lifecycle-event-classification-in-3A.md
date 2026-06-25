# ADR-0004 — Lifecycle-event classification is owned by the Intent Parser (3A)

Status: Accepted · Date: 2026-06-21 · Deciders: Arun (review)
Related: `layers/3E-context-assembler.md` §8, `system-design-spec.md` (component A),
`contracts/gtm-workflow-catalog.schema.json` (binding)

## Context

The recipe-driven Assembler (ADR-0002) selects a recipe by the request's GTM `lifecycle_event`
(acquire, activate, convert, onboard, adopt, expand, renew, winback, executive). Something must produce
that classification. Two placements:

- **In the Assembler (3E)** — the Assembler infers the lifecycle event itself. Keeps the dependency
  internal, but duplicates intent work the parser already does and couples classification to packing.
- **In the Intent Parser (3A)** — the parser, which already extracts metric/dimensions/grain/as-of,
  also classifies the lifecycle event and emits it on `RequestContext`.

## Decision

The **Intent Parser (3A) owns lifecycle-event classification** and emits `intent.lifecycle_event` plus
a classification confidence and an optional deliverable hint on `RequestContext`. The Assembler
**consumes** it via the catalog `binding.map`.

Fallback: if 3A confidence is below the catalog's `low_confidence_threshold` (default 0.6) or the event
is unknown, the Binder selects `generic_fallback` and flags `recipe_confidence=low` on the package and
in the audit record. The Assembler never guesses a specific recipe from a low-confidence signal.

## Consequences

- One place reasons about intent; the Assembler stays focused on assembly. Grain (already a 3A output)
  and lifecycle event are produced together and stay consistent.
- 3A's output contract grows by two fields (`lifecycle_event`, `lifecycle_confidence`); 3A's design doc
  must add the classifier (LLM-based or grammar/DSL, tactical).
- Recipe coverage (Stage 4 eval metric) becomes a direct read on 3A classification quality: low
  coverage points at the parser or a catalog gap, not at the packer.
- The fallback path guarantees the Assembler always produces a governed, provenance-tagged package even
  when intent is ambiguous, rather than failing the request.
