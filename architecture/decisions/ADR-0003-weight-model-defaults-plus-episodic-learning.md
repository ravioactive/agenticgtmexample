# ADR-0003 — Weight model: opinionated defaults + human-gated episodic learning

Status: Accepted · Date: 2026-06-21 · Deciders: Arun (review)
Related: `layers/3E-context-assembler.md` §6, `contracts/assembly-recipe.schema.json` (learning),
`config-examples/smb-recipe-library.yaml`

## Context

The Assembler ranks candidates by a composed trust score; the business weights in that score are the
"business logic as input" the layer exists to encode. The question is where those weights come from and
whether they adapt. Options:

- **Full per-tenant config** — every weight declared by the tenant, no shipped defaults. Maximum
  flexibility, heavy onboarding. Wrong for SMB/direct buyers who will not staff a config team.
- **Opinionated defaults + override** — ship a default weight/precedence/recipe set tuned for the SMB
  motion; tenants override only deltas. Light onboarding, but static.
- **Live learning (online RL on the weights)** — adapt weights automatically from outcomes. Powerful,
  but mutates a governance-critical path with no human review; unreviewable and unsafe.

## Decision

Two tiers:

1. **Tier 1 — opinionated SMB defaults + override (ships day one).** The default catalog encodes Ruvu's
   POV on the SMB subscription motion. Tenants change only what differs.
2. **Tier 2 — learned from episodic, human-gated (compounds over time).** The episode hook links each
   action's outcome to the `assembly_ref`. An **offline** job aggregates *answer-to-action* and
   *outcome* by `(recipe, segment_key)` and proposes element-weight deltas. A human (catalog owner /
   analyst) promotes a delta before it affects live assembly. Promotion bumps the recipe version and is
   audited; rollback is versioned.

Explicitly rejected: live/online weight mutation on the live path.

## Consequences

- Onboarding stays light (Tier 1) while fidelity compounds with use (Tier 2), matching the deck's
  "measure slope, not launch."
- Requires the episode write loop (`ctx.episode.record` with `assembly_ref`), an offline aggregation
  job, and a promotion workflow with audit. These are Phase-3 items; Phase 1–2 run on defaults only.
- Adds a drift monitor obligation (Stage 4): a promoted delta that degrades answer-to-action must alarm
  and be rollback-able.
- `segment_key` per recipe must be chosen carefully (open question §14.3): too fine and deltas never
  reach significance; too coarse and they don't capture nuance.

## Feedback-bias guards (resolves red-team F7)

`answer-to-action` is a biased signal: the Assembler controls what is surfaced, so agents can only act on
what is surfaced, and the loop risks reinforcing what already gets shown (survivorship/confirmation bias).
Human gating reviews the delta, not the bias in the signal. Required guards:

1. **Counterfactual logging.** Every assembly records what was *evicted* (already in `ContextPackage.meta.evictions`), so the learning job sees candidates that were never surfaced, not only winners.
2. **Exploration budget.** A small randomized fraction of assemblies promote an otherwise-evicted candidate (logged as exploration), to gather signal on context the current weights suppress.
3. **Outcome over action.** Weight deltas are evaluated against the *outcome* (conversion/retention), not just answer-to-action, on a **holdout** segment, before promotion.
4. **Drift alarm.** A promoted delta that degrades answer-to-action or outcome on the holdout alarms and is rolled back (Stage 4).
