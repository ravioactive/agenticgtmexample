# Build plan — Adobe GTM Agentic Insights: roadmap, sequencing and staffing analysis

Status: **awaiting Arun's approval.** Nothing is built until the roles are confirmed,
the assumptions are accepted or corrected, and the gap list is filled.

Sources this is grounded in:

- `Adobe GTM_Agentic_Insights_BRD_v0.4.docx` — Chapters 1–4, live-bar acceptance
  criteria, Appendix C roles & responsibilities split, L0–L5 model.
- `items_to_build_and_mockups.xlsx` — Deliverable 1 (BOM 1–5) and Deliverable 2
  (BOM 1–5), each with artifacts, technical description, BRD alignment, mockup binding.
- `mockups/scenario-data.json` — 42 component ids with EXISTS / EXTEND / NEW build state.
- `mockups/adobe-gtm-mockups.html` — 20 pages, each tagged with its deliverable id.
- `tech_stack.md` — Azure Databricks, Unity Catalog, Purview, Databricks Managed MCP,
  Copilot Studio, M365/Teams, Durable Functions, Sentinel, Power BI, Claude Projects.

---

## Part 1 — The order of work

### Phase A · The combined ledger (the spine's raw material)

**A1. Normalise one work ledger.** Join four things that currently live apart:
BOM item (D1.1–D1.5, D2.1–D2.5) → artifact/capability from the spreadsheet →
component id and build state (EXISTS / EXTEND / NEW) → mockup page that shows it →
BRD chapter and acceptance criterion. Expected 45–60 work packages.

**A2. Attribute every work package** with what the later analysis needs:
predecessor edges, role-skill mix, effort in person-weeks, maximum useful
concurrency, Adobe-side gate dependency, value tier, and risk.

**A3. Drive sized work off parameters, not constants.** Where a work package's size
comes from a count rather than a judgement — L2 remediation, context curation,
evaluation runs — the count is an input with a seeded value, and the effort is
computed from it. Re-tuning a figure later is data entry, not a rebuild: the ledger
structure, the dependency graph, the swimlanes and the phase boundaries are all
independent of the numbers flowing through them.

Every seeded value carries a provenance label, reusing the mockup vocabulary:

| Label | Meaning |
|-------|---------|
| **BRD** | Stated in the document. Example: L2 maturity 95 / 95 / 80 / 80 / 40 per RTM. |
| **DERIVED** | Computed from a BRD figure by a stated rule. Example: tables to remediate per RTM. |
| **RUVU ASSUMPTION** | Ours, with no BRD basis. Example: person-days per remediated table. |

The three parameter blocks:

- **L2 sizing** — table population (seed 425, `BRD` estate figure, `RUVU ASSUMPTION`
  that all of it is L2), per-RTM share (seed 20% each, `RUVU ASSUMPTION`), current and
  target maturity (`BRD`), person-days per remediated table (seed 2.0) and per
  validated table (seed 0.25), pipelines per table (seed 1:3) and days each (seed 3).
- **Context curation** — target concept count, per-RTM split, reviewer throughput,
  connector count.
- **Evaluation** — questions per capability, capability-RTM combinations to certify,
  human-eval rounds, rework factor per round.

Output: one ledger table, and a coverage check that every BOM artifact and every
NEW/EXTEND component lands in exactly one work package.

### Phase B · The unconstrained roadmap spine

**B1. Identify milestones by incremental value**, ranked by value density
(value delivered per person-week) subject to dependency order — not by BOM number.

**B2. Derive the spine**: the critical path through the milestones, plus the
offshoots that can run beside it and the point at which each merges back.

**B3. Lay swimlanes orthogonally**, one per role, across the milestone axis. One
extra lane — **delivery coordination** — is drawn as an uncosted band: its steps are
scheduled and named, but it carries no FTE and never enters a capacity sum.

Output: swimlane × milestone diagram with no time or headcount limit — dependency
order only. This yields the theoretical floor duration (critical path length) and
the peak concurrent demand per role. Everything in Part 2 is this spine, squeezed.

### Phase C · Four constrained analyses

| # | Fixed | Free | Question it answers |
|---|-------|------|---------------------|
| C1 | Resources (minimum crew) | Time | How long with the fewest people of each skill? |
| C2 | Time (several horizons) | Resources | What crew does each horizon demand, and where does adding people stop helping? |
| C3 | Resource budget per phase | Time per phase | Foundations-first: what completes inside each headcount envelope? |
| C4 | Time budget per phase | — (same envelopes as C3) | What completes inside each fixed window at those same crew sizes? |

