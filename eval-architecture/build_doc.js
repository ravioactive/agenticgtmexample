const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  Header, Footer, AlignmentType, LevelFormat, ImageRun, HeadingLevel,
  BorderStyle, WidthType, ShadingType, PageNumber, PageBreak, TableOfContents,
  VerticalAlign, TabStopType
} = require("docx");

const DIR = __dirname;
const IMG = (n) => fs.readFileSync(`${DIR}/diagrams/${n}`);

// ---------- palette ----------
const NAVY = "12233F", BLUE = "2E6FE0", GREY = "5B6470", LIGHT = "F5F8FD",
      HEADFILL = "1F3A63", ROWALT = "EEF3FB", GREEN = "1F9D6B", ORANGE = "C2410C",
      LINE = "C7D6EC";

// ---------- helpers ----------
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const H3 = (t, brk = false) => new Paragraph({ heading: HeadingLevel.HEADING_3, pageBreakBefore: brk, children: [new TextRun(t)] });

function P(runs, opts = {}) {
  const children = (Array.isArray(runs) ? runs : [runs]).map(r =>
    typeof r === "string" ? new TextRun(r) : r);
  return new Paragraph({ spacing: { after: 140, line: 276 }, children, ...opts });
}
const B = (t) => new TextRun({ text: t, bold: true });
const T = (t) => new TextRun(t);

function bullet(runs, level = 0) {
  const children = (Array.isArray(runs) ? runs : [runs]).map(r =>
    typeof r === "string" ? new TextRun(r) : r);
  return new Paragraph({ numbering: { reference: "bullets", level }, spacing: { after: 80, line: 272 }, children });
}
function num(runs) {
  const children = (Array.isArray(runs) ? runs : [runs]).map(r =>
    typeof r === "string" ? new TextRun(r) : r);
  return new Paragraph({ numbering: { reference: "nums", level: 0 }, spacing: { after: 80, line: 272 }, children });
}

function img(name, w, h, caption) {
  const parts = [ new Paragraph({
    alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 },
    children: [ new ImageRun({ type: "png", data: IMG(name),
      transformation: { width: w, height: h },
      altText: { title: caption || name, description: caption || name, name: name } }) ]
  }) ];
  if (caption) parts.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 180 },
    children: [ new TextRun({ text: caption, italics: true, size: 18, color: GREY }) ] }));
  return parts;
}

const CW = 9360; // content width DXA (US Letter, 1" margins)
const bd = { style: BorderStyle.SINGLE, size: 4, color: LINE };
const borders = { top: bd, bottom: bd, left: bd, right: bd,
                  insideHorizontal: bd, insideVertical: bd };

function cell(content, { w, head = false, fill, alignCenter = false } = {}) {
  const runs = (Array.isArray(content) ? content : [content]);
  const paras = runs.map(r => new Paragraph({
    alignment: alignCenter ? AlignmentType.CENTER : AlignmentType.LEFT,
    spacing: { after: 40, line: 264 },
    children: (Array.isArray(r) ? r : [r]).map(x => typeof x === "string"
      ? new TextRun({ text: x, bold: head, color: head ? "FFFFFF" : NAVY, size: head ? 19 : 19 })
      : x)
  }));
  return new TableCell({
    width: { size: w, type: WidthType.DXA },
    shading: { fill: head ? HEADFILL : (fill || "FFFFFF"), type: ShadingType.CLEAR },
    margins: { top: 70, bottom: 70, left: 110, right: 110 },
    verticalAlign: VerticalAlign.CENTER,
    children: paras
  });
}

function table(widths, rows) {
  return new Table({
    width: { size: CW, type: WidthType.DXA },
    columnWidths: widths,
    borders,
    rows: rows.map((cells, ri) => new TableRow({
      tableHeader: ri === 0,
      children: cells.map((c, ci) => cell(c.content, {
        w: widths[ci], head: ri === 0,
        fill: ri === 0 ? undefined : (ri % 2 === 0 ? ROWALT : "FFFFFF"),
        alignCenter: c.center
      }))
    }))
  });
}
const tc = (content, center = false) => ({ content, center });

