# Stage 0 — Foundations & Spine Contracts

Status: DRAFT for review · Owner: Arun · Date: 2026-06-21
Closes the Stage 0 gate in `00-plan-of-plans.md`. Locked decisions: see `decisions/ADR-0001`.

This doc is the cross-cutting foundation every other layer composes against: the **contract register**
(the typed schemas), the **component register** (the canonical 3A–3F names), the **portable-core vs
swappable** boundary, the **buy-vs-build** map, and the deployment posture. The storage-layer taxonomy is
in `concepts/storage-layer-taxonomy.md`.

## 1. Contract register (source of truth for the spine's data contracts)

All schemas live in `architecture/contracts/`. Seven core contracts + the assembler/config contracts the
later stages introduced.

| Contract | File | Produced by | Consumed by |
| --- | --- | --- | --- |
| **RequestContext** | `request-context.schema.json` | ingress/authn + 3A | all downstream |
| **CanonicalIDRegistry** | `canonical-id.schema.json` | 3B resolution | every layer (keys) |
| **ProvenanceTag** | `provenance-tag.schema.json` | ingest (Stage 2) + 3E finalize | agents, audit |
| **ContextPackage** | `context-package.schema.json` | 3E assembler | agents, eval harness |
| **PolicyDecision** | `policy-decision.schema.json` | 3C governance | 3D, 3E, audit |
| **AuditRecord** | `audit-record.schema.json` | Stage 4 logger | compliance (query) |
| **MutationEnvelope** | `mutation-envelope.schema.json` | write path (Stage 1/2) | source-of-record, audit |
| AssemblyRecipe | `assembly-recipe.schema.json` | GTM Context Engineer | 3D (fan_out) + 3E (pack) |
| GTMWorkflowCatalog | `gtm-workflow-catalog.schema.json` | GTM Context Engineer | 3E binder |
| MetricsCatalog | `metric-descriptor.schema.json` | Finance/RevOps + GTM CE | 3E, agents |
| BenchmarkThresholds | `benchmark-thresholds.schema.json` | tenant owners | 3E, harness |
| JTBDCatalog | `jtbd-catalog.schema.json` | GTM Context Engineer | recipes |

Config-as-code (not contracts): `signal-taxonomy.yaml`, the example bundles in `config-examples/`.
Bundle integrity is gated by `eval/lint_config_bundle.py`.

## 2. Component register (source of truth for the 3A–3F labels)

Canonical ids and names, so every doc cites one set (the spine spec used bare letters A–E; this is the
numbered set the plan and all layer docs use).

| id | Component | Stage doc |
| --- | --- | --- |
| 3A | Intent Parser & Decomposition Engine | (pending) |
| 3B | Identity Resolution & Canonical Registry | (pending) |
| 3C | Permission & Governance Interceptor | (pending) |
| 3D | Retrieval Orchestrator | (pending) |
| **3E** | **Context Assembler & Provenance Tagger** | `layers/3E-context-assembler.md` (done) |
| 3F | Storage Layers & Source-System Read Adapters | `concepts/storage-layer-taxonomy.md` + (pending) |

Cross-cutting: Stage 1 lifecycle, Stage 2 ingestion/sync, Stage 4 governance/observability
(`layers/4-eval-and-feedback-harness.md`), Stage 5 configurability, Stage 6 deployment.

## 3. Portable-core vs swappable-infrastructure boundary

The moat is the governed/resolved/assembled context, not the plumbing. Build in-house; rent the rest.

| Build (portable core, in-house) | Buy / swappable (behind the Context API) |
| --- | --- |
| Canonical ID registry + resolution logic | Vector store (pgvector / Qdrant) |
| Governance interceptor + policy model | Graph store (Kuzu / Neo4j) |
| Context Assembler + recipe/metric/JTBD model | Probabilistic matcher (e.g. Splink) |
| Provenance + audit + eval/feedback harness | Warehouse + transform (Snowflake/Databricks + dbt) |
| MCP server / Context API surface | Ingestion (Fivetran/Airbyte + CDC) |
| | LLM / agent runtime (Agentforce, Claude, Sierra, custom) |

Test every core decision against: "would this still hold if we swap the CRM, the vector store, the IdP,
the precedence rules, or the entire GTM stack?" Anything that hard-codes one company's stack into the
core is rejected.

## 4. Buy-vs-build posture

Opinionated about the architecture, agnostic about the vendors, including the agent vendor. Each concrete
vendor pick is its own ADR (the reference stack is a revisable starting menu, ADR-0001). The agent is a
consumer; the context layer outlives any runtime.

## 5. Deployment posture (carried from ADR-0001)

Single-tenant in the customer's VPC only (no multi-tenant SaaS). Config-as-code bundle primary (GitOps)
with a thin admin API for runtime toggles. Built on the customer's warehouse, dbt models, and IdP, the
spine is added to what they already own.

## 6. Stage 0 exit

Seven core contracts authored and consistent with the 3E build that exercised them; storage taxonomy
fixed; configurability boundary and buy-vs-build stated. **Next:** Stage 1 (lifecycle skeleton) or Stage
3A (Intent Parser), the direct upstream that produces `RequestContext.intent`.
