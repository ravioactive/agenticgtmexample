# Context Spine — Plan of Plans

Status: DRAFT for review · Owner: Arun · Last updated: 2026-06-20 (rev 2, post spec-review)

This is the meta-plan: how we go from the high-level System Design Spec to complete tactical
clarity, layer by layer, with a review gate at each step. It is not the architecture itself. It is
the sequence, the deliverables per stage, and the questions that must be answered before each stage
can close.

Rev 2 folds in the sixteen findings from `01-spec-review.md` and two scope decisions taken at
review (write-back in scope, bi-temporal in scope). See section 5 for the resolution map.

---

## 1. Operating model (how each stage runs)

Each stage produces three things and ends in a review with you:

1. **A design doc** for the layer (`architecture/layers/NN-<layer>.md`): functional behavior,
   interfaces, data contracts, failure modes, and how it interlocks with neighbors.
2. **A decision log** of the choices made (`architecture/decisions/ADR-NNNN-*.md`, one ADR per real
   decision) with options, trade-offs, and the call.
3. **Contracts / schemas / config examples** the layer introduces (`architecture/contracts/`,
   `architecture/config-examples/`).

Two classes of question per stage:

- **Critical (show-stopper):** changes the shape of the architecture. We do not proceed past the
  stage until these are answered.
- **Tactical:** a technical choice that needs consensus but does not block the skeleton (e.g.
  pgvector vs Qdrant). I propose a recommended default, flag it inline, and we confirm when we reach
  that detail. Tracked in `architecture/decisions/tactical-register.md`.

Design rule that overrides everything: **the Spine must stay pluggable and configurable per
company.** Every layer decision is tested against "would this still hold if we swap the CRM, the
vector store, the IdP, the source-precedence rules, or the entire GTM stack?" Anything that
hard-codes one company's stack into the core is rejected.

---

## 2. The stage sequence

```
Stage 0  Foundations & Spine Contracts      (cross-cutting; must come first)
Stage 1  Request Lifecycle Skeleton          (read + write paths, ingress+authn, error taxonomy)
Stage 2  Ingestion & Sync Pipeline           (source -> spine, write-back, bi-temporal, freshness origin)
Stage 3  Component Deep Designs              (one review per component, 3A..3F)
Stage 4  Governance & Observability          (audit, drift, freshness SLA, eval harness)
Stage 5  Configurability & Onboarding        (adapter SDK + per-tenant config bundle)
Stage 6  Deployment, Ops & Phasing           (topology, tech decisions, Phase 1 cut line)
```

Change from rev 1: Ingestion & Sync is now its own Stage 2 (was wrongly folded into a read-side
"adapter" component). The read components shift to Stage 3. Reason: freshness, source precedence,
and bi-temporal correctness are all properties of how and when data enters, so the ingest model
must be settled before the read components that depend on it.

---

### Stage 0 — Foundations & Spine Contracts

**Objective.** Lock the cross-cutting decisions and the data contracts that every other layer
depends on, so later stages compose instead of colliding.

**Deliverables.**
- The core contracts as schemas, now seven:
  - `RequestContext` — intent, entities, grain, **as-of / bi-temporal intent**, **token budget**
    (declared by the caller, see F2), **caller identity reference**, and a **lineage ID minted at
    ingress** (F6).
  - `CanonicalID` + registry record — cross-reference, match weights, confidence.
  - `ProvenanceTag` — source, **valid-time + transaction-time** (bi-temporal, F11), freshness,
    staleness flag, confidence, lineage ID.
  - `ContextPackage` — the assembled, self-describing output with receipts.
  - `AuditRecord` — expanded to include **access decision + policy version, produced-output
    reference/hash, staleness flags, resolution confidence, budget evictions** (F10).
  - `MutationEnvelope` — **new: the write-back request** (agent-authored fact or update), carrying
    target, payload, caller identity, lineage, and intended source-of-record.
  - `PolicyDecision` — promoted to first-class (resolves open C0.3): the allow/deny/redact result,
    with reason and policy version, emitted by governance and recorded in audit.
