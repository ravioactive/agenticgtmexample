# Jobs-to-Be-Done (JTBD) as governed context — definition and boundaries

Status: v0.2 (complete across the nine lifecycle events; deeper layers still bounded) · Owner: GTM Context Engineer · Date: 2026-06-21
Machine-readable catalog: `../config-examples/jtbd-catalog.yaml` (schema: `../contracts/jtbd-catalog.schema.json`)
Referenced by: recipes via `jtbd_ref`. Companion: `../../research/00-canonical-smb-gtm.md` (#14).

This document defines, precisely and with deliberate boundaries, what "JTBD" means inside Ruvu's context
layer, what we include now, and what we are knowingly leaving out and why. The goal is a formulation that
is **correct even though limited**, with every exclusion captured so it can be revised later without
discovering a silent gap.

## 1. The construct we adopt

We use JTBD in the customer sense: a **Job-to-Be-Done is the progress a subscriber is trying to make in a
given circumstance**, for which they "hire" the product. We combine the two canonical schools
deliberately:

- **Christensen ("jobs as progress")** for the framing: a job has a *situation/trigger*, a *desired
  progress*, and *functional + emotional + social* dimensions.
- **Ulwick / Outcome-Driven Innovation** for the measurable part: a job is served by a set of *desired
  outcomes* (success criteria the customer would use to judge progress).

We adopt JTBD as **governed context**: a named, versioned entry an agent can reason over, not a research
artifact. It answers, at assembly time, "what is this subscriber actually trying to accomplish, and have
they made that progress?" That is what lets an activation or expansion answer reason about *value*, not
just *usage*.

## 2. What a JTBD entry contains (the formulation)

A JTBD entry is intentionally small and structured:

```
jtbd_id            # stable id, e.g. jtbd_reach_first_value
job_statement      # "When <situation>, I want to <motivation>, so I can <expected outcome>."
job_type           # core | related | emotional | social
segment_scope      # which ICP segments / plan tiers this job applies to
trigger            # the circumstance that activates the job
desired_outcomes   # 2-5 measurable success criteria (Ulwick-style), each linkable to a metric_id
value_moment       # the observable event that evidences the job was done (links to activation_event / signals)
anti_signals       # observable signs the job is NOT getting done (links to risk signals)
version, status    # versionable as code; definition changes bump version
```

`desired_outcomes` and `value_moment` are the bridge to the rest of the system: outcomes link to
`metric_id`s in the Metrics Catalog, and `value_moment` links to the `activation_event` definition and to
signal types. So JTBD is not free-floating prose; it is wired to governed metrics and signals.

## 3. The catalog (one customer job per lifecycle event)

Complete across the nine lifecycle events. Recipes reference these via `jtbd_ref`. Full structured
entries (trigger, desired_outcomes wired to metric_ids, value_moment, anti_signals) live in
`../config-examples/jtbd-catalog.yaml`.

| jtbd_id | job_statement (abbrev.) | Event | Serves recipe(s) |
| --- | --- | --- | --- |
| `jtbd_find_a_solution` | "When I hit a problem, I want to find something that can solve it, so I can make progress." | acquire | acquisition_fit_snapshot* |
| `jtbd_reach_first_value` | "When I just signed up, I want a first useful result fast, so I can tell if it's worth my time." | activate | activation_state_brief |
| `jtbd_evaluate_and_adopt` | "When I'm trialing, I want to confirm this solves my problem for my team, so I can justify paying." | convert | trial / self_serve / sales_assisted conversion |
| `jtbd_get_set_up` | "When I've decided to use it, I want my workspace set up correctly, so I can rely on it for real work." | onboard | onboarding_plan* |
| `jtbd_make_it_a_habit` | "When I use it regularly, I want it to keep delivering value with low effort, so it stays in my workflow." | adopt | engagement_health_snapshot* |
| `jtbd_expand_to_more` | "When it's working for my team, I want to do more with it, so I get more value (and justify spend)." | expand | expansion_readiness + self_serve / sales_assisted |
| `jtbd_justify_renewal` | "When renewal approaches, I want to confirm it's still worth it, so I can continue and defend the spend." | renew | renewal_risk_brief |
| `jtbd_decide_whether_to_return` | "When I've lapsed, I want to know if it now fits my needs again, so I can decide whether to come back." | winback | winback_brief* |
| `jtbd_share_success` | "When it worked for me, I want to bring in teammates/peers, so we benefit together (and I look good)." | referral | referral_advocacy_brief |

\* Recipe is bound in the catalog but not yet authored in the example library; the job exists so the recipe
can reference it when authored. Recipes for stages whose job exists carry `jtbd_ref`; none reference a
placeholder.

## 4. Boundaries — what is IN, by design

- JTBD as **governed context entries** wired to metrics and signals (above).
- A **small catalog** keyed to lifecycle recipes via `jtbd_ref`.
- **Customer-side jobs** (the subscriber's progress). This is the sense that improves assembly fidelity.

## 5. Boundaries — what is OUT (captured so it is revisable, not lost)

Each exclusion is intentional for v0.2, with the reason and the trigger to revisit:

1. **Full ODI outcome-statement libraries** (the 50-150 granular "minimize the time it takes to..."
   statements per job). *Why out:* heavy to author and maintain; we keep 2-5 outcomes per job for now.
   *Revisit when:* a recipe needs fine-grained outcome scoring.
2. **JTBD discovery research methodology** (switch interviews, forces of progress, demand-side surveys).
   *Why out:* that is how you *author* jobs, not what the runtime *consumes*. *Revisit when:* we
   formalize how the GTM Context Engineer sources/validates jobs.
3. **Persona / psychographic modeling.** *Why out:* JTBD deliberately separates the job from the
   demographic; mixing them dilutes the construct. *Revisit when:* there is a proven need for
   persona-conditioned assembly.
4. **Seller/GTM-actor jobs** (what the rep/CSM/agent is trying to do). *Why out:* those are better modeled
   as recipes/deliverables (a renewal brief IS the seller's job served). Folding seller jobs into JTBD
   would double-model. *Revisit when:* we want an explicit map from seller job to recipe.
5. **JTBD-to-message/play generation.** *Why out:* using JTBD to draft outreach is an agent capability,
   not a context-layer definition. *Revisit when:* a play-generation agent needs it.
6. **Competitive / "hired away" jobs** (why a customer fires you for an alternative). *Why out:* needs
   churn-reason data we have not modeled. *Revisit:* alongside a churn-reason metric.
7. **Per-stage job depth beyond one core job.** Each lifecycle event has a single core customer job;
   related/emotional/social variants and multi-job stages are out for now. *Revisit when:* a recipe needs
   to assemble against more than the core job.

Note: the prior v0.1 exclusion of renewal/expansion/win-back/onboarding jobs is now **resolved** — those
jobs are in the catalog (§3).

## 6. Why correct-but-limited is the right call here

A wrong-but-complete JTBD model (placeholder jobs for every stage, persona soup, invented outcomes) would
quietly mislead every recipe that references it. A correct-but-limited model with explicit exclusions
lets the assembler reference real jobs where they exist (`jtbd_ref` present) and cleanly omit them where
they don't (no `jtbd_ref`), with this document as the registry of what is deliberately missing. Nothing is
lost silently; section 5 is the to-do list.
