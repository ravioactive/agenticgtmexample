# ADR-0007 — Eval & feedback harness as a parallel system, with agent governance primitives

Status: Accepted · Date: 2026-06-21 · Deciders: Arun (review)
Related: `layers/4-eval-and-feedback-harness.md`, ADR-0003 (learning loop), omissions-tracker #13

## Context

The deck commits the eval harness to Phase 1, and the research is unambiguous that what breaks agentic
GTM is data quality, identity, and governance lagging deployment. A test suite bolted on at the end does
not address this; what is needed is a standing system that generates eval data, watches prod, feeds prod
signal back into the datasets, and governs the agents.

## Decision

Stand up the eval & feedback harness as a **parallel system** to the runtime, with four coupled jobs:

1. **Eval dataset generation methodology** — per-recipe golden sets built from three sources (prod-seed
   primary, synthetic augmentation, SME-labeled gold), grading *assembly assertions* (provenance 100%,
   correct recipe bound, required elements present, correct metric resolved+disambiguated, no unflagged
   stale, within budget). Datasets are versioned and pinned to recipe/catalog/threshold versions.
2. **Prod observability & monitoring** — quality metrics + agent-behavior telemetry, keyed to
   `assembly_ref` and the expanded `AuditRecord`, with drift and threshold alarms.
3. **Feedback loop** — chosen agent responses + behaviors + outcomes + prod metrics, human-curated, flow
   back into dataset generation and into weight-delta proposals (ADR-0003). Both paths human-gated.
4. **Agent governance primitives** — agent identity (every agent a scoped principal), prompt/version
   registry, rollback for any promoted change, and the eval suite as a hard **release gate**.

## Consequences

- Eval is a gate, not just a monitor: a recipe/catalog/prompt change cannot ship if it regresses its
  golden set or drops provenance coverage below 100%.
- The layer compounds with use, by construction: prod behavior improves the golden sets and the weights.
- New obligations: `assembly_ref` extends to carry agent prompt version; an outcome-attribution window per
  recipe; PII/consent scrubbing in dataset generation (B2C).
- Ownership: the GTM Context Engineer owns curation and promotion; spine engineers own the runtime hooks
  (telemetry, identity passthrough, rollback mechanics).
- Phasing: golden sets + core monitors + gate for the 2 flagship recipes in P1; full plane + identity +
  registry in P2; the feedback loop in P3.