- **Metrics Catalog** as a first-class config artifact (config-as-code): metric and dimension
  definitions, grain rules, and **source-precedence hierarchy** (F1, F7). This is distinct from any
  retrieved data layer.
- **Authoritative storage-layer taxonomy** (F14): one named set, one-line definition and access
  rule per layer, reconciled with the deck (the spec's "Semantic" retrieval layer is the Knowledge
  Graph; the catalog is config, not a layer). Decide whether the layer set is itself
  tenant-configurable.
- Configurability model: tenant config bundle (config-as-code primary), portable-core vs swappable
  -infrastructure boundary, buy-vs-build map.
- Deployment posture statement: single-tenant in customer VPC.

**Critical questions (gate).**
- C0.1 Tenancy — **RESOLVED:** single-tenant in customer VPC only.
- C0.2 Configuration surface — **RESOLVED:** config-as-code bundle primary, thin admin API for
  runtime toggles only.
- C0.3 Complete contract set — **RESOLVED:** seven contracts above, `PolicyDecision` made
  first-class.
- C0.4 Stack authority — **RESOLVED:** reference stack is a revisable starting menu; each pick is an
  ADR.
- C0.5 Scope — **RESOLVED:** **write-back is in scope for v1**, and **bi-temporal is in scope for
  v1**. Both thread through Stage 1 (write lifecycle), Stage 2 (bi-temporal stamping, write-back
  propagation), and Stage 3 storage/retrieval.

**Tactical questions.** Config file format (YAML vs JSON vs TS); schema language (JSON Schema vs
Protobuf vs Zod); contract versioning scheme.

---

### Stage 1 — Request Lifecycle Skeleton

**Objective.** Make the request lifecycle concrete end to end for **both read and write**, every
hop, every interface, and every way a request can fail or degrade, before we deepen any component.

**Deliverables.**
- **Ingress + authentication surface** as the true Step 0 (F9): the MCP / GraphQL / REST gateway and
  token validation against the tenant IdP. Establishes a trusted Caller Identity; the runtime holds
  no source credentials.
- Two interlock sequence diagrams:
  - **Read path:** ingress/authn -> parse -> **governance-scoped identity resolution** -> fine-grained
    governance -> orchestrated retrieval -> assembly. Note the change from rev 1: **governance wraps
    identity resolution** rather than following it, so PII matching and registry lookups never run
    before the caller is authorized (F5).
  - **Write path:** ingress/authn -> parse/validate -> identity resolution -> **write governance** ->
    persist with lineage -> propagate to source-of-record (or stage) -> audit (uses
    `MutationEnvelope`).
- Component interface signatures keyed to the Stage 0 contracts.
- Error and degradation taxonomy: Resolution Exception, Access Deny, Partial Failure, Stale Data,
  Budget Overflow, Write Conflict, with prescribed handling for each.
- **Two budgets defined and assigned** (F2): Orchestrator owns fan-out / per-layer candidate limits
  and timeouts; Assembler owns the single final token budget and is the only packer.
- Latency budget allocation across hops against the stated p95 target.

**Critical questions (gate).**
- C1.1 Governance-wraps-resolution: confirm the two-phase authz (coarse pre-resolution gate, then
  fine-grained on the resolved Canonical ID), versus resolution over a pre-authorized partition.
- C1.2 Sync-only vs streaming/async assembly for large packages.
- C1.3 Hard end-to-end latency SLO, uniform or per-tier.
- C1.4 Write path: does the Spine write through to the source-of-record synchronously, stage for
  approval, or keep agent-authored facts in a Spine-owned store flagged as agent-asserted (the deck
  warns about agents writing "back as truth")?

**Tactical questions.** Internal transport (in-process vs gRPC vs HTTP); correlation-ID mechanics.

