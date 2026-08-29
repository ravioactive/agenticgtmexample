# What building an agent actually requires

*Framing note for Ravi — this is the reasoning behind the deck, not the deck itself. Use it to steer the conversation; send the slides.*

## 1. What BV actually asked, and why the deck did not already answer it

BV asked two things in one sentence: what comprises the agent build, and why does something you are confident about take months. They are not the same question, and the second is the one that matters.

The existing deck answers the agent as a **runtime artifact**. Slide 19 traces one request through seven steps with latencies. Slide 15 shows the context layer feeding it. Both are good, and neither answers BV, because BV is asking about the agent as a **delivered capability inside a governed enterprise**. Nothing in the deck covers the distance between "the code works" and "four hundred people across five routes to market trust the answer and Security has signed the release".

That gap is the whole answer. The deck showed anatomy; BV asked about delivery.

## 2. The arithmetic that settles it

Decomposing the plan into BV's own terms:

| | Person-weeks | Hours | Share |
|---|---|---|---|
| **Build — the agent itself** | 38.00 | 1,520 | 22% |
| Govern — access, permissions, enforcement | 26.80 | 1,072 | 15% |
| Prove — the evaluation loop | 30.70 | 1,228 | 17% |
| Roll out — five routes to market | 25.00 | 1,000 | 14% |
| Foundation — context layer, architecture, data readiness | 55.67 | 2,227 | 32% |
| **Total** | **176.17** | **7,047** | |

**The build is 22% of the programme.** The three paths Ravi named come to 82.50 person-weeks — **2.17 times the build**. On top of that sit **14 weeks** of approval time owned by Adobe IT, Privacy, IT Security and the AI Council, which no amount of Ruvu staffing compresses.

## 3. The reframe to hold in the room

Do not answer "there is hidden work we did not mention". That reads as a walk-back and invites a line-by-line audit of the price.

Answer instead: **the build was never the long pole — Adobe's acceptance bar is.** Four criteria in Adobe's own BRD do the damage:

- at least 95% accuracy, measured against an owner-approved answer key
- under 8 seconds at the 95th percentile
- at least 5 of 8 non-technical users succeeding unassisted
- zero access-control violations

Any one of those turns a four-week build into a programme. Accuracy needs a versioned test set and an approved key per capability per route. Zero violations needs identity carried into the query and evidence that it held. Five-of-eight needs a facilitated panel with real users. Adobe wrote the bar; the bar is what costs the months. That is a scope conversation, not a defensive one.

The sentence to say out loud: *"We could build the four skills in about six weeks. Proving they meet your bar, on your data, under your governance, for five routes to market, is the other nine tenths."*

## 4. What the agent is actually made of

Twelve components, 38.00 person-weeks, 1,520 hours. This is the part BV asked about directly and it should be answered directly and with pride — it is real engineering, not a wrapper.

| Component | What it is | Person-weeks | Hours |
|---|---|---|---|
| **Databricks MCP connectors** | The connector from Copilot into governed Databricks data, on an approved MCP pattern. | 4.00 | 160 |
| **Intent-routing orchestrator** | The router: an intent taxonomy and classifier that decides which skill answers. | 4.00 | 160 |
| **Analyst operations skill** | Capability four: RTB review deck, QBR pack, drift and anomaly flags. | 4.00 | 160 |
| **Artifact generators** | The generators that turn an answer into a Power BI view, a deck or an email draft. | 3.50 | 140 |
| **Skill framework and scaffold** | The shared scaffold every skill reuses: packaging format, invocation contract, deployment path. | 3.00 | 120 |
| **Pipeline and bookings skill** | Capability one: coverage, stalled deals, forecast variance, leadership email draft. | 3.00 | 120 |
| **Retention risk skill** | Capability two: risk-ranked accounts, QBR health slide, outreach draft. | 3.00 | 120 |
| **Accounts and briefing skill** | Capability three: account briefing, call-prep notes, top-account list, risk flags. | 3.00 | 120 |
| **Front-end surfaces and output templates** | The surfaces a user actually reads: answer layout, refusal and withholding behaviour. | 3.00 | 120 |
| **Hub template definition** | The hub template: source types, owner model, access pattern, refresh cadence. | 3.00 | 120 |
| **Persona-framing engine** | Persona framing: the same governed answer, shaped for who asked. | 2.50 | 100 |
| **Hub and front-door handoff boundary** | The boundary deciding which questions belong in a hub and which at the front door. | 2.00 | 80 |

Two things to draw out. First, only four of the twelve are the capabilities themselves; the other eight are the scaffold, the router, the connector, the generators and the surfaces — built once and reused, which is the anti-multiplication argument the deck already makes on slide 30. Second, none of these twelve can be demonstrated to anyone until the governance path has cleared, which is why build effort and build calendar are different numbers.