// ================= build children =================
const kids = [];

// ---- Cover ----
kids.push(new Paragraph({ spacing: { before: 1600, after: 0 }, alignment: AlignmentType.LEFT,
  border: { bottom: { style: BorderStyle.SINGLE, size: 18, color: BLUE, space: 8 } },
  children: [ new TextRun({ text: "Evaluation as an Operating Discipline", bold: true, size: 52, color: NAVY }) ] }));
kids.push(new Paragraph({ spacing: { before: 180, after: 40 },
  children: [ new TextRun({ text: "For the AI Semantic Layer — OCC Converse Agentic Architecture", size: 30, color: BLUE }) ] }));
kids.push(new Paragraph({ spacing: { before: 40, after: 400 },
  children: [ new TextRun({ text: "How an enterprise stands up, deploys, and continuously operates evaluations — and why that keeps an agentic system safe, trusted, and in control.", italics: true, size: 22, color: GREY }) ] }));
kids.push(P([ B("Audience:  "), T("Senior Director — Architecture Review") ]));
kids.push(P([ B("Framing:  "), T("Strategy brief (not an implementation spec)") ]));
kids.push(P([ B("Aligned to:  "), T("“AI Semantic Layer – Architecture Review” (OCC Converse / Cognito, Adobe DPaaS, Adobe MCP Server, Azure enablers)") ]));
kids.push(P([ B("Status:  "), T("Draft for discussion · July 2026 · Internal") ]));
kids.push(new Paragraph({ spacing: { before: 500, after: 0 },
  children: [ new TextRun({ text: "Diagrams in this document are generated from editable Mermaid (.mmd) source files included alongside it, so any figure can be revised and re-rendered as the architecture evolves.", italics: true, size: 18, color: GREY }) ] }));

// ---- TOC (static, always visible) ----
kids.push(H1("Contents"));
function tocEntry(text, page, bold = false) {
  return new Paragraph({
    spacing: { after: 90, line: 276 },
    tabStops: [{ type: TabStopType.RIGHT, position: 9360, leader: "dot" }],
    children: [
      new TextRun({ text, bold, size: 22, color: NAVY }),
      new TextRun({ text: "\t" + page, bold, size: 22, color: NAVY }),
    ],
  });
}
[
  ["Executive summary", "3"],
  ["1.  The enterprise eval lifecycle", "4"],
  ["2.  Alignment to the target architecture", "6"],
  ["3.  Deployment lifecycle of the evals — dev to stage to production", "9"],
  ["4.  Instrumentation, monitoring, and the feedback loop", "11"],
  ["5.  Strategic objectives — staying in control", "13"],
  ["Recommended next steps", "15"],
  ["Appendix A — Key terms", "16"],
  ["Appendix B — Editable diagram sources", "17"],
].forEach(([t, p]) => kids.push(tocEntry(t, p)));

// ---- Executive summary ----
kids.push(H1("Executive summary"));
kids.push(P([ T("OCC Converse is moving from a set of promising agents to a "), B("production semantic layer that finance, marketing, and sales leaders will act on."), T(" At that point the binding constraint is no longer whether an agent "), new TextRun({ text: "can", italics: true }), T(" answer — it is whether we can "), new TextRun({ text: "prove", italics: true }), T(" it answered correctly, notice quickly when it does not, and correct it before the business feels it. That proof system is evaluation.") ]));
kids.push(P([ T("This brief frames evaluation not as a QA gate at the end, but as an "), B("operating discipline"), T(" that runs continuously across the stack — the same way observability or security does. It sets out five things the review asked for: the eval lifecycle, how it maps onto our target architecture, how evals themselves are promoted from dev to production, how production feeds good and bad examples back into better evals, and the strategic objectives the whole system is designed to hit.") ]));
kids.push(P([ B("The core argument in one line:  "), T("evaluation is the control system that lets us scale agents without scaling risk — and its most valuable property is not a quality score, but "), B("short time-to-detect and time-to-correct"), T(" when something drifts.") ]));

