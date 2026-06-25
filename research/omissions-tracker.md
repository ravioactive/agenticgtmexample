# Omissions tracker — canonical SMB GTM vs Ruvu's design

Status: living doc · Owner: Arun · Date: 2026-06-21
Purpose: every GTM concept the canonical model (`00-canonical-smb-gtm.md`) says a rigorous SMB-GTM
design should know, checked against Ruvu's current materials (the GTM deck + Modernizing-Selling +
Capabilities in `../context/`, and the assembler design in `../architecture/`). So you can confirm each
gap is **intentional** rather than a **miss**, and pull any in on discussion.

Status legend: ✅ Covered · 🟡 Partial · ⬜ Omitted.
Decision legend: KEEP-OUT (intentional) · PULL-IN (recommend adding) · DECIDE (your call).

| # | Concept (source) | In canonical SMB model | Present in Ruvu? | Status | Impact on output quality if missing | Recommendation |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **Context/semantic layer distinction** | Core | Deck slide 5/9/13; assembler §5A | ✅ | — | KEEP; Ruvu is ahead here |
| 2 | **Identity resolution / lead-to-account** | Core | Deck slide 15; spine 3B | ✅ | — | KEEP |
| 3 | **Contested definitions → governed metrics** | Core | Deck failure 01; ADR-0005 metric descriptors | ✅ | — | KEEP; now operationalized |
| 4 | **Bi-temporal / as-of** | Rare in field | ADR-0001; assembler as-of | ✅ | — | KEEP; exceeds field |
| 5 | **Episodic learning ("which plays worked")** | Signal-based GTM | Assembler §6 learning loop | ✅ | — | KEEP |
| 6 | **Lifecycle stages acquire→winback** | AARRR + bowtie | SMB recipe library (8 events) | ✅ | — | KEEP |
| 7 | **GTM Engineer role owns the catalog** | Clay 2023; now standard | Flagged as open question, role unnamed | 🟡 | Without a named owner, recipe + metric catalogs rot; the deck's "analysts govern definitions" is the same idea under-named | PULL-IN: name the GTM-engineer/catalog-owner role in the operating model (ties to open Q §14.3) |
| 8 | **Referral / virality / PLG growth loops** (AARRR 2nd R; flywheel) | Real acquisition engine for self-serve SMB | Absent from the 8-stage lifecycle | ⬜ | A self-serve agent that ignores referral/network signals misses a primary SMB growth lever; no recipe assembles referral context | DECIDE: add a `referral`/`advocacy` lifecycle event + recipe, or consciously scope out for v1 |
| 9 | **Efficiency / unit economics** (CAC, LTV:CAC, magic number, quick ratio, payback) | a16z canonical | Implicit in `executive_rollup`; not specified | 🟡 | Exec/RevOps answers without these read incomplete to a finance buyer | PULL-IN: specify these metrics in the `executive_rollup` recipe + Metrics Catalog |
| 10 | **Activation event / time-to-value as a governed definition** | PLG core | `activate`/`onboard` recipes exist; TTV/aha not first-class | 🟡 | Activation answers vary if "activated" isn't a governed definition (same contested-definition risk) | PULL-IN: add activation_event + TTV as Metric Descriptors with per-tenant definition |
| 11 | **PLG vs PLS vs sales-assisted motion blends within SMB** | Verna/Reforge | Catalog swappable across motions; intra-SMB blend not modeled | 🟡 | A pure self-serve vs sales-assisted account needs different assembly (e.g. human touch context) | DECIDE: motion as a recipe/catalog dimension, or handle via tenant override |
| 12 | **Signal taxonomy (event-level, time-sensitive)** | Pocus/Common Room/Koala | Freshness floors + volatile-edge sync (deck slide 13); taxonomy not enumerated | 🟡 | Without a named signal taxonomy, recipes can't reliably request the right triggers | DECIDE: enumerate an SMB signal taxonomy feeding `vector_chunks`/`graph_facts` |
| 13 | **Agent governance specifics** (agent identity, prompt versioning, QA, rollback) | Apollo/HockeyStack | Governance plane has audit/OPA/eval; agent identity + prompt versioning under-specified | 🟡 | Buyers now ask; gaps slow procurement | DECIDE: Stage 4 governance to add agent identity + prompt/version registry |
| 14 | **Jobs-to-be-done / ICP as context** | Christensen/Ulwick | ICP-fit in `acquire` recipe; JTBD not represented | ⬜ | Minor for assembly; matters for play design | KEEP-OUT for v1 (note it) |
| 15 | **Source / multi-touch attribution** | HockeyStack wedge | `acquire` recipe has source attribution; MTA model absent | 🟡 | Attribution answers will be single-touch only | DECIDE: attribution model as a Metric Family later |
| 16 | **Benchmark thresholds (activation%, free-to-paid, NRR)** | OpenView (dated 2022-23) | Not hard-coded (good) | ✅ | Hard-coding stale benchmarks would mislead | KEEP-OUT: keep thresholds tenant-config, never default to public benchmarks |
| 17 | **Consent / privacy for B2C direct subscription** | GDPR/CCPA | `session_user` consent; deck B2C policy | ✅ | — | KEEP |
| 18 | **Win-back / reactivation** | Retention canon | `winback_brief` recipe | ✅ | — | KEEP |

