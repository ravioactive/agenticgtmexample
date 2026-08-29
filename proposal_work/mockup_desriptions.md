### **Deliverable 1: AI-Native Data & Context Foundation**

* **Mockup 1: Target-State Architecture Blueprint**
A comprehensive system diagram mapping the L0–L5 Medallion architecture on Azure Databricks, Unity Catalog RBAC enforcement, and MCP bridging.
* **Demo Focus:** Walk through the data flow from raw ingestion (L0) to the MCP gateway, visually proving that un-permissioned data cannot bypass RBAC to reach M365 Copilot.


* **Mockup 2: Context Curation & Privacy Workflow UI**
An administrative web interface displaying the Business Context Repository's intake queue, automated redaction tags, and approval controls.
* **Demo Focus:** Show a raw draft concept from SharePoint, highlight where the Privacy engine auto-redacted PII, and demonstrate a named SME clicking "Approve" to mark it "Agent-Ready."


* **Mockup 3: Live Evaluation & Scorecard Dashboard**
An executive monitoring dashboard visualizing real-time metrics against the strict "Live Bar" criteria and outcome targets.
* **Demo Focus:** Run a live automated test suite and watch live gauges update to show Accuracy ($\ge 95\%$), P95 Latency ($<8\text{s}$), and a "Pass" indicator for Zero RBAC Violations.



---

### **Deliverable 2: GTM Agentic Use Cases & Delivery Platform**

* **Mockup 4: Pipeline / Bookings Copilot Skill**
An M365 Copilot chat interface tailored for sales leadership and ops.
* **Demo Focus:** Display a stalled-deal alert appearing in the chat flow, followed seamlessly by the generation of an inline-drafted leadership briefing email.


* **Mockup 5: Retention Risk Copilot Skill**
An M365 Copilot chat interface designed for customer success and renewal managers.
* **Demo Focus:** Prompt the agent for at-risk accounts to generate a risk-ranked list and a dynamically rendered QBR health slide.


* **Mockup 6: Accounts & Briefing Copilot Skill**
An M365 Copilot chat interface built for account managers and field sellers.
* **Demo Focus:** Generate an automated pre-call prep brief that pulls directly from Dynamics CRM and Chorus conversational intelligence.


* **Mockup 7: Analyst Ops Copilot Skill**
An M365 Copilot chat interface for analysts automating run-the-business (RTB) tasks.
* **Demo Focus:** Demonstrate asynchronous rendering by requesting a multi-slide QBR deck, receiving an instant acknowledgment, and showing a background notification pinging the user when the PPTX file is fully generated seconds later.


* **Mockup 8: Claude Project Domain Hub Workspace**
The UI of a specialized Claude Project acting as an internal thought partner for analysts and RTM owners.
* **Demo Focus:** Simulate a scenario-planning conversation (e.g., territory adjustments) and hover over inline citation tags linking back to Jira epics and stakeholder transcripts to prove grounded reasoning.


* **Mockup 9: M365 Copilot Single Entry Point & Routing**
The main end-user conversational interface inside Microsoft Teams/Copilot demonstrating intent classification.
* **Demo Focus:** Show an Executive receiving a high-level summary for a pipeline query, then show an Analyst asking the exact same question and receiving a granular data table with drift flags—proving background intent-routing and persona adaptation.


* **Mockup 10: Observability Console & Skill Registry**
A backend CoE governance dashboard showing active agent sessions, cost controls, and the centralized Skill Registry.
* **Demo Focus:** Simulate a high-compute query getting intercepted and blocked by the Cost Guardrail Enforcer before execution, returning a graceful error to the user while sending an alert trace to Azure Sentinel.