## 5. The three paths, and why each one holds velocity

### (a) Govern — 26.80 person-weeks

Access and permissions have to be provisioned, deployed, enforced **and verifiably evidenced** by the team that owns governance. The work is not requesting access; it is proving enforcement holds under agent access and producing the pack that lets Security sign a release.

| Component | What it is | Person-weeks | Hours |
|---|---|---|---|
| **Sensitive-information detection and redaction** | Detection and redaction applied before any draft context row is written, tuned with Adobe Privacy. | 4.00 | 160 |
| **RBAC enforcement validation** | Prove Unity Catalog row/column security and Entra pass-through hold under agent access. | 3.00 | 120 |
| **IT Security evidence package** | Audit logging, access evidence and the verification pack that supports the agent-publishing gate. | 3.00 | 120 |
| **Azure Sentinel integration** | Agent telemetry into the enterprise SIEM in real time. | 3.00 | 120 |
| **Skill registry** | Invocation rules, version control and lifecycle state for every skill in the estate. | 3.00 | 120 |
| **Agent packaging and publishing** | Copilot Studio packaging and the handoff through which Adobe publishes each release. | 2.50 | 100 |
| **Lifecycle and deprecation policy** | How a skill is promoted, versioned, deprecated and removed, and who decides. | 2.30 | 92 |
| **Redaction test evidence and tuning** | Test corpus, false-positive and false-negative evidence, tuning rounds with Privacy. | 2.00 | 80 |
| **Identity pass-through end to end** | The asking user's identity carried into the query so access control applies at the data, not the prompt. | 2.00 | 80 |
| **RBAC test suite** | Automated boundary tests proving zero unauthorised exposure across the test set. | 2.00 | 80 |

The dependency: four separate Adobe bodies each own a decision here, and three of them gate work that cannot start without them.

### (b) Prove — 30.70 person-weeks

This is the path Ravi described in most detail and it is the one most likely to be underestimated by a reader, because it looks like testing and it is not. It is a round trip through production behaviour, and every hop needs an Adobe counterpart who knows the platform.

| Step | Who does it | Why it is not instant |
|---|---|---|
| A user asks something and the answer is wrong or withheld | Adobe user, on Adobe’s platform | The behaviour only exists in production. It cannot be reproduced from a spec. |
| Find the trace behind that answer | Ruvu, using session and tool-call tracing | Requires the tracer to be live, which requires the AI Council gate to have cleared. |
| Decide whether it is a real defect or a definition dispute | Adobe RTM owner with Ruvu | Most “wrong answers” at this layer are two teams meaning different things by one metric. |
| Promote the trace to an evaluation case and author the answer key | Ruvu proposes, Adobe RTM owner approves | An eval without an owner-approved key proves nothing. |
| Fix the skill, the context or the routing | Ruvu | The only step in the loop that is purely build work. |
| Re-run the versioned test set and confirm no regression | Ruvu, on the harness | Confirms the fix and that nothing else broke. |
| Redeploy and verify in production | Ruvu, published through Adobe | Publishing runs through the IT Security gate each time. |

| Component | What it is | Person-weeks | Hours |
|---|---|---|---|
| **Human evaluation protocol and rounds** | Protocol kit plus the facilitated rounds that test whether 5 of 8 non-technical users succeed unassisted. | 8.00 | 320 |
| **Evaluation harness engine** | The runner that executes a versioned test set against a capability and records accuracy, latency, cost and citations. | 4.00 | 160 |
| **Session and tool-call tracer** | Turn-by-turn session logging and tool execution tracing for every request. | 3.50 | 140 |
| **Answer-key authoring** | Defensible answer key per capability, proposed by us and approved by the RTM owner. | 3.20 | 128 |
| **Test-question generator and versioned sets** | Generation and version control of test sets per capability. | 3.00 | 120 |
| **Citation validation and hallucination detection** | Check that every claim resolves to a governed source before the answer is returned. | 3.00 | 120 |
| **Accuracy, latency and cost scoring** | Scoring against the answer key, P95 latency measurement and per-query cost metering. | 2.50 | 100 |
| **Routing-quality measurement** | Measure whether questions reach the right skill, and what happens when they do not. | 2.00 | 80 |
| **Baseline intake** | Collect Adobe baselines with named measurement owners — the precondition for any target. | 1.50 | 60 |

The velocity risk is specific: **the loop cannot run faster than Adobe can identify the right trace and confirm the right answer.** A defect found on Monday that waits nine days for an RTM owner to confirm what the metric should have said is a nine-day defect regardless of how fast the fix is.

