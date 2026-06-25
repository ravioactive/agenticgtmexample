# Talk Track: Full Deck Walk (Slides 3–18)
## Running example: "Will the Northwind account renew?"
### Grounded in Adobe mid-market context · June 2026

**Slide map (new deck · Ruvu_Adobe_Deck_with_Phase1.pptx · Jun 25 2026)**

| Old # | New # | Section |
|-------|-------|---------|
| — | 3 | AI Brain overview |
| — | 4 | Why we're here / Phase 1 |
| — | 5 | HubSpot case study |
| — | 6 | Impact by role |
| — | 7 | Context Layer overview |
| 6 | 8 | The whole stack / 6 layers |
| 9 | 9 | Pre-processing pipeline |
| 7 | 10 | Inside the Assembler |
| 8 | 11 | Six-step table |
| 10 | 12 | Context API + recipes |
| — | 13 | Loops, limits, artifact |
| 11 | 14 | Walkthrough (overview) |
| — | 15 | Annotated Assembler data flow |
| — | 16 | Northwind table (detailed) |
| — | 18 | FAQ |

---

## Session setup (say before touching slide 3)

> "Thanks for making time. We have about sixty minutes — the goal is not a product demo, it's alignment on a question: what is the highest-value thing we could do with your mid-market data, and is Ruvu the right partner to do it?
>
> We'll spend the first fifteen minutes on context — why we're here, what Ash's team shipped at HubSpot, what each role in the room gets out of this. Then we'll go into the architecture, which is the part worth understanding before anything gets designed. And we'll trace one real question — 'will the Northwind account renew?' — all the way through the system so you can see exactly what 'context layer' means in practice.
>
> We'll leave the last twenty minutes open for wherever the conversation goes."

---

## Slide 3 — The whole system: three layers, one motion

**Headline:** Adobe's data on the left. Agents on the right. Context Layer in the middle — built once, shared by everything.

### What to say

The diagram is the system in one picture. Three columns.

**Left: Mid-market data sources.** Dynamics CRM, Call Intelligence (Gong), Product Usage, Intent Signals, Decision Log. These are the systems you already have. This is not a proposal to replace them or add new ones — it's a proposal to connect them.

**Middle: The AI Brain / Context Layer.** This is what Ruvu builds. One shared layer, scoped to the mid-market motion, that reads from all five source systems and makes what they contain usable by agents. The key words are *shared* and *compounds*: every agent reads from the same layer, and every interaction makes the layer smarter.

**Right: Mid-market agents.** Signal Agent (ICP monitoring, intent prioritization), Prospecting Agent (outreach, sequences, meeting booking), Opportunity Prep Agent (research, proposal drafting, context briefs), CRM Hygiene Agent (post-call updates, stage movement, notes), Renewal Agent (health signals, risk flags, expansion triggers). These are the five agents the motion needs. None of them are useful without a context layer that gives them accurate, governed, sourced answers.

**The coordination layer at the bottom:** Governance, routing rules, handoff protocols, feedback loops, rep trust. This is what prevents agents from running into each other or producing conflicting answers. It's not visible to reps; it's what makes the system trustworthy.

> "The reason the context layer is the right starting point — before any agent gets designed — is that agents are only as smart as the data they reason on. A Renewal Agent running on stale or unsourced data is a Renewal Agent that confidently gives wrong answers at scale. The context layer is what makes the agents on the right safe to ship."

---

## Slide 4 — Why we're here: two pressures, Phase 1 scope

**Headline:** Two pressures on the mid-market motion. One proposal to fix both — starting with a current-state read before anything gets built.

### What to say

> "There are two pressures we keep hearing from mid-market GTM teams, and Adobe's motion is no exception."

**Pressure 1: Rep productivity.** AEs spend meaningful time on prep, CRM hygiene, and admin that doesn't require their judgment. SCs assemble technical context manually that could be automated. Reps source their own prospects when they could be selling. The question isn't whether AI can help — it's which part of the workflow it helps with first, and whether the output is trustworthy enough for a rep to act on.

**Pressure 2: Capacity.** The SDR motion can't book at the volume the pipeline needs without headcount. CSMs are stretched across too many accounts — for Adobe mid-market, that ratio limits how deeply anyone can cover the book. AEs have room to cover more ground, but the current model limits how much ground each rep can actually cover. An agentic motion adds capacity that compounds over time without adding headcount.

> "Today is about alignment, not a pitch. We want to agree on three things: what the scope of Phase 1 looks like for Adobe, who the right Adobe team is to partner with, and when we start. The proposal is a current-state assessment first — we read your data landscape before anything gets designed, so we're not guessing about where the signal actually is."

**What to emphasize if pressed on Phase 1 timing:** Phase 1 is observation, not construction. We're mapping what exists, what's governed, and where the highest-value context gaps are before a line of agent code gets written.

---

## Slide 5 — Case study: what Ash shipped at HubSpot

**Headline:** This isn't a prototype. These are production numbers from a motion Ash ran.

### What to say

> "Before we get into architecture, it helps to have a concrete picture of what this looks like when it's done. Ashfaq led the agentic GTM build at HubSpot. Here's what it produced."

Walk the four numbers:

- **82%** of inbound chats handled with zero human involvement — after iteration, not at launch. The first version was worse. The slope mattered more than the starting point.
- **10,000+** meetings booked per quarter by a Prospecting Agent running alongside human reps — not instead of them. The reps that worked with the agent outperformed those who didn't.
- **+13%** win rate in opportunities where AI was involved. That's not AI replacing judgment — it's AI giving reps better context so their judgment is sharper.
- **1,850%** growth in qualified leads from AI-generated answers, Q1 2025 to Q1 2026. That's a capacity number, not a quality number — volume the team couldn't have generated with headcount.

> "Three things Ash learned that are directly applicable here:"

**1. Data quality before agents.** Teams with the highest returns invested in data quality first. If the CRM is messy, agents are confidently wrong at scale. This is why Phase 1 starts with an assessment, not a build.

**2. Better prompts beat models.** Rewriting agent instructions to handle one task at a time delivered bigger performance jumps than upgrading the underlying model. Architecture beats vendor selection — which is also why the context layer matters more than which LLM sits on top of it.

**3. Measure slope, not launch.** Teams that shut agents down after thirty days gave up too early. The right question is not how good it was at launch — it's how fast it's improving. The learning loop we'll show you in the architecture is what makes the slope steep.

> "Call summaries and opportunity summarization are now table-stakes. The frontier has moved to the reasoning and orchestration layers above them — which is what we'll show you next."

---

## Slide 6 — Impact by role: what each persona gets

**Headline:** Three roles in the room today. Here's what changes for each of them.

### What to say

Read the room before deciding which persona to lead with. If there are AEs or CSMs present, start there. If it's a leadership or RevOps audience, lead with the Sales Leader frame.

**Account Executive:**
> "Every call starts already prepared. Usage trends, last Gong call, renewal date, open support tickets — all surfaced before they open their laptop. Post-call admin writes itself from the transcript. The shift is from assembling to selling: the prep work that used to take thirty minutes and four tabs happens in seconds, and the AE spends that time on the conversations only they can lead."

**Sales Leader:**
> "Pipeline reviews stop being status calls. You come in already knowing which accounts are at risk, which reps need coverage, where expansion plays are sitting untouched. The forecast reflects what the data actually shows — not what an AE said on a Friday call from memory. That's the difference between managing the pipeline and managing the forecast."

**Analyst & Insights:**
> "They move from reporting to analysis. Exec questions — softening segments, declining usage, what's driving renewal risk — get answered from one governed source. No two-day extraction cycles, no reconciliation between Finance's ARR and RevOps's ARR. They stop pulling data and start thinking about what it means."

**Framing line:**
> "Same data you have today. What changes is how fast it's accessible, how governed it is, and who can act on it without a data ticket."

---

## Slide 7 — The Context Layer in one minute

**Headline:** A shared layer between the tools that ask questions and the systems that hold the answers.

### What to say

This is the pivot from "why" to "what." Keep it tight — the architecture slides that follow will go deep.

> "The Context Layer is one thing: a shared layer that sits between the agents on the right and the data systems on the left. It's built once. Every agent and every analyst tool reads from the same place and gets the same governed answer.
>
> Three properties matter. First: one shared way in — a single Context API, same call, same governed answer for every agent. Second: governed and sourced — it resolves identity, applies access policy, retrieves facts, and ties every number to its source with a confidence score. Third: runs on data you already have — CRM, billing, usage, support, calls. No new systems, no data migration project. Your data never leaves your cloud.
>
> The reason this is the moat: agents are only as good as the context they get. Build the context layer well, and every agent that reads from it inherits that quality. Skip it, and you have five agents with five different answers about the same account."