kids.push(H3("What we are asking the review to endorse"));
kids.push(bullet([ B("Treat evaluation as first-class architecture,"), T(" owned inside the Governance & Trust layer of Cognito — not bolted on per team.") ]));
kids.push(bullet([ B("Fund the feedback loop,"), T(" not just the judges: instrumentation, trace capture, triage, and the path back into datasets are where quality compounds.") ]));
kids.push(bullet([ B("Adopt gate-based promotion"), T(" for eval assets (dev → stage → prod) on the existing Azure DevOps / MCP versioning rails.") ]));
kids.push(bullet([ B("Commit to measurable control targets"), T(" — time-to-detect and time-to-correct — as the executive-level health metric for the agentic platform.") ]));

// ============ Section 1 ============
kids.push(H1("1. The enterprise eval lifecycle"));
kids.push(P([ T("Evaluation at enterprise scale is a "), B("closed operating loop,"), T(" not a one-time test pass. Each stage feeds the next, and production feeds the beginning. The loop is what turns scattered “spot checks” into a system that improves every week and can be audited at any point.") ]));
kids.push(...img("render/01-eval-lifecycle.png", 600, 272, "Figure 1 — The enterprise eval operating loop. Governance sets the thresholds and ownership that make each stage accountable."));
kids.push(H3("The stages, and why each exists"));
kids.push(num([ B("Instrument & capture."), T(" Every agent step, tool call, SQL query, and retrieval emits a trace. Without this there is nothing to evaluate and nothing to debug. It is step zero.") ]));
kids.push(num([ B("Error analysis first."), T(" Humans read real traces and code failures into a named taxonomy (e.g. wrong tool, hallucinated metric, ignored filter, silent policy drift). This — not a dashboard — is what decides the roadmap. It is the single highest-leverage activity in the discipline.") ]));
kids.push(num([ B("Curate golden datasets."), T(" Recurring failures become versioned test cases. Critically, we capture "), B("good"), T(" examples too — they become reference exemplars and regression anchors that protect flows that already work.") ]));
kids.push(num([ B("Define metrics & build judges."), T(" One binary question per failure mode (“did the SQL use the right date filter?”) rather than vague 1–5 “quality” scores. Automated scorers and LLM-as-judge are built here.") ]));
kids.push(num([ B("Validate judges against humans."), T(" A judge is only trustworthy once it agrees with expert labels (measured with Cohen’s kappa and true-positive/true-negative rates). An unvalidated judge is theater.") ]));
kids.push(num([ B("Offline gate."), T(" The validated suite runs as a regression gate that blocks releases that make things worse.") ]));
kids.push(num([ B("Online eval."), T(" A sample of live production traffic is scored continuously to catch drift, abuse, and the long tail no offline set anticipated.") ]));
kids.push(num([ B("Detect & correct."), T(" Breaches trigger alerts, triage, and rollback; every new failure (and win) flows back into the datasets. The loop closes.") ]));
kids.push(P([ new TextRun({ text: "Strategic read: ", bold: true, color: ORANGE }), T("the value is the loop, not any single metric. A judge is a cog; the loop is the machine that keeps quality compounding and risk bounded as we add agents.") ]));

