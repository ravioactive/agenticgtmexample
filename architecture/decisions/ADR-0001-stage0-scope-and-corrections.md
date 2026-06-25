# ADR-0001 — Stage 0 scope decisions and accepted spec corrections

Status: Accepted · Date: 2026-06-20 · Deciders: Arun (review)

## Context

Before locking the plan of plans, the System Design Spec was reviewed (`01-spec-review.md`),
producing sixteen findings (four BLOCKER, seven MAJOR, five MINOR). Two of them required a scope
decision rather than a structural fix. This ADR records those decisions and the acceptance of the
remaining corrections, so later stages have a single source of intent.

## Decision

### Scope decisions
1. **Write-back is in scope for v1.** The Spine is not read-only. Agents may write facts/updates
   through the Spine. This introduces a write request lifecycle (Stage 1), write governance (3C),
   a `MutationEnvelope` contract (Stage 0), and write-back propagation to source-of-record
   (Stage 2). Agent-authored facts must be lineage-tagged and distinguishable from source-of-record
   truth (the deck warns about agents writing "back as truth").
2. **Bi-temporal is in scope for v1.** Every stored fact carries valid-time and transaction-time.
   The Intent Parser detects as-of intent (3A), ingestion stamps both times (Stage 2), the
   Orchestrator filters by as-of (3D), and storage layers are bi-temporal (3F). Retrofitting this
   later would be expensive, so it is built in from the start.

### Prior Stage 0 decisions (carried, for completeness)
- Tenancy: single-tenant in customer VPC only.
- Configuration surface: config-as-code bundle primary; thin admin API for runtime toggles only.
- Stack authority: reference stack is a revisable starting menu; every concrete pick is its own ADR.
- Deliverable depth: architecture docs + contracts + diagrams + example configs (no app code / IaC).
- Contract set: seven core contracts, with `PolicyDecision` promoted to first-class (resolves the
  open C0.3 question).

### Accepted corrections (all sixteen findings)
All findings accepted. Structural ones change the plan: new Stage 2 (Ingestion & Sync, F8);
governance wraps identity resolution (F5); ingress + authentication surface added to Stage 1 (F9);
the "Semantic Layer" split into a config-as-code Metrics Catalog vs the Knowledge Graph data layer
(F1, F7); two token budgets with the Assembler as sole packer (F2); expanded `AuditRecord` (F10);
async-refresh-or-flag freshness rule (F3); authoritative storage-layer taxonomy (F14). Remaining
findings are handled within their stages per the resolution map in `00-plan-of-plans.md` section 5.

## Consequences

- Larger v1 surface: ingestion, write-back, and bi-temporal each add real engineering. Phase 1 cut
  line (Stage 6) must decide how much of each ships first.
- The clean five-step lifecycle from the spec is superseded by a read path and a write path, with
  governance wrapping resolution.
- Source-of-record ownership for write-back becomes a Stage 2 critical question.
- The spec document itself remains as the original blueprint; this plan supersedes it where they
  diverge. Open question for Arun: annotate/correct the spec in place, or let the plan supersede it.