---

## Setup line (say before touching slide 8)

> "Before I walk through the architecture, let me give you the scenario we're going to trace all the way through — because this is the use case that matters most for your mid-market motion right now.
>
> Eighty-five percent of your mid-market revenue is upsell and renewal. An AE has a renewal coming up on one of their accounts — let's call it Northwind — ninety days out. The question they need answered is: **will this account renew, and what do I do about it?**
>
> Right now, to answer that, the AE opens Dynamics for the contract date and ARR, switches to the product usage dashboard to check whether they've been active, opens Gong to find the last call, checks email to see when they were last touched, maybe pulls a QBR deck from SharePoint. Four or five tabs, thirty minutes of work, and half of what they find is out of date or in a different system with a slightly different number.
>
> What I'm going to show you is how the same question gets answered in seconds — with every fact sourced, every conflict resolved, and a confidence score the AE can actually act on. Keep Northwind in mind as we go through the architecture."

---

## Slide 8 — The whole stack, and where the Assembler sits

**Headline:** Six layers inside one deployment boundary. Adobe's data lands once; every agent and every report reads from the same place.

### What to say

The diagram shows six storage layers, all inside Adobe's own cloud. Start with where Adobe's data actually lands:

- **L1 · Semantic / Metrics catalog** — This is where the governed numbers live. Renewal date, ARR at risk, NRR, usage trend over the last 90 days. The renewal date Dynamics shows, the ARR the billing system holds, the usage signal the product data warehouse emits — they all resolve here into versioned, defined metrics. When we say "ARR" in this layer, it means one specific formula, owned by one team, with a version stamp. That matters because Finance, RevOps, and the field all use the word differently.

- **L2 · Knowledge graph** — The relationship layer. Account → contacts → billing owner → champion → renewal history. Who actually signs the check at Northwind. Whether the champion you've been calling is still in their role. The firmographic enrichment — headcount growth, product lines they own — sits here too.

- **L3 · Vector store** — The text layer. Gong transcript chunks, support ticket content, QBR notes, email threads. Not the full transcripts — the right passages, re-ranked at retrieval time based on what the question needs.

- **L4 · Documents** — Original artifacts on demand. The contract, the last QBR deck, a proposal. Retrieved by reference, not pre-loaded into every answer.

- **L5 · Episodic memory** — What worked before. Which renewal plays converted for accounts in this segment with this usage profile. Not generic best practices — Adobe's own track record, accumulated over time.

- **L6 · Session / User** — Current state. Who is asking, what their permissions are, what consent the account has given on how their data is used.

> "The six layers are built once. Every agent — the Renewal Agent, the Opportunity Prep Agent, the CRM Hygiene Agent — all read from the same layers. There is no per-agent copy of the data, no separate pull, no reconciliation. That is what the context layer means in practice: not a new system sitting next to the others, but the layer that connects the systems you already have and makes them readable by agents."

**The cross-cutting strip at the bottom:** access policy, lineage, tracing, audit, evaluation gates. These run across every call, every layer. They are what makes the answer trustworthy, not just fast.

---

## Slide 9 — From signal to context: how every request is parsed, resolved, and governed

### The four raw inputs to the Intent Parser

**1. The raw query string**
"Will Northwind renew?" — or whatever the agent or AE typed. This is the only unstructured input. Everything else is structured context that anchors and disambiguates it.

**2. The caller's session and role**
From the `session` block that arrives with every request: `caller_role: "ae"`, `caller_id: "user_ae_jsmith@adobe.com"`, and the AE's `user_prefs`. Role is load-bearing here: it directly informs `grain.motion`. An AE making this request → `sales_assisted`. A self-serve product user triggering an automated pulse → `self_serve`. Without the caller context, the Intent Parser can't reliably resolve motion, and motion determines which recipe branch the Binder resolves.

**3. The lifecycle event taxonomy**
The enumerated set of valid `lifecycle_event` values — `acquire`, `activate`, `convert`, `onboard`, `adopt`, `expand`, `renew`, `winback`, `referral` — drawn from the recipe schema and the JTBD catalog. This is the label set the classifier maps against. Without it, 3A is doing open-ended NLU; with it, it's a bounded multi-class classification, which is why confidence 0.94 is achievable and interpretable.

**4. The JTBD catalog + Workflow Catalog (config, not runtime data)**
These are the two config files the Recipe Binder reads from the left side of the diagram, but the Intent Parser reads a lightweight version of them too — specifically, the `jtbd_ref` associations and the `deliverable_hint` field mappings. When the query is "will Northwind renew?", the JTBD entry for `renew` names `jtbd_evaluate_renewal_risk` with desired outcomes tied to `renewal_date`, `arr_at_risk`, `usage_trend_90d`. That's how "renew" → `renewal_risk_brief` falls out: it's a catalog lookup, not a model inference on the deliverable name itself.

### The four components — walk the diagram left to right

**Intent Parser:**
> "Bounded classifier — not open-ended intent detection. It maps the query against nine lifecycle stages. The confidence score is well-calibrated because the label set is fixed. Low confidence doesn't produce an empty response — it triggers a safe fallback package and surfaces the uncertainty."

**Identity Resolver:**
> "Resolves 'Northwind' to one canonical account ID across CRM, MAP, and data warehouse. Exact match runs first: email domain, DUNS, tax ID. Probabilistic ML (Splink) handles the fuzzy cases. Every resolved ID carries the method used and a confidence score. That resolution confidence propagates forward — an ambiguous entity resolution pulls down the final package confidence."

**Governance Interceptor:**
> "Two passes. A coarse check on the raw query, then a fine-grained check after the account is resolved — so entitlements apply to the real account, not just the question. GDPR and CCPA purpose-limits are enforced here, before any data moves. Billing line-items and quota attainment are redacted at this stage. They never reach the retrieval list."

**Retrieval Orchestrator:**
> "Fans out in parallel across all six data tiers. The assembly recipe caps how many results come from each tier so no single source dominates. Every candidate comes back tagged with its source system, freshness date, and confidence. The Assembler receives 23 scored candidates for the Northwind question."

### Canned answer: when an Adobe architect asks about the bounded classifier

> "The Intent Parser is a bounded classifier — it's mapping the natural language query against a fixed taxonomy of nine lifecycle events defined in the recipe catalog. That's why the confidence score is well-calibrated: it's not open-ended intent detection, it's a nine-way match with a fallback to `generic_fallback` if nothing clears the threshold. The caller's role is the other critical input — it's what resolves whether this is a sales-assisted motion or a self-serve motion, and that determines which recipe branch the Binder resolves downstream."

---

## Slide 10 — Inside the Assembler: the pipeline

**Headline:** One question enters. The pipeline runs top to bottom. A sourced, confidence-scored brief comes out.

### What arrives at the Assembler (pretext — know this before walking the diagram)

Before touching the diagram, it helps to have a concrete picture of what the Assembler actually receives. By the time the question "will Northwind renew?" reaches the Recipe Binder, three upstream stages have already done their work:

- **Intent Parser** has classified the question: `lifecycle_event = "renew"`, `deliverable = "renewal_risk_brief"`, `grain = account / sales-assisted motion`, horizon = next quarter.
- **Identity Resolver** has mapped "Northwind" to a canonical account ID (`acct_adobe_mm_0041827`) with 0.99 confidence — exact CRM match, no ambiguity.
- **Governance Interceptor** has issued a policy decision: the calling AE can see ARR and usage metrics, but not raw billing line items or other reps' quota data.

The assembled `RequestContext` handed to the Recipe Binder looks like this:

```yaml
request_id: "rc_7f3a2b19-e041-4c88-b9a4-d820fce10447"
lineage_id:  "ln_adobe_mm_renew_northwind_20260624"
as_of:       "2026-06-24T09:14:00Z"
token_budget: 12000

intent:
  lifecycle_event:            "renew"
  lifecycle_event_confidence: 0.94
  deliverable_hint:           "renewal_risk_brief"
  temporal_scope:
    reference_date: "2026-06-24"
    horizon:        "next_quarter"

grain:
  level:  "account"
  motion: "sales_assisted"

identity:
  canonical_account_id: "acct_adobe_mm_0041827"
  account_name:         "Northwind Traders"
  crm_id:               "dynamics://accounts/0041827"
  resolution_confidence: 0.99
  resolution_method:    "deterministic"

policy:
  caller_id:   "user_ae_jsmith@adobe.com"
  caller_role: "ae"
  permitted_elements:
    - semantic_metrics
    - graph_facts
    - vector_chunks
    - episodic_summary
    - doc_refs
  redaction_set:
    - "billing.line_items"
    - "compensation.quota_attainment"
  consent_state:  "b2b_standard"
  data_residency: "us-west-2"

session:
  session_id:  "sess_jsmith_20260624_0914"
  user_prefs:
    brief_verbosity:    "standard"
    preferred_currency: "USD"
```

