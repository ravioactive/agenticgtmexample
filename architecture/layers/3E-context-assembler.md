# Stage 3E — The Context Assembler (The Context Layer)

Status: DRAFT for review · Owner: Arun · Last updated: 2026-06-21
Depends on: `system-design-spec.md`, `architecture/00-plan-of-plans.md` (rev 2), `decisions/ADR-0001`
Scope decision for this doc: **recipe-driven assembler** (not the narrow packer, not the full read spine).
GTM motion this doc targets: **SMB / direct-subscription (self-serve, PLG) lifecycle.**

---

## 0. Why this doc exists, and why it is its own artifact

In the spine spec the Context Assembler is one line of the lifecycle: rank, pack to a token budget,
tag provenance, return. That is the mechanism. It is not yet the asset.

The thesis the whole company rests on (Hirak's line in the founder email, and slide 7 of the GTM
deck) is that agents are interchangeable and the **governed, resolved, provenance-tagged context they
reason over is the moat.** If that is true, then the component that decides *what context to combine,
how to weight it, and why those elements belong together for the question being asked* is the
component that produces the moat. That component is the Assembler. This document treats it as the
core deliverable, with the depth the architects and the buyer will want to interrogate.

The Assembler is the one place where a business motion (the SMB subscription lifecycle) is turned
into an engineered artifact (a budgeted, provenance-tagged context package). Everything below the
Assembler is plumbing that stays constant across customers. Everything the customer recognizes as
"their GTM" enters here, as configuration, not code.

---

## 1. Scope and boundary

### 1.1 What the Assembler is, in one sentence

> A **recipe-driven packer**: given a resolved, governed, retrieved set of candidate context, it
> selects the **Assembly Recipe** for the GTM lifecycle event in the request, applies business
> weights and source precedence, packs the result to a token budget, finalizes provenance, and emits
> one self-describing `ContextPackage`.

### 1.2 The reframe versus the spine spec

The spec's component 3E was a packer with no knowledge of the business. This design keeps the packer
core and adds two things in front of it:

1. A **GTM Workflow Catalog** of **Assembly Recipes**, one per lifecycle event and intermediate
   deliverable. The catalog is configuration, shipped with opinionated SMB defaults, tenant-overridable.
2. A **weight and precedence resolver** that composes the trust score the packer ranks on, from
   recipe priorities, source precedence, freshness, confidence, and an **episodic-learned delta**.

The recipe is the unit that "embodies the canonical GTM workflow with a component per lifecycle event
and intermediate deliverable" (your phrasing). Slide 16's "renewal brief, 12,000 tok" is exactly one
recipe; this design generalizes that single example into a governed catalog.

### 1.3 In scope

- Recipe selection from the Workflow Catalog, keyed by `intent.lifecycle_event` + deliverable type.
- Recipe inheritance and override resolution (defaults → tenant → request hint).
- Element-level planning: per-element sub-budgets, required vs droppable, freshness floor, precedence.
- The final token budget and trust-per-token packing (the Assembler is the **sole packer**, per F2).
- Provenance finalization and package-level confidence.
- The `ContextPackage` output contract and the `assembly_ref` that the write-back loop links to.
- The episodic learning loop: outcome → recipe/segment weight deltas, human-gated.

### 1.4 Out of scope (owned elsewhere, consumed here)

- Ingress/authn, decomposition, identity resolution, governance, retrieval (Stages 1, 2, 3A–3D, 3F).
- Lifecycle-event *classification* itself. The Assembler **consumes** `intent.lifecycle_event`; the
  Intent Parser (3A) produces it. See ADR-0004 and the interlock in §8.
- Metric definitions and source-precedence *facts* (the Metrics Catalog, Stage 0). The Assembler reads
  precedence; it does not define it.
- Writing the episode. `ctx.episode.record` (the one write tool) lives in the write path (Stage 1/2);
  the Assembler only stamps the `assembly_ref` that makes the episode attributable.

### 1.5 The boundary rule (so the recipe does not leak into the wrong layer)

The recipe is selected once, early (right after intent + grain are known), and is **shared with the
Retrieval Orchestrator to scope its fan-out** and **owned by the Assembler for the final pack**. This
respects the two-budget split (F2): the recipe carries two distinct limit sets, `fan_out` (Orchestrator
owns: per-layer candidate counts, timeouts) and `pack` (Assembler owns: per-element token sub-budgets
and the single final token budget). One artifact, two consumers, no double-ownership.

---

## 2. The three questions, answered

### Q1 — What should the Assembler combine?

Not "everything retrieved." It combines a **named element set declared by the recipe for this
lifecycle event**, drawn from the six storage layers plus the Metrics Catalog, at the **customer grain
the question needs** (for SMB: individual + light account, i.e. user → workspace/team → domain). The
canonical element vocabulary (every recipe is built from these):