// ============ Section 2 ============
kids.push(H1("2. Alignment to the target architecture"));
kids.push(P([ T("Evaluation does not need a new stack — it maps cleanly onto the layers already in the OCC Converse / Cognito design. The overlay below shows where each eval responsibility plugs in. The key point for this review: "), B("the Governance & Trust layer of Cognito already names “Quality” and “Audit & Observability” — that is the natural home of the eval control plane,"), T(" and the Azure enablers already provide the runtime substrate.") ]));
kids.push(...img("render/02-architecture-alignment.png", 438, 740, "Figure 2 — Eval responsibilities overlaid on the target architecture, layer by layer. Green = home of eval assets (Foundation Assets); orange = the eval control plane (Governance & Trust)."));
kids.push(H3("Layer-by-layer mapping", true));
kids.push(P([ T("Each row ties an architecture layer (in its own vocabulary) to the eval responsibility it carries and the specific named components that host it.") ]));
kids.push(table([1750, 3400, 4210], [
  [ tc("Architecture layer"), tc("Eval responsibility"), tc("Hosted by (named components)") ],
  [ tc([[B("Serving")]]), tc("Edge guardrails + online scoring of the final answer; capture implicit user signals"), tc("Alerts (Teams/Slack), OCC Converse NL, Embedded (MS Dynamics/Clari); Secure API endpoints") ],
  [ tc([[B("Agent Orchestration")]]), tc("Register eval suites & judges as versioned assets; surface per-agent scorecards"), tc("Adobe MCP Server — Server Registry/Catalog, Version Control, Monitoring") ],
  [ tc([[B("Agentic Semantic — Business Agent Store")]]), tc("Task-success and business-KPI scorecards per agent"), tc("Pipeline, Retention, Performance, Bookings, Signal agents") ],
  [ tc([[B("Agentic Semantic — Orchestration Engine")]]), tc("Trajectory / tool-call / SQL-correctness / plan-adherence evals at the span level"), tc("LangGraph + LangChain: Intake, Retrieval, SQL Author, Execution, Email, Dashboard agents") ],
  [ tc([[B("Agentic Semantic — Foundation Assets")]]), tc("Home for eval artifacts: golden datasets, judge prompts, scorers, thresholds"), tc("Metric Store (Databricks), Context (PostgreSQL), Skills, Prompt Library, Tools/Connectors") ],
  [ tc([[B("Agentic Semantic — Governance & Trust")]]), tc([[B("The eval control plane")], ["Thresholds, sign-off, audit, quality reporting"]]), tc("Quality; Audit & Observability; Privacy & Security; Normalization & Canonicalization") ],
  [ tc([[B("Sales Data Platform")]]), tc("Ground-truth and reference-outcome sourcing for golden sets"), tc("Adobe DPaaS: CRM/Pipeline, Product Usage, Gainsight, Marketing, Finance, Clari, Market Intel") ],
  [ tc([[B("Platform Enablers (Azure)")]]), tc("Runtime substrate: trace storage, metrics/alerting, eval CI/CD, secrets"), tc("Logging & Tracing (Blob), Monitoring & Observability (Azure Monitor), CI/CD (Git/Azure DevOps), Key Vault, MS Foundry") ]
]));
kids.push(P([ new TextRun({ text: "Strategic read: ", bold: true, color: ORANGE }), T("evaluation is additive, not disruptive. It formalizes capabilities the architecture already anticipates — Quality and Audit & Observability under Governance & Trust — and reuses the Azure enabler rails, so the incremental cost is integration and ownership, not new infrastructure.") ]));

// ============ Section 3 ============
kids.push(H1("3. Deployment lifecycle of the evals — dev to stage to production"));
kids.push(P([ T("Evals are software. They are authored, versioned, tested, and promoted through the same disciplined path as the agents they govern — on the existing Git / Azure DevOps and MCP versioning rails. Promotion is "), B("gated:"), T(" an eval asset only advances when it meets explicit criteria, which is what prevents a well-meaning change from silently degrading quality.") ]));
kids.push(...img("render/03-deployment-lifecycle.png", 500, 414, "Figure 3 — Eval assets flow dev → stage → production through gates, versioned and audited throughout."));
kids.push(H3("What happens in each environment"));
kids.push(table([1500, 4000, 3860], [
  [ tc("Environment"), tc("Activity"), tc("Exit / promotion gate") ],
  [ tc([[B("Dev")]]), tc("Author rubrics, judge prompts, scorers and datasets; run against a small golden set (20–50 cases); calibrate the judge against human labels"), tc("Judge agrees with humans on the seed set; asset passes review as a pull request") ],
  [ tc([[B("Stage / Pre-prod")]]), tc("Full regression on the versioned golden set (500+ cases); bias & drift checks (position, verbosity, model-family); shadow-run against production-like traffic"), tc([["Judge–human agreement κ ≥ 0.6; ", B("no P0/P1 regressions"), " versus the current baseline"]]) ],
  [ tc([[B("Production")]]), tc("Online eval on a traffic sample; live guardrails and per-agent scorecards; alerting wired to rollback / version-pin"), tc("Continuous — breaches trigger correction and feed the loop (Section 4)") ]
]));
kids.push(P([ new TextRun({ text: "Strategic read: ", bold: true, color: ORANGE }), T("because eval assets are versioned and gated, every quality claim is reproducible and auditable — we can always answer “which version of which check passed, on what data, on what date.” That is what makes the platform defensible to finance, audit, and leadership.") ]));

