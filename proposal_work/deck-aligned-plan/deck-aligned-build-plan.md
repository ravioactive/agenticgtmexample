# Deck-aligned build plan

**Chapter 1 and Chapter 2 resourcing, milestone by milestone, recomposed to match the structures printed in the proposal deck.**

Source deck: `Adobe_Ch12Proposal_Consolidated_v22_20260815.pptx`, 76 slides. Source effort model: `proposal_work/staffing/ledger.json`, 60 work packages, 226.3 person-weeks.

## What this document changes, and what it does not

Neither source is modified. The deck is untouched. `staffing-analysis.html` and the ledger it reads are untouched. This document is a third artifact that takes the ledger's work packages and re-composes them into milestones that map onto what the deck already tells Adobe.

The ledger organised its eight milestones around technical readiness — what each one makes possible. The deck organises Chapter 1 around four calendar phases and Chapter 2 around three pattern stages running in three work streams. Those two structures do not line up: measured against the deck as printed, only two of the ledger's eight milestones sat whole inside a single chapter. This document adopts the deck's structure and moves the packages to fit it.

Three consequences follow, and all three are recorded rather than absorbed. Some packages split across the new boundary (Appendix D). Some do not survive the deck's assumptions and are marked defunct (Appendix B). Some things the deck promises had no package at all, and those are newly created with a stated derivation (Appendix C).

## Notation

| Term | What it means |
|---|---|
| **A1–A4** | The four Chapter 1 milestones in this plan, one per phase column on slide 17. |
| **B0–B4** | The five Chapter 2 milestones in this plan, drawn from the pattern stages on slide 30 and the lane segments on slide 31. |
| **M0–M7** | The **original** ledger milestones in `staffing-analysis.html`. Referenced only in Appendix A, which traces where each one went. |
| **WP-1.2c** | A work package: one unit of work with an owner, an effort figure and a place in the dependency order. The number after WP is the deliverable it belongs to. |
| **WP-N1** | A work package created by this document because the deck promises something the ledger does not cover. Derivation in Appendix C. |
| **person-week** | One person working one five-day week, taken as 40 hours. This conversion is not an assumption: the deck's own $495,000 ÷ 1,800 hours = $275 exactly, matching its stated blended rate. |
| **RTM** | Route to market. Adobe has five: SMB, X-RTM, CORP, EDU and Channel. |
| **the live bar** | Adobe's four-part acceptance standard: at least 95% accuracy, under 8 seconds at the 95th percentile, at least 5 of 8 non-technical users succeeding unassisted, and zero access-control violations. Slide 34. |
| **pathfinder** | The one route taken end to end through acceptance first, so the rest are configuration rather than rebuilds. Slides 30 and 32. |
| **defunct** | An activity that does not survive the deck's stated assumptions. It is recorded with the reason, not deleted. |

Two roles are carried in the roster but never placed on the duration clock: security and governance, and platform engineering. Their effort is counted and their tasks are named; they are given unlimited capacity so they can never gate a package or set a finish date. Adobe-owned approval time is removed on the same principle, and slide 37 already states that position to Adobe: "Approval timing shifts pilots, never the build."

## The deck structures this plan aligns to

**Chapter 1, slide 17** prints four phase columns with inclusive week bounds. Slide 16 prints three stage gates against them.

| Phase on slide 17 | Weeks | Becomes |
|---|---|---|
| UNDERSTAND + BASELINE · weeks 1-4 | 1–4 | **A1 · Baseline established** |
| DESIGN + PRIORITIZE · weeks 4-8 | 4–8 | **A2 · Target state specified** |
| ENGINEER FOUNDATION · weeks 7-13 | 7–13 | **A3 · Foundation engineered** |
| VALIDATE + PREPARE BUILD · weeks 12-16 | 12–16 | **A4 · Foundation validated, Chapter 2 priced** |

Stage gates, slide 16: week 4 baseline and scope confirmed; week 12 foundation validated and implementation backlog confirmed; week 16 Chapter 2 scoped, staffed and priced on Chapter 1 evidence. These are Ruvu-controlled and are kept.

**Chapter 2, slide 30** prints three pattern stages; **slide 31** prints three work-stream lanes with build, pilot and scale segments; **slide 32** prints the four rollout waves.

| Deck structure | Becomes |
|---|---|
| Slide 31, lane 2.3 landing first — "2.3 lands first because the 2.1 pilots stand on its routing" | **B0 · Single entry point live** |
| Slide 30, stage 01 · BUILD THE PATTERN ONCE, M5–7 | **B1 · Agent layer built once** |
| Slide 30, stage 02 · PROVE IT IN THE PATHFINDER RTM, M7–8 | **B2 · Pathfinder route proven on the live bar** |
| Slide 33, stream 2.3 observability, guardrails, lifecycle and registry | **B3 · Governed operations** |
| Slide 30, stage 03 · CONFIGURE THE PATTERN PER RTM, M8+; slide 32 waves 02–04 | **B4 · Configured across all five routes** |

B1 is the milestone the deck argues hardest for and the ledger did not have. Slide 30 states the case it exists to win: four capabilities across five routes is "4 × 5 = 20 builds, 20 acceptance cycles" if built the wrong way. B1 is the pattern built one time, so that the other four routes are configuration. In the ledger those activities were scattered across three milestones with no single named state to reach.

## The nine milestones

### A1 · Baseline established

**Chapter 1 · weeks 1–4 · 4 weeks · 20.00 person-weeks · 800 hours · 7 packages**

Establish the factual baseline every verdict stands on.

*Where it comes from in the deck.* Slide 17, phase UNDERSTAND + BASELINE, weeks 1-4.

*Finished when.* Verdicts issued per component, per-RTM readiness baseline recorded, first versioned test sets exist.