Each produces: schedule, per-role utilisation, what finishes, what defers, and the
binding constraint (dependency, gate, or headcount).

Two rules hold across all four, and each analysis states them on its own page:

- **Delivery coordination is never counted.** It appears in the schedule, never in a
  headcount, utilisation figure or cost line. Every capacity view repeats the callout
  that this load sits inside the costed roles.
- **The AI-engineer lane includes front-end surface work.** Because that lane carries
  design-and-iterate effort with no separate designer, expect it to saturate first
  and to appear on the critical path in most scenarios. Where it does, the analysis
  says so rather than reporting a clean number.

### Phase D · The exploded cost calculator

Unit cost per role is an input. Time and headcount are seeded, editable, and reset
on reload. Grain: **week** for time, **0.1 FTE** for resources. Slices:

- component-wise (any subset of work packages)
- month-wise, for one or more resources
- resource-wise, across one or more months
- phase-wise, with variable headcount and variable week count

Costed roles only: data engineer, AI engineer, analyst, and whichever of the three
proposed additions you approve. Delivery coordination has no rate and no row.

The calculator also exposes the **A3 parameter blocks**, so a corrected table count
or a revised productivity coefficient reflows every dependent number — work-package
effort, lane loading, schedule length, phase contents and cost — without touching the
roadmap structure. Each input shows its provenance label and its seeded value, and
reverts to the seed on reload.

### Phase E · Assembly and verification

Single self-contained HTML in the house template — left sidebar with collapsible
nav, page switching, up/down keyboard nav, automatic light/dark, click-to-define
popovers, History/localStorage guarded in try/catch. All charts, diagrams and
illustrations as inline SVG with text no smaller than 80% of body font size.

**Two rules that govern how the document is written**

*Resolutions are surfaced twice.* Every decision in the register carries an id
(`R-B2.2`). Wherever that decision shapes a number, a layout or a claim, the id
appears inline as a clickable marker that opens the resolution — question, answer,
who decided it. All of them are also collected in a dedicated register section, so a
reader can either follow a number back to its reason or read the whole basis at once.

*No number is hard-coded in prose (R-B3.3).* Because pricing and the onshore/offshore
split are decided later, every figure in the document is either a BRD constant or is
rendered from the parameter model. Changing an input changes the sentence. This is
what makes the HTML transferable — someone else can re-cost it without editing text.

Verification pass: arithmetic re-computed independently, every ledger row traced to a
BOM artifact, every inline `R-` marker resolving to a register entry, no orphan
register entries, no diagram text below the size floor, and no numeral in prose that
is not either BRD-sourced or bound to a parameter.

---

## Part 2 — Roles: what I propose to staff

**Approved (R-D1).** The three additions are *in addition to* your three, giving six
costed roles and a minimum crew of **5.0 FTE**. Delivery coordination is a seventh,
uncosted lane.

### Confirmed by you

| Role | Owns |
|------|------|
| **Data Engineer** | L2 remediation for Channel/CORP/EDU, L3/L4 agent-ready views, ingestion connectors. **Owns the data half of the live bar**: freshness and lineage checks, RBAC test fixtures, partition-enforcement tests, pipeline correctness. |
| **AI Engineer** | MCP tooling, intent router, persona framing, packaged skills, hub template, redaction and hallucination detection. **Owns the model half of the live bar**: the evaluation harness itself, accuracy scoring against the answer key, P95 latency and cost measurement, citation validation, regression runs per skill version. **Also owns the front-end surfaces** — see the alert below. |
| **Analyst** (business/data) | Concept curation, KPI and definition reconciliation, test-question sets, answer keys, human-eval session facilitation, target-setting framework. |

There is no separate evaluation or QA hire. The live bar is built and run by the two
engineers who own the two halves of it, against answer keys the analyst authors.

