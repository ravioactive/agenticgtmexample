# Stage 4 (deepened) — Eval & Feedback Harness, and Agent Governance

Status: DRAFT for review · Owner: Arun · Date: 2026-06-21
Relationship: deepens Stage 4 of `00-plan-of-plans.md`. Stands as a **parallel harness** to the runtime,
not a test suite bolted on at the end. Related: ADR-0003 (learning loop), ADR-0007 (this doc),
`layers/3E-context-assembler.md` §10.

## 0. Why parallel, and why now

The deck commits the eval harness to Phase 1 ("a context layer without measurement is a liability"). The
research sharpens it: across sources, what breaks agentic GTM is data quality, identity, and **governance
lagging deployment** (Apollo: most orgs have no visibility into which agents exist, what data they touch,
or their permissions). So this harness has four jobs, and they form one loop, not four projects:

1. **Eval dataset generation** — how we build and refresh the datasets we grade on.
2. **Prod observability & monitoring** — what we watch on the live system.
3. **The feedback loop** — prod outcomes and chosen agent behaviors flow back into dataset generation.
4. **Agent governance primitives** — agent identity, prompt/version registry, rollback, release gate.

```mermaid
flowchart LR
  PROD[Prod runtime\nAssembler + agents] --> OBS[Observability\nmetrics · traces · agent telemetry]
  OBS --> CUR[Curation\nhuman-gated selection of\nchosen responses + behaviors + outcomes]
  CUR --> DG[Dataset generation\nseed + synthesize + label\nversioned golden sets]
  DG --> EVAL[Eval suite\nper-recipe golden Qs + assertions]
  EVAL --> GATE[Release gate\nblocks regressions]
  GATE --> PROD
  EVAL -. proposes .-> WD[Weight-delta proposals\nADR-0003 · human-gated]
  WD --> PROD
```

## 1. Eval dataset generation methodology

The dataset is per **recipe** (one golden set per deliverable), because a recipe change should gate on its
own set (3E §10). Each item is a `(question/trigger, caller context, as-of, expected assembly assertions)`
tuple, not just a Q/A pair.

Generation has three sources, blended and versioned:

1. **Seed from prod (primary).** Real questions/triggers that hit each recipe, sampled for coverage across
   segment, grain, and as-of. Carries the strongest signal because it reflects real usage.
2. **Synthetic augmentation.** Programmatic variants (paraphrases, edge as-of values, ambiguous-metric
   cases, missing-required-element cases) to cover failure modes the prod sample is thin on. Generated,
   then human-reviewed.
3. **SME-labeled gold.** A verified subset (~80/recipe, per the deck) where the GTM Context Engineer /
   analyst fixes the expected answer and the assertions.

**Assertions graded** (not just answer text): provenance coverage = 100%, correct recipe bound, required
elements present, correct metric *resolved and disambiguated* (right family default + variant index),
no stale fact past floor unless flagged, package within budget. Datasets are versioned artifacts;
a dataset version pins to recipe + metric-catalog + threshold versions so a graded run is reproducible.

## 2. Prod observability & monitoring

Two planes, both keyed to `assembly_ref` and the expanded `AuditRecord`:

- **System/quality metrics** (the 3E §10 set, monitored continuously): recipe coverage, provenance
  coverage, required-floor refusal rate, budget efficiency / eviction rate, freshness-SLA conformance,
  resolution drift, package confidence, p95 latency, **answer-to-action by recipe**.
- **Agent-behavior telemetry**: which agent (identity) called which recipe, what it did with the package
  (action taken, abstained, asked a clarifying question), and the downstream outcome. This is what makes
  the feedback loop possible and what governance audits.

Dashboards + alarms: drift alarms on the ID registry (deck), threshold-breach alarms (using the
benchmark-thresholds config, not public defaults), and a **weight-delta drift alarm** (a promoted delta
that degrades answer-to-action must alarm and be rollback-able, per ADR-0003).