## Suggested triage (my recommendation, your decision)

- **Pull in now** (cheap, raises fidelity, buyer-visible): #7 name the GTM-engineer/catalog-owner role;
  #9 unit-economics in `executive_rollup`; #10 activation/TTV as governed descriptors.
- **Decide soon** (architecture-shaping): #8 referral/PLG loops as a lifecycle event; #11 intra-SMB
  motion dimension; #12 signal taxonomy; #13 agent-governance specifics.
- **Intentionally out for v1** (note, revisit): #14 JTBD as context; #15 multi-touch attribution.
- **Guardrail to hold**: #16 never ship public benchmarks as default thresholds.

None of these invalidate the recipe-driven assembler or the spine. They are additive: most land as new
recipes, new Metric Descriptors/Families, or new signal types, all config-as-code.

## Resolution log — 2026-06-21 (Arun pulled in #7,8,9,10,11,12,13,14,15,16)

| # | Resolution | Where |
| --- | --- | --- |
| 7 | Named the role **GTM Context Engineer**; owns recipe/metrics/signal/threshold/JTBD catalogs + the eval/feedback loop | `architecture/concepts/gtm-context-engineer-role.md` |
| 8 | Added **Referral / Advocacy** lifecycle event + `referral_advocacy_brief` recipe | `config-examples/smb-recipe-library.yaml`; 3E §3 |
| 9 | Added **efficiency** metric family (CAC, LTV, LTV:CAC, payback, magic number, quick ratio) + `executive_rollup` recipe | `config-examples/metrics-catalog-example.yaml`; recipe library |
| 10 | Added **activation** family (activation_rate, time_to_first_value, activation_event as a governed definition) + `activation_state_brief` | metrics catalog; recipe library |
| 11 | **Motion** is now a recipe dimension; self-serve + sales-assisted authored as separate deliverables extending a base | ADR-0006; recipe library; assembly-recipe schema |
| 12 | **Signal taxonomy** SoT (7 types, 2 collapses recorded) + config | `concepts/signal-taxonomy.md`; `config-examples/signal-taxonomy.yaml` |
| 13 | **Eval & feedback harness** (dataset gen, prod observability, prod→dataset loop) + agent governance (identity, prompt versioning, rollback, release gate) | `layers/4-eval-and-feedback-harness.md`; ADR-0007 |
| 14 | **JTBD** definition, correct-but-limited, with all exclusions captured | `concepts/jtbd-definition.md` |
| 15 | **Attribution** metric family (first/last/multi-touch) added | metrics catalog |
| 16 | **Benchmark thresholds** parameterized as tenant-set config with provenance; no public defaults | ADR-0008; `contracts/benchmark-thresholds.schema.json`; example |

Still intentionally out for v1 (noted, revisable): JTBD exclusions in `concepts/jtbd-definition.md` §5;
multi-touch attribution *model* internals (only the metric family is in); renewal/expansion/onboarding
JTBD entries (recipes omit `jtbd_ref` rather than reference a placeholder).