Three things worth flagging for the room:

1. **`lifecycle_event_confidence: 0.94`** — not 1.0. The Intent Parser is a classifier, not a rules engine. At 0.94 this is a clean match and the Binder proceeds. If it came back at 0.55, the Binder would bind `generic_fallback` and flag `recipe_confidence: low` in the output package rather than guess.

2. **`resolution_method: "deterministic"`** — the rep typed "Northwind" and got an exact CRM hit. If they had typed "Northwind Trading Co," the Identity Resolver might have returned 0.87 confidence with a fuzzy-merge flag. That lower resolution confidence propagates forward and pulls down the final package confidence — the system doesn't silently absorb ambiguity, it surfaces it.

3. **`redaction_set: ["billing.line_items"]`** — the governance decision lands *before* the element plan is built. The Element Planner never even puts billing line items on the retrieval list. Unseeable facts never reach the menu.

This is the single object the Recipe Binder reads. Everything below is derived from it.

---

### What to say

This is the inside of the Context Assembler — the single component that takes "will Northwind renew?" and turns it into an answer the agent can act on. Six subcomponents, in sequence. Configuration feeds in from the left; neighbor services sit on the right.

Walk the diagram top to bottom using the renewal scenario:

**Step 1 · Recipe Binder** *(feeds from left: Workflow Catalog, Jobs-to-be-done catalog)*

The question arrives. The Intent Parser has already classified it: lifecycle event = **RENEW**, deliverable = `renewal_risk_brief`. The Recipe Binder looks that up in the Workflow Catalog — a versioned configuration file — and pulls the renewal recipe. The recipe is a small declared object: it says what facts a renewal decision needs, how much to trust each source, and what's required versus optional. This is the moment the architecture becomes business-aware. No code change — the recipe is config.

**Step 2 · Element Planner** *(reads: Metrics catalog, signal taxonomy, governance decision)*

The Element Planner expands the recipe into a concrete fact plan. For the renewal recipe, that means:
- `renewal_date` and `arr_at_risk` — **must-haves**. A renewal brief without these is not a brief, it's a gap.
- `nrr` and `usage_trend_90d` — **required**.
- Billing owner and champion validity from the graph — **required**.
- QBR notes, support ticket sentiment, episodic renewal plays — **droppable under budget pressure**, ranked by trust.

It also applies the governance decision here. This AE can see ARR. They cannot see raw billing line items. That filter runs before the retrieval list is even built — unseeable facts never make it onto the menu.

**Step 3 · Weight & Precedence Resolver** *(reads: candidates from Retrieval Orchestrator, precedence table, learned adjustments)*

The Orchestrator has gone and pulled candidates from all six layers. Now every candidate gets a trust score: recipe priority × source precedence × freshness × source confidence × any learned segment adjustments.

For Northwind: the billing system says ARR is $48,000. Dynamics says $47,500 — last updated three weeks ago. Precedence rule says billing > CRM for financial facts. The resolver takes $48,000, logs the conflict, and keeps going. The AE doesn't see a discrepancy — they see the right number and, if they look at provenance, the explanation.

**Step 4 · Trust-per-token Packer**

Greedy fill against a 12,000-token budget. Required elements go in first — renewal date, ARR, usage trend. Then the packer fills remaining space with whatever has the highest trust-per-token ratio from the droppable pool: a recent QBR note that mentions contract satisfaction, a support ticket from last month, the episodic summary of which plays converted for mid-market accounts with similar usage profiles.

One rule: if a financial fact is stale past the freshness floor — if the invoice data is more than 30 days old and the recipe marks financials fail-closed — the packer doesn't guess. It withholds and flags it. A wrong number on a renewal call is worse than no number.

**Step 5 · Provenance Finalizer**

Every fact in the package gets a source receipt: what system, which timestamp, what confidence. The overall package gets a confidence score — a weighted mean, bounded below by the weakest required element.

For Northwind, the package lands at **0.82 confidence**. Usage data from the product warehouse is fresh and high-confidence. One vector chunk — a sentiment read from a call six months ago — pulls the overall score down slightly. The AE sees 0.82 and knows the brief is actionable but not airtight on that dimension.

**Step 6 · Outcome Hook**

The package gets stamped with its assembly reference: recipe id + version + package hash. This is what closes the learning loop. Ninety days later, when this renewal closes or churns, the AE logs the outcome. That outcome flows back and gets attributed to this exact assembly, this exact recipe version. Over time, the recipe gets sharper for mid-market accounts with this usage profile.

> "This is the architecture. Six steps, one service, one output: a sourced brief in seconds. Now let me show you what the AE actually calls — and what a recipe looks like as a configuration object."

---

## Slide 11 — What each step does, why it exists, and what it reads

**Headline:** The table form of the pipeline. Each row is one step; columns are what it does, why it exists, and what it reads.

### What to say

Use this slide to let the table do the work. Narrate it as a brief scan, not a full read — the audience has the visual. Anchor each row in the Northwind renewal scenario.

**Row 1 · Recipe Binder:**
> "Reads from the Workflow Catalog and the JTBD catalog — both config files. The renewal question maps to one recipe, unambiguously. No match: fall back to a generic brief and flag low confidence. You always get *something* — it's never a silent failure."

**Row 2 · Element Planner:**
> "This is where the governance decision lands first. The Metrics Catalog tells it that 'ARR' for this tenant means the Dynamics billing ARR, not CRM-reported ARR. Usage trend means 90-day rolling average from the product warehouse — not whatever the AE typed in a note last month. Definitions are in the config, not in the prompt."

**Row 3 · Weight & Precedence:**
> "This is where source conflicts get resolved and logged. The arbitration is visible in the audit record. If an inspector ever asks 'why did the model act on $48,000 not $47,500?' — the answer is in the audit log, not in someone's memory."

**Row 4 · Trust-per-token Packer:**
> "The only step allowed to pack. Nothing else writes to the context package. The stale-invoice rule is worth flagging for Adobe: your product usage data is near-real-time from the warehouse. Your Dynamics CRM data depends on how often reps log. The packer treats those differently — fresh warehouse signal scores higher and lands more often. Which is also an incentive to keep CRM hygiene up: stale CRM facts get crowded out by better sources."

**Row 5 · Provenance Finalizer:**
> "What you see on the brief is not a black box. Every number has a tag: source, timestamp, confidence. The AE can ask 'where did this usage number come from' and get an answer. Leadership can ask 'why did the renewal agent flag this account' and get an audit trail. That's what makes the output trustworthy enough for a rep to actually act on."

**Row 6 · Outcome Hook:**
> "This is the compounding mechanism. The recipe gets smarter with every renewal that closes or churns. Not automatically — a human reviews proposed weight adjustments before they go live. But the learning loop is wired in from day one, so the system is designed to improve, not just to run."

---

## Slide 12 — How agents reach it, and what a recipe is

**Headline:** Eight tools. Most agents use two. The recipe catalog is the asset that captures how Adobe sells.

### What to say

**The Context API:**

> "The Renewal Agent doesn't query Dynamics. It doesn't call the Gong API. It doesn't write SQL against the usage warehouse. It calls one endpoint: `ctx.assemble`, passes the account ID and the question, and gets back a `ContextPackage` — a governed, sourced, confidence-scored brief shaped by the renewal recipe."

Walk the eight tools briefly:

- **`ctx.assemble`** — the primary call. One call, one governed answer, shaped by the recipe.
- **`ctx.metric`** — if the agent needs a single governed number in isolation: "what is the NRR for this account?" One number, one definition, one source.
- **`ctx.graph.path`** — relationship traversal: "is the champion still at Northwind? Who else is in the buying committee?"
- **`ctx.search`** — semantic search across the vector store: "find QBR notes where contract scope came up."
- **`ctx.doc`** — lazy document fetch: pull the actual contract, the last QBR deck, on demand.
- **`ctx.recall`** — episodic memory: "what renewal plays converted for mid-market accounts with usage down 15–20% in the last 90 days?"
- **`ctx.user.prefs`** — session state: current rep's preferences, consent state for the account.
- **`ctx.episode.record`** — the single write. When the renewal closes: log the outcome, close the learning loop.

> "Most renewal agents need two of these: `ctx.assemble` to get the brief, and `ctx.episode.record` to log what happened. The other six exist for agents that need more granular access — a pipeline review agent pulling a specific metric, an SC doing a technical deep-dive on product usage patterns."

**What a recipe is:**

