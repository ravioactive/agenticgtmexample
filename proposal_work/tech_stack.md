### **Part 2: Frameworks, Tools, and Methodology for the Deliverables**

To build the architecture proposed in the [Adobe\_Ch12Proposal\_hv Deck](https://docs.google.com/presentation/d/18By0R4cvM2zz0i1YoM-YUsuhj3uH2xfhyH03fbImvGQ/edit#slide=id.g3f69f641bbe_0_10417), you need a highly specific set of enterprise tools that bridge Microsoft 365 and Azure Databricks.

#### **For Deliverable 1 (AI-Native Data & Context Foundation)**

* **Methodology:** **DataOps & Medallion Architecture (Lakehouse Pattern).** You are not building an app; you are building governed data pipelines.  
* **Core Tools:**  
  * **Azure Databricks & Delta Lake:** The required foundation for L0–L5 data processing and hosting the semantic tables (Data Dictionary, Query Library).  
  * **Databricks Unity Catalog:** The absolute necessity for enforcing the "Zero RBAC violations" metric. This is where row-level and column-level security is managed.  
  * **Microsoft Purview (or similar Data Governance tool):** Used in conjunction with the Adobe Privacy team for the automated sensitive-information redaction engine before ingesting SharePoint data.  
* **Evaluation Framework (The Live Harness):**  
  * **DeepEval or Arize AI (or custom LLM-as-a-judge framework):** To build the automated scoring engine that tests for the 95% accuracy metric (Faithfulness and Answer Correctness against the L2/L3 data).  
  * **Databricks System Tables (Billing/Usage):** To instrument the per-query cost ceiling and the P95 latency tracking.

#### **For Deliverable 2 (GTM Agentic Use Cases & Delivery Platform)**

* **Methodology:** **Declarative Copilot Development & Configuration Waves.** You are building 4 core skills and rolling them out via configuration, avoiding the "20 agent" sprawl trap.  
* **Core Tools:**  
  * **Microsoft Copilot Studio & Model Context Protocol (MCP):** Recent advancements allow Microsoft Copilot Studio to connect directly to **Databricks Managed MCP Servers**. This is the exact toolchain required to integrate Copilot with the governed Databricks functions, Unity Catalog, and the Query Library securely.  
  * **Claude Projects / Anthropic Console:** For building the RTM/Domain Knowledge Hubs. The "Exportable Blueprint" methodology requires storing system prompts, source maps, and retrieval configurations as external JSON/YAML configurations rather than hardcoding them into the Anthropic UI.  
  * **Azure Sentinel / SIEM:** For the observability architecture. The session logs, tool execution traces, and hallucination detection metrics must be piped here for IT Security compliance.  
  * **Azure Durable Functions (or Databricks Workflows):** Required to handle the asynchronous generation of PPTX decks and Power BI dashboards to bypass the 8-second synchronous latency constraint.