# Resolution register

Every question raised for the staffing analysis, and how it was closed. This is the
single source of truth for the deliverable's assumptions.

**Each resolution is surfaced twice** — inline at every point in the deliverable where
it shapes the content, as a clickable `R-xx` marker; and collected here, in a
dedicated register section of the HTML. A reader who hits a number can always reach
the reason for it in one click.

Source column: **Ruvu** = decided by Ruvu · **BRD** = stated in the document ·
**Default** = proposed default, accepted without amendment.

---

## Register

| id | Question | Resolution | Source |
|----|----------|-----------|--------|
| **R-D1** | Are the three proposed roles additions or substitutions? | **Additions to the three originally prescribed.** All three approved: solution architect 0.5 FTE, security & governance engineer 1.0, platform/DevOps 0.5. Team is six costed roles. | Ruvu |
| **R-D2** | Scope boundary | **Chapters 1 and 2 only.** Chapter 3 unification assessment and Chapter 4 Modernizing Selling excluded. Build only, no run or hypercare tail. | Ruvu |
| **R-D3** | Analysis thresholds | Horizons 16 / 24 / 34 weeks; phase windows 6 / 8 / 8 / 4 weeks. Phase envelopes revised to **5 → 7 → 9 → 6 FTE** — see the open item below, the old floor of 4 is now below minimum crew. | Default, revised |
| **R-B1.1** | Bench size | **One of each role.** No pre-determined headcount; the plan proposes what the work needs. | Ruvu |
| **R-B1.2** | Fractional allocation | Fractional to 0.5 for architect and DevOps; whole people otherwise. Calculator grain is 0.1 FTE regardless. | Default |
| **R-B1.3** | Availability | 90% net of leave; nobody shared with another client. | Default |
| **R-B1.4** | Seniority | Mid-to-senior. | Default |
| **R-B1.5** | Timezone overlap | 4 hours daily overlap with Adobe Pacific. | Default |
| **R-B1.6** | Start dates | Everyone available at T0; ramp 0.5 in week 1, 0.75 in week 2 for anyone added later. | Default |
| **R-B1.7** | Hiring | No hiring; the bench exists today. **Interpreted** — see the open item below. | Default |
| **R-B2.1** | What "L2 maturity %" counts | **Modelled fact and dimension tables.** BRD glossary: "L2 = processed and modeled fact/dimension tables (the layer to which the stated maturity percentages apply)." | BRD |
| **R-B2.2** | L2 denominator and per-RTM split | **425 tables, split evenly at 85 per RTM.** Build-out means closing the gap to the committed readiness level — modelling the tables that do not exist yet and completing the partly-built ones — not repairing anything broken. Not merely an estimating convenience — an even split is a **design choice**, so the solution scales as data sources and destinations grow rather than being tuned to today's uneven estate. | Ruvu |
| **R-B2.3** | Pipelines per RTM | 1 pipeline per 3 tables built or completed, 3 person-days each. | Default |
| **R-B2.4** | Channel's source systems | **Same L0 sources** as the other RTMs. | Ruvu |
| **R-B2.5** | Existing Adobe estimate | None. The BRD asks the vendor to produce the "gap-closure plan and effort estimate against the committed Layer 2 targets". Sizing is a deliverable. | BRD |
| **R-B2.6** | Who writes the L2 code | Vendor is "Lead — engineering build"; Adobe provides "Business-rule input, QA sign-off"; staff augmentation to accelerate existing efforts. Build for Channel, CORP, EDU; validation only for SMB and X-RTM. | BRD, Appendix C row 1.1 |
| **R-B3.1** | Rate card | **None available.** Placeholder unit costs, visibly marked, uniform across roles. | Ruvu |
| **R-B3.2** | Cost or price | **Prices.** | Ruvu |
| **R-B3.3** | Location split | **Uniform pricing.** Onshore/offshore decided later, which makes full parameterisation a **requirement**, not a convenience — the HTML must stay transferable and re-costable without a rebuild. | Ruvu |
| **R-B3.4** | Margin row | Not exposed. One rate per role. | Default |
| **R-B3.5** | Budget or headcount cap | None. Nothing is capped. | Default |
| **R-B4.1** | Start date | Week-relative. No calendar dates. | Default |
| **R-B4.2** | End date | None committed. | Default |
| **R-B4.3** | Fiscal quarter boundaries | Unknown; treated as external context. | Default |
| **R-B4.4** | Whose L2 targets | Adobe's own. Referenced, not binding on us. | Default |
| **R-B4.5** | Fixed checkpoints | None. | Default |
| **R-B5.1** | RTM owner hours | 4h/week per RTM owner. Optimistic across five in parallel; flagged where it binds. | Default |
| **R-B5.2** | Privacy turnaround | 3 weeks. | Default |
| **R-B5.3** | IT Security review | 3 weeks from submission, not yet started. | Default |
| **R-B5.4** | AI Council cadence | Monthly; one cycle of latency. | Default |
| **R-B5.5** | Human-eval participants | 8 users per capability, available every 2 weeks. | Default |
| **R-B5.6** | Adobe governance model | Weekly steering, single point of contact. | Default |
| **R-S1.1** | Context concept target | 800 agent-ready concepts (160 seeded today). | Default |
| **R-S1.2** | Concept split | Even across RTMs — consistent with R-B2.2. | Default |
| **R-S1.3** | Reviewer throughput | 25 concepts per reviewer per week. | Default |
| **R-S1.4** | Connectors | 4 types — SharePoint, wiki, transcripts, decision docs — one implementation each. | Default |
| **R-S2.1** | Questions per capability | 100. | Default |
| **R-S2.2** | Certification scope | 4 skills certified on X-RTM and SMB first, then rolled to CORP, EDU, Channel. | Default |
| **R-S2.3** | Human-eval rounds | 2 per capability, with rework between. | Default |
| **R-S2.4** | Answer-key sign-off | Ruvu proposes, RTM owner approves. | Default |
| **R-S3.1** | Claude Projects formalised | All 12. | Default |
| **R-S3.2** | Hub organisation | 5 RTM hubs; remaining projects mapped into them. | Default |
| **R-S3.3** | Migration owner | Ruvu builds the template and 2 exemplars; Adobe does the rest. | Default |
| **R-S4.1** | Access lead time | 2 weeks from T0. | Default |
| **R-S4.2** | Data access | Masked sandbox; production read for data engineers only. | Default |
| **R-S4.3** | Device constraints | Standard VPN, own hardware. | Default |
| **R-S4.4** | Copilot publishing | Adobe publishes on our behalf; adds a handoff step per skill release. | Default |
| **R-S4.5** | Repos and CI | Adobe's tenancy; adds onboarding time. | Default |
| **R-S5.1** | Change freezes | Two weeks at each quarter end. | Default |
| **R-S5.2** | Holidays | Standard only. | Default |
| **R-S5.3** | Release cadence | None fixed; deploy when a gate clears. | Default |