> ### ⚠ Scope increase carried by the AI engineer
>
> There is no UX or conversation designer on this programme. The front-end surfaces
> — Copilot answer layouts, persona framing, output templates for decks, dashboards
> and email drafts, refusal and withholding behaviour, and the artefacts used in the
> unassisted-usability test — are produced by the **AI engineer using LLM-assisted
> front-end code generation**.
>
> This is a real widening of that role beyond MCP, routing and skills. Two
> consequences the analysis must carry rather than hide:
>
> 1. The AI-engineer lane absorbs design iteration effort, so it saturates earlier
>    than the other lanes and is a likely critical-path owner in every scenario.
> 2. The "≥5 of 8 non-technical users succeed unassisted" criterion is met by
>    iterating generated surfaces against human-eval rounds, not by a design phase
>    preceding build. Rework loops after each eval round are budgeted into the
>    AI-engineer estimate explicitly, not treated as contingency.
>
> Every per-role capacity chart will show this loading, and the alert is repeated at
> the point in the roadmap where it first binds.

### Additions — approved (R-D1)

| Role | Why it cannot fold into the three above |
|------|------------------------------------------|
| **Solution Architect** (~0.5 FTE) | D1.1 is an *endorse-or-critique verdict* on Adobe's L0–L5 architecture plus a target-state blueprint, and D2.2 requires a portability blueprint. Adobe's Appendix C puts the vendor at "Lead — draft designs, benchmarking" with Adobe co-owning approval. That is architect work reviewed by Adobe architects. |
| **Security & Governance Engineer** | D1.3 is an IT Security evidence package and D2.4 is Sentinel/SIEM integration and RBAC test suites. The Copilot publishing gate is an Adobe IT Security approval. Unity Catalog, Purview and Entra ID work is a distinct skillset from data engineering. |
| **Platform / DevOps Engineer** (~0.5 FTE) | Environments, CI/CD, Durable Functions for the async path, cost telemetry plumbing, deployment of skills through Copilot Studio. Without it this silently lands on the AI engineer and inflates that lane. |

### Delivery coordination — a function, not a headcount

Delivery and resource coordination is **absorbed by the vendor staff already on the
programme**. There is no delivery lead line item and no FTE is counted for it, but
the function is real and is tracked throughout:

- It **keeps its own swimlane** in the roadmap, so gate management, RTM-owner
  scheduling, evidence packaging and Adobe co-approval steps stay visible as work
  that must happen on a date.
- Every roadmap step that needs it **names the responsibility explicitly** —
  which Appendix C row it serves, which Adobe owner it engages, what it produces.
- It is **excluded from every capacity calculation**: minimum-crew sizing (C1),
  horizon staffing (C2), phase envelopes (C3, C4), utilisation charts, and the cost
  calculator. Its lane renders as an uncosted band, visually distinct from the
  costed lanes.
- Each capacity view carries a callout stating that coordination load sits inside
  the costed roles and is not separately funded — so a reader cannot mistake the
  uncosted lane for free capacity, and cannot double-count it later.

### Adobe-side participants

**Adobe-side roles are modelled as gates, not as staff:** RTM business owners
(definitions, approvals), Privacy team (redaction policy), IT Security (agent
publishing), AI Council (session-data retention), CoE analysts (test participants).
They set gate durations and HITL curation throughput; they are not ours to schedule.

---

## Part 3 — Assumptions, now closed

**Superseded by `RESOLUTIONS.md`.** Every item below has been answered — by you, by
the BRD, or by an accepted default — and carries an `R-` id there. The register is
the source of truth; this section is kept only as the reasoning that produced the
questions. Two open items remain, both stated at the end of the register: the phase
envelope floor (O1) and what "resources free" means in the C2 analysis (O2).

### Original assumption list

**Scope**

1. Scope is Chapters 1–2 only — Deliverable 1 (BOM 1–5) and Deliverable 2 (BOM 1–5).
   Chapter 3 (unification assessment) and Chapter 4 (Modernizing Selling) are excluded;
   the BRD states Chapter 4 is "scoped, staffed, and sequenced separately."
2. Build only. No run/support, hypercare or managed-service tail is priced.
3. Five RTMs: SMB, X-RTM, CORP, EDU, Channel. L2 remediation effort is weighted by
   the stated maturity gap (Channel ~40% is the heaviest).

**Estimating**

4. Effort in person-weeks. 1.0 FTE = 5 days; 15% deducted for ceremonies, reviews
   and context-switching; 90% availability net of leave.
5. Ramp: a person added mid-flight delivers 0.5 in week 1 and 0.75 in week 2.
6. Concurrency is capped per work package (typically 1–3). Coordination overhead
   grows ~5% per head above 6 concurrent. This is what stops the "50 people, 1 day"
   outcome you flagged.
7. Weeks are the base grain. A month is 4.33 weeks in month-wise views.

