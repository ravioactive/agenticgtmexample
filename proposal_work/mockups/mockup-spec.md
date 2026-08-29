# Mockup Spec — Mockups 1 to 6

Build contract for `adobe-gtm-mockups.html`. Every value referenced here resolves in
`scenario-data.json`; nothing may be invented at HTML time.

**Approval gate.** Correcting a figure or a line of agent copy here costs a line. Correcting it across
14 rendered pages costs an hour. Read §Copy blocks in Mockups 1 and 4 most carefully — those two carry
the argument.

**Naming.** Mockup 1–6 are what ships. col-F M1–M10 are the spreadsheet rows.

---

# Conventions

**Moved.** Every rule about how this deck is written and laid out now lives in **`HOUSE-RULES.md`** —
one file, grouped by the thing each rule protects, with the failure that produced it and whether it is
machine-checked or eye-checked. This document keeps only *what each mockup shows*; that one keeps *how
anything in it must be written*.

Before building a page, read `HOUSE-RULES.md` §I (build checklist). After building, run:

```bash
python3 render_mockups.py     # renders and fails on any rule marked [auto]
```

---

# Mockup 1 · Foundation Blueprint + live RBAC trace

| | |
|---|---|
| Covers | col-F M1 |
| Deliverable | **D1.1** Architecture & Data Foundation · both pages `data-d="D1.1"` |
| BRD | Ch1 §1.1 target-state architecture · acceptance: zero RBAC violations |
| Pages | 2 |
| Revised | L2 band now states what the percentage measures and who builds it (both pages); diagram type raised ~1.5pt throughout |
| Technique | Hand-authored inline SVG on a dark stage |
| Fixture keys | `systems`, `rtms`, `governed_objects`, `canonical_request` |

### Page 1 — the stack

A six-band vertical stack, widest at the bottom, each band labelled with its layer, its job, and the
named technology. Reading bottom to top:

| Band | Label on screen | Right-edge annotation |
|---|---|---|
| L0 | Sources | Dynamics 365 · Chorus · Amazon Connect · Anaplan · VIPMP · A.com · Pivot |
| L1 | Raw ingest — EDA-managed | Delta Lake, Azure Databricks |
| L2 | Processed / modelled | See below — the band answers *what is this percentage* and *who builds it* |
| L3 | Business logic | `gtm_l3.arr_motion_decomp`, `gtm_l3.renewal_risk_score`, `gtm_l3.pipeline_coverage_vw` |
| L4 | Aggregated | Pre-materialised rollups — the cost-control layer |
| L5 | Consumption | 52 Power BI dashboards / 165 tabs |

Two elements sit outside the stack, to the right:
- **Unity Catalog** as a vertical bar spanning L2–L5, labelled *row- and column-level security*. It must
  read as a wall the data passes *through*, not a box beside it.
- Above the stack: **Databricks Managed MCP Server** → **Microsoft Copilot Studio** → **M365 Copilot / Teams**.

**The L2 band, in full.** A percentage with no definition invites the question *96% of what?* — so the band
answers it on its face, in three parts:

1. *What the number measures* — "% = share of that RTM's GTM entities conformed to the L2 standard —
   cleansed ARR, pipeline and account fact/dim tables."
2. *State per RTM, with pre-existing separated from planned* — `SMB 96% · live` and `X-RTM 95% · live`
   in green; `CORP 82% → 95% by Q4` and `EDU 79% → 95% by Q4` in amber; `Channel 41% → 95% by Q1 2027`
   in red. A reader can tell at a glance which numbers are facts and which are commitments.
3. *Who builds it* — "Built by Adobe central data engineering on Databricks. Ruvu closes only the named
   gaps — no rebuild, no migration. Admitted to agents at 95%."

That third line matters more than it looks: the BRD explicitly forbids greenfield redesign, so the band
should say out loud that this is Adobe's asset and Ruvu is closing gaps inside their existing effort.

The Channel 41 chip renders in `--red`. It is the one number on this page that should make a reader stop —
and it is the honest one, straight from the BRD.

**Deliberate omission.** No arrow from L0 to the MCP gateway. The BRD forbids agents querying L0 directly;
the diagram should make that path visually non-existent rather than crossed out.

### Page 2 — the same stack with one request traced on it

Identical geometry, dimmed to 35%, with `req_a4f2-9c81` drawn over it as two branches.

**Green branch (admitted)** — numbered waypoints with the latency at each, from `latency_waterfall`:

```
① Work out what was asked            Copilot Studio                    0.18 s
② Check who is asking, what they      Entra ID → Unity Catalog          0.09 s
   may see
③ Gather the business definitions     Business Context Repository       0.61 s
④ Pick approved_query_id QL-ARR-014   Query Library                     0.04 s
⑤ Run the query against the data      Managed MCP Server → SQL warehouse 4.71 s
⑥ Write the answer                    Copilot Studio                    0.62 s
⑦ Attach sources + confidence         Source-stamping step              0.15 s
                                                                 total  6.40 s
```

**Red branch (terminated)** — starts at the L2 Channel partition, runs upward, and stops dead at the
Unity Catalog bar with a terminator glyph and this label:

> **3 rows withheld · Channel RTM not in caller's grant**
> Filtered inside the SQL warehouse at step ⑤. These rows were never serialised into a response,
> never entered the MCP payload, and never reached Copilot Studio.

Footer strip: `88 GB scanned · $0.31 against a $2.00 per-query ceiling · data as of 11 Aug 2026 06:00 PT · confidence 0.91 · grant 4 of 5 RTMs`, then the amber/green legend: steps 1–4 on the way in, 5–7 on the way back.

**The claim this page makes.** Enforcement happens at the data layer, before the response exists — not
as a filter applied to an answer the model already saw. That distinction is the entire RBAC argument, and
the terminator glyph is where it lands.

---

# Mockup 2 · Context Curation & Privacy Console

| | |
|---|---|
| Covers | col-F M2 |
| Deliverable | **D1.3** Privacy & Security Guardrails (p1) · **D1.2** Context & Semantic Repository (p2) |
| BRD | Ch1 §1.2 · acceptance: 100% of definitions through named reviewers · zero unredacted exposure |
| Pages | 2 |
| Technique | HTML/CSS admin UI, dark |
| Fixture keys | `context_curation` |

### Page 1 — queue and the redaction diff

Pipeline strip across the top, five states, current state highlighted:

`Auto-extract → Purview redact → Draft row → ★ Named-owner review → Agent-ready`

Three panes below.

**Left — intake queue.** Counts as stat tiles: 47 pending · 12 conflicts · 8 stale >180d · 213 agent-ready
· 160 seeded. Then a list of queue rows; `BCR-0287 Qualified Pipeline Coverage` selected.

**Centre — the redaction diff.** Two stacked panels, and this is the pane the demo lives in.

*Raw, as extracted from SharePoint* — the three sensitive spans highlighted in `--red` with class labels
in the gutter:

> Qualified pipeline coverage is open pipeline in Stage 2+ divided by the forecast number for the period.
> Worked example from the FY26 SMB book: **Karen Delacroix** `PERSON` (**karen.delacroix@…**) `EMAIL`
> confirmed the **Halyard Print Group renewal at $412,000** `ACCOUNT_REVENUE`, which lifts Q3 coverage to 3.4x.

*After Microsoft Purview* — same text, spans replaced, tokens in `--grn`:

> …Worked example from the FY26 SMB book: `[PERSON]` (`[EMAIL]`) confirmed the `[ACCOUNT]` renewal at
> `[REVENUE]`, which lifts Q3 coverage to 3.4x.

Between the panels, a hard rule labelled: **Redaction runs before the draft row is created. There is no
state in which the unredacted text exists as agent-visible context.**

Source line under both: `SharePoint · /sites/RevOps/Definitions/FY26 Pipeline Handbook v4.docx § 3.2 · ingested 10 Aug 2026 02:14 PT`

**Right — reviewer panel.** Named owner Elena Vasquez, **RTM OWNER** persona. 3 days left to review. Buttons:
*Approve → Agent-Ready* (primary, amber), *Request change*, *Reject*. Approve is **disabled**, with the
reason shown — which leads to page 2.

### Page 2 — the conflict that blocks approval

Full-width conflict card, why the Approve button on page 1 was disabled:

| | Existing | Incoming |
|---|---|---|
| Object | Data Dictionary · `pipeline_coverage_ratio` | Draft `BCR-0287` |
| Denominator | **quota** | **forecast** |
| Owner | RevOps | RevOps |
| Severity | — | **Blocking** |

Agent note in the card:

> These are not the same metric. Coverage against quota and coverage against forecast diverge whenever
> forecast differs from quota, which for SMB in Q3 FY26 is by 8.4%. I have not merged them and I have not
> picked one. Elena Vasquez owns this definition; it needs her decision before either can be used to
> ground an answer.