| Package | What the work is | Person-weeks | Roles |
|---|---|---|---|
| **Evaluation harness engine** · WP-1.4a | The runner that executes a versioned test set against a capability and records accuracy, latency, cost and citations. | 4.00 | AIE 3.00, DVO 1.00 |
| **Current-state discovery** · WP-M2 | Walk L0–L5, the access-control model and cost governance with Adobe; collect the evidence the verdict matrix rests on. | 3.00 | DE 1.00, SA 1.50, SEC 0.50 |
| **Endorse-or-critique verdict matrix** · WP-1.1a | Evidence-based verdict on the L0–L5 architecture, access control and cost governance against industry practice. | 3.00 | DE 0.50, SA 2.00, SEC 0.50 |
| **Target-setting framework** · WP-1.5a | Framework and proposed numeric targets across the four value pillars, with stated reasoning per target. | 3.00 | AN 2.00, SA 1.00 |
| **Test-question generator and versioned sets** · WP-1.4b | Generation and version control of test sets per capability. | 3.00 | AIE 2.00, AN 1.00 |
| **Context-layer validation and benchmarking** · WP-1.2a | Endorse or critique the dictionary, KPI lineage, query library and the in-build context repository. | 2.50 | AN 1.00, SA 1.50 |
| **Baseline intake** · WP-1.5b | Collect Adobe baselines with named measurement owners — the precondition for any target. | 1.50 | AN 1.50 |

Seat allocation across the window: Enterprise AI Architect 1.50 FTE, Context Architect 0.25 FTE, Data Engineer 0.62 FTE, Eval Specialist 2.62 FTE.

### A2 · Target state specified

**Chapter 1 · weeks 4–8 · 5 weeks · 15.00 person-weeks · 600 hours · 5 packages**

Turn verdicts into a target state and a sequenced plan the owners approve.

*Where it comes from in the deck.* Slide 17, phase DESIGN + PRIORITIZE, weeks 4-8.

*Finished when.* Target-state diagram and data-model standards accepted; gap-closure plan sized per route; numeric targets proposed for approval.

| Package | What the work is | Person-weeks | Roles |
|---|---|---|---|
| **Target-state architecture blueprint** · WP-1.1b | Target-state diagram and data-model standards for core GTM entities, separating L2 foundation maturity from L3 consumption readiness. | 4.00 | DE 1.50, SA 2.50 |
| **Sensitive-information detection and redaction** · WP-1.3a | Detection and redaction applied before any draft context row is written, tuned with Adobe Privacy. | 4.00 | AIE 1.50, SEC 2.50 |
| **Context repository schema refinement** · WP-1.2b | Schema and status model for concepts, owners, freshness and agent-ready state. | 3.00 | AN 1.00, DE 2.00 |
| **L2 gap-closure plan and effort estimate** · WP-1.1c | The estimate the BRD asks the vendor to produce, per RTM, against the committed Layer 2 targets. | 2.00 | AN 0.50, DE 1.00, SA 0.50 |
| **Source-team onboarding** · WP-1.2f | Map each source team to a named reviewer and prioritise content with the owning function. | 2.00 | AN 1.50, CO 0.50 |

Seat allocation across the window: Program Lead 0.10 FTE, Enterprise AI Architect 0.60 FTE, Context Architect 1.30 FTE, Data Engineer 0.90 FTE, Eval Specialist 0.10 FTE.

### A3 · Foundation engineered

**Chapter 1 · weeks 7–13 · 7 weeks · 31.17 person-weeks · 1247 hours · 8 packages**

Build the context and readiness layer while Adobe data engineering closes Layer 2.

*Where it comes from in the deck.* Slide 17, phase ENGINEER FOUNDATION, weeks 7-13.

*Finished when.* Repository machinery live, filtering running upstream of any draft row, concepts reaching owner-approved state, harness reporting weekly.

| Package | What the work is | Person-weeks | Roles |
|---|---|---|---|
| **Concept curation to agent-ready** · WP-1.2e | Prepare, dedupe and route concepts until owner-approved agent-ready status is reached across all RTM scopes. | 10.67 | AN 10.67 |
| **Cross-functional ingestion connectors** · WP-1.2c | Connectors for RevOps, SOps, Product and Finance sources — SharePoint, wikis, transcripts, decision docs. | 6.00 | DE 6.00 |
| **Curation and review workflow** · WP-1.2d | Freshness tracking, staleness flagging, conflict detection across overlapping concepts, named-reviewer routing. | 4.00 | AIE 2.00, AN 1.00, DE 1.00 |
| **Accuracy, latency and cost scoring** · WP-1.4d | Scoring against the answer key, P95 latency measurement and per-query cost metering. | 2.50 | AIE 2.50 |
| **L3/L4 agent-ready views** · WP-1.1i | Rollups and pre-joined views shaped for agent retrieval rather than dashboard rendering. | 2.50 | DE 2.00, SA 0.50 |
| **Redaction test evidence and tuning** · WP-1.3d | Test corpus, false-positive and false-negative evidence, tuning rounds with Privacy. | 2.00 | AN 1.00, SEC 1.00 |
| **RBAC test suite** · WP-1.4e | Automated boundary tests proving zero unauthorised exposure across the test set. | 2.00 | DE 0.50, SEC 1.50 |
| **RBAC enforcement validation** · WP-1.3b (50% of it) | Prove Unity Catalog row/column security and Entra pass-through hold under agent access. | 1.50 | DE 0.50, SEC 1.00 |

Seat allocation across the window: Enterprise AI Architect 0.07 FTE, Context Architect 2.10 FTE, Data Engineer 1.50 FTE, Eval Specialist 0.79 FTE.

### A4 · Foundation validated, Chapter 2 priced

**Chapter 1 · weeks 12–16 · 5 weeks · 9.50 person-weeks · 380 hours · 5 packages**

Prove the foundation on the live bar and hand Chapter 2 a priced starting line.

*Where it comes from in the deck.* Slide 17, phase VALIDATE + PREPARE BUILD, weeks 12-16.

*Finished when.* Foundation re-tested per route against the bar; security evidence delivered; blueprint exported; Chapter 2 scope, staffing and price locked on evidence.

