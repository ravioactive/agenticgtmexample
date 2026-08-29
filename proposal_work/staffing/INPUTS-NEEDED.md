# Inputs needed before the staffing analysis can carry real numbers

Answer by item number. Short values are fine — "B1.2: 1 DE, 1 AIE, 1 analyst, all
1.0 FTE" is a complete answer. Anything you skip, I use the stated default and mark
it as an assumption in the deliverable.

Legend: **→** what format I need · **default** what I assume if you skip it.

---

## Group D · Decisions that gate the build

**D1. The three proposed roles — approve, reject, or fold each.**
Solution architect (~0.5 FTE), security & governance engineer (1.0), platform/DevOps
(~0.5 FTE).
→ yes / no / fold-into-X for each.
default: all three included as proposed.

**D2. Scope confirmation.** Chapters 1–2 only (D1 BOM 1–5, D2 BOM 1–5); Chapter 3
unification assessment and Chapter 4 Modernizing Selling excluded; build only, no
hypercare or run tail.
→ confirm, or name what to add.
default: as stated.

**D3. Threshold values for the analyses.** Horizons 16 / 24 / 34 weeks; phase
envelopes 4 → 7 → 9 → 6 FTE; phase windows 6 / 8 / 8 / 4 weeks.
→ confirm or replace the numbers.
default: as stated.

---

## Group B · Blockers — the numbers are guesses without these

### B1 · Ruvu's bench and availability

- **B1.1** How many people are actually available, per role?
  → e.g. "2 DE, 1 AIE, 1 analyst, 0 architect".
  default: 1 of each named role.
- **B1.2** Can people be fractional, or only whole?
  → "fractional to 0.5" / "whole only".
  default: fractional to 0.5 for architect and DevOps, whole for the rest.
- **B1.3** Availability percentage each — dedicated or shared with other clients?
  → "% per person".
  default: 90% net of leave, no sharing.
- **B1.4** Seniority per role.
  → junior / mid / senior per role.
  default: mid-to-senior; affects the effort multipliers I apply.
- **B1.5** Timezone and overlap hours with Adobe (Pacific).
  → "IST, 3h overlap" or similar.
  default: 4 hours of daily overlap; anything less lengthens every gated step.
- **B1.6** Can anyone start after T0 — notice periods, ramp-in dates?
  → "AIE available from week 3".
  default: everyone available at T0.
- **B1.7** Is any of this hiring rather than bench?
  → "hire needed for X, ~N weeks to fill".
  default: no hiring; everyone exists today.

### B2 · L2 remediation size — mostly answerable from the BRD

I said the denominator was missing. It is not: the BRD states it. Four of the six
items are now resolved from the document, and the two that remain are parameters in
the calculator rather than blockers.

**Resolved from the BRD — no answer needed**

- **B2.1 · Unit — RESOLVED.** Appendix glossary: "L2 = processed and modeled
  fact/dimension tables (**the layer to which the stated maturity percentages
  apply**)". Chapter 1.1 repeats it: "The maturity percentages and committed
  readiness targets apply to Layer 2." The unit is modelled fact and dimension
  tables.
- **B2.5 · Existing estimate — RESOLVED, and it inverts the question.** No Adobe
  estimate exists to inherit. Chapter 1.1 asks the *vendor* to produce one:
  "Gap-closure plan and **effort estimate** against the committed Layer 2 targets
  (staff augmentation)." Sizing this is a deliverable, not a prerequisite.
- **B2.6 · Who writes the code — RESOLVED.** Appendix C, row 1.1: Adobe provides
  "Business-rule input, QA sign-off"; the vendor is "**Lead — engineering build**";
  the note reads "Staff augmentation to accelerate existing efforts". We lead the
  build, augmenting Adobe's in-flight effort, with Adobe supplying business rules and
  signing off QA.