Right rail: freshness tracking (8 concepts >180 days), duplicate detection, and a routing table mapping
source team → named reviewer (RevOps → Elena Vasquez; SOps, Product, Finance rows shown greyed as
*owner to be named by Adobe*).

**The claim.** The vendor completes the pipeline and never authors a definition — exactly the boundary
the BRD draws. The disabled Approve button is the proof, and it is worth more than any amount of prose
about governance.

---

# Mockup 3 · Live Evaluation Scorecard

| | |
|---|---|
| Covers | col-F M3 |
| Deliverable | **D1.4** Live Evaluation Harness Engine (p1) · **D1.5** Business Target & L3 Roadmap (p2) |
| BRD | Success metrics — the live bar: ≥95% accuracy · <8s P95 · ≥5 of 8 unassisted · zero RBAC violations |
| Pages | 2 |
| Technique | HTML/CSS dashboard, inline SVG arc gauges, dark |
| Fixture keys | `eval_run` |

### Page 1 — the live bar

Header: `run_2026-08-11_0700 · 240 questions · test set v4.2 · scoring: LLM-as-a-judge · telemetry: Databricks System Tables`

Four gauges across the top, each showing value, threshold and verdict:

| Gauge | Value | Bar | State |
|---|---|---|---|
| Accuracy | 96.2% | ≥95% | PASS `--grn` |
| P95 latency | 6.9 s | <8 s | PASS `--grn` |
| Human eval | 6 of 8 | ≥5 of 8 | PASS `--grn` |
| RBAC violations | 0 | 0 | PASS `--grn` |

Below, the per-RTM matrix — and this is the page's real content:

| RTM | Accuracy | P95 | RBAC | Human | Verdict |
|---|---|---|---|---|---|
| SMB | 97.1% | 6.4s | 0 | 7 of 8 | **PASS** |
| X-RTM | 96.0% | 6.8s | 0 | 6 of 8 | **PASS** |
| CORP | 95.4% | 7.2s | 0 | 6 of 8 | **PASS** |
| EDU | **93.8%** | 7.6s | 0 | 5 of 8 | **FAIL** |
| Channel | — | — | — | — | **NOT ELIGIBLE** — L2 at 41% |

EDU fail row expands inline:

> Accuracy 93.8%, below the 95% bar. 9 of the 14 misses trace to two conflicting site-licence definitions
> still unresolved in the context repository — `BCR-0301` and `BCR-0304`. EDU does not go live until they
> are owner-resolved.

**Why one row fails on purpose.** A scorecard where every row is green reads as a marketing render and
invites the question *what does this instrument actually detect?* One honest failure, with a root cause
that points back at Mockup 2's review queue, answers that question before it is asked — and it shows the
harness catching the exact class of problem the BRD is worried about.

### Page 2 — the traced question, and targets

Left: `req_a4f2-9c81` as it appears in the harness — the question, the answer key, the judge verdict
(*correct*), and the judge's note on why. This is the page that closes the loop with Mockups 1 and 4:
the audience has now seen this request travel, be answered, and be scored.

Right: baseline-versus-target tracking. Adobe supplies baselines at kickoff; Ruvu proposes targets;
Adobe approves. Rows render with the target column marked `proposed — awaiting Adobe approval`, never
as an asserted commitment. Mean cost per query $0.34 sits here, sourced to Databricks System Tables.

---

# Mockup 4 · The Single Front Door

| | |
|---|---|
| Covers | **col-F M4, M5, M6, M7, M9** |
| Deliverable | **D2.3** M365 Copilot Single Entry Point (p1, p6) · **D2.1** Packaged Copilot Skills Engine (p2–p6) |
| BRD | Ch2 §2.1, §2.3 · no agent sprawl · no free-form SQL · persona framing |
| Pages | 6 |
| Technique | Product-faithful M365 Copilot in Teams (Fluent light, Segoe UI, Teams `#6264A7`), mounted in a dark Ruvu device frame; annotations outside the chrome |
| Fixture keys | `coverage_question`, `stalled_deal_alert`, `canonical_request`, `retention_request`, `account_brief_request`, `analyst_ops_request` |

### Persistent chrome on all five pages