| Package | What the work is | Person-weeks | Roles |
|---|---|---|---|
| **Observed L3 AI-readiness plan** · WP-1.5c | L3 readiness assessed from the harness query logs produced in A3. Reduced from the ledger form, which assessed it from production agent logs — see Appendix B. | 3.00 | AN 0.50, DE 1.50, SA 1.00 |
| **Foundation blueprint export pack** · WP-N2 | Package the target-state architecture, data-model standards, context schema and harness configuration as an exportable set Adobe can operate without Ruvu. | 2.00 | DE 0.50, SA 1.50 |
| **Chapter 2 scope, staffing and price lock** · WP-N3 | Convert week-16 evidence into the Chapter 2 backlog, the staffing shape and the priced starting line. | 2.00 | AN 0.50, CO 0.50, SA 1.00 |
| **IT Security evidence package** · WP-1.3c (50% of it) | Audit logging, access evidence and the verification pack that supports the agent-publishing gate. | 1.50 | CO 0.25, SEC 1.25 |
| **Per-RTM foundation validation runs** · WP-N1 | Run the harness across all five routes to market against the foundation, without skills, and record accuracy, latency and cost per route. | 1.00 | AIE 0.50, AN 0.50 |

Seat allocation across the window: Program Lead 0.15 FTE, Enterprise AI Architect 0.70 FTE, Data Engineer 0.65 FTE, Eval Specialist 0.40 FTE.

### B0 · Single entry point live

**Chapter 2 · months 5–5.9 · 4 weeks · 13.50 person-weeks · 540 hours · 5 packages**

The front door lands first, because the capability pilots stand on its routing.

*Where it comes from in the deck.* Slide 31, lane 2.3 SINGLE ENTRY POINT, BUILD segment. Slide 31 note: "2.3 lands first because the 2.1 pilots stand on its routing."

*Finished when.* A question reaches governed data through Copilot on an endorsed MCP pattern, under the asking user's own identity, and is routed to the right destination.

| Package | What the work is | Person-weeks | Roles |
|---|---|---|---|
| **Databricks MCP connectors** · WP-2.3b | Managed MCP tooling connecting Copilot to the governed L2/L3 layers and the query library. | 4.00 | AIE 2.00, DE 2.00 |
| **Intent-routing orchestrator** · WP-2.3c | Intent taxonomy, classifier and routing layer behind one entry point. | 4.00 | AIE 4.00 |
| **Copilot PoC review and verdict** · WP-2.3a | Endorse or critique the PoC integration pattern, RBAC enforcement, governed retrieval and cost controls. | 2.00 | SA 1.00, SEC 1.00 |
| **Identity pass-through end to end** · WP-2.3e | The asking user's identity carried into the query so access control applies at the data, not the prompt. | 2.00 | DVO 0.50, SEC 1.50 |
| **RBAC enforcement validation** · WP-1.3b (50% of it) | Prove Unity Catalog row/column security and Entra pass-through hold under agent access. | 1.50 | DE 0.50, SEC 1.00 |

Seat allocation across the window: Enterprise AI Architect 0.26 FTE, Data Engineer 1.66 FTE, Agent / Wave Engineer 1.53 FTE.

### B1 · Agent layer built once

**Chapter 2 · months 5–7 · 8 weeks 3 days · 33.20 person-weeks · 1328 hours · 11 packages**

The pattern is built one time: four capability skills behind one entry point, the artifacts they produce, the surfaces users read, and the hub template — none of it rebuilt per route.

*Where it comes from in the deck.* Slide 30, stage "01 · BUILD THE PATTERN ONCE, M5-7". Slide 33, work stream 2.1: "Four capability skills, the routing taxonomy, and harness question banks as packaged Copilot skills"; work stream 2.2: "Standard hub template". Slide 30 states the argument this milestone exists to win: "4 x 5 = 20 builds, 20 acceptance cycles" is the trap, and building once is the answer.

*Finished when.* All four skills invocable through the orchestrator; artifact generators rendering dashboard, deck and email; hub template defined; answer keys authored and owner-approved.

| Package | What the work is | Person-weeks | Roles |
|---|---|---|---|
| **Analyst operations skill** · WP-2.1e | RTB review deck, QBR pack, drift and anomaly flags — including the asynchronous long-running path. | 4.00 | AIE 3.00, DVO 1.00 |
| **Artifact generators** · WP-2.1f | Reusable atomic operations that render Power BI views, PowerPoint decks and email drafts. | 3.50 | AIE 3.00, DVO 0.50 |
| **Answer-key authoring** · WP-1.4c | Defensible answer key per capability, proposed by us and approved by the RTM owner. | 3.20 | AN 3.20 |
| **Skill framework and scaffold** · WP-2.1a | The shared packaging, invocation contract and deployment path all four skills reuse. | 3.00 | AIE 2.00, DVO 1.00 |
| **Pipeline and bookings skill** · WP-2.1b | Coverage view, stalled-deal flags, forecast variance, leadership email draft. | 3.00 | AIE 3.00 |
| **Retention risk skill** · WP-2.1c | Risk-ranked account list, QBR health slide, outreach email draft. | 3.00 | AIE 3.00 |
| **Accounts and briefing skill** · WP-2.1d | Account briefing, call-prep notes, top-account list, risk flags. | 3.00 | AIE 3.00 |
| **Front-end surfaces and output templates** · WP-2.1g | Answer layouts, persona-framed presentation, refusal and withholding behaviour, output templates. LLM-generated by the AI engineer — no designer on the programme. | 3.00 | AIE 3.00 |
| **Hub template definition** · WP-2.2a | Required source types, owner model, approved data-access pattern, refresh cadence and usage guidance. | 3.00 | AN 1.50, SA 1.50 |
| **Persona-framing engine** · WP-2.3d | Same governed answer, framed for the persona that asked. | 2.50 | AIE 2.50 |
| **Hub and front-door handoff boundary** · WP-2.2b | Which questions belong in a specialist hub and which belong at the single entry point. | 2.00 | AIE 1.00, SA 1.00 |

Seat allocation across the window: Enterprise AI Architect 0.29 FTE, Context Architect 0.17 FTE, Eval Specialist 0.37 FTE, Agent / Wave Engineer 2.99 FTE.

### B2 · Pathfinder route proven on the live bar

**Chapter 2 · months 7–8 · 4 weeks 2 days · 14.50 person-weeks · 580 hours · 6 packages**

One route takes all four capabilities and one hub end to end through acceptance. Everything after this is configuration.

*Where it comes from in the deck.* Slide 30, stage "02 · PROVE IT IN THE PATHFINDER RTM, M7-8". Slide 32, WAVE 01 THE PATHFINDER: "All four capabilities and one hub, taken end to end through live-bar acceptance in a single route."

