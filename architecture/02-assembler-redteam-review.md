# Red-team review — Context Assembler spec (Stage 3E + its config artifacts)

Reviewer stance: adversarial. Date: 2026-06-21 · Scope: `layers/3E-context-assembler.md`,
`layers/4-eval-and-feedback-harness.md`, the contracts (`assembly-recipe`, `gtm-workflow-catalog`,
`metric-descriptor`, `benchmark-thresholds`, `jtbd-catalog`), the example configs, ADR-0002…0008.
Method: read for internal contradictions, unbacked claims, and cross-artifact reference integrity; the
integrity findings were confirmed by a cross-reference script over the YAML/JSON, not by eye alone.

## Verdict

**Band: rework-light.** The architecture holds and is, in places, ahead of the field. But it is **not
buildable as written**: four structural gaps (F1–F4) would each produce silent wrong behavior at
runtime, and one named contract (the agent-facing `ContextPackage` output schema) does not exist. None
require a redesign; each is a bounded spec addition. Close F1–F5 before any build; the rest are
schedulable.

**Strongest defensible claim** (what survives scrutiny): the separation of a vendor-agnostic spine from a
config-as-code business layer (recipes, metrics, signals, thresholds, JTBD), with provenance on every
fact and no public-benchmark defaults. That is genuinely differentiated and internally coherent.

**The line a skeptical architect pounces on first:** "Your recipes reference metrics, signals, and jobs
by id — show me that every id resolves, and show me what the agent actually receives." Today the first
half has a hole (F1) and the second half (the output schema) is missing (F5).

---

## Findings

Severity: BLOCKER (resolve before build) · MAJOR (resolve before GA) · MINOR (track).