> "A recipe is not code. It's a small versioned configuration object — a YAML file — that answers one question: for this moment in the customer journey, what context does a good decision need, and how much do we trust each piece?
>
> For the renewal recipe — trigger: renewal approaching 90 to 120 days out. Deliverable: `renewal_risk_brief`. Element set: usage trend and ARR as must-haves, billing owner and champion from the graph as required, QBR notes and support sentiment as droppable. Business logic: usage trend weighted 2x, invoice data fail-closed on staleness, ARR sourced from billing system not CRM.
>
> That's it. No prompt engineering per account. No custom retrieval logic per agent. One recipe, version-controlled, auditable, improvable over time."

**The recipe lifecycle map:**

Point to the four examples on the slide:
- Trial mid-flight → `trial_conversion_brief`
- Renewal approaching → `renewal_risk_brief`
- Account ready for more → `expansion_readiness_brief`
- Customer has churned → `win-back brief`

> "Each recipe is the distillation of one GTM motion into a configuration object. The renewal recipe encodes what Ash and his team learned shipping the renewal motion at HubSpot and Salesforce. The expansion recipe encodes the signal pattern that predicts upsell — and for Adobe, that's significant, because a customer using Creative Cloud whose team has grown 40% and has never been offered Document Cloud is a signal that exists in your data today. The recipe is what makes it findable.
>
> As you build more recipes, the catalog becomes the asset. It's version-controlled, it's auditable, it improves with every closed deal. That is what 'intelligence lives in the context layer' actually means in practice."

---

## Slide 13 — Three loops, where it refuses, what it emits

**Headline:** The system isn't a pipeline that runs once. It has three loops and a clear definition of what it won't do.

### What to say

**The three loops:**

> "The architecture has three feedback loops. They're worth naming because they're what makes this a compounding system, not a one-time integration."

**Loop 1 — Retrieval (synchronous):** Step 1 hands the Retrieval Orchestrator the scope; it reads across all six storage tiers in parallel and returns scored candidates to Step 3. This loop runs inside every assembly call. It's what makes the answer current rather than cached.

**Loop 2 — Learning (async, human-gated):** Step 6 stamps the assembly reference and opens the outcome channel. When the rep logs the result — Northwind renewed, or churned — that outcome flows to episodic memory, becomes a proposed weight adjustment, and feeds back into Step 3. This loop runs on a cadence, not per-call. And critically: it never improvises live. A human approves every proposed weight adjustment before it affects a production assembly. The recipe gets sharper; it doesn't get revised automatically.

**Loop 3 — Write-back (outer):** An agent may write a fact back — a rep updates the champion contact, logs a meeting outcome, flags an account status change. That write travels as a separate request carrying the assembly reference, lands lineage-tagged in the appropriate storage tier, and is not treated as ground truth unless promoted by governance. This is how the system stays current without agents overwriting governed data.

**Where it refuses to guess:**

> "This is the part of the architecture that makes the outputs trustworthy. The system has explicit refusal conditions — these are not edge cases, they're design decisions."

- **Ambiguous metric:** return the default definition, list the alternatives the caller may see, and surface the ambiguity.
- **No matching recipe:** fall back generically, or decline if a substantive required fact is missing.
- **Two requests tangled together:** ask which one is meant rather than guessing.
- **Stale or unavailable financial figure:** withhold it rather than flag and ship. A withheld field is visible as a gap; an incorrect number on a renewal call is not.

> "The withhold behavior on stale financial data is the one worth pausing on for Adobe specifically. Your CRM hygiene varies by team and by rep. A number that's three weeks stale in Dynamics — but current in the billing system — doesn't get averaged or carried forward with a caveat. It gets replaced by the billing record, or withheld if neither source meets the freshness floor. The AE sees the right answer or sees a gap. Not a confident wrong answer."

**The artifact it emits:**

> "Every call produces one object: a `ContextPackage`. Three sections."

- **`meta`** — the receipt header: which recipe and version, as-of timestamp, grain, confidence score, coverage report, eviction list, the assembly reference. Everything you need to audit the answer.
- **`sections`** — the typed, governed payload, keyed by fact. Only what survived governance and made the budget. Nothing unsourced.
- **`provenance_index`** — per-fact receipts pinned to every element in the sections: source system, both time axes (created and as-of), freshness score, confidence.

> "The package is ephemeral — assembled, returned, consumed, discarded. The assembly reference persists. That's what makes the learning loop honest: the ref is what links the outcome to the exact context that drove the decision."

---

### Extended material — how agents consume the ContextPackage (Northwind scenario, three personas)

*Use this section for deep-dive follow-up sessions, technical audiences, or when the room asks "show me what the agent actually reads and does." The three-persona walkthrough traces the Northwind renewal scenario through the AE Renewal Agent, the SDR Prospecting Agent, and the BI/Analyst Rollup — from the same account event, through different ContextPackages, to different outputs and write-backs.*

**The agent consumption contract — six steps every agent runs**

The package doesn't carry instructions about what to do. It carries facts, their sources, and a confidence score. The agent provides the reasoning. The contract loop every agent runs:

```python
pkg = ctx.assemble(
    question="will Northwind renew?",
    budget=12000,
    as_of="2026-06-24T09:14:00Z",
    purpose="renewal_risk_brief"
)

# 1. Validate schema — receipt must be present
assert pkg.meta.assembly_ref

# 2. Gate on confidence and coverage — surface the gap, don't guess
if pkg.meta.coverage.missing or pkg.meta.package_confidence < 0.4:
    return refuse_or_caveat(pkg.meta)

# 3. Read sections — typed, governed, sourced
answer = reason_over(pkg.sections, grain=pkg.meta.grain)

# 4. Cite every fact used — provenance_ref links fact → source receipt
for fact in answer.facts_used:
    cite(fact, pkg.provenance_index[fact.provenance_ref])

# 5. Resolve ambiguous metrics — surface alternatives, don't pick silently
for m in pkg.sections.get("semantic_metrics", []):
    if m.get("ambiguous_metric"):
        answer.note_alternatives(m["variant_index"])

# 6. Act, then close the learning loop
act(answer)
ctx.episode.record(
    account="acct_adobe_mm_0041827",
    action=answer.action_taken,
    outcome="pending",
    assembly_ref=pkg.meta.assembly_ref
)
```

The key property: every agent is interchangeable at the interface. The Renewal Agent, the Opportunity Prep Agent, and a future CFO dashboard all call `ctx.assemble`. The context layer governs access; the recipe shapes the package; the agent reasons and acts. No agent has privileged direct data access.

**Four exits after every consumption**

After an agent consumes the package, four things happen in parallel:

1. **Agent channel (sync, MCP/REST):** The answer reaches the calling agent in milliseconds. The package is returned, consumed, discarded.
2. **Audit sink (DynamoDB + S3 Object Lock):** The assembly receipt, governance decision, and packed element list are written to immutable audit storage. Compliance audit lives here.
3. **Lineage channel (OpenLineage → OpenSearch):** A full data-lineage record traces from source system → fact → answer → action. Every "why did the agent do that?" question is answered from here.
4. **Episodic channel (EventBridge → Kinesis → S3 → Aurora L5):** When `ctx.episode.record()` fires, the outcome event flows async to episodic memory. Proposed weight adjustments wait for human review before affecting the next assembly.

Write-back that changes governed data travels separately as a **MutationEnvelope** — `origin: agent_asserted`, with a propagation mode (`write_through / stage_for_approval / spine_only`). Agent-asserted facts never become source-of-record without explicit human promotion.

---

#### Persona 1 — AE / Renewal Agent

**Agent role**

The Renewal Agent is a brief generator scoped to the renewal motion. Its job is to surface a single high-signal answer per account: is this renewal at risk, and what is the specific action the AE should take right now? It runs in two modes — on-demand when an AE or their workflow opens an account, and autonomously on a scheduled sweep of all accounts with renewals in the next 60–120 days, queuing pre-call briefs before the AE looks. Outcome: a sourced, confidence-scored brief with the recommended play, key contacts, open risk signals, and ARR — delivered to the AE's workspace with every fact tagged to its source.

The AE persona has access to three agents in the AI Brain (Renewal, Opportunity Prep, CRM Hygiene). Routing is automatic: the `lifecycle_event` in the RequestContext determines which agent activates. A renewal approaching → Renewal Agent. A live deal needing a pre-call brief or proposal → Opportunity Prep Agent. A completed call needing notes synced to CRM → CRM Hygiene Agent. If the AE is working a renewal that also has an expansion angle, both Renewal and Opportunity Prep can run in parallel against the same account — the Signal Agent dispatches them independently and they each call `ctx.assemble` with their respective recipes.

**What the Renewal Agent calls**

The RequestContext from the Northwind YAML — `caller_role: ae`, `lifecycle_event: renew`, `deliverable_hint: renewal_risk_brief` — enters the Assembler. The AE's Renewal Agent calls:

```python
pkg = ctx.assemble(
    question="Will Northwind renew?",
    budget=12000,
    as_of="2026-06-24T09:14:00Z",
    purpose="renewal_risk_brief"
)
```

**The ContextPackage the Renewal Agent receives**

```json
{
  "meta": {
    "assembly_ref": "renewal_risk_brief@2.1.0#a4f73b9c",
    "recipe_id": "renewal_risk_brief",
    "recipe_version": "2.1.0",
    "motion": "sales_assisted",
    "jtbd_ref": "jtbd_evaluate_renewal_risk",
    "as_of": "2026-06-24T09:14:00Z",
    "grain": "account",
    "lineage_id": "ln_adobe_mm_renew_northwind_20260624",
    "recipe_confidence": 0.94,
    "package_confidence": 0.82,
    "coverage": {
      "required_satisfied": 5,
      "required_total": 5,
      "missing": []
    },
    "evictions": [
      { "element_id": "vector_chunks#call_sentiment_dec25",
        "reason": "below_trust", "trust_score": 0.31 },
      { "element_id": "billing.line_items",
        "reason": "redacted_by_policy" }
    ]
  },
  "sections": {
    "semantic_metrics": [
      {
        "requested": "renewal_date", "resolved": "contract_renewal_date",
        "value": "2026-09-23", "unit": "date",
        "ambiguous_metric": false, "provenance_ref": "p1"
      },
      {
        "requested": "arr_at_risk", "resolved": "arr_billing",
        "value": 48000, "unit": "USD",
        "ambiguous_metric": true,
        "variant_index": ["arr_crm (stale, $47500, as_of 2026-06-03)"],
        "provenance_ref": "p2"
      },
      {
        "requested": "usage_trend_90d", "resolved": "product_usage_rolling_90d",
        "value": -18, "unit": "percent_change",
        "ambiguous_metric": false, "provenance_ref": "p3"
      },
      {
        "requested": "nrr", "resolved": "net_revenue_retention",
        "value": 94, "unit": "percent",
        "ambiguous_metric": false, "provenance_ref": "p4"
      }
    ],
    "graph_facts": [
      { "key": "billing_owner", "value": "David Park, CFO", "provenance_ref": "p5" },
      { "key": "champion", "value": "Sarah Chen, VP Operations — confirmed in role",
        "provenance_ref": "p6" },
      { "key": "seats_contracted", "value": 47, "provenance_ref": "p7" }
    ],
    "vector_chunks": [
      {
        "text": "QBR Feb 2026: satisfaction 7/10. Raised concerns about integration complexity with existing workflows. Usage concentrated in 2 of 5 licensed features.",
        "score": 0.71, "provenance_ref": "p8"
      },
      {
        "text": "TKT-8821 (P1, open 2026-06-17): API rate-limiting causing failures in Northwind's automated reporting workflow.",
        "score": 0.99, "provenance_ref": "p9"
      }
    ],
    "episodic_summary": [
      {
        "key": "renewal_play_efficacy",
        "value": "For mid-market accounts with >10% usage decline in 90d: 'proactive QBR + usage recovery session' converted at 68%. Trigger window: 60–90 days before renewal date.",
        "provenance_ref": "p10"
      }
    ]
  },
  "provenance_index": [
    { "ref": "p1", "source": "billing_system",
      "valid_time": "2026-06-20T00:00:00Z", "freshness": "4d", "stale": false, "confidence": 0.97 },
    { "ref": "p2", "source": "billing_system",
      "valid_time": "2026-06-20T00:00:00Z", "freshness": "4d", "stale": false, "confidence": 0.97 },
    { "ref": "p3", "source": "product_data_warehouse",
      "valid_time": "2026-06-24T06:00:00Z", "freshness": "3h", "stale": false, "confidence": 0.96 },
    { "ref": "p4", "source": "revenue_ops_cube",
      "valid_time": "2026-06-22T00:00:00Z", "freshness": "2d", "stale": false, "confidence": 0.93 },
    { "ref": "p5", "source": "knowledge_graph",
      "valid_time": "2026-06-15T00:00:00Z", "freshness": "9d", "stale": false, "confidence": 0.91 },
    { "ref": "p6", "source": "knowledge_graph",
      "valid_time": "2026-06-18T00:00:00Z", "freshness": "6d", "stale": false, "confidence": 0.94 },
    { "ref": "p7", "source": "billing_system",
      "valid_time": "2026-06-20T00:00:00Z", "freshness": "4d", "stale": false, "confidence": 0.97 },
    { "ref": "p8", "source": "gong_transcript_chunk",
      "valid_time": "2026-02-14T00:00:00Z", "freshness": "130d", "stale": false, "confidence": 0.71 },
    { "ref": "p9", "source": "zendesk_support",
      "valid_time": "2026-06-17T00:00:00Z", "freshness": "7d", "stale": false, "confidence": 0.99 },
    { "ref": "p10", "source": "episodic_l5_store",
      "valid_time": "2026-06-01T00:00:00Z", "freshness": "23d", "stale": false, "confidence": 0.88 }
  ]
}
```

**What the Renewal Agent reads and does**

The agent reads the package in section order:

- **`semantic_metrics`:** Renewal 90 days out (2026-09-23). ARR $48K from billing — `ambiguous_metric: true` surfaces the CRM variant ($47,500 stale); agent notes the discrepancy and cites the billing source as authoritative (recipe precedence: billing > CRM for financial facts). Usage down 18% in 90 days. NRR at 94%.
- **`graph_facts`:** Champion Sarah Chen confirmed in role — no contact risk. Economic buyer is David Park (CFO). 47 seats contracted.
- **`vector_chunks`:** P1 ticket TKT-8821 open since June 17 — API rate-limiting breaking automated reporting (trust 0.99 → leads the agent's response). QBR satisfaction 7/10 in February; feature adoption concentrated in 2 of 5 features. December 2025 call sentiment chunk was evicted (trust 0.31 — below the recipe floor).
- **`episodic_summary`:** Proactive QBR + usage recovery session converts at 68% for accounts with this usage profile. Window: 60–90 days before renewal — Northwind is inside that window now.

Agent output (what surfaces to the AE or the Renewal workflow):

```
RENEWAL RISK BRIEF — Northwind Traders · as of 2026-06-24
Confidence: 0.82 · Recipe: renewal_risk_brief v2.1.0

Signal: Usage −18% (90d rolling). P1 ticket open since Jun 17 — API rate-limiting
breaking automated reporting (TKT-8821). QBR satisfaction 7/10 (Feb 2026).

Renewal: 2026-09-23 · ARR: $48,000 (billing; CRM shows $47,500 — stale Jun 3)
Champion: Sarah Chen, VP Operations — in role
Economic buyer: David Park, CFO · Seats: 47

Recommended play: Proactive QBR + usage recovery session
→ 68% conversion for this segment profile (episodic, 23d old)
→ Initiate now — 60-day window open
→ Resolve TKT-8821 before the call — it is the anchor complaint

Sources: p1–p2 billing_system · p3 product_data_warehouse · p9 zendesk · p8 gong · p10 episodic_l5
```

**Output systems the Renewal Agent writes to:**

- **Dynamics CRM:** Creates "Renewal Risk Follow-up" task; tags account `renewal_at_risk`; sets `renewal_play = proactive_qbr`. Propagation mode: `stage_for_approval` — AE reviews before it goes live in Dynamics.
- **Zendesk:** Flags TKT-8821 for escalation and CSM resolution before renewal call.
- **Calendar:** Proposes QBR invite to Sarah Chen and David Park within 72 hours.
- **Gong:** Tags Northwind as `renewal_risk` for next call prep context.

**Write-back — closing the learning loop:**

```python
ctx.episode.record(
    account="acct_adobe_mm_0041827",
    action="save_play_initiated_proactive_qbr",
    outcome="pending",           # updated to "renewed" or "churned" at close
    assembly_ref="renewal_risk_brief@2.1.0#a4f73b9c"
)
```

When the renewal closes, the outcome flows to L5 episodic memory. The 68% conversion figure for "proactive QBR on usage-declining accounts" is confirmed or corrected. The recipe weight for this play sharpens. A human reviews the proposed weight adjustment before it affects the next assembly.

**Slide 6 value delivered (Account Executive):** *"Every call starts already prepared. Post-call admin writes itself. They stop assembling and start selling."* The AE got the brief, the play, the contact, and the first action — in seconds, from data they already have.

---

#### Persona 2 — SDR / Prospecting Agent

**Agent role**

The Prospecting Agent handles the outbound contact motion. Its job is one of two things depending on the trigger: in the renewal context, it multi-threads at-risk accounts — finding contacts at the account not yet engaged in the renewal conversation and routing them into a targeted sequence before scope locks in; in the net-new acquisition context, it runs continuously against the ICP watch list, monitoring intent signals and surfacing prioritized targets. Outcome: a contact discovery brief with ranked prospects, intent-backed talking points, and a ready-to-launch outreach sequence — delivered to Outreach and the AE's Slack channel.

The SDR persona works with one primary agent: the Prospecting Agent. The renewal brief itself is not the SDR's scope — that stays with the Renewal Agent (AE). The Signal Agent dispatches both in parallel when an at-risk account event fires: Renewal Agent to the AE's queue, Prospecting Agent to the SDR's queue. The two agents never conflict because they consume different sections of the ContextPackage (Renewal Agent reads `semantic_metrics` and `episodic_summary`; Prospecting Agent calls `ctx.graph.path` and `ctx.search`, which don't overlap). If the same SDR later needs to prep for an outreach call with one of the contacts they discovered, the Opportunity Prep Agent handles that — different recipe, same context layer.