| Element | Source layer | What it carries (SMB) | Default disposition |
| --- | --- | --- | --- |
| `semantic_metrics` | L1 Metrics Catalog | Governed numbers: PQL/PQA score, usage depth, MRR, trial days left, NRR | Always-in (pinned) |
| `graph_facts` | L2 Graph + registry | user→workspace→domain→billing owner; seats; champion; plan/tier | Required |
| `vector_chunks` | L3 Vector | Reranked support tickets, in-app feedback, call/email touches, docs | Droppable, top-k |
| `doc_refs` | L4 Documents | Lazy original pointers (agreement, invoice) via MCP resources | Reference-only |
| `episodic_summary` | L5 Episodic | Which plays converted/retained for this segment, and their lift | Required |
| `session_user` | L6 Session/User | Current session state, prefs, **consent/purpose state (B2C)** | Context-gated |
| `provenance_index` | cross-cut | source · valid-time · transaction-time · freshness · lineage per fact | Always-in (pinned) |

The recipe says which of these are **required** (a renewal brief without renewal date and ARR-at-risk
is malformed), which are **droppable under budget pressure**, and the **floor** below which the
package is refused rather than shipped degraded.

### Q2 — How should it combine?

Three inputs feed the combination, exactly as you asked: business weights and logic, the data in a
parseable agent-friendly form, and the memory/knowledge stores.

1. **Business weights and logic as input.** Each recipe declares, per element: a priority weight, the
   per-element token sub-budget, the source-precedence reference (which source wins on conflict, from
   the Metrics Catalog), the freshness floor, and required/droppable. These are **opinionated SMB
   defaults shipped in the catalog**, overridable per tenant. This is the "business weights and logic
   as an input" you specified, made declarative and version-controlled.

