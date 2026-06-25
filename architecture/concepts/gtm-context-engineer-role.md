# The GTM Context Engineer (role definition)

Status: v0.1 · Owner: Arun · Date: 2026-06-21
Answers omissions-tracker #7 and the recurring "who owns the catalog" open question in
`layers/3E-context-assembler.md`. Grounding: `../../research/00-canonical-smb-gtm.md` (Clay coined
"GTM engineering" in 2023).

## Why the role exists

The context layer turns a business motion into config-as-code: the recipe catalog, the Metrics Catalog
(descriptors + families), the signal taxonomy, the benchmark thresholds, and the JTBD catalog. Someone
has to **own, govern, and iterate** that config, and own the eval/feedback loop that improves it. The
field already named this person, the **GTM engineer** (Clay). We specialize the title to **GTM Context
Engineer** because at Ruvu the job is specifically to engineer the *context layer's* business
configuration, not general outbound automation.

This is the human answer to the operating-model point the Modernizing-Selling proposal called "80% of the
work," and to the deck's line that analysts "move from answering repeat questions to governing the
definitions the layer serves." That governing function is this role.

## What they own (the config-as-code bundle)

- **Recipe catalog** (`config-examples/smb-recipe-library.yaml`): authors and versions recipes per
  lifecycle event/deliverable and motion; decides granularity; manages `extends` fragments.
- **Metrics Catalog** (`metric-descriptor` + families): owns metric definitions, family defaults, and
  disambiguation policy (with Finance/RevOps as definition owners per metric).
- **Signal taxonomy** (`signal-taxonomy.yaml`): owns the taxonomy, including collapse/split decisions.
- **Benchmark thresholds** (`benchmark-thresholds.yaml`): sets targets/bands with provenance; enforces the
  no-public-defaults rule.
- **JTBD catalog** (`concepts/jtbd-definition.md`): authors and bounds the jobs.
- **The eval & feedback harness** (`layers/4-eval-and-feedback-harness.md`): owns golden-set curation,
  promotes weight deltas (human gate), and watches drift.

## What they do NOT own (boundary)

- **The spine runtime** (resolution, governance interceptor, orchestrator, assembler engine, MCP server,
  storage) — owned by the platform/spine engineers (per the founder note, Ravi + Sukumar). The GTM
  Context Engineer configures the spine; they do not build it.
- **Source-of-record systems** (CRM, billing) — owned by the customer.
- **Definition authority for regulated metrics** — Finance/RevOps own the *definition* of ARR, GRR, etc.;
  the GTM Context Engineer encodes and versions it, and cannot override `locked_fields`.

## How they differ from adjacent roles (from the research)

- **vs RevOps:** RevOps operates and reports; the GTM Context Engineer builds and governs the context
  config. Large overlap in practice (Bloomberry: ~9/10 responsibilities shared); the differentiator is
  *building/iterating the system* vs *running it*.
- **vs spine engineer:** spine engineers own the runtime and contracts; the GTM Context Engineer owns the
  business config that rides on those contracts.
- **vs the analyst:** the analyst the deck describes *becomes* (part of) this role when they shift from
  answering questions to governing the definitions the layer serves.

## Placement

Incubate inside the customer's RevOps (Clay's observed pattern), federated to growth/CS as the catalog
grows. At Ruvu-run engagements, Ruvu staffs this role until the customer's owner is ready, then hands it
over (matching the Modernizing-Selling "scale down as the team scales up" model).

## Open question it resolves and the one it raises

Resolves: "who owns the recipe/metric/signal/threshold/JTBD catalogs" — the GTM Context Engineer.
Raises (for you): at a customer, is this a Ruvu-provided role during the engagement, a named customer
hire, or the repositioned analyst? (Tracked as open question §14.3 in the assembler doc.)