**Schedule**

8. T0 = programme start. Everything is week-relative; no calendar dates until you
   give me a start date.
9. Environment and access provisioning: 2 weeks before productive work (Databricks
   workspace, Unity Catalog roles, Entra, repos, Copilot Studio).
10. Adobe approval gates: 3 weeks each for IT Security agent publishing, Privacy
    redaction policy, and AI Council retention approval, running concurrently with
    other work where the dependency allows.

**Thresholds for the analyses** (chosen to sit in normal industry ranges)

11. Minimum crew (C1): 1 DE + 1 AIE + 1 Analyst + 0.5 Architect + 1.0 Security +
    0.5 DevOps = **5.0 FTE** (revised upward from 4.0 by R-D1).
12. Time horizons (C2): critical-path floor, then 16 / 24 / 34 weeks.
13. Phase envelopes (C3 and C4 share these): **5 → 7 → 9 → 6 FTE** — revised, since
    the old floor of 4 sits below the minimum crew. Open item O1.
14. Phase windows (C4): 6 / 8 / 8 / 4 weeks = 26 weeks total.
15. Cost is currency-neutral; unit cost per role per week is your input, seeded with
    placeholder values clearly marked as placeholders.

---

## Part 4 — What I needed from you · CLOSED

All items below are resolved in `RESOLUTIONS.md`. Retained as the record of what was
asked and why it mattered.

### Original request list

### Blocking — the analysis is guesswork without these

1. **Ruvu's available bench**: how many people, which skills, seniority, what %
   availability, and whether any are shared with other clients. My "least resources"
   answer is shaped by whether a person can be 0.5 FTE or must be 1.0.
2. **L2 remediation size.** Channel at ~40% → 95% is potentially the single largest
   item in the programme. How many tables, pipelines or KPIs per RTM? Without a
   count I am estimating a number that could swing the whole plan.
3. **Rate card / unit costs** to seed the calculator: role rates, currency,
   onshore-offshore split, and whether these are cost or price.
4. **Contract start date and any hard deadline.** The BRD cites L2 targets at end of
   Q4 and Channel at Q1 2027 — is our engagement expected to land inside those?
5. **Adobe-side capacity commitment**: hours per week from RTM owners, Privacy, IT
   Security and CoE analysts. This sets gate durations and curation throughput, and
   it is the most common reason plans of this shape slip.

### Important — changes sizing, not structure

6. **Context repository target**: 160 concepts are seeded. What count constitutes
   "agent-ready across all RTM scopes"?
7. **Test-set size**: questions per capability for the ≥95% bar, number of human-eval
   participants, and how many evaluation rounds before acceptance.
8. **The 12 Claude Projects**: do we formalise all 12 into the hub template, or a
   subset, and who migrates them?
9. **Environment access reality**: production data or sandbox only, VDI/BYOD
   constraints, and when access actually lands.
10. **Change-freeze windows**: quarter-end freezes are normal in GTM orgs and would
    move milestones.

### Useful — affects presentation only

11. Ruvu's standard pod shape and delivery methodology, if there is a house standard
    I should conform to.
12. Whether payment milestones are tied to SOW phases, so phase boundaries can align.
13. Preferred phase naming, if Adobe expects specific programme vocabulary.

### Topics where my confidence is low and I will not invent

- Ruvu's commercial model, margin expectations and rate structure.
- Adobe's procurement norms for this engagement.
- Actual productivity data for Databricks L2 remediation in Adobe's estate.
- Adobe's internal approval lead times — my 3-week gate assumption is a placeholder
  drawn from typical enterprise security review, not from anything Adobe has stated.

---

## Part 5 — Deliverable

One self-contained HTML file, house template, with these sections:

1. Combined ledger — every work package traced to BOM, component, mockup, BRD clause
2. Milestone spine — value-ranked, with the critical path called out
3. Swimlane roadmap — six costed role lanes plus the uncosted coordination lane,
   parallel offshoots and merge points
4. C1 minimum-crew schedule (5.0 FTE)
5. C2 time-horizon analysis with the marginal-return curve
6. C3 phased fixed-resource plan
7. C4 phased fixed-time plan
8. Exploded cost calculator, including the A3 parameter blocks
9. **Resolution register** — every `R-` id, its question, answer and source, linked
   from every inline marker in the preceding sections

On approval I will build Phase A first and show you the ledger before continuing,
since every later number depends on it.
