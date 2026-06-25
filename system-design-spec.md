This plan is structured as a **System Design Specification** document. It focuses on functional behavior and component interlocks, explicitly excluding vendor choices (e.g., Neo4j vs. Kuzu) so you can focus on the *what* and *how it connects*.

You can copy the section below into a new tab titled **"System Design Spec: The Context Spine."**\-----System Design Spec: The Context Spine1. The Spine Request Lifecycle (Interlock Diagram)

The "Spine" acts as the middleware between the user/agent request and the underlying data storage. All components must function in this specific sequence to maintain provenance and security:

1. **Decomposition & Intent Parsing:** Receives natural language \-\> Extracts Entities/Metrics \-\> Identifies Scope.  
2. **Identity Resolution:** Takes extracted entities \-\> Resolves to a *Canonical ID* (e.g., merging "Acme Corp" and "acme.com" into one ID).  
3. **Governance & Access Control:** Intercepts the Canonical ID \-\> Verifies permissions (RBAC/ABAC) based on the *Caller Identity*.  
4. **Orchestrated Retrieval:** Fetches data from parallel storage layers (Semantic, Graph, Vector, Docs, Episodic) based on the authorized Canonical ID.  
5. **Context Assembly:** Aggregates, ranks, and filters raw data \-\> Tags with Provenance (source, freshness, lineage) \-\> Packages to Token Budget \-\> Returns to Agent.

---

**Architectural Principles**

* **\[AI Recommendation: Architectural Decision\]** Adhere to a "Vendor-Agnostic Spine" strategy: Build core components (Canonical Registry, Context Assembly, Governance Interceptor) in-house to ensure portability; outsource commodity infrastructure (Vector DBs, Matching Algorithms) to maintain flexibility.

2\. Component Functional Specs

A. Intent Parser & Decomposition Engine

* **Functional Goal:** Transform natural language queries into machine-readable "intent objects." It must perform schema alignment (mapping user-phrased metrics to the canonical definitions in the Semantic Layer) and extract the specific "customer grain" (Individual vs. Account) required for the current request.  
* **Interlock:** It does not query data. It produces the `Request Context` (Intent, Entities, Grain) which the Identity Resolution service uses as its input.  
* **Key Requirements:**  
  * Must identify the `bi-temporal` nature of the question (e.g., "pipeline as of forecast lock").  
  * Must separate the "Question" from the "Caller Identity" metadata.  
  * Must decompose queries into specific components: metric, dimensions, grain, and as-of time.

B. Identity Resolution Service

* **Functional Goal:** Serve as the "Canonical Truth" service. It maps disparate, non-standard identifiers from source systems (Dynamics CRM, Product Logs, etc.) to a singular, stable `Canonical ID`.  
* **Interlock:** Every downstream retrieval must be keyed to this `Canonical ID`. If resolution fails or is ambiguous (e.g., "Which Acme?"), it must trigger a "Resolution Exception" back to the orchestrator rather than returning partial/wrong data.  
* **Key Requirements:**  
  * Maintain an ID Registry (Cross-reference table).  
  * Support fuzzy-match logic for B2C individuals (PII-safe) and deterministic logic for B2B accounts.  
  * Must utilize deterministic rules and probabilistic matching (e.g., Splink) with explainable match weights. Below-threshold pairs should be routed to a human review queue.  
  * **\[AI Recommendation: Operational Logic\]** If ID matches fall below the defined probabilistic threshold (e.g., Splink \< 0.9), trigger a "Resolution Exception" workflow. Flag for human review via an MCP-compatible task queue (e.g., Jira/Slack) linked to the Canonical ID Registry.

C. Permission & Governance Interceptor

* **Functional Goal:** Enforce "Policy below the prompt." This component acts as a mandatory filter between the Identity Resolution service and the Orchestrator. It evaluates the `Canonical ID` \+ `Caller Identity` against the defined RBAC/ABAC (Role/Org/Deal-team scoping).  
* **Interlock:** It acts as a guardrail. If the caller does not have permissions for the resolved `Canonical ID`, the request is dropped *before* the retrieval orchestrator initiates a data fetch.  
* **Key Requirements:**  
  * Must handle B2C privacy constraints (GDPR/CCPA "purpose limitation").  
  * Must return a "deny" signal that is auditable in the system logs.

D. Retrieval Orchestrator (The "Parallel Fetcher")

* **Functional Goal:** Execute data retrieval across the six storage layers simultaneously. It manages the lifecycle of a query: firing async calls to storage layers (Semantic, Graph, Vector, Documents, Episodic, User/Session) and aggregating the results into a unified raw data structure.  
* **Interlock:** It respects the `Token Budget` provided by the assembler. If storage layers return data exceeding the budget, the Orchestrator applies pre-defined ranking rules (e.g., "Semantic data has priority over Vector embeddings").  
* **Key Requirements:**  
  * Handle "partial failures" (e.g., if the Vector DB times out, return a status flag rather than failing the entire request).  
  * Inject `freshness` and `source` headers for every piece of raw data returned.  
  * Must implement per-layer timeouts to maintain system responsiveness.  
  * **\[AI Recommendation: Operational Logic\]** If data exceeds the defined Freshness SLA, implement a "Degraded Graceful" policy: allow the query to proceed, but append a "Stale" metadata flag to the Provenance Tag in the output.  
  * **\[AI Recommendation: Operational Logic\]** Implement a "Source Precedence Hierarchy" codified as configuration-as-code in the Semantic Layer to handle conflicting values (e.g., CRM vs. CPQ). Arbitration rules must be logged in the System Audit Log.

