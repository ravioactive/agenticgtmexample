# ADR-0008 — Benchmark thresholds are tenant-set config with provenance; no public defaults

Status: Accepted · Date: 2026-06-21 · Deciders: Arun (review)
Related: `contracts/benchmark-thresholds.schema.json`, `config-examples/benchmark-thresholds-example.yaml`,
omissions-tracker #16

## Context

The Assembler and the eval/observability harness need to judge "is this number healthy / good / at-risk"
(e.g. is a 32% activation rate good?). The temptation is to bake in public benchmarks. The research shows
why that is dangerous: the most-cited PLG benchmark source (OpenView) wound down in 2024, so public
numbers are dated 2022-23; benchmark definitions vary wildly; and a wrong "healthy" verdict is worse than
none because it is confidently misleading. The current design correctly does not hard-code thresholds;
this ADR holds that with fidelity by giving thresholds a controlled parameterization.

## Decision

Thresholds are **tenant-set config-as-code** (`benchmark-thresholds` contract), not runtime constants.

- The runtime ships **no numeric defaults.** Absence of a threshold means "no target set"; the Assembler
  **omits** the healthy/at-risk judgment rather than guessing (`policy.no_public_defaults: true`,
  `missing_threshold_behavior: omit_judgment`).
- Every threshold carries **provenance**: `direction`, `target`/`healthy_band`, `source`
  (`tenant_set` | `historical_self` | `peer_cohort` | `external_benchmark`), `owner`, `as_of`, and a
  `review_cadence` (thresholds drift; they expire and must be re-confirmed).
- **External benchmarks are opt-in and labeled.** `source: external_benchmark` requires a `source_note`
  citation + date; it is a conscious tenant choice, never a silent default.
- Metric Descriptors reference a threshold via `threshold_ref`; the threshold is governed separately from
  the metric definition so targets can change without versioning the metric.

## Consequences

- "This number is good" becomes an auditable claim (who set the target, from what source, when).
- No misleading verdicts from stale public benchmarks; the system says "no target set" instead of guessing.
- The GTM Context Engineer owns thresholds and the review cadence; Finance/RevOps own the ones in their
  domain.
- Eval and observability consume the same thresholds, so prod alarms and graded "good/bad" use one source
  of truth.