*Finished when.* The pathfinder route clears accuracy, latency, usability and access criteria on every capability; the eight-user panel has run; routing quality measured.

| Package | What the work is | Person-weeks | Roles |
|---|---|---|---|
| **Human evaluation protocol and rounds** · WP-1.4f | Protocol kit plus the facilitated rounds that test whether 5 of 8 non-technical users succeed unassisted. | 8.00 | AIE 4.00, AN 4.00 |
| **Routing-quality measurement** · WP-2.3g | Measure whether questions reach the right skill, and what happens when they do not. | 2.00 | AIE 1.50, AN 0.50 |
| **Hub exemplar builds** · WP-2.2c (50% of it) | Two hubs built to the template as working exemplars; Adobe replicates the rest. | 1.50 | AIE 0.50, AN 1.00 |
| **Per-RTM skill configuration** · WP-2.1h (20% of it) | Configure the four skills for each RTM rather than cloning agents — the anti-multiplication position. | 1.20 | AIE 0.72, AN 0.48 |
| **Hub readiness acceptance tests** · WP-2.2e (50% of it) | Representative questions from RTM owners, analysts, data engineers and RevOps, run against each hub. | 1.00 | AIE 0.25, AN 0.75 |
| **Skill certification against the live bar** · WP-2.1i (20% of it) | Run each skill-RTM pair through the harness until accuracy, latency, usability and access criteria all pass. | 0.80 | AIE 0.40, AN 0.40 |

Seat allocation across the window: Context Architect 0.34 FTE, Eval Specialist 2.72 FTE, Agent / Wave Engineer 0.28 FTE.

### B3 · Governed operations

**Chapter 2 · months 7.5–9 · 6 weeks 3 days · 23.80 person-weeks · 952 hours · 9 packages**

Every session traced, every claim checked against a source, cost bounded, and the security evidence Adobe needs in order to publish.

*Where it comes from in the deck.* Slide 33, work stream 2.3: "Observability into Sentinel: session, turn, tool call, citation, latency, and cost on one trace" and "RBAC and cost guardrails; skill lifecycle and anti-sprawl registry". Slide 31 lane 2.3 SCALE segment.

*Finished when.* Sentinel receiving telemetry; citation validation live; per-query cost ceiling enforced; registry and lifecycle policy in force; agent published through Adobe.

| Package | What the work is | Person-weeks | Roles |
|---|---|---|---|
| **Session and tool-call tracer** · WP-2.4a | Turn-by-turn session logging and tool execution tracing for every request. | 3.50 | AIE 2.50, DVO 1.00 |
| **Citation validation and hallucination detection** · WP-2.4b | Check that every claim resolves to a governed source before the answer is returned. | 3.00 | AIE 3.00 |
| **Azure Sentinel integration** · WP-2.4c | Agent telemetry into the enterprise SIEM in real time. | 3.00 | DVO 1.00, SEC 2.00 |
| **Cost guardrail enforcer** · WP-2.4d | Per-query cost ceiling, partition enforcement and the quarterly cost-per-active-user review. | 3.00 | AIE 1.50, DVO 1.50 |
| **Skill registry** · WP-2.5a | Invocation rules, version control and lifecycle state for every skill in the estate. | 3.00 | AIE 1.50, DVO 1.50 |
| **Agent packaging and publishing** · WP-2.3f | Copilot Studio packaging and the handoff through which Adobe publishes each release. | 2.50 | AIE 1.00, DVO 1.50 |
| **Lifecycle and deprecation policy** · WP-2.5b | How a skill is promoted, versioned, deprecated and removed, and who decides. | 2.30 | CO 0.30, SA 1.00, SEC 1.00 |
| **Cost telemetry from system tables** · WP-2.4e | Databricks System Tables wired into the cost view so the guardrail measures something real. | 2.00 | DE 1.50, DVO 0.50 |
| **IT Security evidence package** · WP-1.3c (50% of it) | Audit logging, access evidence and the verification pack that supports the agent-publishing gate. | 1.50 | CO 0.25, SEC 1.25 |

Seat allocation across the window: Program Lead 0.08 FTE, Enterprise AI Architect 0.31 FTE, Context Architect 0.46 FTE, Data Engineer 1.96 FTE, Agent / Wave Engineer 0.84 FTE.

### B4 · Configured across all five routes

**Chapter 2 · months 8–9 · 4 weeks 2 days · 15.50 person-weeks · 620 hours · 6 packages**

The remaining routes onboard in waves. Context, personas, routing weights and test deltas move; the pattern is never rewritten.

*Where it comes from in the deck.* Slide 30, stage "03 · CONFIGURE THE PATTERN PER RTM, M8+". Slide 32 waves 02, 03 and 04, with Channel sequenced last to its own Layer 2 readiness.

*Finished when.* All twenty remaining capability-route pairs pass the live bar; hubs live per route; portable blueprint handed over; consolidation roadmap accepted.

| Package | What the work is | Person-weeks | Roles |
|---|---|---|---|
| **Per-RTM skill configuration** · WP-2.1h (80% of it) | Configure the four skills for each RTM rather than cloning agents — the anti-multiplication position. | 4.80 | AIE 2.88, AN 1.92 |
| **Skill certification against the live bar** · WP-2.1i (80% of it) | Run each skill-RTM pair through the harness until accuracy, latency, usability and access criteria all pass. | 3.20 | AIE 1.60, AN 1.60 |
| **Agent consolidation roadmap** · WP-2.5c | Consolidation candidates across Tron agents and the 52 dashboards, sequenced against Adobe's deprecation gates. Adobe decides what retires. | 3.00 | AN 1.50, SA 1.50 |
| **Portable implementation blueprint** · WP-2.2d | Domain assets, source mappings, operating instructions, retrieval config, evaluation questions and ownership metadata separated from any vendor implementation. | 2.00 | SA 2.00 |
| **Hub exemplar builds** · WP-2.2c (50% of it) | Two hubs built to the template as working exemplars; Adobe replicates the rest. | 1.50 | AIE 0.50, AN 1.00 |
| **Hub readiness acceptance tests** · WP-2.2e (50% of it) | Representative questions from RTM owners, analysts, data engineers and RevOps, run against each hub. | 1.00 | AIE 0.25, AN 0.75 |

