# ADR-0002 — The Context Assembler is recipe-driven

Status: Accepted · Date: 2026-06-21 · Deciders: Arun (review)
Related: `layers/3E-context-assembler.md`, `contracts/assembly-recipe.schema.json`,
`contracts/gtm-workflow-catalog.schema.json`

## Context

The spine spec defined the Context Assembler (3E) as a packer: rank, pack to a token budget, tag
provenance. That mechanism does not encode any business motion, so it cannot, on its own, "embody a
canonical GTM workflow with a component per lifecycle event and intermediate deliverable." Three
scopes were considered for this build:

- **Narrow packer only** — keep 3E as-is, weights as tuning knobs. Smallest, but the questions of
  *what to combine* and *why* relocate upstream; the Assembler cannot be the core deliverable.
- **Full assembly spine** — recast decompose → resolve → govern → retrieve → assemble as one
  "Assembler." Most complete narrative, but reopens Stage 1 and 3A–3F, reproduces existing docs, and
  muddies the founder ownership split (resolution/assembly/MCP across Ravi + Sukumar).
- **Recipe-driven assembler** — keep the packer core, add a config catalog of Assembly Recipes (one
  per lifecycle event/deliverable) plus a weight/precedence resolver in front.

## Decision

Adopt the **recipe-driven assembler**. The GTM workflow is a configuration artifact, a
`GTMWorkflowCatalog` of `AssemblyRecipe`s, not hard-coded logic. The Assembler selects the recipe for
the request's `lifecycle_event`, applies the recipe's business weights and source precedence, packs to
the recipe's token budget, and finalizes provenance.

Each recipe carries two distinct limit sets: `fan_out` (consumed by the Retrieval Orchestrator 3D) and
`pack` (owned by the Assembler). One artifact, two consumers, preserving the single-packer rule (F2).

## Consequences

- The canonical SMB subscription lifecycle ships as the default catalog; swapping the catalog runs a
  different motion (enterprise stages, B2C) on the same Assembler. This is the portability the spine
  promises, now concrete.
- New config artifacts and contracts (recipe, catalog) enter Stage 0's bundle.
- A new cross-layer dependency: 3A must classify the `lifecycle_event` (see ADR-0004).
- Blast radius is contained to 3E plus config; resolution, governance, retrieval are unchanged.
- The Assembler becomes the business-facing surface of the context layer, demonstrable to buyers as
  "their GTM motion," while the spine underneath stays vendor- and motion-agnostic.

## Open follow-ups

- C3E.1 recipe granularity (per-deliverable vs per-event) — recommended per-deliverable with shared
  fragments. C3E.3 whether the recipe is read at retrieve-time to scope 3D fan-out — recommended yes.