## 3. The feedback loop (prod → dataset generation)

This is the part the deck calls "the layer compounds with use." Concretely:

1. Every agent action links to its `assembly_ref` and records an **outcome** via `ctx.episode.record`.
2. Observability aggregates `(chosen response + agent behavior + outcome + prod metrics)` by
   `(recipe, segment)`.
3. **Curation (human-gated):** the GTM Context Engineer selects high-signal episodes, both wins and
   instructive failures, into a curated feedback store. Selection criteria are explicit (acted-on +
   good outcome; or acted-on + bad outcome; or refused/abstained cases) so curation is auditable, not
   vibes.
4. Curated episodes feed **dataset generation** (§1 source 1) as new golden items and feed **weight-delta
   proposals** (ADR-0003). Both paths are human-gated before they affect prod.

The loop closes: prod behavior improves the golden sets and the recipe weights; the improved recipes ship
through the release gate; prod gets smarter. We **measure slope** (rate of improvement), not launch quality.

**Bias guards (ADR-0003, red-team F7).** `answer-to-action` is biased because the Assembler controls what
is surfaced. The loop counters this with: counterfactual logging of evictions (`ContextPackage.meta.evictions`),
a small randomized **exploration budget** that surfaces otherwise-evicted candidates, evaluation of weight
deltas against **outcome on a holdout** (not just action), and a drift alarm that rolls back a degrading delta.

## 4. Agent governance primitives (the #13 gap, made explicit)

Required for agents to be trusted in GTM (research consensus). These live in the spine/governance plane
but are listed here because the harness is what verifies them:

- **Agent identity.** Every agent is a first-class principal (its own identity + scoped permissions),
  passed through to retrieval (token exchange → row-level security). No anonymous agents. Audit records
  *which agent* assembled what for whom.
- **Prompt / version registry.** Agent prompts and the recipes/catalogs they depend on are versioned;
  every prod action records the versions in play (`assembly_ref` already carries recipe id+version; extend
  to agent prompt version). Reproducibility and blast-radius analysis depend on this.
- **Rollback.** Any promoted change (recipe version, weight delta, prompt version, threshold) is
  individually rollback-able, with the drift alarm as the trigger.
- **Release gate (per recipe, F13).** The eval suite is a CI gate scoped to the **recipe (and recipe
  version)**, not the whole release. A recipe version cannot go live until its golden set exists, passes,
  and holds provenance coverage at 100%; a regression or missing golden set blocks *that recipe*, not the
  others. This absorbs golden-set authoring debt: the catalog can grow (11 recipes today, more as motion
  forks and stages fill in) without an all-or-nothing release, because an ungraded recipe simply stays
  dark until its set ships. Resolves C4.2: the gate is a hard block per recipe, with no cross-recipe
  tolerance band.

## 5. Critical questions (review gate)

- C4.1 — Curation ownership and rate: who curates the feedback store and how often (the GTM Context
  Engineer is the proposed owner; confirm capacity).
- C4.2 — Release gate strictness: **RESOLVED (F13)** — hard block per recipe/recipe-version; no
  cross-recipe tolerance band. An ungraded recipe stays dark rather than blocking the release.
- C4.3 — Outcome attribution window: how long after an action we wait to call the outcome (varies by
  recipe: conversion days, renewal months); this sets how fast the loop can learn.
- C4.4 — PII in datasets: golden sets seeded from prod must be consent/purpose-scrubbed (B2C); confirm the
  scrubbing step in dataset generation.

## 6. Phasing

- **P1:** golden sets for the 2 flagship recipes; provenance-coverage + recipe-coverage monitors live;
  release gate on those 2.
- **P2:** full observability plane keyed to `assembly_ref`; agent identity + prompt/version registry.
- **P3:** the feedback loop (curation → dataset + weight-delta proposals), human-gated; rollback + drift
  alarms.
- **P4:** slope reporting; quarterly worst-recipe audit drives dataset and weight investment.
