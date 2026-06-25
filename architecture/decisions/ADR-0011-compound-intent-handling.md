# ADR-0011 — Compound / multi-intent handling

Status: Accepted · Date: 2026-06-21 · Deciders: Arun (review)
Related: red-team F14, `contracts/request-context.schema.json`, `layers/3E-context-assembler.md`,
ADR-0004 (lifecycle classification)

## Context

Recipe binding is 1 event → 1 recipe, but real GTM questions are often compound: "Is this account a churn
risk or an expansion play?" maps to two lifecycle events; "how did EMEA do and why" can mix executive
rollup with a drill-down. Forcing a single pick silently answers half the question (F14).

## Decision

Two behaviors, with single-intent as the safe default:

1. **Default: single-intent with clarify-back.** 3A emits a primary `lifecycle_event` plus
   `intent.alternatives` (other candidate events with confidence). If the top candidate is clear (margin
   over the runner-up above a threshold), the Assembler binds it normally. If the top two are within the
   margin (genuinely ambiguous), the Assembler does **not** guess: it returns a low-confidence envelope
   that names the candidate intents and asks the caller/agent to disambiguate (clarify-back), the same
   discipline as metric disambiguation (ADR-0005) and recipe-miss (F12).

2. **Opt-in: multi-recipe composition.** When the caller sets `compose: true` (or a surface known to want
   composite briefs, e.g. an executive surface), the Assembler binds the top-N recipes and composes one
   package under a **shared token budget**: each recipe gets a sub-allocation, overlapping elements are
   de-duplicated (a fact assembled once, referenced by both), and the package meta records the multiple
   `recipe_id`s. The budget invariant (F4) applies to the composite total, so composition never blows the
   budget; it reallocates it.

Both paths preserve provenance, governance (the redaction set applies across all composed recipes), and
the single-packer rule (the Assembler still does one final pack).

## Consequences

- `RequestContext.intent` gains an `alternatives` array and an optional `compose` flag.
- The Assembler's Lifecycle/Recipe Binder handles three cases: clear single, ambiguous → clarify-back,
  compose → multi-recipe shared-budget pack.
- Composition is opt-in to keep the common path simple and cheap; the default never silently answers a
  compound question with half an answer.
- De-duplication across composed recipes needs an element-identity rule (same fact, same provenance_ref);
  specified at build time.