- **Work split — RESOLVED.** Same row: "**L2 build-out for Channel, CORP, EDU; final
  L2 validation for SMB and X-RTM**; separate L3 AI-agent-readiness plan." Three RTMs
  get build, two get validation only, and L3 is explicitly deferred — Chapter 1.1
  says a full L3 estimate "follows initial agent usage".

**Still open — seeded, not blocking**

- **B2.2 · Denominator and per-RTM split.** The BRD gives one estate-level figure:
  "roughly 425 core production tables, close to 12,000 data columns, and nearly 1,100
  tracked KPIs across ~200 TB". It does **not** say how many of the 425 are L2, nor
  how they divide across the five RTMs — it says only that RTMs are "largely
  independent, each with its own dashboards, pipelines, stakeholders, and investment
  history", so expect them to differ.
  → a per-RTM table count, if you can get one.
  default: 425 treated as the L2 population, split evenly at 85 per RTM scope. Both
  the total and the split are calculator inputs, labelled as our inference, not BRD.
- **B2.3 · Pipelines per RTM.** Not in the BRD.
  → count, if known.
  default: 1 pipeline per 3 remediated tables, at 3 person-days each.
- **B2.4 · Channel's source systems.** The BRD's independence statement supports
  Channel having its own pipelines, but lists no sources.
  → list the differences.
  default: same L0 sources as the other RTMs. Probably wrong for Channel and would
  understate it — flagged in the deliverable.

**What the seeded arithmetic produces**

Applying the BRD's own maturity figures to an evenly split 425:

| RTM | Current | Target | Tables to remediate |
|-----|---------|--------|---------------------|
| SMB | ~95% | 95% | 0 — validation only |
| X-RTM | ~95% | 95% | 0 — validation only |
| CORP | ~80% | 95% | ~13 |
| EDU | ~80% | 95% | ~13 |
| Channel | ~40% | 95% | ~47 |
| **Total** | | | **~73 build, ~170 validate** |

At 2.0 person-days per remediated table and 0.25 per validated table, the L2 lane is
roughly **37 person-weeks**. Every one of those coefficients is an input.

### B3 · Rate card to seed the calculator

- **B3.1** Rate per role, per week or per hour, with currency.
  → table, or "use placeholders".
  default: clearly-marked placeholder values, all equal, so the arithmetic is
  demonstrable but the totals are obviously not real.
- **B3.2** Are those costs or prices?
  → cost / price.
  default: price.
- **B3.3** Onshore-offshore split per role, if rates differ by location.
  → "AIE onshore, DE offshore" plus both rates.
  default: single location, single rate per role.
- **B3.4** Should the calculator expose margin as a separate input?
  → yes / no.
  default: no — one rate per role, no margin row.
- **B3.5** Any not-to-exceed budget or maximum headcount from procurement?
  → figure.
  default: none, so nothing is capped.

### B4 · Start date and deadlines

- **B4.1** Programme start date (T0).
  → date, or "keep week-relative".
  default: week-relative, no calendar dates.
- **B4.2** Is there a contractual end date or a date the proposal commits to?
  → date.
  default: none.
- **B4.3** Adobe's fiscal quarter boundaries. The BRD cites "end of Q4" for CORP/EDU
  and "Q1 2027" for Channel; I need the actual dates those map to.
  → date ranges.
  default: I treat them as external context, not as commitments we must meet.
- **B4.4** Are those L2 targets ours to hit, or Adobe's own internal targets?
  → "ours" / "Adobe's".
  default: Adobe's — our plan references them but is not bound by them.
- **B4.5** Any fixed demo, checkpoint or steering date to plan around?
  → dates.
  default: none.

### B5 · Adobe-side capacity and gate durations

These set the gate durations, and gates are the most common reason a plan of this
shape slips.

- **B5.1** Hours per week committed by RTM business owners, per RTM.
  → "4h/week per RTM owner".
  default: 4h/week each, which is optimistic for five RTMs in parallel.