Seat allocation across the window: Enterprise AI Architect 0.81 FTE, Context Architect 1.02 FTE, Eval Specialist 0.97 FTE, Agent / Wave Engineer 0.78 FTE.

## Chapter 1 — resource count by seat and allocation

| Seat | Person-weeks | Hours | Mean FTE over the chapter | Deck states | Deviation |
|---|---|---|---|---|---|
| Program Lead | 4.00 | 160 | 0.25 | 160 | held as stated |
| Enterprise AI Architect | 13.00 | 520 | 0.81 | 192 | **+170.8%** |
| Context Architect | 22.17 | 887 | 1.39 | 544 | **+63.0%** |
| Data Engineer | 20.75 | 830 | 1.30 | 448 | **+85.3%** |
| Eval Specialist | 18.50 | 740 | 1.16 | 456 | **+62.3%** |
| **Total** | **78.42** | **3137** | **4.90** | **1,800** | **+74.3%** |

Program Lead is carried at the deck's stated 160 hours rather than derived. The ledger models no management, steering or commercial overhead — its delivery-coordination role is 2.3 person-weeks across the whole programme and is marked uncosted — so a derived figure would understate the seat rather than measure it.

Allocation by milestone, in FTE across each milestone's own window:

| Seat | A1 | A2 | A3 | A4 |
|---|---|---|---|---|
| Program Lead | — | 0.10 | — | 0.15 |
| Enterprise AI Architect | 1.50 | 0.60 | 0.07 | 0.70 |
| Context Architect | 0.25 | 1.30 | 2.10 | — |
| Data Engineer | 0.62 | 0.90 | 1.50 | 0.65 |
| Eval Specialist | 2.62 | 0.10 | 0.79 | 0.40 |

## Chapter 2 — resource count by seat and allocation

| Seat | Person-weeks | Hours | Mean FTE over the chapter | Deck states | Deviation |
|---|---|---|---|---|---|
| Program Lead | 4.25 | 170 | 0.24 | 170 | held as stated |
| Enterprise AI Architect | 9.00 | 360 | 0.52 | 210 | **+71.4%** |
| Context Architect | 10.40 | 416 | 0.60 | 590 | **-29.5%** |
| Data Engineer | 19.25 | 770 | 1.11 | 490 | **+57.1%** |
| Eval Specialist | 19.20 | 768 | 1.10 | 550 | **+39.6%** |
| Agent / Wave Engineer | 42.10 | 1684 | 2.42 | 690 | **+144.1%** |
| **Total** | **104.20** | **4168** | **6.00** | **2,700** | **+54.4%** |

Program Lead is carried at the deck's stated 170 hours rather than derived. The ledger models no management, steering or commercial overhead — its delivery-coordination role is 2.3 person-weeks across the whole programme and is marked uncosted — so a derived figure would understate the seat rather than measure it.

Allocation by milestone, in FTE across each milestone's own window:

| Seat | B0 | B1 | B2 | B3 | B4 |
|---|---|---|---|---|---|
| Program Lead | — | — | — | 0.08 | — |
| Enterprise AI Architect | 0.26 | 0.29 | — | 0.31 | 0.81 |
| Context Architect | — | 0.17 | 0.34 | 0.46 | 1.02 |
| Data Engineer | 1.66 | — | — | 1.96 | — |
| Eval Specialist | — | 0.37 | 2.72 | — | 0.97 |
| Agent / Wave Engineer | 1.53 | 2.99 | 0.28 | 0.84 | 0.78 |

## Deviation register

Every number the deck states as a limit or a direction, with this plan beside it. The deck is the baseline; a positive deviation means this plan needs more than the deck sells.

### Effort and price

| Anchor | Where the deck states it | Deck | This plan | Deviation |
|---|---|---|---|---|
| Chapter 1 hours | slides 40, 42 | 1,800 | 3,137 | **+74.3%** |
| Chapter 2 hours, committed | slides 41, 42 | 2,700 | 4,168 | **+54.4%** |
| Chapter 2 hours, full tail | slide 42 | 3,450 | 4,168 | **+20.8%** |
| Programme hours, committed | slide 42 | 4,500 | 7,305 | **+62.3%** |
| Programme hours, full tail | slide 42 | 5,250 | 7,305 | **+39.1%** |
| Chapter 1 price at $275 | slides 39, 42 | $495,000 | $862,620 | **+74.3%** |
| Chapter 2 price at $275 | slides 41, 42 | $750,000 – $950,000 | $1,146,200 | **+52.8%** to **+20.7%** |
| Programme all-in | slide 42 | $1.245M – $1.445M | $2.009M | **+61.4%** to **+39.0%** |

The blended rate is one number for every seat, so the price deviation and the hour deviation are the same percentage. One precision note: the deck's stated hours and stated prices do not quite reconcile — $750,000 ÷ $275 is 2,727 hours against the "~2,700" printed — so the price-derived figure runs about 1.7 points below the hours-derived one. Hours are used as the anchor throughout.

### Per seat

| Seat | Ch1 deck | Ch1 plan | Deviation | Ch2 deck | Ch2 plan | Deviation |
|---|---|---|---|---|---|---|
| Program Lead | 160 | 160 | held | 170 | 170 | held |
| Enterprise AI Architect | 192 | 520 | **+170.8%** | 210 | 360 | **+71.4%** |
| Context Architect | 544 | 887 | **+63.0%** | 590 | 416 | **-29.5%** |
| Data Engineer | 448 | 830 | **+85.3%** | 490 | 770 | **+57.1%** |
| Eval Specialist | 456 | 740 | **+62.3%** | 550 | 768 | **+39.6%** |
| Agent / Wave Engineer | — | — | — | 690 | 1684 | **+144.1%** |

### Time and capacity

