Here is a systematic, six-part analysis for each platform function and topic area discussed in the **[Adobe GTM_Agentic_Insights_BRD_v0.4](https://docs.google.com/document/d/1pYl81UrtAPBbCixzQpFyJYAeWQQQJu8fOq6jhqk-oC8/edit?tab=t.0)** document.

---

## 1. Data Architecture (L0–L5 Medallion Lakehouse)

### 1. What exists and works today

* **Engine & Scale:** Built entirely on **Azure Databricks** (~200 TB storage, ~425 core production tables, ~12,000 columns, ~1,100 KPIs).
* **Medallion Layers:**
* **L0 (Sources):** Transactional systems (**Microsoft Dynamics, Chorus, Amazon Connect, Anaplan, VIPMP, A.com, Pivot**).
* **L1 (Raw):** EDA-managed ingested raw tables and event logs.
* **L2 (Processed/Modeled):** Cleansed ARR, pipeline, and account fact/dim tables. Maturity varies by Route-to-Market (RTM): SMB & X-RTM are ~95%; CORP & EDU are ~80%; Channel is at ~40%.
* **L3 (Business Logic):** Encodes calculation logic, RTM segmentation, and ARR/pipeline business definitions.
* **L4 (Aggregated):** Rollups and pre-joined views feeding BI and queries.
* **L5 (Consumption):** 52 **Microsoft Power BI** dashboards across 165 tabs.



### 2. What they ask to develop on it

* **L2 Gap Closure:** A gap-closure plan and staff augmentation to raise L2 readiness to 95% across all RTMs (CORP/EDU to 95% by Q4; Channel to 95% by Q1 2027).
* **Target-State Architecture:** Documented target-state architecture diagrams and entity standards for GTM data.
* **AI-Agent Readiness:** Adjustments to L3 and L5 to support downstream AI agent consumption alongside traditional BI.

### 3. How they ask to develop what from pt. 2

* Execute a phased, RTM-by-RTM rollout plan.
* Provide staff augmentation to perform the data engineering work required for L2 gap closure.
* Defer full L3 AI-agent readiness assessment until *after* initial agent usage generates real traceability and observability logs on query/retrieval patterns.

### 4. What they restrict me from doing on it

* **Strict prohibition against greenfield redesigns:** Rebuilding or migrating off Azure Databricks is explicitly **Out of Scope**.
* **No Direct L0 Queries:** Agents and dashboards are strictly forbidden from querying raw Layer 0 sources directly (must route through L2/L3).

### 5. Goals, metrics and acceptance criteria

* **L2 Target Maturity:** SMB/X-RTM (95%), CORP/EDU (95% by Q4), Channel (95% by Q1 2027).
* **Live Bar Performance:** P95 response latency of $<8\text{ seconds}$ on queries.
* **Access Control:** Zero RBAC violations across test query sets.

### 6. Assessment: Gaps, hidden issues & deep-dive areas

* **Critical Data Debt Bottleneck:** Channel RTM being at 40% maturity represents a massive data engineering drag. Agent capabilities for Channel sellers will either lag behind or run on unmodeled data.
* **Circular Dependency on L3 Readiness:** Deferring L3 AI-agent readiness until *after* agents are live creates a catch-22: agent responses will be poor if L3 isn't optimized for retrieval, but L3 won't be optimized until agents generate trace logs.
* **Deep-Dive Requirement:** Databricks serverless compute cost guardrails. High-frequency agent queries calling heavy aggregations over 200 TB can cause severe compute cost overruns if not constrained by aggressive caching and pre-materialized L4 views.

---

## 2. Context & Semantic Layer

### 1. What exists and works today

* **Governed 4-Component Metadata Layer (Databricks Tables):**
1. **Data Dictionary:** Live with ~28,000 definitions across hundreds of tables.
2. **KPI Lineage:** Live, tracing ~1,100 KPIs across 52 dashboards end-to-end.
3. **Query Library:** Live with >200 pre-approved, safe SQL query patterns.
4. **Business Context Repository:** In active build, seeded with 160 concepts from docs, wikis, and transcripts.


* **Curation Workflow:** An AI-assisted curation pipeline with a supplemental narrative operating guide for agents.

### 2. What they ask to develop on it

* Complete and harden the **Business Context Repository**.
* Build automated cross-functional ingestion connectors covering **SharePoint, wikis, document libraries, and meeting transcripts** (from RevOps, SOps, Product, and Finance).
* Implement automated sensitive-information filtering/redaction before draft context creation.
* Build freshness tracking, staleness flagging, conflict/duplicate definition detection, and human-in-the-loop (HITL) review routing per named owner.

### 3. How they ask to develop what from pt. 2

* Treat context metadata as production data managed in Databricks tables.
* Tune sensitive-data redaction algorithms in direct partnership with the Adobe Privacy team.
* Establish a multi-stage curation pipeline: Auto-extract $\rightarrow$ Redact/Filter $\rightarrow$ Draft Row $\rightarrow$ Named Owner Review $\rightarrow$ Marked "Agent-Ready."

### 4. What they restrict me from doing on it

* **No Definition Authoring:** The vendor is strictly forbidden from writing or altering business definitions/rules (owned exclusively by Adobe named RTM business owners).
* **No Policy Creation:** Defining privacy or redaction rules is owned by Adobe Privacy.
* **No Unreviewed Context:** Draft context rows cannot be exposed to agents without explicit named-owner approval.

### 5. Goals, metrics and acceptance criteria

* **Grounding Quality:** $\ge 95\%$ correct/defensible responses against the test-question set.
* **Governance Gating:** $100\%$ of candidate definitions routed through named reviewers before agent use.
* **Privacy Compliance:** Zero exposure of unauthorized or unredacted sensitive data.

### 6. Assessment: Gaps, hidden issues & deep-dive areas

* **Human Review Bottleneck:** Forcing every single ingested context row through named business owners will cause massive operational stagnation. Subject Matter Experts (SMEs) rarely prioritize reviewing metadata queues.
* **Query Library Rigidness:** Restricting agents to >200 pre-approved SQL patterns prevents hallucination but severely limits Copilot's ability to answer novel, multi-variable ad-hoc questions without continuous developer maintenance of the Query Library.
* **Deep-Dive Requirement:** Schema-drift synchronization. When underlying Databricks L2/L3 schemas change, how do the Data Dictionary and Query Library update without breaking active agent tool calls?

---

## 3. Business-Facing Copilot Capabilities

### 1. What exists and works today

* **Legacy Testing Ground (Tron):** An interim Adobe platform running 3 live production agents used to validate early workflows and question banks.
* **Reporting Estate:** 52 Power BI dashboards delivering static "what" metrics.
* **Target Scopes Defined:** Four primary use cases identified: **Pipeline/Bookings, Retention, Accounts, Analyst Ops**.

### 2. What they ask to develop on it

* Finalize and build reusable, packaged **Copilot Skills** (not one-off scripts) for:
* *Pipeline/Bookings:* Coverage views, stalled-deal flags, forecast variance, leadership email drafting.
* *Retention:* Risk-ranked account lists, QBR health slides, outreach email drafting.
* *Accounts:* Account briefings, call-prep notes, top-account lists.
* *Analyst Ops:* RTB review decks, QBR packs, drift/anomaly flags, weekly Jira updates.


* End-to-end demonstration in at least one RTM (generating dashboard, deck, and email) before broad rollout.

### 3. How they ask to develop what from pt. 2

* Package atomic operations (deck/dashboard/email generation) as modular Copilot skills that an orchestrator can invoke.
* Ground capabilities strictly in Chapter 1 Databricks data and semantic assets.
* Implement persona-framing logic (exec vs. seller vs. analyst) driven by the business context layer.

### 4. What they restrict me from doing on it

* **No Free-Form SQL:** Copilot agents are strictly forbidden from executing free-form SQL generation outside the pre-approved Query Library.
* **No Anti-Pattern Agent Sprawl:** Building standalone, one-off, or siloed agents outside the single entry point is banned.

### 5. Goals, metrics and acceptance criteria

* **The "Live" Acceptance Bar (All 4 must be met):**
1. *Accuracy:* $\ge 95\%$ correct/defensible outputs against test sets.
2. *Latency:* $<8\text{ seconds}$ P95 response time.
3. *Usability:* $\ge 5 \text{ of } 8$ non-technical users complete defined tasks unassisted.
4. *Access Control:* Zero RBAC violations across test runs.



### 6. Assessment: Gaps, hidden issues & deep-dive areas

* **The 8-Second SLA vs. Complex Artifact Generation:** Generating a multi-slide QBR deck or dynamically creating a Power BI dashboard requires multi-step LLM reasoning, retrieval, and rendering. Achieving a P95 latency under 8 seconds for complex deck generation is technically unfeasible without asynchronous background processing.
* **Persona Drift:** Role-based response framing risks presenting contradictory metrics to an Exec versus an Analyst if logic layers aren't perfectly aligned.
* **Deep-Dive Requirement:** Detailed API extensibility bounds of Microsoft 365 Copilot (Declarative Copilots / Graph Connectors / Plugin latency) when rendering rich outputs like PowerPoint files or Jira tickets.

---

## 4. RTM / Domain Knowledge Hubs (Claude Projects)

### 1. What exists and works today

* **Active Production Footprint:** **12 Claude Projects are live today** for analytics, data science, and thought-partnership workflows.
* **Connectivity:** Already wired into Adobe’s core data and collaboration systems, demonstrating working specialist context hubs.

### 2. What they ask to develop on it

* Formalize and standardize Claude Projects into a repeatable RTM/Domain Knowledge Hub model.
* Integrate ongoing operational context: **Jira epics, sprint plans, roadmap updates, stakeholder decks, call summaries/transcripts, decision records**.
* Deliver an exportable, vendor-agnostic implementation blueprint so domain hubs can be migrated off Anthropic/Claude to another enterprise platform if necessary.

### 3. How they ask to develop what from pt. 2

* Establish a standardized Claude Project template (source maps, instructions, retrieval patterns, evaluation sets, governance controls).
* Connect hubs directly to governed Databricks data (no unmanaged file extracts).
* Build clear intent boundaries and handoff mechanisms between Claude Projects (specialist thought partner) and M365 Copilot (broad front door).

### 4. What they restrict me from doing on it

* **No Ungoverned Backdoor:** Cannot use Claude Projects as an unmanaged replacement for governed data access, RBAC, or Chapter 1 context controls.
* **No Platform Lock-in:** Architecture must remain portable rather than tightly coupled to Anthropic-proprietary features.
* **No Primary Front Door:** Cannot treat Claude Projects as the enterprise-wide delivery layer for general business users.

### 5. Goals, metrics and acceptance criteria

* Grounded thought-partner outputs (scenario exploration, tradeoff analysis) with 100% citation transparency, confidence framing, and freshness indicators.
* Zero RBAC leakage across project boundaries.
* Exportable blueprint enabling migration to another platform without loss of domain logic.

### 6. Assessment: Gaps, hidden issues & deep-dive areas

* **Dual-Platform Friction & Shadow AI:** Running 12 live Claude Projects alongside a new M365 Copilot front door creates user confusion. Power users will naturally favor Claude Projects for deep work, bypassing Copilot and undermining the single-entry-point strategy.
* **The "Portability" Fallacy:** System prompts, context window management, and retrieval behavior tuned for Claude 3.5 Sonnet do not port seamlessly to Azure OpenAI or Copilot Studio without significant prompt re-engineering.
* **Deep-Dive Requirement:** Automated sync pipelines between Databricks L2/L3 data tables and Claude Project context stores to avoid manual file re-uploads.

---

## 5. Delivery, Consumption & Orchestration (M365 Copilot Entry Point)

### 1. What exists and works today

* **Microsoft 365 Copilot PoC:** Currently underway and established as the preferred enterprise target platform.
* **Legacy Learnings:** Tron interim agent platform providing question bank and workflow telemetry.

### 2. What they ask to develop on it

* **Integration Pattern:** Best-practice Copilot-to-Databricks integration via Model Context Protocol (MCP) or approved tooling.
* **Intent Routing:** Single-entry-point routing taxonomy and orchestrator to invoke skills/sub-agents without creating sprawl.
* **Observability Architecture:** Session/turn logging, tool call tracking, citation quality, latency, token/cost tracking, hallucination detection, and SIEM integration.
* **Cost Guardrails:** Partition enforcement, per-query cost ceilings, and quarterly cost-per-active-user reviews.

### 3. How they ask to develop what from pt. 2

* Build MCP tool connections linking Copilot to L2/L3 Databricks layers and Query Library.
* Implement routing rules, fallback behaviors, and routing-quality test sets subject to Adobe IT Security approval.
* Establish logging layers compliant with AI Council and Privacy team requirements.

### 4. What they restrict me from doing on it

* **No Model/Licensing Involvement:** Vendor is strictly forbidden from participating in LLM selection, licensing, or commercial terms with Microsoft/Anthropic.
* **No Governance Approvals:** Vendor does NOT own IT Security approval or Privacy/AI Council chat data retention approvals.
* **No Retirement Decisions:** Vendor recommends agent consolidation candidates, but Adobe RTM owners make all final retirement decisions.

### 5. Goals, metrics and acceptance criteria

* Clearance of the **Live Bar Standard** ($\ge 95\%$ accuracy, $<8\text{s}$ P95 latency, $\ge 5/8$ usability, zero RBAC violations).
* Successful Adobe IT Security approval for agent publishing.
* Strict enforcement of per-query cost ceilings.

### 6. Assessment: Gaps, hidden issues & deep-dive areas

* **Security Gate Blockade:** M365 Copilot publishing is currently blocked pending IT Security review. If the proposed Databricks MCP connector or RBAC pass-through model fails security scrutiny, the entire enterprise front-door delivery timeline stalls.
* **Orchestration Misrouting:** Routing queries across 5 distinct RTMs with differing data maturities requires a highly sophisticated intent classifier. Misrouting an SMB query to an Enterprise skill will cause silent hallucination or drop accuracy below 95%.
* **Deep-Dive Requirement:** End-to-end network hop latency profiling: $\text{M365 Copilot} \rightarrow \text{MCP Gateway} \rightarrow \text{Databricks Serverless SQL Warehouse} \rightarrow \text{Response Rendering}$.

---

## 6. CXO & C&P GTM Unification Assessment

### 1. What exists and works today

* **C&P GTM Estate:** 52 Power BI dashboards, 165 tabs across 5 RTMs, supported by Databricks medallion architecture.
* **CXO Estate:** Operates as a separate, parallel data estate under the exact same executive leader, supporting B2B accounts.

### 2. What they ask to develop on it

* Cross-organizational platform and dashboard inventory across both CXO and C&P GTM.
* Redundancy and overlap analysis against C&P context and data layers.
* Target Operating Model (TOM) and shared governance framework.
* Prioritized rationalization and consolidation roadmap aligned with C&P’s dashboard deprecation gates.

### 3. How they ask to develop what from pt. 2

* Perform a "validate & endorse" assessment before proposing changes.
* Respect necessary operational differences—maintain "loose coupling" for RTMs (like EDU and Channel) whose operating models differ materially from Enterprise/CORP.

### 4. What they restrict me from doing on it

* **No Execution Scope:** Vendor is explicitly restricted from *executing* the unification under this BRD (scope is strictly an assessment, TOM design, and roadmap).
* **No Forced Uniformity:** Out of scope to force tight coupling on RTMs that require loose operational autonomy.

### 5. Goals, metrics and acceptance criteria

* Delivery of a validated unification roadmap and shared Target Operating Model.
* Contribution toward the overarching dashboard rationalization goal of reducing **52 dashboards down to 5 or fewer**.

### 6. Assessment: Gaps, hidden issues & deep-dive areas

* **Political & Organizational Friction:** CXO and C&P GTM have historically operated independently. Proposing shared data models or deprecating CXO dashboards will trigger territorial resistance among middle management.
* **Definition Collisions:** Account hierarchies, opportunity stages, and ARR calculations likely differ between CXO and C&P.
* **Deep-Dive Requirement:** Audit CXO metric definitions against C&P’s 28,000-definition Data Dictionary to catch schema and logic collisions early.

---

## 7. Modernizing Selling Strategy & Signal Requirements

### 1. What exists and works today

* Direct selling motions across **SDR, AE, SC, and CSM** roles using Dynamics CRM, Chorus, Amazon Connect, and Anaplan.
* Manual seller briefing, account research, and call-prep processes.

### 2. What they ask to develop on it

* **Section 4.1 (Strategy & Diagnostic):** Map current field selling motions, identify high-value agentic use cases, define agent-job absorption boundaries, set a North Star, and build a transformation roadmap.
* **Section 4.2 (Platform Signals):** Define platform data and signal requirements to feed directly into Chapters 1–3 as a first-class demand source alongside RevOps.

### 3. How they ask to develop what from pt. 2

* Conduct observational field diagnostics and interviews across SDR, AE, SC, and CSM roles.
* Prioritize high-impact seller signals (renewal risk, stalled deals, account briefs).
* Feed signal definitions directly into L2/L3 Databricks pipelines and semantic layers.

### 4. What they restrict me from doing on it

* **Section 4.1 is NOT a Build:** Vendor is strictly forbidden from treating 4.1 as a platform software build (it is purely strategy and diagnostic design).
* **No Disconnected Silos:** Seller signals must build upon the Chapter 1 governed Databricks foundation rather than creating isolated sales tools.

### 5. Goals, metrics and acceptance criteria

* Seller adoption rates for agent-generated account briefings, call-prep notes, and outreach drafts.
* Measurable reduction in seller time spent manually gathering account context.
* Final delivery of a field-validated strategy diagnostic and prioritized signal backlog.

### 6. Assessment: Gaps, hidden issues & deep-dive areas

* **Seller Resistance & Friction:** Sellers will ignore agent outputs if they are forced to leave their primary tools (Outlook, Teams, Dynamics). Signals must be delivered in-stride.
* **Alert Fatigue:** Automated renewal-risk or stalled-deal flags will be ignored if L3 threshold parameters are too sensitive, generating high false-positive noise.
* **Deep-Dive Requirement:** Real-time ingestion of conversational intelligence from **Chorus** and activity telemetry from **Dynamics CRM** into Databricks L2 to ensure account briefings reflect live, same-day deal dynamics.