### (c) Roll out — 25.00 person-weeks

Reaching hundreds of users across five routes is not a turn-key deployment. It needs a sequence, qualification gates before each audience grows, and enough observability to tell whether the last wave is safe to build on.

| Wave | Routes | What it is |
|---|---|---|
| **Wave 01** | SMB | the pathfinder — all four capabilities and one hub, end to end through acceptance |
| **Wave 02** | X-RTM, CORP | the first proof it travels; context, personas and routing weights move |
| **Wave 03** | EDU | heavier definition variance, sequenced behind its own owner reviews |
| **Wave 04** | Channel | sequenced to its own Layer 2 readiness and a reseller motion that reports differently |

| Component | What it is | Person-weeks | Hours |
|---|---|---|---|
| **Per-RTM skill configuration** | Configure the four skills for each RTM rather than cloning agents — the anti-multiplication position. | 6.00 | 240 |
| **Skill certification against the live bar** | Run each skill-RTM pair through the harness until accuracy, latency, usability and access criteria all pass. | 4.00 | 160 |
| **Hub exemplar builds** | Two hubs built to the template as working exemplars; Adobe replicates the rest. | 3.00 | 120 |
| **Cost guardrail enforcer** | Per-query cost ceiling, partition enforcement and the quarterly cost-per-active-user review. | 3.00 | 120 |
| **Agent consolidation roadmap** | Consolidation candidates across Tron agents and the 52 dashboards, sequenced against Adobe's deprecation gates. Adobe decides what retires. | 3.00 | 120 |
| **Portable implementation blueprint** | Domain assets, source mappings, operating instructions, retrieval config, evaluation questions and ownership metadata separated from any vendor implementation. | 2.00 | 80 |
| **Hub readiness acceptance tests** | Representative questions from RTM owners, analysts, data engineers and RevOps, run against each hub. | 2.00 | 80 |
| **Cost telemetry from system tables** | Databricks System Tables wired into the cost view so the guardrail measures something real. | 2.00 | 80 |

Each wave repeats a qualification cycle: configure the context and personas for that route, run the test set, clear the bar, then widen the audience. The pattern is not rebuilt, but the proof is redone — that is the cost that scales with routes.

## 6. The joint operating model

Two of the three paths depend on Adobe responding. State that as a shared obligation with named owners, not as a caveat. The point is not to pre-allocate blame; it is that these turnarounds are what makes the timeline achievable, and they belong in the plan rather than in a risk register.

| Adobe owner | Decision they own | Assumed turnaround | What stalls without it |
|---|---|---|---|
| **Adobe IT** | Environment and access provisioning — Workspace, Unity Catalog roles, Entra identities, repo and CI onboarding inside the tenancy. | 2 weeks | Nothing starts. This gate heads the critical path. |
| **Adobe Privacy** | Redaction policy approval — What counts as sensitive, and what the redaction rule is. Adobe owns the definition; we build the detection, the filtering and the tests. | 3 weeks | No context row can be written, so the context layer stalls. |
| **Adobe CoE** | Baseline metrics provision — The current adoption, analyst-hours and cycle-time numbers every target is set against. | 2 weeks | Targets cannot be proposed, so the measurement framework has nothing to hold. |
| **RTM owners** | Definition approvals — Sign-off that a concept, metric or answer key is correct for that route to market. | throughput-bound | Throughput-bound rather than a fixed wait: paced by how fast reviewers clear the queue. This is the one that scales with rollout. |
| **Adobe IT Security** | Agent-publishing approval — Audit logging, access evidence and the verification pack behind each release. | 3 weeks | The agent cannot be published, so nothing reaches a user. |
| **Adobe AI Council** | Session-data retention — Whether turn-by-turn session data may be captured and kept. | 4 weeks | Tracing stays off, so the evaluation loop has nothing to learn from. |

Fixed approval time totals **14 weeks**. The RTM-owner queue is the one that does not have a fixed duration: it is paced by reviewer capacity, and it is the only Adobe dependency that grows as rollout widens. If one thing is worth negotiating in the next session, it is named reviewers per route with an agreed response window.

## 7. What to ask for at the end

Close on three asks, all small and all specific:

1. **Named counterparts per route to market**, with an agreed turnaround for definition and answer-key approvals. This is the single largest lever on velocity.
2. **The AI Council decision on session-data retention, brought forward.** Tracing is the input to the entire evaluation loop; every week it is deferred is a week the loop cannot learn.
3. **A standing security review slot** rather than a per-release submission, so publishing is a scheduled event rather than a queue.

---

*Every figure here is computed from the staffing ledger. Build components and effort come from the work-package model; approval durations from the gate model; wave structure from slide 32 of the proposal deck.*