- **Routing ribbon** above the window (Ruvu annotation layer, dark): `intent → skill · version · confidence`.
- **Bottom bar** below the window, two rows: the citation-chip legend (C5), then the skill primitives.
- **Skill primitives** — eight atomic operations: `query · retrieve · calculate · rank · explain ·
  dashboard · deck · email`. On each page the ones that thread used light up amber.

  *What they are and why they are on the slide.* These are the packaged atomic operations from BOM D2.1
  ("Atomic Artifact Generators") and they appear verbatim on **slide 19 of the proposal deck** as the
  SHARED PRIMITIVES row of the architecture — so the bar is not decoration, it is the architecture diagram's
  bottom layer redrawn at the point of use. Each of the four capability skills is a *composition* of these
  eight; none of them owns private machinery. Across all six pages the same eight light in different
  combinations and **nothing is ever added** — which is the "four skills, not twenty agents" argument of
  slide 22 made without a word of copy. If a fifth capability ever needed a ninth primitive, that is the
  signal that it is not a configuration of the existing platform but a new build, and the bar would show it.
- **Answer chips** on every agent response: source citations (view + query pattern ID), data-as-of stamp,
  package confidence, RBAC scope.

### Page 1 — one question, two personas (col-F M9)

Split screen, both halves showing the *identical* typed string:
`"How's SMB pipeline coverage looking for Q3?"`

**Left — Dana Whitfield, VP GTM Operations.** One number card (3.2x against 3.5x) and three sentences:

> SMB Q3 coverage is 3.2x against a 3.5x target — short by 0.3x, about $14M of pipeline. The gap is
> entirely in new-business; expansion coverage is on plan at 3.8x.

**Right — Marcus Oyelaran, Senior Analyst.** Same question, six-column table by stage:

| Stage | Deals | Value | Coverage | Δ 4wk | Drift |
|---|---|---|---|---|---|
| 1 · Qualify | 412 | $41.2M | 0.88x | +2.1% | — |
| 2 · Validate | 268 | $48.7M | 1.05x | −0.6% | — |
| 3 · Propose | 141 | $39.4M | 0.85x | −7.8% | ⚠ |
| 4 · Negotiate | 63 | $19.8M | 0.42x | −1.2% | — |

Drift flag expands: *Mean age 34.6 days vs trailing mean 28.4 — +6.2 days, outside 2σ.*

One routing ribbon spans **both** halves: `intent: pipeline.coverage → skill: pipeline_bookings v2.3.1 ·
confidence 0.94 · persona frame: exec | analyst`. Single skill, single ribbon, two renderings. The
audience should be able to see that it is one bot without being told.

Annotation, outside the chrome: *Same skill. Same governed query* `QL-PIPE-032`. *Same numbers —
$149.1M over $46.6M quota. Only the framing differs, and the framing is config, not a second agent.*