| Anchor | Where the deck states it | Deck | This plan | Deviation |
|---|---|---|---|---|
| Chapter 1 elapsed | slides 11, 16, 17, 40, 42 | 16 weeks | held to 16 weeks | 0% by construction |
| Chapter 1 mean crew | derived: 1,800 h ÷ 16 wk ÷ 40 | 2.81 FTE | 4.90 FTE | **+74.3%** |
| Chapter 2 elapsed, as drawn | slide 31, months 5–9 | 17 weeks 2 days | held | 0% by construction |
| Chapter 2 elapsed, as stated | slides 41, 42, "four to seven months" | 17 weeks 2 days to 30 weeks 2 days | 17 weeks 2 days | inside the stated band |
| Chapter 2 mean crew, four-month case | derived: 2,700 h ÷ 4 months | 3.88 FTE | 6.00 FTE | **+54.4%** |
| Chapter 2 mean crew, seven-month case | derived: 3,450 h ÷ 7 months | 2.84 FTE | 3.43 FTE | **+20.8%** |
| Named seats, Chapter 1 | slide 40 | 5 | 5 | 0% |
| Named seats, Chapter 2 | slides 41, 51 | 6, or 7 at the upper range | 6 | 0% |

Chapter 2 is reported against both window readings because the deck carries two. Slide 31 draws months 5-9; slides 41 and 42 say "four to seven months". This plan covers all five routes to market, which is the deck's own full-tail scope, so the seven-month case is the like-for-like comparison and the four-month case is the harder one.

**The deviation is in allocation, not headcount.** Both chapters hold the deck's elapsed time and the deck's seat roster. What moves is the percentage each seat is booked at. That is a materially cheaper correction than adding named people, and it is the single most useful thing in this register.

### Peak concurrent crew

- **Chapter 1** — peak 8.00 FTE, mean 4.90 FTE. Peak-to-mean ratio 1.63, so the crew is not flat across the chapter and a single stated allocation per seat will misprice at least one phase.
- **Chapter 2** — peak 7.27 FTE, mean 6.00 FTE. Peak-to-mean ratio 1.21, so the crew is not flat across the chapter and a single stated allocation per seat will misprice at least one phase.

## Appendix A · Recomposition ledger

Where every original ledger milestone went. Read this to trace any figure in `staffing-analysis.html` into this plan.

| Original milestone | Original effort | Now sits in | Person-weeks moved |
|---|---|---|---|
| **M0** · Access granted and the estate understood | 3.00 | A1 3.00 | 3.00 |
| **M1** · Architecture endorsed and target state specified | 13.50 | A1 5.50, A2 6.00, B0 2.00 | 13.50 |
| **M2** · One governed answer, end to end | 18.00 | A3 4.00, B0 11.50, B1 2.50 | 18.00 |
| **M3** · The acceptance test exists and can be run | 16.20 | A1 8.50, A3 4.50, B1 3.20 | 16.20 |
| **M4** · Context layer agent-ready | 31.67 | A2 9.00, A3 22.67 | 31.67 |
| **M5** · Capabilities packaged | 30.50 | B1 22.50, B2 8.00 | 30.50 |
| **M6** · Governed operations | 27.30 | A4 1.50, B2 2.00, B3 23.80 | 27.30 |
| **M7** · Every capability certified on every route to market | 31.00 | A1 3.00, A4 3.00, B1 5.00, B2 4.50, B4 15.50 | 31.00 |

| Original milestone | Effort not carried forward | Why |
|---|---|---|
| M0 · Access granted and the estate understood | 3.20 | both mobilisation packages are defunct — Appendix B |
| M7 · Every capability certified on every route to market | 51.94 | Layer 2 build-out and validation, owned by Adobe data engineering — Appendix E |

Package-level trace, every package that moved to a milestone other than the obvious one:

| Package | Was in | Now in | Person-weeks |
|---|---|---|---|
| Endorse-or-critique verdict matrix · WP-1.1a | M1 | **A1** | 3.00 |
| Target-state architecture blueprint · WP-1.1b | M1 | **A2** | 4.00 |
| L2 gap-closure plan and effort estimate · WP-1.1c | M1 | **A2** | 2.00 |
| L3/L4 agent-ready views · WP-1.1i | M2 | **A3** | 2.50 |
| Context-layer validation and benchmarking · WP-1.2a | M1 | **A1** | 2.50 |
| Context repository schema refinement · WP-1.2b | M4 | **A2** | 3.00 |
| Cross-functional ingestion connectors · WP-1.2c | M4 | **A3** | 6.00 |
| Curation and review workflow · WP-1.2d | M4 | **A3** | 4.00 |
| Concept curation to agent-ready · WP-1.2e | M4 | **A3** | 10.67 |
| Source-team onboarding · WP-1.2f | M4 | **A2** | 2.00 |
| Sensitive-information detection and redaction · WP-1.3a | M4 | **A2** | 4.00 |
| RBAC enforcement validation · WP-1.3b | M2 | **A3** | 1.50 |
| RBAC enforcement validation · WP-1.3b | M2 | **B0** | 1.50 |
| IT Security evidence package · WP-1.3c | M6 | **A4** | 1.50 |
| IT Security evidence package · WP-1.3c | M6 | **B3** | 1.50 |
| Redaction test evidence and tuning · WP-1.3d | M4 | **A3** | 2.00 |
| Evaluation harness engine · WP-1.4a | M3 | **A1** | 4.00 |
| Test-question generator and versioned sets · WP-1.4b | M3 | **A1** | 3.00 |
| Answer-key authoring · WP-1.4c | M3 | **B1** | 3.20 |
| Accuracy, latency and cost scoring · WP-1.4d | M3 | **A3** | 2.50 |
| RBAC test suite · WP-1.4e | M3 | **A3** | 2.00 |
| Human evaluation protocol and rounds · WP-1.4f | M5 | **B2** | 8.00 |
| Target-setting framework · WP-1.5a | M7 | **A1** | 3.00 |
| Baseline intake · WP-1.5b | M3 | **A1** | 1.50 |
| Observed L3 AI-readiness plan · WP-1.5c | M7 | **A4** | 3.00 |
| Skill framework and scaffold · WP-2.1a | M5 | **B1** | 3.00 |
| Pipeline and bookings skill · WP-2.1b | M5 | **B1** | 3.00 |
| Retention risk skill · WP-2.1c | M5 | **B1** | 3.00 |
| Accounts and briefing skill · WP-2.1d | M5 | **B1** | 3.00 |
| Analyst operations skill · WP-2.1e | M5 | **B1** | 4.00 |
| Artifact generators · WP-2.1f | M5 | **B1** | 3.50 |
| Front-end surfaces and output templates · WP-2.1g | M5 | **B1** | 3.00 |
| Per-RTM skill configuration · WP-2.1h | M7 | **B2** | 1.20 |
| Per-RTM skill configuration · WP-2.1h | M7 | **B4** | 4.80 |
| Skill certification against the live bar · WP-2.1i | M7 | **B2** | 0.80 |
| Skill certification against the live bar · WP-2.1i | M7 | **B4** | 3.20 |
| Hub template definition · WP-2.2a | M7 | **B1** | 3.00 |
| Hub and front-door handoff boundary · WP-2.2b | M7 | **B1** | 2.00 |
| Hub exemplar builds · WP-2.2c | M7 | **B2** | 1.50 |
| Hub exemplar builds · WP-2.2c | M7 | **B4** | 1.50 |
| Portable implementation blueprint · WP-2.2d | M7 | **B4** | 2.00 |
| Hub readiness acceptance tests · WP-2.2e | M7 | **B2** | 1.00 |
| Hub readiness acceptance tests · WP-2.2e | M7 | **B4** | 1.00 |
| Copilot PoC review and verdict · WP-2.3a | M1 | **B0** | 2.00 |
| Databricks MCP connectors · WP-2.3b | M2 | **B0** | 4.00 |
| Intent-routing orchestrator · WP-2.3c | M2 | **B0** | 4.00 |
| Persona-framing engine · WP-2.3d | M2 | **B1** | 2.50 |
| Identity pass-through end to end · WP-2.3e | M2 | **B0** | 2.00 |
| Agent packaging and publishing · WP-2.3f | M6 | **B3** | 2.50 |
| Routing-quality measurement · WP-2.3g | M6 | **B2** | 2.00 |
| Session and tool-call tracer · WP-2.4a | M6 | **B3** | 3.50 |
| Citation validation and hallucination detection · WP-2.4b | M6 | **B3** | 3.00 |
| Azure Sentinel integration · WP-2.4c | M6 | **B3** | 3.00 |
| Cost guardrail enforcer · WP-2.4d | M6 | **B3** | 3.00 |
| Cost telemetry from system tables · WP-2.4e | M6 | **B3** | 2.00 |
| Skill registry · WP-2.5a | M6 | **B3** | 3.00 |
| Lifecycle and deprecation policy · WP-2.5b | M6 | **B3** | 2.30 |
| Agent consolidation roadmap · WP-2.5c | M7 | **B4** | 3.00 |
| Current-state discovery · WP-M2 | M0 | **A1** | 3.00 |