**What problem the SDR Agent is solving**

The SDR's job in the Northwind renewal motion is not the renewal conversation itself — that is the AE and CSM's territory. The SDR's job is *multi-threading*: identifying contacts at Northwind who are not yet engaged in the renewal conversation and adding them before scope locks in. Episodic memory for the mid-market cohort shows that renewing accounts where a net-new contact was added within 60 days of renewal date have 22% higher post-renewal expansion rates.

The SDR Prospecting Agent is triggered automatically when the Signal Agent raises a renewal risk flag on Northwind.

**What the SDR Agent calls — granular ctx tools, not `ctx.assemble`**

The SDR's `caller_role: sdr` carries a different permitted-elements set: graph facts and vector signals, but not ARR or billing data. Rather than requesting a renewal brief, the SDR agent uses the granular ctx tools:

```python
# 1. Find contacts at Northwind not currently in CRM
contacts = ctx.graph.path(
    entity="acct_adobe_mm_0041827",
    pattern="domain_contacts_not_crm_engaged",
    as_of="2026-06-24"
)
# Returns: 3 contacts on northwindtraders.com domain with no CRM record,
# sourced from ZoomInfo + LinkedIn enrichment in L2 (Knowledge Graph)

# 2. Intent signals for those contacts and the account
intent = ctx.search(
    query="Northwind Traders workflow automation integration API",
    entity_scope="acct_adobe_mm_0041827",
    date_range="last_90d"
)
# Returns: job posting vector chunk — "Digital Operations Lead" hiring signal,
# indicating a new automation initiative directly in Adobe's product footprint

# 3. Episodic: what SDR play works for at-risk renewals in this segment
play = ctx.recall(
    pattern="sdr_multithread_at_risk_renewal",
    segment="midmarket_manufacturing"
)
# Returns: "SDR add-2+ contacts play: +22% post-renewal expansion for this cohort"
```

**What the SDR Agent reads from the output layers:**

From **L2 (Knowledge Graph):** 3 unengaged contacts at Northwind — IT Manager (infrastructure decisions), Director of Operations (process owner), Digital Innovation Manager (new to role, 4 months in). All confirmed via email domain and LinkedIn enrichment.

From **L3 (Vector Store):** Job posting: "Northwind Traders is hiring a Digital Operations Lead to expand its workflow automation team." Intent signal: the account is actively building capacity in the exact process automation area where Adobe's product sits — and where TKT-8821 is causing pain.

From **L5 (Episodic):** Adding 2+ contacts to at-risk renewal accounts within 60 days of renewal → +22% post-renewal expansion rate for this segment profile.

**What the SDR Agent produces:**

```
MULTITHREAD BRIEF — Northwind Traders · SDR play · as of 2026-06-24
Account status: renewal at risk · Renewal: 2026-09-23

3 unengaged contacts identified (L2, confirmed domain):
1. Marcus Webb — IT Manager · infrastructure decisions · no CRM record · hot lead
2. James Yoon — Digital Innovation Manager (new role, 4mo) · automation charter · hot lead
3. Priya Shah — Director of Operations · process owner · hold pending AE confirmation

Intent signal: "Digital Operations Lead" job posting (last 30d) → automation initiative in flight
→ Aligns directly to API rate-limiting issue (TKT-8821) — lead with that angle

Recommended sequence: Route Webb and Yoon to Northwind_Renewal_Multithread in Outreach.
Lead message: API integration reliability + workflow automation capability.
Do not contact Shah until AE confirms she is not already in the renewal conversation.

Historical play efficacy: +22% expansion rate when 2+ contacts added within 60d (episodic_l5)
```

**Output systems the SDR Agent writes to:**

