Conversations with Adobe:

---------- Forwarded message ---------
From: Ash Mohiuddin <ashfaq@ruvu.ai>
Date: Fri, Jun 19, 2026 at 1:41 AM
Subject: Data Quality Follow Up: Modernizing Selling
To: Nick Woo <nwoo@adobe.com>, <lammers@adobe.com>, mvalt@adobe.com <mvalt@adobe.com>, Sandeep Arora <Saarora@adobe.com>, Eduardo Deiros Collado <deirosco@adobe.com>
CC: Hirak Vora <hirak@ruvu.ai>


Christina, Nick, Meredith, & Eduardo,

Attaching three case studies as a follow-up from our conversation last week. Two are from the same Fortune 100 SaaS company (name withheld), one is from a mid-market B2B SaaS company. We've kept the names out but the outcomes are real.

Case Study 01 is a CSM intelligence agent built on a shared context layer. Field CSMs and AEs had no single place to understand account health before a QBR - everything was manual and disconnected from the system of record. The agent pulled account intelligence from CRM, training data, and product usage into one place. It became the highest-rated internal field tool with no mandate to adopt it. 200K+ selling hours reclaimed weekly across 25K users, and the team attributed roughly $190M in retained ARR to the churn reduction it enabled.

Case Study 02 is from the same company, focused on CRM data hygiene and seller trust. Reps were working from inconsistent account data, spending time validating information instead of selling, with low confidence in pipeline and forecasting as a result. We built workflows that drafted CRM updates, captured seller activity, and standardized records against the sales process so reps could focus on discovery and deal progression instead of data admin. The result was 3-4 hours saved per rep per week, fields going from 63% to 85% complete, and a 12-point improvement in seller trust in CRM data, validated via seller survey.

Case Study 03 is a mid-market story. Reps had complete data on fewer than half of their active opportunities, so the tools they were trying to use were producing bad outputs. We fixed CRM hygiene at the point of save rather than after the fact, rebuilt the lead-to-opportunity conversion logic so source attribution stayed intact, and unified calls, emails, and product usage signals into one context layer. The SDR agent that came after the data fix reached 4,400 qualified meetings per month - that number wasn't possible before the signal data was sorted.

All three cases speak to what came up in our conversation, particularly the point Christina made about getting accurate inputs in place first. Case Study 02 is the most direct response to that, and Case Study 03 shows what becomes possible on the other side of fixing the foundation.

We are also updating the data quality workstream in the engagement based on your feedback - specifically to cover seller-facing data consistency, signal capture gaps, and the readiness of what's already in the system before anything is layered on top.

Hirak has time with Sandeep set up next week to go deeper on the data and context layer architecture. If you have questions or want to get on a call, just let us know.

Attachment: ./RuVu_Adobe_CaseStudies (6-18-2026).pdf

---------


---------- Forwarded message ---------
From: Ash Mohiuddin <ashfaq@ruvu.ai>
Date: Mon, Jun 15, 2026 at 9:05 AM
Subject: Modernizing Mid-Market Selling
To: <lammers@adobe.com>, mvalt@adobe.com <mvalt@adobe.com>
CC: Nick Woo <nwoo@adobe.com>, Anna Gordon <anna@ruvu.ai>, Hirak Vora <hirak@ruvu.ai>, Eduardo Deiros Collado <deirosco@adobe.com>, Diane Lowe Caldwell <dlowe@adobe.com>


Hi Christina and Meredith,

Looking forward to seeing you both tomorrow at 11 a.m. in San Jose (I will be in person). I wanted to send over the draft proposal so you have a chance to look through it before we meet (see attachment). I believe you have seen a previous version Nick shared. 

A bit of background on me: I spent several years at Adobe as a GTM analytics executive, working closely with Nick and Maninder on DDOM. Most recently I was at HubSpot for three years, where I led a full transformation of how their sales and GTM motion runs with agents at the center. I started Ruvu to bring that same approach to other B2B SaaS companies, covering the full GTM motion from sales through renewals.

Nick and I have been working on this proposal over the last three weeks. Here is what it the approach:

- A current state assessment of how the mid-market motion actually works today. We get close to the reps to understand what each role spends time on, what the jobs are by role, and what is really happening in the field before anything gets designed.
- A data and AI readiness assessment covering what the CRM and signal data looks like, where the gaps are, and what needs to be in place before agents can do anything useful.
-Define a future state operating model detailing who runs the process, how it gets measured and implemented, and clear roles/responsibilities. 
- A prioritized set of recommendations on where to start, with use cases ranked by impact and readiness and a clear view on what to buy, what to build, and in what order.

Tomorrow I would love to hear your perspective on what good looks like for mid-market selling, what matters most to you and your teams, and where you see the biggest opportunity. We are still shaping Phase 1 and your input will directly inform how we scope it.

See you tomorrow.

Attachment: ./Ruvu_Adobe_Modernizing_Selling_Phase1_Draft_6-25-2026.pdf


---------


Ash Mohiuddin
Attachments
Wed, Jun 10, 9:51 PM (11 days ago)
to me, Hirak, sukumar, Anna

Ravi, Sukumar,Hirak --

Attached is a rough draft of the Context Layer deck. Treat it as a working document. Content and structure will keep changing.

We have two things to deliver. 

First is a client-facing deck. Second is a working architecture and a functional product with agents. We need to get aligned on our strategy and approach before anyone starts building.

WHAT WE ARE BUILDING

The thesis, in Hirak's words: agents don't fail at reasoning, they fail at context. Every agent runtime -- Agentforce, Sierra, Glean, custom builds -- sits on the same handful of frontier models. Reasoning quality is converging. Switching cost on the agent is falling toward zero. The governed, resolved, provenance-tagged context the agent reasons over is not commoditizing. That is the asset. That is what we build.

The product is a context layer with six storage layers (semantic, knowledge graph, vector, documents, episodic memory, user/session) sitting under a resolution and assembly spine. The spine is the part most architecture diagrams forget to draw. It decomposes the question, resolves identity to a canonical ID, retrieves from all layers in parallel scoped by that ID and the caller's permissions, ranks against a token budget, and assembles one grounded package with provenance on every fact. The agent never sees a database. It sees eight typed tools.

Real GTM questions decompose into all four retrieval types at once -- metric, relational, semantic, and episodic. That is why the layer above them is where the engineering actually lives.

ADOBE GOES FIRST, AND THIS SHAPES THE BUILD ORDER

Adobe wants to use this for their individual business (B2C) first, with B2B as the follow-on. This changes the sequence.

The first entity model is the individual graph, not the account graph. User to consent to behavior to purchase history to lifecycle stage. Identity resolution starts at the individual grain -- resolving a subscriber across Creative Cloud, Document Cloud, and Experience Cloud is the first hard problem. Privacy controls (GDPR, CCPA, consent state, purpose limitation) are first-class from day one, not a phase two item.

After Adobe, we go to Canva, then Docusign. Canva is a B2B/B2C hybrid. Docusign is where the agreement itself becomes the context signal.


THREE THINGS WE NEED TO ALIGN ON BEFORE WE WRITE CODE

1. Architecture and stack choices
The deck has the full reference architecture. Ravi and Sukumar, I need your read on where we start lean versus where we need production-grade from the beginning. Specifically: pgvector versus Qdrant for the vector layer, Kuzu versus Neo4j for the graph, and whether we run Splink for entity resolution in phase one or use deterministic-only matching to start.

2. Who owns what
My current thinking is that Ravi and Sukumar own the spine -- the resolution service, the assembly logic, the MCP server, and the data models. Junior engineers own ingestion connectors, the eval harness, and the front-end surfaces. Push back on this if it does not match how you see it.

3. The minimum build that is credible for the Adobe meeting
We do not need everything. We need enough to show Adobe a live demo of the individual context layer answering a real question about their B2C subscribers, with provenance on every number. What is that minimum, and what does it take to get there?

The eval harness is not an afterthought. It ships in phase one: golden questions, provenance coverage, freshness SLA, answer-to-action rate, agent quality scores, and resolution drift monitoring.

Attachments: ./context-layer-pitch-deck-v3.html, ./The_Context_Layer_GTM (1).pptx