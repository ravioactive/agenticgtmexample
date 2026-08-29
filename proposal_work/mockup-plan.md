# Mockup Plan — Adobe GTM Agentic Insights Proposal

Status: plan for approval. No assets built yet.
Sources read: `items_to_build_and_mockups.xlsx` (sheet 1, col F + BOM columns), `mockup_desriptions.md`,
`project_build_context.md`, `tech_stack.md`, `Adobe_Ch12Proposal_Master.pptx` slides 7–12 and 18–24.
Decisions locked with Arun: 6 consolidated assets · Adobe-plausible fictional data · pixel-faithful
M365 Copilot chrome.

**Naming convention used throughout this document.**
- **Mockup 1 … Mockup 6** = the six assets we will build and ship.
- **col-F M1 … col-F M10** = the ten mockup rows described in column F of the spreadsheet.
Mockups 1, 2 and 3 map one-to-one onto col-F M1, M2, M3. Mockups 4, 5 and 6 are the consolidation.

---

## 1. Consolidation: 10 col-F rows + 10 BOM items → Mockups 1–6

Column F already bundles BOM items into rows (BOM 1.3→col-F M2, BOM 1.5→col-F M3, BOM 2.5→col-F M10).
The consolidation below goes one step further and merges the five col-F rows that render the *same surface*.

| Ship as | Title | Covers col-F rows | Covers BOM items | Surface | Palette |
|---|---|---|---|---|---|
| **Mockup 1** | Foundation Blueprint + live RBAC trace | M1 | D1.1 Architecture & Data Foundation | System diagram (inline SVG) | Ruvu dark |
| **Mockup 2** | Context Curation & Privacy Console | M2 | D1.2 Context & Semantic Repository, D1.3 Privacy & Security Guardrails | Admin web UI | Ruvu dark |
| **Mockup 3** | Live Evaluation Scorecard | M3 | D1.4 Live Evaluation Harness, D1.5 Business Target & L3 Roadmap | Exec dashboard | Ruvu dark |
| **Mockup 4** | The Single Front Door | **M4, M5, M6, M7, M9** | D2.1 Packaged Copilot Skills Engine, D2.3 M365 Copilot Single Entry Point | M365 Copilot in Teams | Fluent light, in dark frame |
| **Mockup 5** | Claude Domain Hub + handoff boundary | M8 | D2.2 RTM / Domain Knowledge Hubs | Claude Project workspace | Claude-native, in dark frame |
| **Mockup 6** | Observability Console, Skill Registry, Cost Guardrail | M10 | D2.4 Observability & Cost Control, D2.5 Governance & Lifecycle Kit | Backend CoE console | Ruvu dark |

**Why Mockup 4 merges five col-F rows.** M4/M5/M6/M7 are four conversations in one chat window; M9 is the
routing frame around them. Rendered as five separate screenshots they read as five products — which is
the "multiplication trap" slide 22 spends a whole page rejecting. Rendered as one window with four threads
sharing one skill palette and one routing ribbon, the asset *is* the argument: four skills, one front door,
five configurations. The reuse claim stops being a bullet and becomes visible.

**Why Mockup 1 absorbs the RBAC proof.** col-F M1's demo focus is "prove un-permissioned data physically
cannot bypass RBAC." A static diagram cannot prove that. Drawing one concrete request onto the diagram —
green path admitted, red path terminated at the Unity Catalog row filter, with the row count that never
left — does.

**Coverage check.** All ten col-F rows and all ten BOM items appear in the table above. Nothing dropped.

---

## 2. Continuity device: one request threaded through Mockups 1, 4, 3, 6

A single request runs through **Mockup 1 → Mockup 4 → Mockup 3 → Mockup 6**, carrying the same identifiers.
The audience sees one question from four angles instead of six unrelated screens.