---

## Consequences worth stating

**The team is six costed roles** (R-D1): data engineer, AI engineer, analyst,
solution architect 0.5, security & governance engineer 1.0, platform/DevOps 0.5.
Plus one uncosted delivery-coordination lane. Minimum crew is therefore **5.0 FTE**,
not the 4.0 in the earlier draft.

**The AI engineer carries the front-end surfaces** with no designer, and the data and
AI engineers split the live-bar evaluation work between them. Both lanes are wider
than their titles suggest, and both are likely critical-path owners.

**Parameterisation is a requirement, not a nicety** (R-B3.3). Because pricing and the
location split are decided later, no number may be hard-coded into prose. Every
figure in the deliverable is either a BRD constant or rendered from the parameter
model, so the HTML can be re-costed by whoever picks it up.

**The even split is a design position** (R-B2.2), not an estimating shortcut. It is
stated as such wherever it appears, because it is the reason the plan scales with new
sources and destinations rather than fitting today's uneven estate.

---

## Open items — two, both small

**O1 · Phase envelope floor.** Approving all three additional roles puts minimum crew
at 5.0 FTE, so the original first-phase envelope of 4 FTE is now below the floor. Revised to **5 → 7 → 9 → 6**.

**O2 · What "resources free" means in the C2 analysis.** Two accepted defaults pull
against each other: the bench is one of each role (R-B1.1), and there is no hiring
(R-B1.7). The time-constrained analysis needs headcount above one per role to hit the
shorter horizons. I intend to read this as: **C2 states the staffing a horizon
demands, whether or not those people exist today**, with the ramp curve applied and
each addition marked as requiring hire or partner supply. It is a staffing
requirement, not a claim about the bench. Confirm.

Neither blocks the build. If you say nothing I proceed as written above.