## Appendix B · Defunct register

Activities the ledger carries that do not survive the deck's stated assumptions. They are not deleted. Each one is a decision to be carried into the next deck revision — either the activity comes back, or the slide that made it defunct is the slide that has to defend itself.

### Environment and access provisioning · WP-M1 — DEFUNCT

**2.00 person-weeks, originally M0.** Roles: DVO 1.5, SEC 0.5.

Slide 37: "Access lands in week one. Databricks read access, a Copilot tenant, and a Claude org. The clock starts when access does." Slide 40 lists it under WHAT WE ASK OF ADOBE. Under the deck's assumption this is an Adobe obligation with no Ruvu line, so the package does not survive.

*Carry-forward.* If Adobe does not provision in week one, this package returns and the whole chain behind it slips day for day — it heads the ledger critical path.

### Governance and gate calendar · WP-M3 — DEFUNCT

**1.20 person-weeks, originally M0.** Roles: CO 1.0, SA 0.2.

Slide 40 gives the Program Lead "delivery, the gates, escalation, commercial ownership", and slide 16 prints the three stage gates as a fixed structure. The work survives; the separate package does not, because its effort is inside the Program Lead allocation the deck already states.

*Carry-forward.* The Program Lead allocation on slide 40 must be large enough to absorb it. At 160 hours across sixteen weeks that seat is booked at 0.25 FTE, which is thin for steering cadence, an owner map per work stream and a gate submission calendar.

### Reduced, not defunct

**Observed L3 AI-readiness plan · WP-1.5c** — 3.00 person-weeks, originally M7, now in A4. Slide 17 phase 4 promises a plan "estimated from observed agent usage", and the ledger notes the BRD defers L3 readiness "until agents are running". No agent runs in Chapter 1, so the activity as the deck words it cannot be performed. It survives in reduced form: readiness assessed from the harness query logs generated during weeks 7-16, not from production agent logs. The wording on the slide should change to match, or the deliverable should move to Chapter 2.

*What it now waits on.* Dropped: Session and tool-call tracer (WP-2.4a), Skill certification against the live bar (WP-2.1i). Added: Accuracy, latency and cost scoring (WP-1.4d). The reduced form assesses L3 readiness from the harness query logs produced in A3, not from production agent telemetry. The session tracer and skill certification it originally waited on are Chapter 2 packages, and waiting on them was the second of the deck's two backward dependencies. The reduced package waits on accuracy, latency and cost scoring instead.

## Appendix C · Packages created by this plan

The deck promises three things in Chapter 1 that no ledger package covers. Rather than map them onto packages that do not fit, they are created here, each with a rate or a parity taken from an existing package so nothing is invented from nothing.

### Per-RTM foundation validation runs · WP-N1

**1.00 person-weeks · A4 · roles AIE 0.5, AN 0.5**

*The work.* Run the harness across all five routes to market against the foundation, without skills, and record accuracy, latency and cost per route.

*Why it is needed.* Slide 17 phase 4 promises "Representative workloads re-tested per RTM against the live bar". No ledger package covers this: WP-2.1i certifies skill-RTM pairs, and no skill exists in Chapter 1.

*How the estimate was derived.* Derived from WP-2.1i, which certifies 20 skill-RTM pairs for 4.0 person-weeks, a rate of 0.2 per pair. Five route foundations at that rate gives 1.0 person-week.

### Foundation blueprint export pack · WP-N2

**2.00 person-weeks · A4 · roles SA 1.5, DE 0.5**

*The work.* Package the target-state architecture, data-model standards, context schema and harness configuration as an exportable set Adobe can operate without Ruvu.

*Why it is needed.* Slide 17 phase 4 promises an "Exportable blueprint pack". The ledger's WP-2.2d is the portable blueprint for knowledge hubs, which do not exist in Chapter 1.

*How the estimate was derived.* Parity with WP-2.2d, the portable implementation blueprint, at 2.0 person-weeks for comparable scope.