```
request_id      req_a4f2-9c81
asked by        Dana Whitfield · VP GTM Operations · exec persona
question        "How does net ARR look this quarter, and what's driving it?"
routed to       skill: pipeline_bookings  ·  intent confidence 0.94
query pattern   QL-ARR-014 (governed Query Library) — no free-form SQL
reads           L3 view gtm_l3.arr_motion_decomp, L2 gtm_l2.fct_arr_daily
data-as-of      2026-08-11 06:00 PT
RBAC            Unity Catalog row filter, 3 rows withheld (Channel RTM, not in grant)
latency         6.4 s  ·  cost $0.31 against a $2.00 per-query ceiling
```

| Where it appears | What that screen shows of it |
|---|---|
| **Mockup 1** | The path drawn on the architecture — both the admitted branch and the branch terminated at Unity Catalog. |
| **Mockup 4** | The conversation that produced it, with the routing chip, the citations and the RBAC scope note. |
| **Mockup 3** | The same question inside the eval harness, scored on all four live-bar criteria. |
| **Mockup 6** | The same `request_id` as a trace waterfall — then a *second*, over-budget request intercepted by the cost guardrail. |

---

## 3. Agent behaviour: what Mockups 4 and 5 must actually show

The differentiator against a generic Copilot demo is that this agent declines to guess. Slide 2 of the
LayerCake deck already names the four refusal modes; every conversation in Mockup 4 and Mockup 5 must
exercise at least one, in the shape a competent text-to-SQL / analytics agent uses:
**confident → not confident → one question with a proposed default.**

| Behaviour | Appears in | Concrete instance |
|---|---|---|
| Ambiguous metric → default + alternatives | Mockup 4, thread 1, before executing | "net ARR" resolves to three catalog entries: `net_arr_reported` (default), `net_arr_cc`, `net_new_arr`. Agent states the default, lists the two alternatives, offers a one-click switch, then runs. |
| Coverage gap → scope stated, not silently dropped | Mockup 4, thread 1 result | "SMB, CORP, EDU, X-RTM included. Channel excluded — L2 coverage 41%, below the 95% threshold. Including it would understate net ARR by an unknown margin." |
| Stale financial fact → withheld | Mockup 4, thread 3 | Anaplan quota snapshot is 9 days old against a 48-hour freshness window for financial facts. Agent shows the gap explicitly rather than the stale number. |
| Two intents → ask | Mockup 4, thread 2 | "at-risk accounts" + "build me the QBR slide" is two jobs. Agent confirms the ranking before rendering the artifact. |
| No recipe → decline or hand off | Mockup 5 | A territory-scenario question arrives at the front door, has no governed skill, and is redirected to the RTM hub with the boundary rule shown on screen. |

Every agent answer additionally carries four chips, because these are the acceptance criteria made visible:
**source citations** (clickable to the L2/L3 view plus the Query Library pattern ID), **data-as-of stamp**,
**package confidence score**, and **RBAC scope** ("your grant: 4 of 5 RTMs").

### Mockup 4, thread by thread

| Thread | col-F row | What it shows |
|---|---|---|
| 1 · Pipeline / Bookings | M4 | System-initiated stalled-deal alert card → the ambiguity turn → cited decomposition → leadership email drafted inline in a collapsed artifact card labelled **Draft — not sent**. Draft-not-sent matters: the BRD forbids autonomous write-back. |
| 2 · Retention | M5 | Risk-ranked table with a *why* column per account, each cell citing the renewal-risk KPI it came from; then a rendered QBR health slide thumbnail with an "open in PowerPoint" affordance. |
| 3 · Accounts & Briefing | M6 | Pre-call brief assembling Dynamics 365 pipeline plus a pull-quote from a Chorus call with speaker and timestamp. The stale-Anaplan withholding appears here. |
| 4 · Analyst Ops | M7 | The async pattern: instant acknowledgement → progress card → notification card when the PPTX lands. Labelled **Azure Durable Functions**, per `tech_stack.md`. This is the honest answer to the tension in `project_build_context.md §3` — an 8-second P95 and multi-slide deck generation cannot both be synchronous. Showing the async split turns a weakness into evidence of engineering judgment. |
| 5 · Routing & persona | M9 | Split screen. Dana (exec) and Marcus (analyst) ask the *identical string*. Dana gets three sentences and one number. Marcus gets a 6-column table with drift flags and the query pattern ID. One routing ribbon above both proves it is one bot, not two. |