2. **Data in a parseable, agent-friendly form.** The packer ranks candidates by **trust-per-token**
   and produces a single self-describing `ContextPackage`: typed sections, every fact tagged with
   `source · as_of · freshness · lineage_id · confidence`, sized to the agent's token budget, against a
   declared output schema (slide 17's contract). The agent never sees a database; it sees receipts.

3. **Memory and knowledge stores that raise fidelity.** Two of the seven elements are memory:
   `episodic_summary` (L5: what worked, for whom) and `session_user` (L6: who we are mid-conversation,
   what they prefer, what consent allows). Knowledge enters through `vector_chunks` and `doc_refs` (L3/L4:
   playbooks, glossary, brand, agreements). These are what let the package "capture business nuance in
   meeting the goal" rather than returning generic facts.

The composed trust score the packer ranks on:

```
trust(candidate) = recipe.element_priority
                 × source_precedence(field, Metrics Catalog)
                 × freshness_factor(as_of, recipe.freshness_floor)
                 × source_confidence
                 × episodic_weight_delta(recipe, segment)      # learned, human-gated
pack order        = trust ÷ tokens, greedy, with required elements pinned first
```

### Q3 — Why these components, and not others?

Because each lifecycle event answers a different business question, so each pulls a different element
mix. The "why" is the mapping from the **canonical SMB lifecycle** (§3) to the element set, and it is
defensible because it traces to what the motion actually needs at that moment:

- A **trial-conversion** decision needs the PQL number (metric), who else is on the domain (graph),
  what converted lookalikes (episodic), and recent friction signals (vector). It does **not** need
  renewal clause history; including it would burn budget and dilute the answer.
- A **renewal-risk** decision needs renewal date and ARR-at-risk (metric), the billing owner and
  champion validity (graph), agreement/usage deltas (vector/doc), and which renewal plays convert by
  segment (episodic).

The recipe encodes that reasoning once, auditable, instead of leaving an LLM to guess what to retrieve
per call. "Naive RAG dumps everything; assembled context scales with the question" (slide 16) is only
true if something decides *what the question needs*. That something is the recipe.

---

## 3. The canonical SMB direct-subscription workflow (the catalog)

The Workflow Catalog is the executable form of the SMB subscription lifecycle. Nine lifecycle events,
each producing one or more intermediate deliverables (the thing an agent or surface consumes). Entity
grain is individual + light account; privacy/consent is first-class because the direct-subscription
motion is largely B2C.

| # | Lifecycle event | Business question | Intermediate deliverable (recipe) | Lead elements |
| --- | --- | --- | --- | --- |
| 1 | **Acquire** | Is this lead/visitor ICP-fit, and where did they come from? | `acquisition_fit_snapshot` | metrics (fit/intent), graph (source attribution), vector (firmographic enrich) |
| 2 | **Activate** | Did they reach first value; what is blocking the aha moment? | `activation_state_brief` | metrics (activation events), session, episodic (activation plays) |
| 3 | **Convert** | Will this trial convert; what unblocks it now? | `trial_conversion_brief` | metrics (PQL, trial days left), graph (domain co-users), episodic, vector |
| 4 | **Onboard** | Is setup complete; what is the next setup step? | `onboarding_plan` | metrics (setup completion), graph (workspace), doc (setup guides) |
| 5 | **Adopt / Engage** | Is engagement healthy or sliding? | `engagement_health_snapshot` | metrics (usage trend, depth), episodic, session |
| 6 | **Expand / Upsell** | Is this account ready to expand; what is the play? | `expansion_readiness_brief` | metrics (PQA, seat saturation), graph (champion, committee), episodic |
| 7 | **Renew** | What is the renewal risk and ARR at stake? | `renewal_risk_brief` | metrics (renewal date, ARR, NRR), graph (billing owner), vector/doc, episodic |
| 8 | **Churn / Win-back** | Why did they leave; is win-back worth it and how? | `winback_brief` | metrics (churn reason, prior MRR), episodic (win-back plays), vector |
| 9 | **Referral / Advocacy** | Who will refer or advocate, and what is the play? | `referral_advocacy_brief` | metrics (promoter, invites, viral coef.), graph (referral network), episodic |

**Motion is a recipe dimension (ADR-0006).** Where motion changes what context is useful, a lifecycle
event has separate **self-serve** and **sales-assisted** deliverables that `extends` a motion-agnostic
base. Shipped instances: `convert` → `self_serve_conversion_brief` / `sales_assisted_conversion_brief`
over `trial_conversion_brief`; and `expand` → `self_serve_expansion_brief` / `sales_assisted_expansion_brief`
over `expansion_readiness_brief`.

**Recipes also reference three governed concept artifacts:** the signal taxonomy
(`concepts/signal-taxonomy.md` + `config-examples/signal-taxonomy.yaml`, recipe `signal_types`), the JTBD
catalog (`config-examples/jtbd-catalog.yaml` + `concepts/jtbd-definition.md`, recipe `jtbd_ref`), and
benchmark thresholds (`contracts/benchmark-thresholds.schema.json`, metric `threshold_ref`). All are
config-as-code owned by the **GTM Context Engineer** (`concepts/gtm-context-engineer-role.md`).

Two cross-cutting recipes round out the catalog:

- `executive_rollup` — board-ready metrics + narrative across the segment, governed, same source layer
  the agents use (slide 12 "executive surface").
- `generic_fallback` — used when `lifecycle_event` is unknown or low-confidence (see §9 recipe-miss).

The catalog itself is a config artifact (`gtm-workflow-catalog.schema.json`). Because the lifecycle is
shipped as default config rather than hard-coded, the same Assembler runs the enterprise 7-stage motion
later by swapping the catalog, which is the portability the whole spine promises.

---

## 4. Inner architecture

Six subcomponents. The first three are the new "business-aware" front; the last three are the packer
core, hardened.

```mermaid
flowchart TD
  RC[RequestContext\nintent.lifecycle_event, grain, as_of,\ntoken budget, caller, lineage_id] --> LB

  subgraph ASM[Context Assembler 3E]
    LB[1 · Lifecycle/Recipe Binder\nselect recipe from Workflow Catalog\nresolve defaults to tenant override]
    EP[2 · Element Planner\nexpand recipe to element plan\nsub-budgets, required/droppable, floors]
    WR[3 · Weight & Precedence Resolver\ncompose trust score per candidate]
    PK[4 · Trust-per-token Packer\ngreedy pack, pin required, record evictions]
    PF[5 · Provenance Finalizer\nfinalize tags, package confidence,\nself-describing output]
    EH[6 · Episode Hook\nstamp assembly_ref for write-back]
  end

  LB -->|fan_out limits| ORC[(Retrieval Orchestrator 3D)]
  ORC -->|candidates + headers| WR
  LB --> EP --> WR --> PK --> PF --> OUT[ContextPackage\n+ assembly_ref]
  PF --> EH
  MC[(Metrics Catalog\nprecedence)] --> WR
  EM[(Episodic Memory L5\nlearned weight deltas)] --> WR
  GOV[(PolicyDecision 3C)] -. redaction set .-> PK
  OUT --> AUD[(Audit: AuditRecord\nrecipe id+version, evictions, confidence)]
  EH -. outcome later .-> LRN[Offline learning job\nanswer-to-action + outcome\nby recipe/segment] -. proposed deltas .-> EM
```

**1 · Lifecycle / Recipe Binder.** Reads `intent.lifecycle_event` and deliverable hint, selects the
recipe, resolves inheritance (catalog default → tenant override → optional per-request hint). Emits the
recipe's `fan_out` block to the Orchestrator and keeps the `pack` block. Handles recipe-miss (§9).

**2 · Element Planner.** Expands the chosen recipe into a concrete element plan: per-element token
sub-budget, required/droppable disposition, freshness floor, precedence reference. This plan is the
contract the packer enforces.

**3 · Weight & Precedence Resolver.** Composes the trust score (Q2 formula) for every candidate the
Orchestrator returned, joining recipe priority, Metrics-Catalog precedence, freshness factor, source
confidence, and the episodic-learned delta. Conflicting sources are arbitrated here and the arbitration
is logged to audit (F7).

**4 · Trust-per-token Packer.** Greedy pack by trust ÷ tokens. Required elements are pinned before
discretionary packing; sub-budgets cap any single element from starving the rest; global budget is the
hard ceiling. Every eviction is recorded. This is the sole packer in the system. **Budget invariant:** on
the resolved recipe, Σ(pinned+required sub-budgets) + headroom ≤ `token_budget`; remaining budget is filled
by droppable elements in trust order. The lint (`eval/lint_config_bundle.py`) enforces this at config time.

**5 · Provenance Finalizer.** Finalizes the `ProvenanceTag` that accreted across hops (F6), computes a
package-level confidence from element confidences and coverage, and serializes the self-describing
`ContextPackage` against the declared output schema. Refuses (does not silently degrade) if a required
element is below its floor.

**6 · Episode Hook.** Stamps the `assembly_ref` (recipe id + version + package hash) so that when the
agent later calls `ctx.episode.record(action, outcome, assembly_ref)`, the outcome is attributable to
the exact assembly that produced the action. This closes the learning loop (slide 10, slide 17).

---

## 5. Contracts introduced

Full schemas live in `architecture/contracts/`. Summary of what this stage adds or extends:

- **`AssemblyRecipe`** (`contracts/assembly-recipe.schema.json`) — new. The element set, dispositions,
  `fan_out` and `pack` budgets, weights, precedence refs, freshness floors, required-floor policy,
  output-schema ref, version.
- **`GTMWorkflowCatalog`** (`contracts/gtm-workflow-catalog.schema.json`) — new. The keyed map of
  lifecycle event + deliverable → recipe, the default library, and the override/inheritance rules.
- **`AssemblerWeights`** — the learnable layer: per (recipe, segment) element-weight deltas, with
  provenance (proposed-by job, promoted-by human, effective dates). Carried in the catalog/config bundle.
- **`ContextPackage`** (extends the Stage 0 contract) — adds `assembly_ref`, `recipe_id`,
  `recipe_version`, `coverage` (which required elements were satisfied), and `evictions`. Full agent-facing
  output schema: `contracts/context-package.schema.json` (ADR-0009).
- **`AuditRecord`** (extends Stage 0) — adds `recipe_id`, `recipe_version`, `precedence_arbitrations`,
  `evictions`, `package_confidence`. So "why did the answer look like this" is a query (slide 20).

---

## 5A. Metric metadata and disambiguation (the `semantic_metrics` element)

This answers: what metadata about the metrics does the Assembler hand the agent, and how does the agent
discover nuance when a business domain has more than one metric (churn, revenue)?

### Why it exists

The deck's failure 01 is *contested definitions*: "NRR", "win rate", "churn" mean different things to
Finance, RevOps, and Sales. A bare number is unusable to an agent unless it also knows which definition it
is, who owns it, and what the alternatives are. The Assembler ships the value plus its identity,
definition, and siblings, so the agent reasons over the CFO's formula and can disambiguate or ask.

### The unit: a Metric Descriptor (Metrics Catalog entry)

Every governed metric is a **versioned descriptor** in the Metrics Catalog (Stage 0, config-as-code):
id, display name, plain-language definition, `formula_ref` (pointer to the governed computation, never
free-form SQL), unit, grain, family, aliases, owner, source-precedence ref, disambiguation hint, related
metrics, caveats, and `version` + `status` + `superseded_by` + effective dates.
Schema: `contracts/metric-descriptor.schema.json`. Example: `config-examples/metrics-catalog-example.yaml`.

### Families solve the >1-metric-per-domain problem

Metrics that answer the same domain question form a **Metric Family**: e.g.
`churn = {logo_churn_rate, gross_revenue_churn_rate, net_revenue_retention}`,
`revenue = {arr, mrr, new_bookings, recognized_revenue}`. A family declares its members, the **default
member** (what a bare "churn" returns), and a **disambiguation policy**
(`return_default_with_variant_index` | `fail_ambiguous` | `return_all`).

### What the Assembler does at runtime

When a recipe's `semantic_metrics.fields` or the agent's question references a metric id, an alias, or a
bare domain:

1. **Resolve** to descriptor(s) via the catalog: id > alias > family.
2. **Disambiguate.** If a family is hit with more than one active member and no explicit pick, apply the
   family policy. Under the default, the package carries the default member's value **plus a compact
   variant index** (each sibling: id, one-line definition, disambiguation hint) and sets
   `ambiguous_metric=true`. The agent answers with the default and surfaces the alternatives, or asks,
   instead of silently picking one (the failure the deck warns about).
3. **Stamp receipts.** Every metric value carries descriptor metadata + source + valid/transaction time +
   confidence.

### Package shape (illustrative)

```json
"semantic_metrics": [
  {
    "requested": "churn",
    "resolved": "gross_revenue_churn_rate",
    "value": 0.061, "unit": "percent",
    "descriptor": { "definition": "Recurring revenue lost to cancellations and downgrades / starting recurring revenue; excludes expansion.",
                    "owner": "Finance", "version": "1.1.0", "formula_ref": "cube.churn.gross_revenue_churn_rate" },
    "source": "billing", "as_of": "2026-06-20T00:00:00Z", "confidence": 0.98,
    "ambiguous_metric": true,
    "variant_index": [
      { "id": "logo_churn_rate", "def": "Customers lost, count-based", "use_when": "counting logos, not dollars" },
      { "id": "net_revenue_retention", "def": "Retention net of expansion; can exceed 100%", "use_when": "you mean NRR" }
    ]
  }
]
```

### Governance and confidence

- **Disambiguation runs after governance (F8).** The family member set is filtered to what the caller may
  access (`PolicyDecision`) *before* the default is chosen and the `variant_index` is built, so siblings the
  caller cannot see (e.g. ARR for a rep) never appear, even as metadata. The `ContextPackage`
  `variant_index` is defined as post-redaction.
- **Package confidence (F9)** is a **min-bounded weighted mean**: the weighted mean of per-fact confidence
  weighted by tokens-in-package, then lower-bounded by the minimum confidence among satisfied pinned+required
  elements. One untrustworthy required fact caps the package (ADR-0009).

### Extendable and versionable as code

- A new metric or variant is a **new catalog entry** (PR-reviewed); no code change, and recipes that
  reference a family pick it up automatically.
- A definition change **bumps the descriptor version**; the prior version stays resolvable so
  as-of/bi-temporal questions ("churn as of Q1") return the definition that was current then (see the
  `_v1` superseded example in the catalog).
- Recipes reference metric **ids/families, not formulas**, so a definition change propagates without
  touching recipes.
- The disambiguation policy is **per-family config**, not hard-coded in the Assembler.

Owned at runtime by the Element Planner (binding `semantic_metrics` to descriptors) and the Provenance
Finalizer (stamping descriptor metadata). See ADR-0005.

---

## 5B. Ambiguity and edge-case handling (red-team F10, F12, F14)

The Assembler refuses to guess in three ambiguity cases; each returns a typed low-confidence envelope, not
a thin "valid" package:

- **Ambiguous metric (F10).** A family hit with more than one active member returns the family default plus
  a variant index (ADR-0005). The resolved default **satisfies** a required-floor; only `fail_ambiguous`
  policy raises a Resolution-incomplete. So disambiguation never spuriously trips the floor.
- **Recipe-miss / thin fallback (F12).** `generic_fallback` requires provenance **and at least one
  substantive element** (`refuse_unless_any: [semantic_metrics, graph_facts, vector_chunks]`). If even
  that is unmet, the Assembler returns a "could not assemble a specific brief" envelope with
  `recipe_confidence=low`, rather than a provenance-only shell.
- **Compound / multi-intent (F14, ADR-0011).** 3A emits `intent.alternatives`. If the top two candidate
  events are within margin, the Assembler **clarifies back** instead of picking one. If the caller sets
  `compose: true`, it binds the top-N recipes and composes one package under a **shared** token budget
  (overlapping facts de-duplicated, budget invariant applied to the composite), still one final pack.

---

## 6. Business-weight model and the episodic learning loop (Q3 locked: defaults + learned)

Two tiers, by deliberate design.

**Tier 1 — opinionated defaults + override (ships day one).** The default catalog encodes Ruvu's point
of view on the SMB motion: which elements lead each recipe, sensible token splits, default precedence
and freshness floors. A tenant changes only what differs from the default. This keeps onboarding light,
which matters because SMB/direct buyers will not staff a config team.

**Tier 2 — learned from episodic (compounds over time).** The episode hook links every action's outcome
to the assembly that produced it. An **offline** job aggregates two signals by (recipe, segment):
*answer-to-action* (did the team act on the package, slide 21) and *outcome* (did the action convert/
retain). It proposes element-weight deltas (e.g. "for SMB trials in EMEA, in-app feedback chunks
out-predict support tickets; raise that element's weight"). Proposals are **human-gated**: an analyst or
the catalog owner promotes a delta before it affects live assembly. Promotion is versioned and audited.

Why human-gated and offline, not live RL: live weight mutation on a governance-critical path is
unreviewable and unsafe (an agent "cannot be talked out of row-level security," and likewise the
context it gets should not silently drift). Slope is measured, not launched (slide 21); the loop
improves the recipe, it does not improvise it. See ADR-0003.

---

## 7. Worked examples

### 7.1 `trial_conversion_brief` (Convert) — 8,000 token budget

```
# pack budget — trial conversion · 8,000 tok
semantic_metrics    ~500 tok   # PQL score, usage depth, trial days left  [PINNED]
graph_facts         ~400 tok   # workspace size, domain co-users, billing owner  [REQUIRED]
episodic_summary    ~600 tok   # conversion plays that worked for this segment  [REQUIRED]
vector_chunks     ~3,500 tok   # top-k reranked: in-app feedback, support, sales touches  [DROPPABLE]
session_user        ~200 tok   # session state, consent (B2C)  [CONTEXT-GATED]
provenance_index    ~300 tok   # source + as_of per fact  [PINNED]
headroom          ~2,500 tok   # agent reasoning
# required-floor: refuse if PQL metric or graph_facts missing
# precedence: billing source > CRM for plan/tier; product_db > CRM for usage
```

### 7.2 `renewal_risk_brief` (Renew) — 12,000 token budget (generalizes slide 16)

```
# pack budget — renewal risk · 12,000 tok
semantic_metrics    ~600 tok   # renewal date, ARR-at-risk, NRR, usage trend  [PINNED]
graph_facts         ~900 tok   # billing owner, champion validity, seats  [REQUIRED]
episodic_summary    ~700 tok   # renewal play efficacy by segment  [REQUIRED]
vector_chunks     ~6,400 tok   # agreement deltas, support sentiment, QBR notes  [DROPPABLE]
doc_refs            ~  -       # lazy: agreement original via MCP resource
provenance_index    ~400 tok   # source + as_of  [PINNED]
headroom          ~3,000 tok
# required-floor: refuse if renewal date or ARR-at-risk missing
# financial fail-closed (F6): stale-past-floor -> withhold; ARR source unavailable -> withhold
```

### 7.3 What changes between them

Same packer, same six subcomponents, different recipe. The renewal brief pins renewal/ARR and weights
agreement deltas heavily; the trial brief pins PQL and weights in-app friction. Neither carries the
other's elements. That difference *is* the canonical workflow expressed as data.

---

## 8. Interlocks with the rest of the spine

| Neighbor | Direction | Contract / signal |
| --- | --- | --- |
| 3A Intent Parser | in | `intent.lifecycle_event` + deliverable hint + grain + as_of (ADR-0004) |
| Metrics Catalog (Stage 0) | in | metric definitions + source-precedence facts |
| 3C Governance | in | `PolicyDecision` (redaction set applied before packing; consent state for B2C) |
| 3D Retrieval Orchestrator | both | out: recipe `fan_out` limits; in: candidates + freshness/source headers |
| 3F Storage / L5 Episodic | in | learned weight deltas (read), episodic summaries (candidate) |
| Stage 1 Write path | out | `assembly_ref` consumed by `ctx.episode.record` |
| Stage 4 Audit | out | expanded `AuditRecord` (recipe id+version, evictions, arbitrations, confidence) |

The one new dependency this design creates on a neighbor: **3A must emit a lifecycle-event
classification.** Today the parser emits metric/dims/grain/as-of. It now also classifies the request to
a lifecycle event so the Binder can pick a recipe. ADR-0004 records this and the fallback when 3A is
unsure.

---

## 9. Failure modes and degradation

| Failure | Trigger | Handling |
| --- | --- | --- |
| **Recipe miss** | `lifecycle_event` unknown or low-confidence from 3A | Bind `generic_fallback` recipe, flag `recipe_confidence=low` in package + audit; do not guess a specific recipe |
| **Element starvation** | one element would consume the whole budget | Sub-budget caps it; overflow goes to eviction list |
| **Required-floor breach** | a required element is missing or below floor | **Refuse** with a typed Resolution-incomplete error, not a silent partial (renewal brief without renewal date is a bug, not an answer) |
| **Stale floor breach** | candidate older than recipe freshness floor | Degraded-graceful: include with `Stale` flag (F3); except where recipe marks the element fail-closed |
| **Precedence × partial failure** | highest-precedence source for a required field unavailable | Recipe sets `on_source_unavailable` per element: `flag` (non-financial, default) or `withhold` (financial, e.g. ARR/billing). Distinct from staleness (`freshness_fail_closed`), so the two never contradict (F6) |
| **Budget overflow** | candidates exceed global budget after pinning | Greedy drop lowest trust-per-token; record every eviction |
| **Learning drift** | proposed weight delta degrades answer-to-action | Human gate + versioned rollback; drift monitor alarms (Stage 4) |

---

## 10. Evaluation (assembler-specific, feeds the Phase-1 eval harness)

The deck commits the eval harness to Phase 1; its full design (dataset generation, prod observability, the
prod→dataset feedback loop, and agent-governance primitives) is in `4-eval-and-feedback-harness.md`
(ADR-0007). The Assembler adds these metrics on top of the shared set:

- **Recipe coverage** — % of live requests that bound a specific (non-fallback) recipe. Low coverage
  means 3A classification is weak or the catalog has gaps.
- **Provenance coverage** — % of packed facts carrying source + as_of + lineage. Target 100; less is a
  bug (slide 21).
- **Required-floor refusal rate** — how often packages are refused for missing required elements; a
  proxy for upstream data/identity gaps.
- **Budget efficiency** — tokens packed vs budget, and eviction rate per recipe; the unit-economics
  story ("assembled context scales with the question").
- **Answer-to-action by recipe** — the trust signal that drives the learning loop; low conversion on a
  recipe is a recipe problem, not a model problem.
- **Weight-delta efficacy** — did promoted deltas improve answer-to-action/outcome vs the prior version.

Golden questions are organized **per recipe** (~80 per use case, slide 21), so a recipe change gates on
its own golden set before promotion.

---

## 11. ADRs (decisions this stage makes)

- **ADR-0002 — Recipe-driven assembly.** The Assembler is recipe-driven; the GTM workflow is a config
  catalog of recipes, not hard-coded logic. (Resolves Q1 scope.)
- **ADR-0003 — Weight model: opinionated defaults + human-gated episodic learning.** No live RL on the
  governed path; offline proposals, human promotion, versioned. (Resolves Q3.)
- **ADR-0004 — Lifecycle-event classification owned by 3A.** The parser emits `lifecycle_event`; the
  Assembler consumes it; fallback is `generic_fallback`. (New cross-layer dependency.)
- **ADR-0005 — Metric descriptors and family disambiguation.** Governed metrics are versioned descriptors
  in the Metrics Catalog; families declare a default + disambiguation policy; the Assembler ships
  descriptor metadata and a variant index so the agent discovers metric nuance. (Resolves the metric-
  metadata question, §5A.)
- **ADR-0006 — Motion as a recipe dimension.** Self-serve and sales-assisted are separate deliverables
  that `extends` a motion-agnostic base. (Resolves omission #11.)
- **ADR-0007 — Eval & feedback harness + agent governance.** Parallel harness: dataset generation, prod
  observability, prod→dataset feedback loop, agent identity / prompt-versioning / rollback / release gate.
  (Resolves omission #13; see `4-eval-and-feedback-harness.md`.)
- **ADR-0008 — Benchmark thresholds as tenant config.** Targets/bands are tenant-set with provenance; no
  public-benchmark defaults; absence omits the judgment. (Resolves omission #16.)
- **ADR-0009 — ContextPackage output contract + package confidence.** The agent-facing output schema
  (`contracts/context-package.schema.json`) and a defined min-bounded-weighted-mean confidence. (Resolves
  red-team F5/F9.)
- **ADR-0010 — Config resolution order + locked fields.** extends < default catalog < tenant override,
  with `locked_fields` enforced last; lint-enforced. (Resolves red-team F11.)
- **ADR-0011 — Compound / multi-intent handling.** Single-intent with clarify-back by default; opt-in
  multi-recipe composition under a shared budget. (Resolves red-team F14.)

---

## 12. Review-gate decisions (ACCEPTED 2026-06-21)

All critical and tactical questions resolved; recommendations accepted.

**Critical.**
- C3E.1 Recipe granularity — **ACCEPTED: one recipe per deliverable**, with shared element fragments via
  recipe `extends` to avoid duplication.
- C3E.2 Required-floor — **ACCEPTED: refuse** on a missing *required* element; never ship a degraded
  package (a financial brief with a hole is worse than no brief).
- C3E.3 Recipe sharing with 3D — **ACCEPTED: the recipe is read at retrieve-time** to scope the
  Orchestrator's fan-out (`fan_out` block) and owned by the Assembler for the final pack (`pack` block).
- C3E.4 Learning autonomy — **ACCEPTED: human-gated promotion only**; no auto-promote.

**Tactical.**
- Recipe authoring format — **YAML** (matches the config-as-code bundle).
- Packing algorithm — **greedy trust-per-token**.
- Package-level confidence — **min-bounded weighted mean**.

These are reflected in the contracts (`extends`, `required_floor`, `fan_out`/`pack`,
`learning.promotion`) and the worked recipes.

---

## 13. Build phasing for the Assembler

Fits inside the deck's 12-week plan; the Assembler spans Phase 2 (assembly spine v1) and Phase 3 (first
agents), and the eval ships in Phase 1.

- **P1 (wks 1–4):** define the recipe + catalog contracts; author 2 flagship recipes
  (`trial_conversion_brief`, `renewal_risk_brief`); ship their golden-question sets; provenance-coverage
  metric live. No learning loop yet.
- **P2 (wks 5–8):** packer core + weight/precedence resolver + provenance finalizer behind `ctx.assemble`;
  the 2 recipes run end-to-end on the live spine; required-floor and eviction logging.
- **P3 (wks 9–12):** episode hook + offline learning job (proposals only, human gate); expand catalog to
  the full 8-event SMB library; eval-gated promotion.
- **P4 (ongoing):** weight-delta efficacy tracking; worst-recipe quarterly audit drives the roadmap.

The credible Phase-1 demo (founder email, item 3): one recipe (`trial_conversion_brief`) answering a real
SMB subscriber question live, with provenance on every number, recipe id + version visible in the audit.

---

## 14. Open questions for you

1. **Flagship recipe for the demo** — `trial_conversion_brief` assumes the demo leads with conversion.
   If the first design partner's pain is renewal or expansion, we lead with that recipe instead.
2. **Segment definition for learning** — what is the unit the learning loop keys on for SMB
   (plan/tier? acquisition source? geo? product line?). This determines how the episodic deltas
   generalize.
3. **Catalog ownership** — who owns the recipe catalog at a customer: Ruvu, the customer's RevOps, or
   the analysts the deck says "move from answering to governing definitions"? This is the operating-model
   question the Modernizing-Selling proposal flagged as 80% of the work. (The GTM-engineer trend in the
   research, `research/00-canonical-smb-gtm.md`, sharpens this: the catalog owner is effectively the
   "GTM engineer" Clay describes.)
4. **Metric disambiguation defaults** — confirm `gross_revenue_churn_rate` as the default for a bare
   "churn" and `arr` for a bare "revenue" (§5A); these are per-tenant Finance/RevOps calls.

---

## 15. Implementation & deployment (reference stack)

Audience-facing detail; the HTML companion renders the layered diagram. Reference stack = a revisable
menu, every pick is its own ADR (ADR-0001). Lean → production fork lets a pilot start small.

### Technology choices

| Concern | Reference pick (lean → production) | Build/buy |
| --- | --- | --- |
| Spine services & Assembler | Python + FastAPI | build |
| Agent surface | Python MCP SDK / FastMCP + REST/OpenAPI adapter | build |
| Recipe/catalog format | YAML config-as-code, JSON Schema validated; `eval/lint_config_bundle.py` CI gate | config |
| Token packing | tiktoken-compatible; greedy trust-per-token | build |
| Vector (L3) | pgvector → Qdrant | buy |
| Graph + ID registry (L2) | Kuzu → Neo4j | buy |
| Metric/semantic (L1) | Cube / dbt-SL | buy |
| Warehouse + transform | Snowflake / Databricks + dbt, bi-temporal | customer |
| Ingestion & sync | Fivetran/Airbyte + Debezium→Kafka CDC | buy |
| Entity matching (3B) | deterministic-first → Splink | hybrid |
| Policy (3C) | OPA (Cedar alt) | buy |
| Identity/authn | OAuth token exchange → row-level security | hybrid |
| Episodic (L5) / session (L6) | Postgres + pgvector / Redis | buy |
| Observability/lineage | OpenLineage + OpenTelemetry; golden-set eval gates | hybrid |

### Code organization

The repo is the source of truth: `contracts/` (JSON Schemas = wire contracts), `config-examples/`
(config-as-code bundle, per-tenant via GitOps), `decisions/` (ADRs), `layers/` + `concepts/` (design),
`eval/` (lint gate + per-recipe golden sets). The runtime is built and validated against these:
`services/spine/{intent,resolve,govern,orchestrate,assembler,mcp_server}` where `assembler/` holds the
six subcomponents from §4, plus pluggable `adapters/` (read + sync). The lint blocks any drift; a new
agent costs ~a tool definition, a new company costs a config bundle.

### Deployment

Single-tenant in the customer's VPC (no multi-tenant SaaS). Containerized spine + MCP server on the
customer's K8s/ECS, connecting out to their warehouse, IdP, and storage; config-as-code via GitOps with a
thin admin API for runtime toggles; secrets in the customer's secret manager; the runtime holds **no
source credentials** (token exchange). Customer owns warehouse/IdP/sources; the spine owns
resolution/governance/assembler/MCP/eval; storage infra (vector/graph) is swappable, customer- or
Ruvu-managed. Resilience: per-layer timeouts + partial-failure flags, degraded-graceful reads vs
fail-closed for financial recipes, immutable audit, drift/eval gates. Phasing rides the 12-week plan
(P1 foundation → P2 layers → P3 first agents → P4 compound).

The concrete code organization and deployment CI/CD plan (polyrepo, GitHub Actions + ArgoCD,
Ruvu-central build → cross-account deploy into the customer VPC, Python runtime) is in
`6-deployment-cicd.md` (ADR-0012).