// ============ Section 4 ============
kids.push(H1("4. Instrumentation, monitoring, and the feedback loop"));
kids.push(P([ T("This is the engine that keeps quality improving after launch. Production is instrumented so that "), B("both failures and successes"), T(" are captured, triaged, and routed back into dev — where they become the next generation of evals. The loop is deliberately symmetric: bad examples harden the guardrails; good examples become the reference for “what correct looks like.”") ]));
kids.push(...img("render/04-feedback-loop.png", 500, 461, "Figure 4 — Production signals (good and bad) captured, triaged, and fed back into dev to produce better evals."));
kids.push(H3("How production is instrumented"));
kids.push(bullet([ B("Instrumentation."), T(" OpenTelemetry-style spans on every agent, tool, SQL, and retrieval step — one trace per OCC Converse session.") ]));
kids.push(bullet([ B("Logging & tracing."), T(" Traces persisted to Azure Blob Storage, giving a complete, replayable record for debugging and audit.") ]));
kids.push(bullet([ B("Monitoring & observability."), T(" Azure Monitor runs online judges and guardrails, tracks business KPIs, and holds the thresholds that define “normal.”") ]));
kids.push(H3("How signals become better evals"));
kids.push(num([ B("Detect."), T(" A threshold breach, anomaly, or user thumbs-down raises a signal.") ]));
kids.push(num([ B("Triage & label."), T(" The case is classified into the failure taxonomy and tagged — "), new TextRun({ text: "bad", bold: true, color: ORANGE }), T(" (an error or a silent deviation) or "), new TextRun({ text: "good", bold: true, color: GREEN }), T(" (a win worth preserving).") ]));
kids.push(num([ B("Enrich datasets in dev."), T(" Bad cases become new regression tests; good cases become exemplars and anchors. This is how the dev environment “absorbs” production reality.") ]));
kids.push(num([ B("Refine judges & rubrics."), T(" Where production revealed a judge disagreeing with humans, the rubric is tightened and re-validated.") ]));
kids.push(num([ B("Re-validate and promote."), T(" The updated evals flow back through the dev → stage → prod gates (Section 3), and the cycle repeats.") ]));
kids.push(P([ new TextRun({ text: "Strategic read: ", bold: true, color: ORANGE }), T("the feedback loop is the compounding-quality flywheel. Every incident permanently raises the floor — the same failure cannot recur silently, because it now has a test. Under-funding this loop (capturing signals but never routing them back) is the most common way enterprise eval programs stall.") ]));