---

### Stage 2 — Ingestion & Sync Pipeline  (new)

**Objective.** Specify how data enters and leaves the storage layers, since freshness, precedence,
and bi-temporal correctness all originate here (F8).

**Deliverables.**
- Source -> Spine ingestion: incremental sync, schema-drift detection, backpressure, health checks
  (reconciled with the deck's source-system adapters).
- **Bi-temporal stamping** (F11): every ingested fact records valid-time and transaction-time;
  defines how as-of queries are later satisfied.
- **Freshness origin and the refresh rule** (F3): read path serves last-known-good with a Stale flag
  and triggers an **asynchronous** refresh out of band; synchronous refresh, if ever allowed, is an
  explicit bounded per-tenant policy.
- **Write-back propagation** (C0.5): how `MutationEnvelope` writes reach the source-of-record,
  conflict handling, and lineage of agent-authored facts.
- Ingestion-side provenance: source and as-of stamped at write time so the read path inherits them.

**Critical questions (gate).** Sync model (CDC vs poll vs push per source); source-of-record
ownership for write-back; bi-temporal storage approach (native vs application-level); replay /
backfill strategy.

---

### Stage 3 — Component Deep Designs

One review per component. Each produces its own layer doc, ADRs, and any schemas. (Was Stage 2 in
rev 1; renumbered.)

**3A — Intent Parser & Decomposition Engine.** NL to intent object; schema alignment to the
**Metrics Catalog** (config, not a data layer, F1); customer-grain extraction (individual vs
account); bi-temporal/as-of detection feeding the as-of filter (F11); separation of Question from
Caller Identity; **grain output consumed by 3B to select match strategy** (F15). *Tactical:*
LLM-based vs grammar/DSL parsing; confidence thresholds.

**3B — Identity Resolution Service & Canonical Registry.** Source IDs to stable `Canonical ID`,
operating **within the caller-authorized scope** set by governance (F5); deterministic (B2B) +
probabilistic (B2C, PII-safe) matching with explainable weights; registry cross-reference.
**Two distinct ambiguity paths** (F12): request-time policy (fail-closed / disambiguate /
low-confidence-with-flag) and the offline human-review queue for registry improvement.
*Critical:* deterministic-only vs probabilistic in Phase 1; registry seeding/correction.
*Tactical:* match engine and **per-tenant threshold as config**, not a constant (F4).

**3C — Permission & Governance Interceptor.** Policy-below-the-prompt; **wraps identity resolution**
and gates retrieval and writes; RBAC/ABAC on `Canonical ID` + `Caller Identity`; B2C
purpose-limitation (GDPR/CCPA) enforced **before** PII processing (F5); emits `PolicyDecision`;
auditable deny. *Critical:* credential pass-through (runtime holds no creds) vs service-identity +
policy. *Tactical:* OPA vs Cedar; policy-bundle distribution.

**3D — Retrieval Orchestrator.** Parallel fan-out across the storage layers; per-layer timeouts;
partial-failure status flags; freshness/source header injection; **candidate selection within
fan-out limits, not final-token pruning** (F2); applies as-of filters (F11); source-precedence
arbitration from the Metrics Catalog, logged to audit (F7). **Partial-failure x precedence rule**
(F16): if the highest-precedence source fails, define degrade-with-flag vs withhold. *Critical:* is
the layer set fixed or tenant-configurable; ranking authority. *Tactical:* concurrency; timeout
defaults.

**3E — Context Assembler & Provenance Tagger.** Raw blocks to LLM/MCP output; **finalizes the
provenance tag** that accreted across hops (F6); self-describing output with confidence/receipts;
**sole owner of trust-per-token packing to the final token budget** (F2). *Critical:* output schema
contract with consuming agents; confidence computation. *Tactical:* packing parameters;
serialization.

**3F — Storage Layers & Source-System Read Adapters.** The authoritative layer set from Stage 0
(F14), each **bi-temporal** (F11); read-adapter contract for pluggable sources. The write/sync side
lives in Stage 2. *Critical:* the adapter contract; storage-layer ownership of the catalog binding.
*Tactical:* vector store; graph store; embedding/refresh pipeline.

---

### Stage 4 — Governance & Observability

**Objective.** Make compliance a query, not a research project, and make the system measurable.

**Deliverables.**
- Audit Logger design over the **expanded `AuditRecord`** (F10): immutable, queryable lineage per
  request including the access decision, policy version, produced-output reference, staleness flags,
  and resolution confidence, for both reads and writes.
- Drift Monitor: resolution-drift capture (bad merges, missed canonical links) and alerting.
- Freshness SLA engine implementing the async-refresh-or-flag rule from Stage 2 (F3).
- Eval Harness spec (Phase 1 requirement): golden questions, provenance coverage, freshness SLA
  conformance, resolution-drift metrics, and the CI gate that blocks regressions.
  Deepened design (eval dataset generation, prod observability, the prod→dataset feedback loop, and
  agent-governance primitives: agent identity, prompt/version registry, rollback, release gate):
  `layers/4-eval-and-feedback-harness.md` (ADR-0007).

**Critical questions (gate).** Audit immutability mechanism and retention; golden-question coverage
and ownership; eval harness as release gate vs monitor.

---

### Stage 5 — Configurability & Onboarding Framework

**Objective.** Prove the Spine is genuinely pluggable by specifying what it takes to stand it up
against a new company's GTM stack.

**Deliverables.**
- Tenant config bundle schema: Metrics Catalog, source-precedence, RBAC/ABAC policies, freshness
  SLAs, identity match rules and thresholds, enabled connectors, enabled storage layers, sync mode.
- Connector/adapter SDK contract (read adapter from Stage 3F, sync adapter from Stage 2).
- "Onboard a new company" golden-path runbook and a worked example config for one concrete stack.

**Critical questions (gate).** Minimum viable config to onboard a tenant; self-serve by the
customer's engineers vs Ruvu-run; how config changes are validated and rolled out.

---

### Stage 6 — Deployment, Ops & Phasing

**Objective.** Land the runtime topology, resolve remaining tactical stack decisions, draw the
Phase 1 cut line.

**Deliverables.**
- Deployment topology (VPC, ingress/egress, network policy, secret management, DR/RTO-RPO),
  reconciled with the Context Engine deployment reference; placement of the cache layer with its own
  freshness/invalidation rules (F13).
- Consolidated tactical-decision register resolved: vector stack, graph stack, entity-resolution
  strategy, transport, sync mechanism, etc.
- Ownership / R&R alignment (spine vs support) and Phase 1 scope.

**Critical questions (gate).** Phase 1 source-system count and which ones; Phase 1 vs later for
probabilistic matching, streaming, multi-environment; ownership split.

**Status (partial, 2026-06-21).** Code organization + deployment CI/CD for the Assembler/spine drafted in
`layers/6-deployment-cicd.md`, with ADR-0012 ratifying: Python runtime; Ruvu-central build → cross-account
deploy into the customer VPC; polyrepo + per-tenant config; GitHub Actions + ArgoCD. Remaining Stage 6:
full topology + DR/RTO-RPO, connector packaging, load/latency SLO validation.

---

## 3. Asset organization

```
architecture/
  00-plan-of-plans.md            <- this file
  01-spec-review.md              <- findings + resolution map
  layers/                        <- one design doc per stage/component
  decisions/                     <- ADRs (one per decision) + tactical-register.md
  contracts/                     <- schemas for the core contracts and adapter interfaces
  config-examples/               <- example tenant config bundles
  diagrams/                      <- interlock, sequence, topology diagrams
eval/                            <- eval harness spec and golden-question sets
```

Working docs are Markdown (versionable, reviewable, diffable). Diagrams as Mermaid in the docs plus
exported SVG where a standalone visual helps.

---

## 4. Scope decisions locked at review (2026-06-20)

- Tenancy: single-tenant in customer VPC only.
- Configuration: config-as-code bundle primary; thin admin API for runtime toggles.
- Stack authority: reference stack is a revisable starting menu; every pick is an ADR.
- Deliverable depth: architecture docs + contracts + diagrams + example configs (no app code / IaC).
- **Write-back: in scope for v1.**
- **Bi-temporal: in scope for v1.**

---

## 5. Spec-review resolution map

How each finding from `01-spec-review.md` is addressed in this plan.

| Finding | Severity | Resolved in |
| --- | --- | --- |
| F1 Semantic Layer conflation | BLOCKER | Stage 0: Metrics Catalog as config, separate from Knowledge Graph; taxonomy fix |
| F2 Token budget double-owned | MAJOR | Stage 1 (two budgets) + 3D (candidates) + 3E (sole packer) |
| F3 Refresh vs degraded-graceful | MAJOR | Stage 2 (async-refresh-or-flag rule) + Stage 4 freshness engine |
| F4 Vendor-agnostic contradiction | MINOR | Stage 3B: engine + threshold demoted to per-tenant config |
| F5 Resolution before governance | BLOCKER | Stage 1 governance-wraps-resolution; 3B scoped; 3C authz-before-PII |
| F6 Lineage minted late | MINOR | Stage 0 RequestContext lineage at ingress; 3E finalizes |
| F7 Precedence in Semantic Layer | MINOR | Stage 0 Metrics Catalog owns precedence; 3D consumes |
| F8 Ingestion/write path missing | BLOCKER | New Stage 2 Ingestion & Sync |
| F9 Caller Identity unauthenticated | BLOCKER | Stage 1 ingress + authn surface (true Step 0) |
| F10 Audit omits decision + output | MAJOR | Stage 0 expanded AuditRecord; Stage 4 logger |
| F11 Bi-temporal not fulfilled | MAJOR | Scope-in (C0.5); Stage 2 stamping, 3D as-of filter, 3F bi-temporal storage |
| F12 Live vs offline resolution | MAJOR | Stage 3B two distinct ambiguity paths |
| F13 No cache / read-only unstated | MINOR | Write-back scoped-in (C0.5); cache placed in Stage 6; Stage 1 write path |
| F14 Storage taxonomy inconsistent | MAJOR | Stage 0 authoritative taxonomy |
| F15 Grain not wired to strategy | MINOR | Stage 3A grain output consumed by 3B |
| F16 Partial failure x precedence | MINOR | Stage 3D degrade-with-flag vs withhold rule |

---

## 6. Stage 0 status — COMPLETE (2026-06-21)

Stage 0 is built. Deliverables:
- Foundations doc: `layers/0-foundations.md` (contract register, component register 3A–3F,
  portable-core vs swappable boundary, buy-vs-build, deployment posture).
- Seven core contracts in `contracts/`: `request-context`, `canonical-id`, `provenance-tag`,
  `context-package`, `policy-decision`, `audit-record`, `mutation-envelope` (all valid; checked by
  `eval/lint_config_bundle.py`).
- Metrics Catalog schema: `contracts/metric-descriptor.schema.json` (+ families, ADR-0005).
- Authoritative storage-layer taxonomy: `concepts/storage-layer-taxonomy.md` (F14).
- Component/contract registers in the foundations doc are the source of truth for the 3A–3F labels.

Note: Stage 3E (Context Assembler) was built ahead of order as the core deliverable; its contracts
(`AssemblyRecipe`, `ContextPackage`, etc.) and ADRs 0002–0009 are in place. **Next:** Stage 1 (lifecycle
skeleton) or Stage 3A (Intent Parser), the direct upstream that produces `RequestContext.intent`.