---

## 4. Packaging

Five files, in `/Users/ravisharma/workdir/ruvu/proposal_work/mockups/`.

| File | Purpose |
|---|---|
| `mockup-spec.md` | One page per mockup, Mockup 1 through Mockup 6: panes, copy, labels, col-F/BOM/BRD traceability, sample data used. Cheapest artefact to correct — approve this before any HTML is written. |
| `scenario-data.json` | Canonical fixture: accounts, ARR figures, RTM names, personas, request_ids, query pattern IDs, timestamps. Single source, so no two mockups can contradict each other. |
| `adobe-gtm-mockups.html` | One self-contained file. Six sections — one per mockup — roughly 14 pages total. Left sidebar nav grouped Mockup 1…6, page switching, up/down keyboard nav, click-to-define popovers on jargon (MCP, Unity Catalog, L2/L3, live bar, RTM, Durable Functions). History/localStorage guarded in try/catch so it renders inside a preview iframe. |
| `render_mockups.py` | Playwright script → `png/mockup-4-p2-routing.png` etc. Each page renders on a fixed 1600×900 stage; `?shot=1` strips nav, counters and hints so the PNG drops into a slide with no cropping. |
| `narrative.md` | The deck walkthrough — see §6. |

**Technique per mockup.**
- **Mockup 1** architecture and the **Mockup 6** trace waterfall: hand-authored inline SVG, not Mermaid.
  Mermaid cannot hold a six-layer stack plus an overlaid two-branch request trace at legible density, and
  auto-layout will fight the geometry on every edit. Mermaid stays available for the two small flow strips
  (Mockup 2's curation pipeline, Mockup 4's routing decision tree) if you want editable source there.
- **Mockups 2, 3, 4, 5, 6** UI: pure HTML/CSS. No images, no chart library. Mockup 3's gauges are inline
  SVG arcs; all tables are real tables. Everything stays text-selectable and re-editable.

**The one design tension to name.** Pixel-faithful M365 Copilot (Mockup 4) means the light Fluent palette
— `#faf9f8` canvas, Segoe UI, Teams `#6264A7`, the Copilot gradient — which clashes with the dark Ruvu deck
the rest of the proposal uses. Resolution: mount the light Copilot window inside a dark Ruvu device frame,
and put every annotation callout *outside* the window chrome. The screenshot stays faithful; the annotations
stay unmistakably yours; the slide stays on-brand. Mockup 5 takes the same treatment for the Claude
workspace. Mockups 1, 2, 3 and 6 are Ruvu-native dark, since they are not Microsoft surfaces.

### Tech-stack labels per mockup (from `tech_stack.md`)

| Mockup | Labels that must appear on screen |
|---|---|
| **1** | Azure Databricks · Delta Lake · L0–L5 medallion · Unity Catalog (row/column-level security) · Databricks Managed MCP Server · Microsoft Copilot Studio · Dynamics 365, Chorus, Amazon Connect, Anaplan, VIPMP, A.com, Pivot at L0 · Power BI at L5 |
| **2** | SharePoint / wiki / transcript connectors · **Microsoft Purview** redaction engine · Databricks tables as the repository store · HITL named-reviewer routing |
| **3** | **DeepEval / Arize AI** LLM-as-a-judge scoring · **Databricks System Tables** (billing/usage) for P95 latency and per-query cost · RBAC test suite · human-eval protocol (≥5 of 8) |
| **4** | Microsoft Copilot Studio declarative agent · Databricks Managed MCP Server · governed Query Library pattern IDs · **Azure Durable Functions** on the async thread · Power BI / PPTX / Outlook draft as atomic artifact generators |
| **5** | Claude Projects / Anthropic Console · source maps + retrieval configs as external JSON/YAML (the portability claim) · Jira, transcripts, decision records as sources |
| **6** | Session & tool-call tracer · hallucination detection · **Azure Sentinel / SIEM** pipe · Cost Guardrail Enforcer against Databricks System Tables · Skill Registry with version control |