// ============ Section 5 ============
kids.push(H1("5. Strategic objectives — staying in control"));
kids.push(P([ T("The eval architecture is designed around a control philosophy: "), B("prevent what you can, detect fast what you cannot, and correct with a bounded blast radius."), T(" Its most strategically important property is not a headline accuracy number — it is "), B("time-to-detect (MTTD)"), T(" and "), B("time-to-correct (MTTR):"), T(" how quickly we know something has gone wrong, and how quickly we contain it. That is what keeps an agentic system from getting out of control.") ]));
kids.push(...img("render/05-strategic-controls.png", 600, 555, "Figure 5 — Defense in depth: prevent → detect → correct. Each layer compresses the time between a problem appearing and the business being protected from it."));
kids.push(H3("The objectives, and the control that delivers each", true));
kids.push(table([2350, 3550, 3460], [
  [ tc("Strategic objective"), tc("Control mechanism"), tc("What it buys us") ],
  [ tc([[B("Trust & adoption")]]), tc("Validated judges + published per-agent scorecards"), tc("Leaders act on OCC Converse output because quality is measured, not asserted") ],
  [ tc([[B("Contained risk")]]), tc("Offline gates + online guardrails + auto-rollback"), tc("Bad changes are stopped pre-ship; live issues are bounded, not systemic") ],
  [ tc([[B("Maximum time to act")]]), tc("Online evals + real-time thresholds in Azure Monitor"), tc([["Detection in ", B("minutes–hours"), ", not weeks — the earliest possible corrective window"]]) ],
  [ tc([[B("Compounding quality")]]), tc("Feedback loop → every failure becomes a permanent test"), tc("The quality floor rises over time; regressions cannot recur silently") ],
  [ tc([[B("Auditability")]]), tc("Versioned eval assets + traced decisions (Audit & Observability)"), tc("Every quality claim is reproducible for finance, audit, and compliance") ],
  [ tc([[B("Cost control")]]), tc("Tiered evals (cheap online sampling; deep offline batches)"), tc("Confidence is bought efficiently; eval spend scales sub-linearly with traffic") ]
]));
kids.push(H3("The metric to put in front of leadership"));
kids.push(P([ T("A single executive-level health view for the agentic platform: ") ]));
kids.push(table([3120, 3120, 3120], [
  [ tc("Signal", true), tc("Question it answers", true), tc("Why a director cares", true) ],
  [ tc([[B("Time-to-detect (MTTD)")]], true), tc("How long until we know a regression or drift occurred?", false), tc("Bounds exposure; shrinking it is the highest-leverage safety investment", false) ],
  [ tc([[B("Time-to-correct (MTTR)")]], true), tc("How long from detection to contained/fixed?", false), tc("Bounds blast radius and business impact per incident", false) ],
  [ tc([[B("Judge–human agreement")]], true), tc("Can we still trust our automated measurement?", false), tc("If this drifts, every other number is suspect — it is the meta-metric", false) ]
]));
kids.push(P([ new TextRun({ text: "Strategic read: ", bold: true, color: ORANGE }), T("if the platform reports MTTD, MTTR, and judge–human agreement on a standing basis, leadership always knows — in the maximum available time — whether OCC Converse is in control, and has a defined lever to pull when it is not.") ]));

// ============ Closing / next steps ============
kids.push(H1("Recommended next steps"));
kids.push(P([ T("A pragmatic sequence that rides the existing Cognito (Sept-2026) and Adobe MCP Server (Nov-2026) milestones rather than adding a parallel track:") ]));
kids.push(num([ B("Now — name an owner."), T(" Assign evaluation to the Governance & Trust layer with a single accountable owner and a first failure taxonomy from existing OCC Converse traces.") ]));
kids.push(num([ B("With Cognito (Sept-2026) — land the assets."), T(" Store golden datasets, judge prompts, and scorers in Foundation Assets; stand up the first trajectory and SQL-correctness evals for the Orchestration Engine agents.") ]));
kids.push(num([ B("With MCP Server (Nov-2026) — wire the rails."), T(" Register eval suites as versioned MCP assets; surface per-agent scorecards through Monitoring; turn on online sampling via Azure Monitor.") ]));
kids.push(num([ B("Ongoing — report control."), T(" Publish MTTD, MTTR, and judge–human agreement as the standing platform health metric.") ]));
kids.push(P([ B("Bottom line:  "), T("evaluation is what converts OCC Converse from an impressive demo into a trusted, auditable, and controllable production system. It reuses the architecture we already have; what it needs is ownership, the feedback loop funded, and a commitment to measure control — not just capability.") ]));

