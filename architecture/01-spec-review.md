# Spec Review — Findings Against `system-design-spec.md`

Status: reviewed; all findings accepted and resolved into the plan · Owner: Arun · Date: 2026-06-20

Review of the System Design Spec for correctness, placement, completeness, and coherence. Each
finding: what the spec says, the problem, the fix, and a **Resolved** line giving the location
(in `00-plan-of-plans.md` / ADR-0001) and nature of the resolution. Severity: BLOCKER (changes
architecture shape), MAJOR (must resolve before the affected stage), MINOR (tighten / make
tenant-configurable).

Scope decisions taken at review (see ADR-0001): write-back **in scope** for v1; bi-temporal **in
scope** for v1.

---

## A. Contradictions and incorrect statements

### F1 — Semantic Layer is two different things, conflated. [BLOCKER]
Component A requires the Intent Parser to align metrics "to the canonical definitions in the
**Semantic Layer**" during Step 1. But Step 4 lists "Semantic" as one of the parallel **storage
layers** retrieved after governance. So the Semantic Layer is simultaneously (a) a metric/dimension
**definition catalog** read at parse time and (b) a **data source** fetched at retrieval time.
Source-precedence config is also told to live "in the Semantic Layer" (Open Q3), compounding the
overload.
**Fix:** split into a **Semantic/Metrics Catalog** (config-as-code: definitions, grain rules,
source-precedence) consulted at parse and assembly time, distinct from the retrieved layer (which is
really the Knowledge Graph).
**Resolved:** Stage 0 — Metrics Catalog defined as a first-class config artifact, separate from the
Knowledge Graph data layer; storage-layer taxonomy reconciled. Nature: structural split + taxonomy
fix.

### F2 — Token budget is owned by two components; double-ranking. [MAJOR]
Component D "respects the Token Budget provided by the assembler" and prunes; Component E then does
"trust-per-token greedy packing within the token budget." Both prune to budget, so the Assembler can
never reach the global optimum.
**Fix:** two budgets. Orchestrator owns fan-out / per-layer candidate limits; Assembler owns the
single final token budget and is the only packer.
**Resolved:** Stage 1 (two budgets defined and assigned), 3D (candidate selection only), 3E (sole
packer). Nature: responsibility split.

### F3 — Freshness: "dynamic refresh" vs "degraded graceful" contradict. [MAJOR]
Section 3 says attempt a dynamic refresh on SLA breach; Component D says do not block, flag stale.
No rule reconciles them, and synchronous refresh fights the latency target.
**Fix:** serve last-known-good with a Stale flag now and trigger an **asynchronous** refresh;
synchronous refresh only as an explicit bounded per-tenant policy.
**Resolved:** Stage 2 (async-refresh-or-flag rule defined at the ingestion source of freshness),
Stage 4 (freshness engine implements it). Nature: decision rule + relocation to ingest.

### F4 — Vendor-agnostic preamble contradicted by the body. [MINOR]
The preamble excludes vendor choices; the body hardcodes Splink, a `< 0.9` threshold, Jira/Slack,
Dynamics, CPQ.
**Fix:** demote to non-binding examples; make the match threshold per-tenant config, calibrated per
linkage.
**Resolved:** Stage 3B — engine and threshold treated as tactical/config, not spec. Nature:
demotion to config; F11/stack-authority decision (revisable menu) reinforces.

---

## B. Sequencing and placement problems

### F5 — Identity Resolution runs before Governance, but it reads data and processes PII. [BLOCKER]
Resolving entities (and fuzzy-matching B2C PII) happens before the caller's authorization and
purpose-limitation are checked. Risks: resolution-as-oracle leak; GDPR purpose-limitation breach
against the spec's own Component C.
**Fix:** governance must scope resolution — coarse pre-resolution authz, resolve within scope, then
fine-grained authz on the resolved Canonical ID.
**Resolved:** Stage 1 — lifecycle redrawn so **governance wraps identity resolution**; 3B operates
within caller-authorized scope; 3C enforces authz before PII processing. Nature: lifecycle reorder
(the clean 5-step line is superseded).

### F6 — Provenance/lineage minted too late. [MINOR]
Component E creates the lineage ID at assembly; it should be minted at ingress and propagated.
**Fix:** mint lineage at ingress; D stamps source/freshness; E finalizes the tag.
**Resolved:** Stage 0 (RequestContext carries lineage ID minted at ingress), 3E finalizes. Nature:
move minting upstream.