| # | Sev | Finding | Why it bites | Recommended fix |
| --- | --- | --- | --- | --- |
| F1 | BLOCKER | **Recipe `fields` reference metrics not in the Metrics Catalog, and via inconsistent keys.** `semantic_metrics.fields` include `pql_score, pqa_score, usage_depth, trial_days_left, renewal_date, arr_at_risk, seat_saturation, usage_trend, promoter_state, invites_sent, viral_coefficient` — none are Metric Descriptors. And `nrr` is used as a field although the descriptor id is `net_revenue_retention` (`nrr` is only an alias). | The entire ADR-0005 value prop (governed definitions, disambiguation, receipts) silently fails for any field that has no descriptor; the agent gets a number with no definition. Mixed id/alias keys make resolution ambiguous. | Make `recipe.fields` resolve through the catalog by **id-or-alias**, and add a **CI lint** that every `fields` entry resolves to an active descriptor. Author the missing descriptors (product metrics) or mark the example catalog explicitly partial with the lint failing-open only in examples. |
| F2 | BLOCKER | **Motion is selected at runtime but its source is unspecified.** `binding.map` keys motion via the deliverable key, and ADR-0006 says motion comes from "3A hint or caller context", but `RequestContext` / ADR-0004 only added `lifecycle_event`. No field, no confidence, no fallback. | If motion is mis-/un-detected, the wrong recipe assembles silently (self-serve brief for a sales-assisted account), and grain flips (workspace vs account, see F8). | Add `motion` (+ confidence) to `RequestContext` as a first-class field parallel to `lifecycle_event`; define fallback to the `default` deliverable when absent/low-confidence; update ADR-0004 or add an ADR. |
| F3 | BLOCKER | **`extends` has no defined merge semantics.** C3E.1/ADR-0006 sell "shared fragments via `extends`", but the schema does not say how a child composes with its parent. In the examples every child **re-lists all elements**, so `extends` currently buys nothing and the duplication it was meant to remove is still there. | The accepted granularity decision (per-deliverable + shared fragments) is unrealized; maintainers will diverge parent/child by hand. | Define `extends` precisely: deep-merge `elements` by `id` (child overrides field-wise), inherit `pack`/`required_floor`/`learning` unless overridden, and have the examples *omit* inherited elements to prove it. Add to the recipe schema doc + a resolver rule. |
| F4 | BLOCKER | **No token-budget conservation invariant.** Nothing enforces that Σ(element `sub_budget_tokens`) + `headroom_tokens` relates to `token_budget`. `executive_rollup` leaves ~2,400 tokens unallocated; others sit at exactly budget. Behavior for slack/overflow at config time is undefined. | A misconfigured recipe silently over- or under-packs; "assembled context scales with the question" is unprovable per recipe. | Add a schema/CI rule: Σ(pinned+required sub-budgets) + headroom ≤ `token_budget`; define that remaining budget is filled by droppable elements in trust order; reject recipes that violate it. |
| F5 | BLOCKER | **The `ContextPackage` output schema does not exist.** Recipes set `output_schema_ref: …/context-package.brief.schema.json`; that file is not in `contracts/`. The whole "self-describing output against a declared schema" claim (slide 17) rests on it. | Consuming agents have no contract to validate against; eval "assertions" (harness §1) have nothing to assert against. | Author `contracts/context-package.schema.json` (typed sections incl. the §5A `semantic_metrics` shape with `resolved`/`descriptor`/`variant_index`/`ambiguous_metric`, provenance index, coverage, evictions, package confidence). This is the agent contract; it is overdue. |
| F6 | MAJOR | **`freshness_fail_closed` vs degrade-with-flag contradiction (renewal).** `renewal_risk_brief.semantic_metrics` sets `freshness_fail_closed: true`, but the same recipe's comment and doc §9 say "if highest-precedence ARR source fails → flag Stale, do not withhold." Withhold vs flag is contradictory for the same element. | Implementers cannot tell whether a stale ARR is withheld (fail-closed) or shipped flagged. Financial correctness is exactly where ambiguity is unacceptable. | Separate the two failure modes explicitly: **staleness past floor** (fail_closed → withhold) vs **source unavailable** (degrade-with-flag or withhold per field). State both per element; remove the contradiction. |
| F7 | MAJOR | **Learning loop has a built-in feedback bias.** Weight deltas are learned from `answer-to-action`, but the assembler controls what is surfaced, so agents act on what is surfaced — a self-reinforcing loop (survivorship/confirmation bias). Human gating reviews the delta, not the bias in the signal. | Recipes converge on what already gets shown, not what is most useful; blind spots get reinforced. | Add exploration/holdout: log counterfactuals (what was evicted), reserve a small randomized exploration budget, and evaluate deltas against outcome (not just action) on a holdout. Note in ADR-0003. |
| F8 | MAJOR | **Disambiguation metadata can leak across permissions.** The `variant_index` lists sibling metrics (e.g. ARR variants) with definitions. If governance redacts a metric the caller may not see, the variant index can still reveal its existence/definition. | A rep could learn ARR siblings exist (and their formulas) via disambiguation metadata even when row-level security hides the value. | Apply the `PolicyDecision` filter to the `variant_index` and descriptor metadata, not just to values. State that disambiguation runs **after** governance. |
| F9 | MAJOR | **Package-level confidence is named but undefined.** "Min-bounded weighted mean" is asserted (ADR/§12) with no definition of weights or bound. | "Receipts" include a confidence the agent will trust; an undefined computation is a number we cannot defend under challenge. | Define the function (inputs: per-element source confidence, resolution confidence, coverage; the bound; the weights) in §5A or a short ADR. |
| F10 | MINOR | **Disambiguation × required-floor interaction unspecified.** If `semantic_metrics` is required and the metric is ambiguous, does returning the family default satisfy the floor? Does `fail_ambiguous` trip a refuse? | Edge-case behavior differs by implementer. | State that the family default satisfies the floor; `fail_ambiguous` is a Resolution-incomplete, not a floor breach. |
| F11 | MINOR | **Override precedence across catalog inheritance + `extends` is ambiguous.** `gtm-workflow-catalog` has `inheritance.deep_merge` + `locked_fields`, and recipes also have `extends`. Two merge mechanisms, no stated order (tenant-override vs parent-extends vs child). | A tenant override of `required_floor` on a recipe that also `extends` a base has undefined outcome. | Define the resolution order: base (`extends`) → catalog default → tenant override, with `locked_fields` enforced last. |
| F12 | MINOR | **`generic_fallback` can pass its floor while being useless.** Its only required element is `provenance_index`; a recipe-miss can return a thin but "valid" package. | The refuse-don't-degrade philosophy (C3E.2) is not applied to fallback usefulness. | Give the fallback a minimal substantive floor (e.g. at least metrics OR graph), or have it return an explicit low-confidence "could not assemble a specific brief" envelope. |
| F13 | MINOR | **Golden-set authoring debt.** Harness commits ~80 golden Qs/recipe; the catalog already has 11 recipes and motion children double the count. P1 covers only 2. | Eval coverage lags the catalog; recipes ship ungraded. | Make the release gate **per recipe** (a recipe cannot go live without its golden set), so coverage debt blocks the unsafe recipe, not the release. |
| F14 | MINOR | **Compound / multi-intent questions unaddressed.** Binding is 1 event → 1 recipe. "Is this account a churn risk or an expansion play?" maps to two. | Real exec/CSM questions are often compound; single-recipe binding forces a wrong pick. | Define multi-recipe assembly (compose packages under a shared budget) or an explicit "single-intent only" constraint with a clarify-back. |
| F15 | MINOR | **Attribution variant index doesn't pin the model.** The `multi_touch_attribution` descriptor says "chosen MTA model" without stating which (linear/position/time-decay); the number changes by model. | The receipts claim "every fact cites its definition", but the attribution definition is under-specified. | Require the attribution model be named in the descriptor/value (a sub-definition), not just "MTA". |

---

## Debrief reflexes