Note for Mockup 4: `tech_stack.md` names **Copilot Studio** connecting to **Databricks Managed MCP Servers**
as the integration path. The chrome stays M365 Copilot in Teams (what the user sees); the annotation layer
names Copilot Studio and the Managed MCP Server (what the architect sees). Both audiences are in the room.

---

## 5. Build order

1. `scenario-data.json` + `mockup-spec.md` covering Mockups 1–6 → **you approve** before HTML. Correcting a
   number here costs a line; correcting it across 14 rendered pages costs an hour.
2. HTML shell: nav, page stage, tokens lifted from `context/context-layer-pitch-deck-v3.html` so it matches
   the existing deck; `?shot=1` mode.
3. **Mockup 1, then Mockup 4** — the two that carry the most argument. Review these two before I continue.
   If the fidelity or density is wrong it is wrong everywhere, and I would rather find that out at two
   mockups than at six.
4. Mockups 2, 3, 5, 6.
5. `render_mockups.py`, PNG export, legibility pass at slide scale — every label ≥ 11px at 1600×900.
6. `narrative.md`.

---

## 6. Deck narrative: eight slides, one arc

Not ten screenshots. One question followed end to end, each slide captioned with the BRD requirement it
discharges — the same traceability posture as slide 7.

| Slide | Says | Shows | Caption ties to |
|---|---|---|---|
| 1 | "One question, end to end" — states the question, the account, the persona | — | Frames the whole section |
| 2 | Where the question travels, and where it gets stopped | **Mockup 1** | Ch1 §1.1 target architecture; zero RBAC violations |
| 3 | Why the answer is defensible: owner-approved, redacted context | **Mockup 2** | Ch1 §1.2 context layer + sensitive-info filtering |
| 4 | One front door, two personas, one question | **Mockup 4**, page 1 | Ch2 §2.3 single entry point, no agent sprawl |
| 5 | Four capabilities, one skill palette — four thumbnails plus one enlarged thread | **Mockup 4**, pages 2–5 | Ch2 §2.1 packaged Copilot skills |
| 6 | Where deep work goes, and the boundary | **Mockup 5** | Ch2 §2.2 knowledge hubs; hub/front-door handoff |
| 7 | The same question, scored on the live bar | **Mockup 3** | Success metrics: ≥95% · <8s P95 · ≥5 of 8 · zero RBAC |
| 8 | The same request, traced and metered — and what happens when it costs too much | **Mockup 6** | Ch2 §2.3 observability, Sentinel, cost ceilings |

Slide 5 is where Mockup 4's async QBR thread (col-F M7) gets enlarged, because that is the moment the
audience realises the 8-second bar and multi-slide deck generation were reconciled deliberately —
via Azure Durable Functions — rather than glossed over.

---

## 7. Open items

- **Fictional account names.** I will propose a set in `scenario-data.json`. Worth a glance to make sure
  none collides with a real Adobe customer.
- **Evaluation vendor on Mockup 3.** `tech_stack.md` offers DeepEval *or* Arize AI *or* a custom
  LLM-as-a-judge framework. Naming a specific vendor on the scorecard is a commitment; leaving it generic
  is weaker. Default: label the panel "LLM-as-a-judge scoring engine" with "DeepEval / Arize" as the
  implementation note in the annotation layer, so the mockup does not pre-commit Adobe to a procurement.
  Say the word if you would rather name one outright.