E. Context Assembler & Provenance Tagger

* **Functional Goal:** Final packaging. It receives raw data blocks, converts them into a standardized LLM-readable format (JSON/MCP tool output), and attaches verifiable "provenance" (Source, As-of date, Freshness, Lineage ID).  
* **Interlock:** It is the final gatekeeper. It must ensure the final package is compliant with the agent's input schema and token constraints.  
* **Key Requirements:**  
  * Tag every fact with its `Provenance ID`.  
  * Generate a `Self-Describing Output`: The agent must receive not just the answer, but the "receipts" (System, Freshness, confidence score).  
  * Must use trust-per-token greedy packing to optimize data selection within the token budget.

---

3\. Governance & System Observability

* **Audit Logger:** Every request must generate an immutable, queryable log entry capturing the full lineage of the assembly. This log must record: `[Request ID]`, `[Caller ID]`, `[Canonical ID]`, `[Requested Metrics]`, `[Sources Retrieved]`, and `[Provenance Tags]`. The audit system must be designed so that compliance review functions as a system query rather than a manual research project, providing an indisputable record of which agent assembled what context, for whom, and what it produced.  
* **Drift Monitor:** The system must capture "Resolution Drift"—how often the ID resolver merges entities incorrectly or fails to find a canonical link.  
* **Freshness SLA:** Components must check the `as-of` timestamp of retrieved data against the `Freshness SLA` requirement. If the data is older than the SLA allows, the Orchestrator must attempt a dynamic refresh (or flag the data as stale).

### Open Questions & Recommended Approaches

While the System Design Spec provides the structural backbone, the following operational questions remain open and require decision-making during implementation.

1. **1\. Strategy for 'Identity Resolution' Exceptions**  
   * **Question:** How does the system handle matches that fall below the probabilistic threshold (e.g., Splink scores \< 0.9) to avoid silent errors?  
   * **Recommended Approach (Added from AI recommendation):** Implement a dedicated 'Resolution Exception' workflow. Rather than discarding the data or defaulting to a 'new entity', flag the pair for human review. Route these via an MCP-compatible task queue (e.g., Jira or Slack integration), linking the record back to the specific Canonical ID Registry entry for quick remediation.  
2. **2\. Fallback Policy for 'Freshness SLA' Breaches**  
   * **Question:** If the Orchestrator determines data is older than the required Freshness SLA, should it block the query or return the data?  
   * **Recommended Approach (Added from AI recommendation):** Adopt a 'Degraded Graceful' policy. Do not block the query; instead, attach a 'Stale' metadata flag to the Provenance Tag in the final Context Assembly. This ensures the agent is aware of the data age and can include a disclaimer (e.g., "Data as of \[Time\], which exceeds the desired freshness SLA") in its response to the user.  
3. **3\. Codifying Precedence Logic**  
   * **Question:** When conflicting sources (e.g., CRM vs. CPQ) provide different values for the same metric, how is the 'Truth' selected?  
   * **Recommended Approach (Added from AI recommendation):** Define a 'Source Precedence Hierarchy' codified as configuration-as-code within the Semantic Layer. For example: CRM \= Absolute Truth for Account Names; Usage Data \= Absolute Truth for Engagement frequency. Avoid implicit or silent arbitration; require the Precedence Policy to be auditable via the System Audit Log.  
4. **4\. 'Buy vs. Build' Framework for Core Components**  
   * **Question:** Which components should be off-the-shelf vendor solutions vs. proprietary in-house builds?  
   * **Recommended Approach (Added from AI recommendation):** Maintain a 'Vendor-Agnostic Spine'. Purchase specialized 'plumbing' components (e.g., Vector DBs for storage, Splink for matching algorithms) where the 'moat' is not in the software itself. Build the 'Canonical Registry', 'Context Assembly Orchestrator', and 'Governance Interceptor' in-house. This ensures the context layer remains portable if the underlying LLM or vector vendor changes in the future.

### Technical Implementation & Build Decisions

5. **1\. Vector Stack Selection:** pgvector (infrastructure simplification) vs. Qdrant (high-performance vector search).  
6. **2\. Graph Stack Selection:** Kuzu (lean pilot approach) vs. Neo4j (production-grade enterprise RBAC).  
7. **3\. Entity Resolution Strategy:** Deterministic-only matching vs. incorporating Splink (probabilistic) in Phase 1\.  
8. **4\. Ownership & R\&R:** Confirm alignment on Spine ownership (Ravi \+ Sukumar for resolution/assembly/MCP) vs. Support ownership (Juniors for ingestion/eval/frontend).  
9. **5\. Eval Harness:** Formalize the requirement to ship the evaluation harness in Phase 1 (incorporating golden questions, provenance coverage, freshness SLA, and resolution drift monitoring).