- **B5.2** Privacy team turnaround for the redaction policy, and their availability.
  → weeks.
  default: 3 weeks.
- **B5.3** IT Security review lead time for Copilot agent publishing — is the PoC
  review already underway, and how far along?
  → weeks, plus current status.
  default: 3 weeks from submission, not yet started.
- **B5.4** AI Council cadence for the session-data retention approval.
  → "meets monthly" or similar.
  default: monthly cadence, one cycle of latency.
- **B5.5** CoE analyst availability for the human-eval rounds — can we get 8
  representative non-technical users per capability, and how often?
  → "8 users, once per fortnight".
  default: 8 users available every 2 weeks.
- **B5.6** Is there a single Adobe decision-maker and a standing governance cadence,
  or does each approval route separately?
  → name the model.
  default: weekly steering, single point of contact.

---

## Group S · Sizing — changes the numbers, not the structure

### S1 · Context repository

- **S1.1** Target concept count for "agent-ready across all RTM scopes". 160 are
  seeded today.
  → number.
  default: 800 — 160 per RTM across five RTMs.
- **S1.2** Distribution across RTMs, if uneven.
  → per-RTM counts.
  default: even split.
- **S1.3** Review throughput — concepts an Adobe reviewer can approve per week.
  → number.
  default: 25/week per reviewer.
- **S1.4** How many source systems do the ingestion connectors cover, and are they
  distinct instances (how many SharePoint sites, which wiki platforms, which
  transcript source)?
  → list.
  default: 4 connector types — SharePoint, wiki, transcripts, decision docs — one
  implementation each.

### S2 · Test sets and human evaluation

- **S2.1** Questions per capability for the ≥95% accuracy bar.
  → number.
  default: 100.
- **S2.2** How many capability-RTM combinations must be certified? Four skills built
  once, but certified per RTM would be 20 certifications.
  → "4" or "20" or a subset.
  default: 4 skills certified on X-RTM and SMB first, then rolled to the other three.
- **S2.3** Human-eval rounds before acceptance.
  → number.
  default: 2 rounds per capability, with rework between.
- **S2.4** Who signs off the answer key — Adobe RTM owners, or does Ruvu propose and
  Adobe approve?
  → name the model.
  default: Ruvu proposes, RTM owner approves.

### S3 · Claude Projects and domain hubs

- **S3.1** How many of the 12 live Claude Projects get formalised into the hub
  template?
  → number.
  default: all 12.
- **S3.2** Are hubs organised per RTM (5) or per domain (12)?
  → "per RTM" / "per domain".
  default: 5 RTM hubs, with the remaining projects mapped into them.
- **S3.3** Who does the migration — Ruvu, or Adobe with our template?
  → "Ruvu" / "Adobe".
  default: Ruvu builds the template and migrates 2 as exemplars; Adobe does the rest.

### S4 · Environment and access

- **S4.1** When does access actually land, or what is the lead time?
  → weeks from T0.
  default: 2 weeks.
- **S4.2** Production data, or sandbox and synthetic only?
  → which.
  default: sandbox with masked data; production read access for DEs only.
- **S4.3** VDI, BYOD, VPN or jump-host constraints?
  → describe.
  default: standard VPN, own hardware.
- **S4.4** Do we get Copilot Studio publishing rights, or does Adobe publish on our
  behalf?
  → which.
  default: Adobe publishes, adding a handoff step per skill release.
- **S4.5** Where do repos and CI live — Adobe Azure DevOps, GitHub, or ours?
  → which.
  default: Adobe's tenancy, which adds onboarding time.

### S5 · Calendar constraints

- **S5.1** Quarter-end change-freeze windows.
  → dates or "none".
  default: two-week freeze at each quarter end.
- **S5.2** Holiday calendar or company shutdowns for either side.
  → dates.
  default: standard holidays only.
- **S5.3** Any release train or deployment cadence we must align to.
  → describe.
  default: no fixed train; we deploy when a gate clears.
