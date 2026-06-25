# Authoritative storage-layer taxonomy

Status: v1 · Owner: Arun · Date: 2026-06-21 · Resolves spec-review F14 (inconsistent taxonomy)

One named set of storage layers, reconciled with the deck (P5) and the spine spec. The recurring
confusion the spec-review flagged: the spec's "Semantic" *retrieval* layer is the **Knowledge Graph**;
the **Metrics Catalog is config, not a data layer** (it defines metrics; it is not where values live).
This doc is the single source of truth for layer ids used in recipes (`element.source_layer`) and
elsewhere.

| Layer | Name | Holds | Access rule | Bi-temporal |
| --- | --- | --- | --- | --- |
| **L1** | Metric / semantic store | Computed governed metric **values** (the numbers behind a Metric Descriptor's `formula_ref`, e.g. Cube/dbt-SL output) | Caller-scoped via `PolicyDecision`; values keyed by Canonical ID | Yes (as-of queries) |
| **L2** | Knowledge graph + Canonical ID registry | Entities and relationships (user→workspace→domain→account, committee, champion, deal/lifecycle state) and the ID crosswalk | Org/deal-team/consent scoping; registry keys every other layer | Yes |
| **L3** | Vector | Embedded unstructured chunks: support tickets, calls, in-app feedback, docs, playbooks | Caller-scoped; reranked at retrieval | Source-stamped |
| **L4** | Documents | Original documents (agreements, invoices), served lazily as MCP resources (`doc_refs`) | Caller-scoped; reference-only in packages | Source-stamped |
| **L5** | Episodic memory | What happened and what worked: actions, outcomes, play efficacy by segment (the learning substrate) | Scoped; feeds the learning loop (ADR-0003) | Append-only, time-stamped |
| **L6** | Session / user | Current session state, user preferences, **consent/purpose state (B2C)** | Caller-owned; consent-gated | Current + history |

Not a layer (config-as-code, Stage 0): **Metrics Catalog** (metric definitions + families),
**Workflow/Recipe Catalog**, **Signal taxonomy**, **Benchmark thresholds**, **JTBD catalog**,
**RBAC/ABAC policy bundle**, **source-precedence table**. These define how the layers are interpreted;
they are owned by the GTM Context Engineer.

**Is the layer set itself tenant-configurable?** The six layers are the fixed contract (recipes and the
orchestrator assume them). A tenant may *disable* a layer it has no data for (e.g. no episodic memory at
day 0) via the config bundle; it cannot invent a new typed layer without a spine change. This keeps the
read path stable while allowing lean starts.

Every layer is bi-temporal or source-time-stamped so the `as_of` filter (3D) and `ProvenanceTag`
valid/transaction times are satisfiable end to end.