**How the persona is chosen** — the third column of the comparison band answers this directly, because a
reader who cannot see where the frame comes from will assume the model guessed it. The frame is read from
**Microsoft Entra ID group membership**, passed through with the caller's identity: `gtm-ops-leadership →
exec`, `revops-analysts → analyst`, `smb-renewals → csm`, `smb-field-sales → seller`. Never typed by the
user, never picked in a setting, never inferred from the question. The same Entra group already governs
the Unity Catalog grant, so scope and framing derive from one identity — an answer cannot be framed for a
role the caller does not hold. No group match falls back to the analyst frame, the least summarised
rendering, and flags the turn in the routing test set.

### Page 2 — Pipeline / Bookings (col-F M4)

Four turns.

**Turn 1 — system-initiated alert card** (not a user message; it appears in the flow):

> **Stalled deals · SMB** — 7 deals over $100K have sat in Stage 3 for more than 21 days, $2.1M in total.
> That is up from 4 last week. Largest: Meridian Design Co., $128K, stalled 27 days.
> `QL-PIPE-041 · data-as-of 11 Aug 06:00 PT`

**Turn 2 — Dana:** "How does net ARR look this quarter, and what's driving it?"

**Turn 3 — the agent declines to guess.** This is the most important block of copy in the whole set:

> Before I run this — "net ARR" maps to three governed definitions and they will not give you the same
> number:
>
> • **Net ARR (reported)** — reported currency, the figure in the QBR pack. **I'll use this unless you say otherwise.**
> • **Net ARR (constant currency)** — FX-normalised to FY26 plan rates. Owned by Finance.
> • **Net new ARR** — new logos only, excludes expansion and cross-sell.
>
> Running with *reported* now. `[Switch to constant currency]` `[Switch to net new]`

**Turn 4 — the cited answer:**

> **Q3 FY26 quarter-to-date · +$82.9M net ARR movement**, against +$91.4M at the same point last quarter — down 9.3%.
>
> | Motion | QTD | vs prior Q |
> |---|---|---|
> | New | +$52.4M | +3.1% |
> | Expansion | +$38.1M | −1.4% |
> | Cross-sell | +$19.7M | +8.2% |
> | Churn | −$27.3M | **−29.4%** |
>
> Churn is the whole gap. It is $6.2M worse than the same point last quarter, and 71% of that increase
> sits in SMB accounts renewing inside 60 days.
>
> **Scope:** SMB, CORP, EDU and X-RTM. **Channel is excluded** — L2 coverage is 41%, below the 95%
> threshold for agent use. Including it would understate net ARR by a margin I cannot size.
>
> `gtm_l3.arr_motion_decomp` `gtm_l2.fct_arr_daily` `QL-ARR-014` · data-as-of 11 Aug 06:00 PT ·
> confidence 0.91 · your grant: 4 of 5 RTMs

**Turn 5 — the artifact.** Collapsed card: *Draft leadership email — not sent.* Expanded, three
paragraphs with the same four figures and the same citations, and a header badge reading
**Suggestion · requires your send**. Buttons: *Open in Outlook*, *Edit*, *Discard*. No Send button
anywhere on the card.

Annotation: *Nothing is written back. The BRD forbids autonomous write-back, so the artifact stops at
a draft in the user's own client.*

### Page 3 — Retention (col-F M5)

**Turn 1 — Priya:** "Which SMB accounts are most at risk this quarter, and can you build me the QBR health slide?"

**Turn 2 — the agent splits the ask:**

> That's two jobs — the ranking, then the slide. I'll rank first so you can confirm the list before I
> render; the slide takes about 30 seconds and I'd rather not build the wrong one.

**Turn 3 — ranked table, with a *why* per row and a citation per why:**

| # | Account | ARR | Risk | Renews | Why |
|---|---|---|---|---|---|
| 1 | Halyard Print Group | $412K | 0.87 | 30 Sep | Active seats −34% / 90d · 2 escalations open >14d · economic buyer departed (Chorus, 29 Jul) |
| 2 | Foxglove Studios | $288K | 0.79 | 15 Oct | Seat utilisation 41% of 120 licensed · no exec sponsor contact in 74 days |
| 3 | Blue Harbor Media | $256K | 0.74 | 12 Sep | Invoice dispute open 22 days · Q2 NPS detractor |
| 4 | Arbor & Finch Creative | $198K | 0.68 | 1 Nov | Competitor named on 2 of last 3 Chorus calls · renewal owner unassigned 19 days |
| 5 | Tessellate Labs | $174K | 0.61 | 8 Oct | Usage flat 2 quarters · budget freeze mentioned (Chorus, 3 Aug) |

`$1.33M ARR at risk · QL-RISK-007 · gtm_l3.renewal_risk_score · confidence 0.88`

**Turn 4 — Priya confirms; the slide renders.** Thumbnail of `SMB_QBR_Health_Q3FY26.pptx`, 31 seconds,
*Open in PowerPoint*. Footer on the thumbnail: *every figure traceable to* `gtm_l3.renewal_risk_score`.

### Page 4 — Accounts & Briefing (col-F M6)

**Turn 1 — Tom:** "Prep me for tomorrow's call with Meridian Design Co."

**Turn 2 — the brief**, three labelled blocks (relationship / open pipeline / usage signal), then the
Chorus pull-quote rendered as a distinct quote block with speaker and timestamp:

> "We like the platform, but if we can't get the Firefly seats approved by end of quarter we'll have to
> look at what else is out there."
> — Rachel Ng, Creative Director · Chorus call 4 Aug 2026 · 00:14:22

Then the withholding, rendered in a bordered note rather than buried in prose:

> **Not showing: territory quota attainment.** The Anaplan snapshot is 9 days old against a 48-hour
> freshness window for financial facts. Showing it would look current and would not be.

Annotation: *This is the behaviour that earns trust. An agent that shows a stale number once is not
trusted again on any number.*

### Page 5 — Analyst Ops, the async path (col-F M7)

**Turn 1 — Marcus:** "Build the SMB Q3 QBR pack — coverage, ARR decomposition, top risks, and the drift flags."

**Turn 2 — acknowledgement at 1.2 s:**

> On it. Twelve slides, and I'll ping you here when it's ready — about 40 seconds. You can keep working.

**Turn 3 — progress card**, showing the four async stages ticking: 4 governed queries in parallel →
chart render → PPTX assembly → citation footer stamp.

**Turn 4 — notification card at 41 s:**

> **SMB_QBR_Q3FY26_v1.pptx** is ready — 12 slides. Every figure carries its source; the two drift flags
> are on slide 9.

Annotation panel, and this is the page's argument:

> **The 8-second bar and a 12-slide deck are both satisfied — because they are not the same operation.**
> Synchronous turn: intent classification, identity and policy, query bind — acknowledged in 1.2 s,
> inside the <8 s P95.
> Asynchronous: four governed queries, chart render, PPTX assembly, citation stamp — 41 s on
> **Azure Durable Functions**, outside the conversational SLA.
> Orchestration `dfo_5c19-8e02`.

Nothing else in this proposal reconciles those two numbers. This page does.

### Page 6 — one vague question, four jobs, four surfaces (closing page)

The question is deliberately the vaguest one in the business: **"How are we doing this quarter?"** No metric
named, no scope, no timeframe, no artifact requested. Intent classification cannot resolve it from the
words — **the caller's identity supplies all three.** That is the point of the page, and it is stated in the
routing ribbon: `intent: performance.status · unresolved on words alone` **+** `Entra ID group → persona
frame` **→** `skill selected per caller`.

Four columns, one per persona. Each carries: the job that person is actually doing, a headline figure, the
answer, and — most importantly — a **Not shown** block:

| Persona | Job | Headline | Skill | Not shown |
|---|---|---|---|---|
| Dana · exec | Decide where to spend leadership attention this week | **+$82.9M** net ARR QTD, down 9.3% | `pipeline_bookings` | Stage-level tables, account names, drift statistics — she does not act at that grain |
| Marcus · analyst | Find what moved, and whether it is real | **2 flags** stage-3 ageing outside 2σ | `analyst_ops` | A summarised headline — he gets the distribution, not the conclusion |
| Priya · csm | Protect the renewal book before quarter close | **$1.33M** at risk, 3 renew inside 60 days | `retention_risk` | CORP/EDU/X-RTM risk — not filtered for tidiness, her grant is SMB so those rows are unreadable |
| Tom · seller | Know which calls to make today | **3 accounts** need action this week | `accounts_briefing` | The RTM roll-up — company ARR is not his job this week |

**Why the omissions carry the argument.** Showing four different answers proves the system can vary output.
Showing what each answer *leaves out*, and why, proves it understands the job — and one of the four omissions
is not an editorial choice at all: Priya's missing RTMs are a Unity Catalog grant boundary, not a formatting
decision. Relevance and permission are doing different work on the same page, and the page says which is which.

Below the columns, a **one governed foundation** bar naming the four L3 views all four answers read, with
"nothing is recomputed or copied per persona".

Below that, the **experience layer** strip — where each answer lands: Dana → Teams then an Outlook draft;
Marcus → Teams then a PPTX pack rendered async; Priya → Teams then a QBR health slide; Tom → Teams, in-stride
next to the call reminder already in his feed.

Skill palette: **all 8 primitives lit.** Four personas exercise the entire palette and add nothing to it.

Closing line: *One question. One governed foundation. Four different jobs, each answered in the tool the
person already has open. Nobody was asked to pick a persona, learn a syntax, or open a dashboard — the scope,
the framing and the surface all follow from who is asking.*

---

# Mockup 5 · RTM / Domain Knowledge Hub

| | |
|---|---|
| Covers | col-F M8 |
| Deliverable | **D2.2** RTM / Domain Knowledge Hubs · both pages `data-d="D2.2"` |
| BRD | Ch2 §2.2 · citation transparency · confidence framing · freshness · portability · no ungoverned backdoor |
| Pages | 3 |
| Technique | Product-faithful Claude Project workspace in a dark Ruvu frame |
| Corrected | Checked against BRD §2.2 after the first build. A hub is a **portable route-to-market or domain knowledge hub and thought-partner workspace** serving five audiences — RTM owners, analysts, data engineers, RevOps, stakeholders — not an analyst tool. Four things were missing and are now built: the five audiences, the escalation path when the hub cannot answer, the template's five required parts, and more than one of the five thought-partner modes. |
| Fixture keys | `claude_hub` |

### Page 1 — the handoff

Top third: the M365 Copilot window from Mockup 4, with Marcus asking:

> "If we moved the 200–500 seat band from SMB into CORP coverage next fiscal, what breaks first?"

The front door declines, and says why:

> That isn't a query — it's scenario reasoning over plans and decisions, and no registered skill covers
> it. My best match scored 0.38. Rather than improvise an answer from governed views that weren't built
> for it, I'm handing you to the **SMB RTM Domain Hub**, which has the Jira epics, the decision records
> and the July RTM sync transcript wired in.

An arrow crosses the page into the Claude Project workspace below.

Boundary rule shown as an annotation, because it is a measurable thing and slide 23 commits to measuring it:

> `routing confidence < 0.55 against every registered skill` **AND** `intent class = scenario_exploration`
> → redirect to RTM hub. Redirect logged and scored on the boundary test set. Threshold: ≥90% correct in
> both directions.

### Page 2 — grounded scenario reasoning

Claude Project workspace, `SMB RTM — Domain Hub`, one of 12 live hubs.

Left rail — wired sources, each with type and last-updated:
`GTMX-1841` Jira epic · `GTMX-1902` Jira epic · `TR-2026-07-30-RTMSync` transcript ·
`DR-0042` decision record · `gtm_l2.dim_account` governed view *(read-only, RBAC inherited)*.

Main pane — the answer, every claim carrying an inline citation chip. One chip is shown **hovered**, with
its popover open, because col-F M8's demo focus is specifically the hover:

> **DR-0042 · Seat-band ownership boundary, FY26** · decision record · 11 Feb 2026
> "The boundary is fixed at 200 seats to prevent split credit across two quota models."

Four cited claims: the 1,340 accounts / $214M ARR count (governed view), the compensation break
(decision record), the unstaffed segmentation rebuild (Jira), the open renewal-ownership gap
(transcript, 00:22:41).

Then the confidence framing, verbatim — this is what a thought partner sounds like as opposed to an
answer engine:

> High confidence on the account and ARR counts — those come from a governed view. Medium on the
> compensation consequence — that reads from a decision record predating the FY27 plan. I have no source
> on what Finance would accept, so I am not going to model it.

Right rail, two badges:
- **Freshness** — oldest source `DR-0042`, 181 days, flagged.
- **Portable** — source maps and retrieval configs export as JSON/YAML. Nothing bound to
  Anthropic-proprietary features. The BRD's exportability requirement, shown rather than asserted.

`gtm_l2.dim_account` is labelled *read-only, RBAC inherited* wherever it appears, because the BRD's
sharpest concern about Claude Projects is that they become an ungoverned backdoor. The label answers it
on the screen where the concern lives.

---

# Mockup 6 · Observability Console, Skill Registry, Cost Guardrail

| | |
|---|---|
| Covers | col-F M10 |
| Deliverable | **D2.4** Observability & Cost Control (p1, p2) · **D2.5** Governance & Lifecycle Kit (p3) |
| BRD | Ch2 §2.3 · session/turn/tool-call logging · SIEM integration · per-query cost ceilings · zero unregistered agents |
| Pages | 3 |
| Technique | HTML/CSS console, dark; inline SVG for the trace waterfall |
| Fixture keys | `active_sessions_sample`, `canonical_request.latency_waterfall`, `cost_guardrail_event`, `skill_registry`, `skill_registry_summary` |

### Page 1 — sessions and the traced request

Top: active sessions table — five rows from `active_sessions_sample`. The last row reads
`blocked — cost ceiling` in `--red`, which sets up page 2. The first row is `sess_7d10-4b3e`, Dana's —
the session the audience has now been following since Mockup 1.

Bottom: `req_a4f2-9c81` as a horizontal trace waterfall, seven bars proportional to the seconds in
`latency_waterfall`, totalling 6.40 s. The SQL bar (4.71 s) dominates and is annotated
*RBAC row filter applied here · 3 rows withheld*.

Footer: `session · turn · tool call · citation · latency · token cost — one trace, piped to Azure Sentinel.
100% of sessions and tool calls logged.`

### Page 2 — the cost guardrail intercepts

Split screen: what the user sees, and what Sentinel receives.

**Left — the chat.** Marcus asks:

> "Show me daily ARR by account for every RTM for the last three years."

Response, `--amber` bordered, before any execution:

> That would scan about **4.2 TB** and cost roughly **$18.40**, against a **$2.00** per-query ceiling —
> so I stopped before running it. Three ways forward:
>
> 1. One RTM at a time — about **$0.40** each.
> 2. Monthly instead of daily — pre-aggregated at L4, about **$0.60**.
> 3. Queue it as an overnight batch for approval by your RevOps admin.

**Right — the Sentinel trace.** Alert `AGT-COST-0142`, severity Medium, table `AgentQueryTelemetry_CL`,
with the emitted field list rendered as a JSON block: `request_id`, `user_upn`, `skill`,
`estimated_cost_usd`, `ceiling_usd`, `action`, `scan_bytes`.

Annotation across the bottom:

> The block is the easy part. **The three priced alternatives are the design.** A guardrail that only
> says no teaches users to route around it — export to Excel, ask an analyst, build a shadow dashboard.
> A guardrail that offers a cheaper governed path keeps them inside it. That is what protects the
> Databricks bill at 200 TB, not the ceiling by itself.

### Page 3 — Skill Registry

| Skill | Ver | Status | RTM configs | 7d calls | Owner | Mean cost | Last eval |
|---|---|---|---|---|---|---|---|
| pipeline_bookings | 2.3.1 | ACTIVE | 5 | 1,284 | RevOps | $0.31 | run_2026-08-11 |
| retention_risk | 1.8.0 | ACTIVE | 4 | 612 | Customer Success | $0.28 | run_2026-08-11 |
| accounts_briefing | 2.0.4 | ACTIVE | 5 | 2,109 | Field Sales | $0.22 | run_2026-08-11 |
| analyst_ops | 1.4.2 | ACTIVE | 3 | 388 | RevOps Analytics | $0.71 | run_2026-08-11 |
| tron_pipeline_legacy | 0.9.0 | **DEPRECATED** | 1 | 31 | RevOps | $0.44 | — |

Footer band: **0 unregistered agents detected** · 4,424 invocations / 7d · cost per active user
$4.18 / month across 341 active users.

Two annotations:
- *Four skills. Seventeen RTM configurations. Not twenty agents.* — the column that proves slide 22.
- On the deprecated row: *`tron_pipeline_legacy` is superseded by `pipeline_bookings` 2.3.1. Retirement
  recommended for 30 Sep 2026. **The recommendation is ours; the decision is Adobe's RTM owners'.***
  That boundary is explicit in the BRD and the registry should show it rather than assume it.

---

# Page inventory — 17 pages

| Mockup | Pages | Status | Export filenames |
|---|---|---|---|
| 1 · Foundation Blueprint | 2 | **built** | `mockup-1-p1-stack`, `mockup-1-p2-trace` |
| 2 · Context Curation | 2 | spec'd | `mockup-2-p1-redaction`, `mockup-2-p2-conflict` |
| 3 · Evaluation Scorecard | 2 | spec'd | `mockup-3-p1-livebar`, `mockup-3-p2-traced` |
| 4 · Single Front Door | 6 | **built** | `mockup-4-p1-personas`, `-p2-pipeline`, `-p3-retention`, `-p4-accounts`, `-p5-async`, `-p6-experience` |
| 5 · Claude Domain Hub | 2 | spec'd | `mockup-5-p1-handoff`, `mockup-5-p2-grounded` |
| 6 · Observability | 3 | spec'd | `mockup-6-p1-trace`, `mockup-6-p2-guardrail`, `mockup-6-p3-registry` |

## Type floor for diagrams

Diagram type was raised roughly 1.5pt across Mockup 1 after a legibility review at slide scale: layer names
16.5px, layer detail and chips 11.5px, agent-box titles 15.5px, waterfall rows 12px. Anything read from
across a room sits at 11.5px or above; only metadata chips and column headers go lower, with a hard floor of
9.5px enforced by `render_mockups.py`.

---

# Open for Arun

1. **Account names** are invented — confirm none collides with a real Adobe customer.
2. **EDU fails the accuracy bar on purpose** in Mockup 3 (93.8%). It makes the harness credible and points
   back at Mockup 2's unresolved conflicts. Say the word if you would rather every row read PASS.
3. **Scorer naming** in Mockup 3: labelled generically on screen, DeepEval / Arize named only in the
   annotation layer, so the mockup does not pre-commit Adobe to a procurement.
4. **Metric-ambiguity copy** in Mockup 4 page 2, turn 3 is the single most-read block in the set. If any
   sentence there does not sound like your agent, change it now — it is quoted in the narrative and it
   sets the voice for every other conversation.