// ---- Appendix ----
kids.push(H1("Appendix A — Key terms"));
const glossary = [
  ["Trace / span", "The full record of one OCC Converse session (trace) and each timed step within it (span). The unit of analysis for agent evaluation."],
  ["Error analysis", "Reading real traces and coding failures into a named taxonomy; the human-led activity that drives the eval roadmap."],
  ["Golden dataset", "A versioned set of inputs with expected outcomes, built from real production cases — the baseline evals regress against."],
  ["LLM-as-judge", "Using an LLM with a rubric to score open-ended output, validated against human labels before it is trusted."],
  ["Judge–human agreement (κ)", "Cohen’s kappa between the judge and human labels; the report card that says whether the judge is trustworthy (≥ 0.6 acceptable)."],
  ["Trajectory eval", "Scoring the agent’s process — tool choice, arguments, plan adherence, SQL correctness — not just the final answer."],
  ["Offline vs online eval", "Offline = regression against a fixed golden set pre-ship (a gate); online = scoring a sample of live traffic (drift & long-tail)."],
  ["MTTD / MTTR", "Mean time to detect / to correct — the control metrics that bound exposure and blast radius."],
];
kids.push(table([2500, 6860], [
  [ tc("Term"), tc("Meaning") ],
  ...glossary.map(([t, d]) => [ tc([[B(t)]]), tc(d) ])
]));
kids.push(H1("Appendix B — Editable diagram sources"));
kids.push(P([ T("Every figure is generated from a Mermaid source file in the "), new TextRun({ text: "diagrams/", font: "Consolas", size: 20 }), T(" folder beside this document. Edit the "), new TextRun({ text: ".mmd", font: "Consolas", size: 20 }), T(" file and re-render to update a figure without rebuilding the document.") ]));
kids.push(table([3600, 5760], [
  [ tc("Figure"), tc("Source file") ],
  [ tc("Fig 1 — Eval operating loop"), tc([[new TextRun({ text: "diagrams/01-eval-lifecycle.mmd", font: "Consolas", size: 20 })]]) ],
  [ tc("Fig 2 — Architecture alignment"), tc([[new TextRun({ text: "diagrams/02-architecture-alignment.mmd", font: "Consolas", size: 20 })]]) ],
  [ tc("Fig 3 — Deployment lifecycle"), tc([[new TextRun({ text: "diagrams/03-deployment-lifecycle.mmd", font: "Consolas", size: 20 })]]) ],
  [ tc("Fig 4 — Feedback loop"), tc([[new TextRun({ text: "diagrams/04-feedback-loop.mmd", font: "Consolas", size: 20 })]]) ],
  [ tc("Fig 5 — Strategic controls"), tc([[new TextRun({ text: "diagrams/05-strategic-controls.mmd", font: "Consolas", size: 20 })]]) ],
]));

// ================= document =================
const doc = new Document({
  creator: "OCC Converse / Sales AI",
  title: "Evaluation as an Operating Discipline — OCC Converse",
  styles: {
    default: { document: { run: { font: "Arial", size: 21, color: NAVY } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 30, bold: true, color: NAVY, font: "Arial" },
        paragraph: { spacing: { before: 260, after: 160 }, outlineLevel: 0,
          border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: BLUE, space: 6 } } } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 25, bold: true, color: NAVY, font: "Arial" },
        paragraph: { spacing: { before: 220, after: 120 }, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 22, bold: true, color: BLUE, font: "Arial" },
        paragraph: { spacing: { before: 160, after: 80 }, outlineLevel: 2 } },
    ]
  },
  numbering: { config: [
    { reference: "bullets", levels: [
      { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 620, hanging: 300 } } } } ] },
    { reference: "nums", levels: [
      { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 620, hanging: 320 } } } } ] },
  ] },
  sections: [{
    properties: { page: {
      size: { width: 12240, height: 15840 },
      margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } } },
    headers: { default: new Header({ children: [ new Paragraph({
      alignment: AlignmentType.RIGHT, spacing: { after: 0 },
      border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: LINE, space: 4 } },
      children: [ new TextRun({ text: "Evaluation as an Operating Discipline — OCC Converse  ·  Internal Draft", size: 15, color: GREY }) ] }) ] }) },
    footers: { default: new Footer({ children: [ new Paragraph({
      alignment: AlignmentType.CENTER,
      children: [ new TextRun({ text: "Page ", size: 16, color: GREY }),
                  new TextRun({ children: [PageNumber.CURRENT], size: 16, color: GREY }),
                  new TextRun({ text: " of ", size: 16, color: GREY }),
                  new TextRun({ children: [PageNumber.TOTAL_PAGES], size: 16, color: GREY }) ] }) ] }) },
    children: kids
  }]
});

Packer.toBuffer(doc).then(buf => {
  const out = `${DIR}/OCC-Converse-Eval-Strategy.docx`;
  fs.writeFileSync(out, buf);
  console.log("WROTE", out, buf.length, "bytes");
});