### F7 — Source-precedence config placed "in the Semantic Layer." [MINOR]
Precedence is governance/semantic configuration, not a data layer (per F1).
**Fix:** precedence lives in the Metrics Catalog config.
**Resolved:** Stage 0 (Metrics Catalog owns precedence), 3D consumes it; logged to audit. Nature:
relocation to config.

---

## C. Missing or incomplete

### F8 — The entire ingestion / write path is absent. [BLOCKER]
The spec is read-only; freshness, precedence, and bi-temporal correctness all originate in how data
enters, which is unspecified.
**Fix:** add an ingestion / connector-sync workstream that populates the storage layers and stamps
as-of/transaction time.
**Resolved:** New **Stage 2 — Ingestion & Sync Pipeline** (incremental sync, schema-drift,
backpressure, health checks, bi-temporal stamping, write-back propagation). Nature: new stage.

### F9 — Caller Identity is never authenticated. [BLOCKER]
The governance model rests on Caller Identity, but the spec never says how it is established or
trusted, so it is spoofable.
**Fix:** add an entry-surface + authentication component (MCP/GraphQL/REST gateway, token validation
against the tenant IdP) as the true Step 0; runtime holds no source credentials.
**Resolved:** Stage 1 — ingress + authentication surface added as Step 0. Nature: new component;
couples to the 3C credential-pass-through fork.

### F10 — Audit record omits the decision and the produced output. [MAJOR]
Recorded fields omit the access decision, the assembled output, staleness flags, resolution
confidence, and budget evictions, despite the section's own promise to record "what it produced."
**Fix:** expand the record to include decision + policy version, output reference/hash, flags,
confidence.
**Resolved:** Stage 0 (`AuditRecord` expanded; `PolicyDecision` first-class), Stage 4 (logger).
Nature: contract expansion.

### F11 — Bi-temporal detection has no downstream fulfillment. [MAJOR]
Component A detects "as of" but nothing stores valid/transaction time or filters by as-of.
**Fix:** make storage and ingestion bi-temporal; D filters by as-of.
**Resolved:** Scoped **in** for v1 (ADR-0001 / C0.5). Stage 2 stamping, 3D as-of filter, 3F
bi-temporal storage, 3A detection feeds the filter. Nature: scope-in + cross-layer fulfillment.

### F12 — Live resolution behavior vs offline human review are conflated. [MAJOR]
The live request cannot wait for a human; the spec never says what the caller receives on ambiguity.
**Fix:** separate request-time policy (fail-closed / disambiguate / low-confidence-with-flag) from
the offline registry-improvement queue.
**Resolved:** Stage 3B — two distinct ambiguity paths specified. Nature: path separation.

### F13 — No caching layer and no read-vs-write scope in the lifecycle. [MINOR]
The lifecycle has no cache and is implicitly read-only.
**Fix:** declare scope explicitly; place cache with invalidation rules.
**Resolved:** Write-back scoped **in** (ADR-0001 / C0.5); Stage 1 adds the write path; cache placed
in Stage 6 with freshness/invalidation rules. Nature: scope decision + cache placement.

---

## D. Naming / coherence

### F14 — Storage-layer taxonomy is inconsistent. [MAJOR]
Step 4 lists five layers; Component D lists six (adds User/Session); "Episodic" and "User/Session"
overlap and are undefined; not reconciled with the deck.
**Fix:** one authoritative layer set with a one-line definition and access rule per layer; reconcile
"Semantic" (per F1) as the Knowledge Graph.
**Resolved:** Stage 0 — authoritative taxonomy; 3F builds to it. Nature: canonicalization.

### F15 — Customer grain (A) does not wire to match strategy (B). [MINOR]
A extracts grain; B chooses fuzzy vs deterministic; the dependency is implied, not stated.
**Fix:** state the wiring (B consumes A's grain).
**Resolved:** Stage 3A — grain output consumed by 3B. Nature: explicit interface wiring.

### F16 — Partial failure does not define interaction with precedence. [MINOR]
If the highest-precedence source times out, the spec does not say whether to degrade to the next or
return low-confidence.
**Fix:** define the partial-failure-times-precedence rule.
**Resolved:** Stage 3D — degrade-with-flag vs withhold rule. Nature: rule definition.

---

## Resolution summary

All sixteen findings accepted. Structural changes (new Stage 2; governance wraps resolution;
ingress+authn; Semantic Layer split; two token budgets; expanded audit; async freshness rule;
authoritative taxonomy) are reflected in `00-plan-of-plans.md` rev 2, section 5 (resolution map) and
recorded in `ADR-0001`. Two scope decisions (write-back in, bi-temporal in) recorded in ADR-0001.
Open follow-up: whether to annotate the source spec in place or let the plan supersede it.