- **Where it reads thinnest / copy-pasted from ambition:** the claim that the layer "scales with the
  question, not data volume" is asserted but unprovable until F4 (budget invariant) and F5 (output schema)
  exist; right now there is no enforced accounting and no contract to measure against.
- **The claim the configs don't yet back:** "every fact arrives with its governed definition" (F1: many
  recipe fields have no descriptor) and "self-describing output against a declared schema" (F5: schema
  absent).
- **The most dangerous silent failure:** F2 (motion mis-resolution) and F8 (permission leak via
  disambiguation) — both fail quietly and look fine in a demo.
- **What is genuinely strong and should be defended as-is:** ADR-0008 (no public-benchmark defaults with
  provenance), the metric family/disambiguation construct (once F1 is closed), bi-temporal as-of, and the
  prod→dataset feedback loop being human-gated rather than live RL.

## Prioritized fix list

1. **Author `contracts/context-package.schema.json`** (F5) — the agent contract; everything else asserts
   against it.
2. **Recipe-field resolution + CI lint** (F1) and **`extends` merge semantics** (F3) — make the
   config-as-code claims real.
3. **Motion as a first-class `RequestContext` field** (F2) and the **budget-conservation invariant** (F4).
4. **Resolve the renewal fail-closed/degrade contradiction** (F6) and **govern the variant index** (F8).
5. Define **package confidence** (F9); schedule the rest.

None of F1–F15 invalidate the recipe-driven design or the spine. They are the gap between a compelling
spec and a buildable one. Closing F1–F5 is roughly a day of spec work, not a redesign.

---

## Resolution log — 2026-06-21 (all BLOCKERs + MAJORs fixed)

Verified by `eval/lint_config_bundle.py` (resolves `extends`, checks field resolution, budget invariant,
and every cross-reference) — exit 0.

| # | Sev | Status | Resolution |
| --- | --- | --- | --- |
| F1 | BLOCKER | RESOLVED | Added 12 product Metric Descriptors; field resolution is id-or-alias (case-insensitive); CI lint fails on any unresolved `semantic_metrics` field. |
| F2 | BLOCKER | RESOLVED | `motion` is a first-class `RequestContext` field with confidence + `default` fallback (ADR-0006 "Runtime motion resolution"). |
| F3 | BLOCKER | RESOLVED | `extends` merge semantics defined (ADR-0006); recipe schema gains `element_overrides`/`omit_elements`; the 4 motion children are now override-only and the lint resolves + validates the merged recipe. |
| F4 | BLOCKER | RESOLVED | Budget-conservation invariant defined in the schema and enforced by the lint on resolved recipes. |
| F5 | BLOCKER | RESOLVED | `contracts/context-package.schema.json` authored (ADR-0009); the agent contract and eval assertion target. |
| F6 | MAJOR | RESOLVED | Split staleness (`freshness_fail_closed`) from source-failure (`on_source_unavailable`); renewal fails closed on both; §9 + §7.2 aligned. |
| F7 | MAJOR | RESOLVED | Feedback-bias guards (counterfactual logging, exploration budget, outcome-on-holdout, drift rollback) in ADR-0003 + harness §3. |
| F8 | MAJOR | RESOLVED | Disambiguation runs after `PolicyDecision`; `variant_index` is post-redaction (ADR-0005 + context-package schema). |
| F9 | MAJOR | RESOLVED | Package confidence defined (min-bounded weighted mean) in ADR-0009 + context-package schema + §5A. |
| F10 | MINOR | RESOLVED | Recipe schema + §5B: family default satisfies the floor; `fail_ambiguous` is Resolution-incomplete, not a floor breach. |
| F11 | MINOR | RESOLVED | ADR-0010 fixes the order (extends < default < tenant override; `locked_fields` last). Tenant-override example added; lint validates both catalogs and fails on any locked-field change (negative-tested). |
| F12 | MINOR | RESOLVED | `refuse_unless_any` OR-group added to the schema; `generic_fallback` now requires provenance + ≥1 substantive element, else a low-confidence "could not assemble a specific brief" envelope (§5B). |
| F13 | MINOR | RESOLVED | Release gate is now per recipe/recipe-version (harness §4, C4.2): an ungraded recipe stays dark instead of blocking the release. |
| F14 | MINOR | RESOLVED | ADR-0011: single-intent + clarify-back by default, opt-in multi-recipe composition under a shared budget; `intent.alternatives` + `compose` added to RequestContext (§5B). |
| F15 | MINOR | RESOLVED | `attribution_model` field added; `multi_touch_attribution` names the governed model (position-based W) and a linear variant ships; the answer always cites the model. |

**Revised band: shortlist (buildable), all findings closed.** Every BLOCKER, MAJOR, and MINOR is resolved;
the config bundle passes the lint end to end (schemas, extends resolution, field/ref resolution, budget
invariant, catalog schemas, and tenant-override locked-field enforcement).