- **Outreach:** Creates 2 new contact records; enrolls Marcus Webb and James Yoon in `Northwind_Renewal_Multithread` sequence. Priya Shah held as a stub with a "check with AE" flag.
- **Dynamics CRM:** Creates contact stubs tagged `sdr_sourced`, `renewal_multithread`, `account=Northwind`. Propagation mode: `spine_only` until AE promotes.
- **Slack (AE's #northwind-renewal channel):** "Added 2 contacts to Northwind renewal motion. Webb (IT Mgr) and Yoon (Digital Innovation — new role, hot signal re: automation initiative). Sequence live. Shah held — let me know if she's already in the convo."

**Write-back:**

```python
ctx.episode.record(
    account="acct_adobe_mm_0041827",
    action="sdr_multithread_play_launched",
    outcome="pending",
    assembly_ref="graph_path@1.0.0#contact_discovery_northwind_20260624"
)
```

**Slide 6 value delivered (Sales Leader frame):** *"Pipeline reviews stop being status calls. You come in knowing which accounts are covered, which plays are running, where reps need support."* The SDR Prospecting Agent works the entire at-risk book simultaneously — dozens of Northwind-scale accounts in the same 60-day window, each one multi-threaded — something no headcount plan matches at scale. Sales Leaders see which plays are running across the full book, not just which accounts are "being worked."

---

#### Persona 3 — BI/Analyst / Rollup Agent

**Agent role**

The Rollup Agent answers portfolio-level questions — not about a single account, but about cohorts and the aggregate state of the book. Its job is to translate the same governed metrics that individual account agents read into segment-level summaries that RevOps, finance, and GTM leadership can act on: ARR at risk by cohort, play coverage gaps, NRR trend vs. baseline, forecast inputs. It runs on a cadence (daily or weekly, configurable) and on-demand when a specific portfolio question arrives. Outcome: a governed digest pushed to BI dashboards, forecast models, and a leadership Slack channel — every number sourced, no reconciliation required.

The analyst persona works with one primary agent (the Rollup Agent) but has two call patterns depending on scope. For standard portfolio questions, the agent calls `ctx.assemble` with the `executive_rollup` recipe at `grain: segment` — this is the pre-configured, version-controlled path. For custom or ad hoc cohort questions that the standard recipe doesn't cover (e.g., "show me accounts where usage declined but ARR expanded"), the agent falls back to direct `ctx.metric` calls with specific filters — same governed definitions, narrower grain, no pre-built recipe needed. The analyst does not choose between these; the context layer resolves which path applies based on whether a matching recipe exists for the question's grain and filter combination. If no recipe matches, the fallback is granular metric calls.

**What problem the Analyst Agent is solving**

When the Northwind renewal risk flag fires, the head of RevOps asks a different question: *How many accounts look like Northwind right now — usage declining, renewal in Q3, open P1 support tickets — and what is the aggregate ARR exposure?* This is a portfolio question, not an account question. The Analyst Agent calls the context layer with a segment grain.

**What the Analyst Agent calls**

```python
# Option A — full assembly with executive_rollup recipe
pkg = ctx.assemble(
    question="How many mid-market accounts have usage down >10% in 90d with Q3 renewals, and what is the aggregate ARR at risk?",
    budget=8000,
    as_of="2026-06-24",
    purpose="executive_rollup",
    grain="segment"
)

# Option B — targeted metric pulls (same governed definitions, finer control)
at_risk_count = ctx.metric(
    name="renewal_at_risk_count",
    filter={"usage_trend_90d_lt": -10, "renewal_quarter": "2026-Q3"},
    grain="segment", segment="adobe_midmarket"
)   # → 14 accounts

arr_exposure = ctx.metric(
    name="arr_at_risk_sum",
    filter={"usage_trend_90d_lt": -10, "renewal_quarter": "2026-Q3"},
    grain="segment", segment="adobe_midmarket"
)   # → $2,140,000

open_p1_count = ctx.metric(
    name="accounts_with_open_p1_ticket",
    filter={"renewal_quarter": "2026-Q3"},
    grain="segment", segment="adobe_midmarket"
)   # → 6 accounts
```

The analyst's `caller_role: analyst` permitted elements are narrower: `semantic_metrics` and `episodic_summary`. Individual transcript passages and contact-level graph facts are out of scope for a portfolio rollup — and the governance layer enforces that before any retrieval starts.

**The ContextPackage the Analyst Agent receives (executive_rollup recipe, grain: segment)**

```json
{
  "meta": {
    "assembly_ref": "executive_rollup@1.0.0#b2e4d9a1",
    "recipe_id": "executive_rollup",
    "recipe_version": "1.0.0",
    "motion": "analytics",
    "jtbd_ref": "jtbd_portfolio_risk_assessment",
    "as_of": "2026-06-24T09:14:00Z",
    "grain": "segment",
    "lineage_id": "ln_adobe_mm_q3_rollup_20260624",
    "recipe_confidence": 0.95,
    "package_confidence": 0.89
  },
  "sections": {
    "semantic_metrics": [
      { "requested": "renewal_at_risk_count", "value": 14, "unit": "accounts",
        "provenance_ref": "q1" },
      { "requested": "arr_at_risk_sum", "value": 2140000, "unit": "USD",
        "provenance_ref": "q2" },
      { "requested": "nrr_cohort_avg", "value": 91, "unit": "percent",
        "descriptor": { "definition": "Avg NRR for usage-declining Q3 renewal cohort vs 96% baseline" },
        "provenance_ref": "q3" },
      { "requested": "accounts_with_open_p1", "value": 6, "unit": "accounts",
        "provenance_ref": "q4" }
    ],
    "episodic_summary": [
      {
        "key": "play_efficacy_usage_decline_cohort",
        "value": "Proactive QBR + usage recovery play: 68% conversion for this cohort historically. 5 of 14 accounts not yet enrolled in any save play.",
        "provenance_ref": "q5"
      }
    ]
  },
  "provenance_index": [
    { "ref": "q1", "source": "revenue_ops_cube",
      "valid_time": "2026-06-24T06:00:00Z", "freshness": "3h", "stale": false, "confidence": 0.95 },
    { "ref": "q2", "source": "billing_system_aggregate",
      "valid_time": "2026-06-22T00:00:00Z", "freshness": "2d", "stale": false, "confidence": 0.97 },
    { "ref": "q3", "source": "revenue_ops_cube",
      "valid_time": "2026-06-22T00:00:00Z", "freshness": "2d", "stale": false, "confidence": 0.93 },
    { "ref": "q4", "source": "zendesk_aggregate",
      "valid_time": "2026-06-24T06:00:00Z", "freshness": "3h", "stale": false, "confidence": 0.99 },
    { "ref": "q5", "source": "episodic_l5_store",
      "valid_time": "2026-06-01T00:00:00Z", "freshness": "23d", "stale": false, "confidence": 0.88 }
  ]
}
```

**What the Analyst Agent reads and produces:**

From `semantic_metrics`: 14 accounts at risk in Q3. $2.14M ARR exposed. Cohort NRR averaging 91% vs 96% baseline — a 5-point gap. 6 of 14 have open P1 support tickets (the Northwind API rate-limiting issue is not a one-off; it is a pattern across the book).

From `episodic_summary`: The proactive QBR play converts at 68% for this cohort. 5 of 14 accounts are not yet enrolled in any save play — 5 × average $153K ARR = approximately $765K in unaddressed risk.

Agent output (structured rollup delivered to RevOps):

```
Q3 MID-MARKET RENEWAL RISK MONITOR — as of 2026-06-24
Confidence: 0.89 · Sources: revenue_ops_cube, billing_system, zendesk, episodic_l5

At-risk accounts (usage <−10% in 90d, Q3 renewal): 14
ARR at risk: $2,140,000
Cohort NRR avg: 91% (baseline 96% — 5pt gap)
Accounts with open P1 ticket: 6 (Northwind TKT-8821 pattern repeated across book)

Save play status: 9 of 14 enrolled in proactive QBR · 5 NOT in any play
ARR in unaddressed accounts: ~$765,000 (avg $153K × 5)

Historical play efficacy for this cohort: 68% conversion
→ If 68% converts across all 14: ~$685K saved · churn exposure ~$455K

Recommendation: Initiate save plays for remaining 5 accounts immediately.
API reliability angle is the correct lead — P1 ticket pattern spans 6 accounts.
```

**Output systems the Analyst Agent writes to:**

- **BI dashboard (Tableau/internal):** Pushes cohort metrics to the live "Q3 Renewal Risk" view — 14-account watchlist, ARR gauge, play status tracker updated in real time.
- **RevOps Slack channel:** Posts the rollup digest above with a link to the dashboard.
- **Forecast model:** Adjusts Q3 churn assumption from 4% to 6% for mid-market based on cohort data; documents the revision with provenance refs from the package.
- **No direct CRM MutationEnvelope:** The analyst's output is a report and a forecast adjustment. The only write to the spine is `ctx.episode.record` logging that the rollup was produced and used for planning.

```python
ctx.episode.record(
    account="segment_adobe_mm_q3_renewal_cohort",
    action="exec_risk_report_generated",
    outcome="reported_to_revops",
    assembly_ref="executive_rollup@1.0.0#b2e4d9a1"
)
```

**Slide 6 value delivered (Analyst & Insights):** *"They move from reporting to analysis. Exec questions — softening segments, declining usage, what's driving renewal risk — get answered from one governed source. No two-day extraction cycles, no reconciliation between Finance's ARR and RevOps's ARR. They stop pulling data and start thinking about what it means."* The analyst asked the context layer one question. They got a sourced, governed answer in seconds — with the same ARR definition Finance uses, the same usage numbers RevOps tracks, and a provenance index that traces every aggregate back to its source.

---

**Framing line for the room after the three-persona walkthrough:**

> "Three people. Three roles. Three different packages from the same underlying account event — the Northwind renewal risk flag. The AE gets a pre-call brief with a specific play and a specific contact. The SDR gets a contact discovery brief with three people to reach, ranked by signal strength. The analyst gets a portfolio-level exposure summary across 14 accounts and $2.1M ARR.
>
> None of them opened Dynamics. None of them reconciled Finance's ARR against RevOps's ARR. None of them extracted data from a warehouse. They all called the same context layer — with different permissions, different recipes, different grains — and got governed answers they could act on immediately.
>
> That is the context layer in practice. Same data you have today. What changes is how fast it's accessible, how governed it is, and which role can act on which slice of it without a data ticket."

---

## Slide 14 — Walkthrough: "Will this account renew?" (overview)

**Headline:** One question. Six steps. Seconds.

### What to say

> "So. Northwind. Renewal in ninety days. The AE — or the Renewal Agent running autonomously across the full book — asks: will this account renew, and what should I do about it?
>
> Let me trace it through at the summary level. The next slide goes into the full step-by-step detail."

Walk the six steps from the slide:

1. **Recipe Binder:** Matches "renew" to the renewal-risk playbook. Exact match. Recipe version `v2.1.0` resolved.
2. **Element Planner:** Lists the facts needed — usage trend, open tickets, invoice status, last QBR. Flags usage and invoice as must-haves.
3. **Weight & Precedence:** Billing says paid at $48K; CRM says $47.5K overdue. Precedence trusts billing as source of record, logs the conflict.
4. **Packer:** Fills the budget with highest-trust facts. A stale invoice fact triggers a withhold, not a guess.
5. **Provenance Finalizer:** Each fact gets a source receipt. Brief lands at 0.82 confidence: usage down 18%, invoice current.
6. **Outcome Hook:** Brief is tagged with assembly reference. When the rep logs the renewal result, it flows back to sharpen the next one.

> "Result: 'Renewal at risk. Usage down 18%, invoice current, one open P1 ticket. Confidence 0.82. Recommend a save play.' In seconds, from the data Adobe already has."

---

## Slide 15 — Inside the Assembler: annotated data flow

**Headline:** The same pipeline, now with the actual values from the Northwind call populated at each step.

### What to say

This slide is a deeper version of slide 10. Use it with technical audiences or when the room has questions after slide 14. Skip or skim with exec audiences.

Walk the annotated flow pointing to actual values:

- **Request Context in:** `lifecycle_event="renew" (0.94)` · `renewal_risk_brief` · `grain: sales_assisted` · `12,000-tok budget` · 5 permitted elements
- **Recipe resolved:** `renewal_risk_brief v2.1.0` — exact match. `fan_out` block goes to Retrieval Orchestrator; `pack` block retained.
- **Element plan:** `arr/renewal_date PINNED fail-closed` · `usage_trend_90d REQUIRED` · `vector_chunks DROPPABLE (6,400 tok)` · `billing.line_items REDACTED` — never fetched.
- **Scored candidates:** ARR billing $48,000 (0.97 · Jun 20) wins over CRM $47,500 (0.91 · Jun 3). Usage −18% (0.96). P1 ticket TKT-8821 (0.99).
- **Packed set:** ~9,100 tokens. 2,900 headroom. Invoice line-item WITHHELD (fail-closed). Call sentiment from Dec 2025 EVICTED (trust 0.31).
- **Context Package out:** conf 0.82 — usage 0.96, arr 0.97, QBR note 0.71 pulls it down. ProvenanceTag on every fact. AuditRecord emitted.
- **Assembly ref:** `renewal_risk_brief::v2.1.0::sha:a4f73b9c` · outcome channel open · `ctx.episode.record()` closes the loop at renewal close.

> "The values you see are the actual Northwind scenario traced through. Nothing is illustrative — every field corresponds to a real step in the assembly."

---

## Slide 16 — Northwind walkthrough: inputs, decisions, outputs (table)

**Headline:** The full step-by-step detail as a reference table. Same flow as slide 14, full fidelity.

### What to say

Use this table form with technical audiences, in follow-up after the meeting, or if someone asks "can you show me exactly what happens at each step." It's the same six steps as slide 14, with explicit in/decision/out for each.

For the talk track, the prose walkthroughs from slides 10 and 14 cover this material. The table adds precision for post-meeting reference. For a live walkthrough, go row by row using the same talking points as slide 14 — the table just lets the audience track the data values at each transition point.

**Key rows worth pausing on in a technical discussion:**

**Row 2 (Element Planner):**
> "This is where `billing.line_items` and `quota_attainment` are removed from the retrieval list entirely — not filtered after retrieval, removed before. The governance decision from upstream means the Orchestrator never even fetches those fields."

**Row 3 (Weight & Precedence):**
> "Trust = priority × precedence × freshness × confidence. That formula is auditable. The arbitration record for the ARR conflict — billing beats CRM, $48K beats $47.5K — lands in the audit sink immediately. If a compliance team asks why the agent acted on $48,000, the answer is in the log, not in an engineer's memory."

**Row 5 (Provenance Finalizer):**
> "The weighted mean comes to ~0.87 before the pull-down from the February QBR chunk and older vector context. Final package confidence: 0.82. That 0.82 is the number the AE sees and the number the learning loop associates with this assembly."

**Bottom tag line:**
> "Northwind · `renewal_risk_brief v2.1.0` · 12,000-token budget · assembled confidence 0.82 · every fact sourced and tagged."

---

## Transition to Q&A (into slide 17)

> "What you've seen is the architecture traced end to end through one real scenario. The recipe catalog ships with defaults built from what we know works in B2B SaaS — HubSpot, Salesforce, Procore — tuned to Adobe's mid-market motion during Phase 1.
>
> The question for you is: what is your highest-value question right now? Is it renewal? Expansion? Pipeline health for your forecast call? Because whatever it is, we can trace it through this same architecture, map it to a recipe, and show you exactly where in your current data landscape you have the signal to answer it — and where the gaps are that Phase 1 is built to find."

---

## Slide 18 — FAQ: common questions, canned answers

### 01 · How do multiple agents leverage the context layer? *(MULTI-AGENT)*

> "Each agent makes a call to `ctx.assemble` with its own question. The context layer is shared infrastructure — the Renewal Agent, the Prospecting Agent, and the CRM Hygiene Agent all call the same endpoint. They each get a different ContextPackage shaped by different recipes, but they all read from the same governed data, the same metric definitions, and the same account graph. No agent has its own copy of the data. That's what prevents the most common failure mode in multi-agent builds: two agents that have different answers about the same account because they're reading from different sources at different staleness levels."

### 02 · How would you build the roadmap for agents — what's the timeline? *(ROADMAP)*

> "Phase 1 is an assessment: we map the current state of your mid-market data, identify the highest-value context gaps, and define the first two or three recipes against your actual data stack. That's typically 60–90 days. Phase 2 is the build: the context layer in your cloud, the first agent — usually Renewal or Opportunity Prep — and the eval harness. Phase 3 is compound: more agents, more recipes, learning loops accumulating. The sequencing principle is context first, then agents. You don't get good agents without a good context layer, and you can't build a good context layer without knowing what your data actually looks like today."

### 03 · How would you build it for B2B vs B2C? *(SEGMENTS)*

> "The architecture is the same. What changes is the grain of the recipes. B2B mid-market is account and opportunity-level — the renewal brief is for an account with a name and an AE. B2C at scale means the grain is user-level or segment-level, and the lifecycle events shift: trial → convert, free → paid, dormant → reactivated. The core stack — intent parsing, identity resolution, governance, assembler, episodic memory — is identical. The recipes are different, the metric definitions are different, and the data sources shift from CRM-heavy to product telemetry-heavy. For Adobe, you have both motions — and the right design decision is whether the two share a context layer with different recipe libraries or run as separate instances. Phase 1 tells us which."

### 04 · How do you know if context is working — is it self-healing? *(OBSERVABILITY)*

> "Three signals. First: answer confidence scores — if your average package confidence is drifting down, something upstream changed: data freshness, a source going unavailable, CRM hygiene declining. Second: the eval harness runs continuous synthetic queries against known ground truth — the Northwind renewal question, with a known right answer, run on a schedule. If the answer changes unexpectedly, you see it before a rep does. Third: the learning loop health — if recipes are not improving, outcomes are not being logged or weight adjustments are not being promoted. It's not self-healing without human involvement — weight adjustments require a human to approve before they go live. But it is self-reporting. The system tells you where it's degrading."

### 05 · How would one maintain the system over time? *(OPERATIONS)*

> "Three maintenance surfaces. First: recipes — as the GTM motion evolves, recipes get updated in config. No code change, version-controlled, auditable. Second: metric definitions — when Finance redefines NRR or RevOps changes the ARR formula, that change lands in the Metrics Catalog once and propagates everywhere. Third: source connectors — as data sources come and go, the connectors layer updates. The context layer is decoupled from the data sources, so replacing a source doesn't break agents. What you do not maintain: per-agent retrieval logic, per-question prompt engineering, per-source confidence calibration. Those are in config, not in code."

### 06 · What does a phased rollout look like — what do you build first? *(ROLLOUT)*

> "Start with observation. Phase 1 runs queries against your existing data stack without agents making decisions — you see what the context layer would have produced for last quarter's renewals, and you compare it to what actually happened. That gives you ground truth before anything goes live. The first production agent is usually the one where the cost of a wrong answer is lowest and the cost of a missing answer is highest. For Adobe mid-market, that's typically the CRM Hygiene Agent — it improves data quality, which makes everything downstream better, and the failure mode is a missed note update, not a bad renewal call. Renewal and Opportunity Prep follow once the context layer has proven itself on data quality."

### 07 · How do you handle context drift or model updates without breaking live workflows? *(RESILIENCE)*

> "Two mechanisms. First: recipe versioning. When a recipe changes, it gets a new version number. Existing packages carry the recipe version that produced them — so a model update doesn't silently change what the Renewal Agent sees. You can run two recipe versions in parallel, compare outputs on synthetic queries, and promote deliberately. Second: the eval harness. Every model update triggers a full eval run against the synthetic ground truth suite before it reaches production. If the new model produces a different confidence score on the Northwind renewal question, you see it before it goes live. What we avoid: a single live recipe whose behavior changes implicitly when the underlying model updates."

### 08 · Who owns the context layer post-delivery — product, platform, or data? *(OWNERSHIP)*

> "The recommendation is platform — specifically the team that owns the CRM and data infrastructure today. The context layer is infrastructure: it runs in your cloud, reads from your data systems, and serves multiple product and GTM teams. Recipe ownership is a different question — recipes are owned by the GTM motion they encode. The renewal recipe is owned by the CSM or RevOps team that defines what a good renewal decision looks like. The context layer is the plumbing; the recipes are the business logic. Keeping those two ownership models separate is what makes the system maintainable as the org evolves and teams change."

---

## Transition out of slide 18 (close)

> "Those are the questions we hear most often. The ones that tend to come up after the first production deployment are the ones worth discussing: what signal is missing from the recipes, where CRM hygiene is creating noise, which recipe version should get promoted. Those are good problems to have — they mean the system is running.
>
> The next step is the Phase 1 assessment. We read your current data landscape, map it against the mid-market motion, and come back with a concrete picture of where the signal exists today and where the gaps are. That's what tells us which recipe to build first and how long Phase 2 takes.
>
> What questions do you have before we talk about what that looks like for Adobe?"

---

*Talk track updated June 2026 · For internal use · Ruvu · Deck source: Ruvu_Adobe_Deck_with_Phase1.pptx (Jun 25 2026, 19 slides) · Architecture sources: 3E-context-assembler.md, context-spine-architecture.html, ADR-0001 through ADR-0012*