### Chapter 2 scope, staffing and price lock · WP-N3

**2.00 person-weeks · A4 · roles SA 1.0, AN 0.5, CO 0.5**

*The work.* Convert week-16 evidence into the Chapter 2 backlog, the staffing shape and the priced starting line.

*Why it is needed.* Slide 17 phase 4 activity "Chapter 2 backlog, staffing, and targets locked on evidence" and deliverable "Chapter 2 scope, staffing, and price". This is the commercial hinge of the whole proposal and the ledger has no package for it at all.

*How the estimate was derived.* Parity with WP-1.1c, the L2 gap-closure plan and effort estimate, at 2.0 person-weeks — the closest analogue, being an estimate produced for Adobe to accept.

## Appendix D · Packages split across the new boundary

Six packages sit on both sides of a milestone boundary the deck draws but the ledger did not. Two of these splits exist specifically to remove a dependency inversion that the deck as printed contains — see Appendix F.

| Package | Split | Why |
|---|---|---|
| **RBAC enforcement validation** · WP-1.3b · 3.00 pw | A3 50%, B0 50% | Slide 37 puts row and column security on L2 and L3 objects inside Chapter 1 — "If it lives only in Power BI today, that gap is named at the week-four" gate. But the ledger package validates RBAC "under agent access", and no agent runs in Chapter 1. Split: half validates enforcement on the governed query path in Chapter 1, half re-validates under agent access once the front door exists. |
| **IT Security evidence package** · WP-1.3c · 3.00 pw | A4 50%, B3 50% | Slide 17 phase 4 promises the evidence pack in Chapter 1, but it depended on RBAC validation that slide 33 schedules in Chapter 2 — a backward dependency in the deck as printed. Splitting it removes the inversion: Chapter 1 evidences the foundation, Chapter 2 evidences the agent layer for the publishing gate. |
| **Hub exemplar builds** · WP-2.2c · 3.00 pw | B2 50%, B4 50% | Slide 32 places one knowledge hub in wave one and the rest in later waves, so one exemplar is built in the pathfinder and one during scale. |
| **Hub readiness acceptance tests** · WP-2.2e · 2.00 pw | B2 50%, B4 50% | Follows the hub builds it tests. |
| **Per-RTM skill configuration** · WP-2.1h · 6.00 pw | B2 20%, B4 80% | Slide 32 grid: 5 of 25 capability-RTM cells sit in wave one, 20 in waves two to four. Split 1/5 to the pathfinder, 4/5 to scale. |
| **Skill certification against the live bar** · WP-2.1i · 4.00 pw | B2 20%, B4 80% | Same 5-of-25 wave split as the configuration it certifies. |

## Appendix E · Excluded from the estimate, recorded here

### Layer 2 build-out — Adobe data engineering owns it

Slide 16: "L2 remediation itself sits with Adobe data engineering." Slide 17 phase 3: "L2 closure sequencing and data-model standards handed to Adobe DE, who own the build." Ruvu keeps the sequencing (WP-1.1c); Adobe owns the build.

| Package | Person-weeks | Role |
|---|---|---|
| Layer 2 build-out, Channel · WP-1.1d | 18.72 | Data Engineer 18.72 |
| Layer 2 build-out, CORP · WP-1.1e | 5.12 | Data Engineer 5.12 |
| Layer 2 build-out, EDU · WP-1.1f | 5.12 | Data Engineer 5.12 |
| L2 final validation, SMB and X-RTM · WP-1.1g | 8.50 | Data Engineer 8.50 |
| Pipeline build and rework · WP-1.1h | 14.48 | Data Engineer 14.48 |
| **Total** | **51.94** | |

**This is a dependency, not a deletion.** Two of these packages — Layer 2 build-out for Channel and the pipeline build and rework behind it — sit on the ledger's critical path. Chapter 2's finish date is therefore gated by a chain Ruvu does not staff. Slide 32 acknowledges half of it: Channel is "sequenced to L2 readiness … last on purpose, not last by neglect." The other half, that the pipeline work gates everything and not only Channel, is not said anywhere.

### Adobe-owned approval time

Removed from the duration on the rule you set, and consistent with slide 37: "Approval timing shifts pilots, never the build."

| Gate | Owner | Weeks removed | What it gates |
|---|---|---|---|
| G1 | Adobe IT | 2 | environment and access provisioning |
| G2 | Adobe Privacy | 3 | the redaction policy, before any draft context row is written |
| G3 | Adobe IT Security | 3 | agent publishing |
| G4 | Adobe AI Council | 4 | session-data retention, before telemetry can be captured |
| G5 | RTM owners | 0 | definition approvals — throughput-bound, paced by reviewer capacity |
| G6 | Adobe CoE | 2 | baseline metrics provision |
| **Total** | | **14** | |

The reviewer-capacity floor inside G5 is removed as well. It is modelled in the ledger not as a delay but as a duration floor on concept curation — the largest single package in Chapter 1 — and it represents Adobe reviewer throughput, so by the same rule it comes out. This is the largest single lever on the Chapter 1 duration and is flagged rather than buried.

## Appendix F · Dependency check

The deck as printed contains two backward dependencies — Chapter 1 deliverables whose evidence base is built in Chapter 2. Both sit in slide 17's phase 4, the window that carries the week-16 repricing gate.

| Deck promise | Depends on | Which the deck schedules in | Resolved by |
|---|---|---|---|
| Slide 17 phase 4: "Security evidence package for IT Security: RBAC, logging, routing behavior" | RBAC enforcement validation, WP-1.3b | Slide 33, work stream 2.3, months 5–9 | Splitting WP-1.3b and WP-1.3c, Appendix D |
| Slide 17 phase 4: "Separate L3 AI-agent-readiness plan, estimated from observed agent usage" | Session and tool-call tracer, WP-2.4a | Slide 33, work stream 2.3, months 5–9 | Reducing WP-1.5c to harness query logs, Appendix B |

After recomposition, backward dependencies across the nine milestones: **0**.

---

*Generated from `model.py` and `build.py`. No figure in this document is typed into the prose; every one is computed from `staffing/ledger.json` and the deck anchors recorded in `model.py`. Correcting an input changes every sentence that depends on it.*
