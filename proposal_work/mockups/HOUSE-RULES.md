# House rules for the Adobe GTM mockups

Everything Arun corrected while Mockups 1 and 4 were built, in one place. **Mockups 2, 3, 5 and 6 are
built against this file.** It is the reference; `mockup-spec.md` describes what each mockup *shows*, this
describes how anything in the deck must be *written and laid out*.

Rules are grouped by the thing they protect. Each carries the failure that produced it, because a rule
without its failure gets argued away six weeks later.

**Enforcement.** Rules marked **[auto]** fail the build. One command runs everything:

```bash
python3 render_mockups.py          # renders PNGs + runs every check; non-zero exit on any violation
python3 render_mockups.py --lint   # language and traceability checks only, no rendering
```

Rules marked **[eye]** cannot be automated and are checked on the rendered PNG before a page is called done.

---

## A · Claims must have a visible basis

The recurring correction. A confident fragment with nothing holding it up reads as marketing, and one
that is *also wrong* destroys the page.

**A1 · Never assert a property of something the reader can check without checking it yourself. [eye]**
The header of the closing page said **"No metric named. No scope. No timeframe."** about the question
*"How are we doing this quarter?"* — which names a timeframe. Any reader looking at the question catches
it. Now: *"doing" is not a metric. "we" is not a scope. The period is the only part the words pin down.*
Before writing a claim about an artifact on the same screen, read the artifact.

**A2 · A short claim gets a qualifier nearby, not a bare assertion. [eye]**
Where the layout only affords a fragment, the fragment names the mechanism and a fuller line sits within
the same eyeline. `unresolved on words alone` became `no skill scores above 0.55 on the words` — same
length, now checkable, and it reuses the same 0.55 threshold as the hub handoff so a reviewer sees one
consistent rule rather than a number invented for this slide.

**A3 · Every withholding, block, exclusion or failure states its reason *and* its consequence. [eye]**
Not `WITHHELD` but *withheld for staleness — a quota that has changed would change what he asks for*.
The reason makes it defensible; the consequence makes it matter. Applies to Mockup 2's redaction,
Mockup 3's EDU failure, Mockup 6's cost block, and any future refusal.

**A3b · Every threshold and criterion says where it came from. [eye]**
Four labels, keyed on the component index page:

| Chip | Means |
|---|---|
| `BRD` | Adobe wrote it. Verbatim or a direct paraphrase of the BRD. |
| `RUVU PROPOSES` | We chose it. Adobe approves before it binds. **Not an Adobe requirement today.** |
| `PROPOSAL DECK` | From the Ruvu deck already shared with Adobe. |
| `STACK NOTE` | From the technology stack note, not the BRD. |

The failure this prevents: Mockup 5 listed five hub-readiness criteria under the word **required**, which asserts
an Adobe requirement Adobe never wrote. The five template *parts* above them are verbatim BRD §2.2; the pass
criteria were mine, inferred from the BRD's answer-quality list. A reviewer checking §2.2 would have found the
parts and not the criteria, and the whole page would have lost credibility over the weakest item on it.
Verified as `BRD`: the live bar, the L2 maturity figures, the five template parts, the acceptance-tests
requirement, per-query cost ceilings. Verified as `RUVU`: the $2.00 ceiling value, the 0.55 handoff threshold,
the freshness windows, the 0.60 risk threshold, the readiness pass criteria.

**A3c · Never sharpen a number Adobe left approximate. [auto]**
The BRD says CORP and EDU are "~80%" and Channel "~40%". I had rendered 82%, 79% and 41% — inventing precision
on Adobe's own figures, which is the single easiest thing for a reader holding the BRD to catch. Adobe's
approximations are now reproduced as approximations.

**A4 · Prefer a threshold to an adjective. [auto]**
"stale" alone is an opinion; `allowed age ≤ 48 h · this one: 9 d` is a fact. Same for accuracy, latency,
risk and coverage: state the bar, the observed value, and the verdict.

**A5 · One deliberate failure per instrument beats an all-green screen. [eye]**
Mockup 3 shows EDU failing accuracy at 93.8% with a named root cause pointing back at Mockup 2's unresolved
definitions. A scorecard where every row passes invites *what does this actually detect?* — answer it before
it is asked. Carry this into Mockup 6: show one blocked query and one deprecated skill, not a clean board.

---

## B · Words: name the thing, don't gesture at it

**B1 · No compressed insider shorthand. [auto]**
The standard to avoid, kept verbatim:

> *"Drawn to scale, the argument is obvious: the turn the bar measures finishes long before the bar, and the
> work the bar was never written for runs on its own clock. Collapse them into one number and either the bar
> breaks or the deck does."*

Four abstractions doing the work of nouns — *turn*, *the bar*, *clock*, *collapse*. A reader who does not
already know the answer cannot recover it. Replaced by:

> *"The 8-second limit applies to the chat reply, and the chat reply finishes in 1.2 seconds. Building the
> deck takes 41 seconds and is counted as a separate background job. If the two were added into one number,
> either the reply would breach the 8-second limit or the deck would have to be cut down."*

**B2 · Banned from prose. [auto]** *turn* (meaning a reply) · *the bar* · *leg* · *grain* · *in-stride* ·
*compound intent* · *atomic operations* · *provenance* · *harness* · *SLA* · *load-bearing* ·
*the whole trick* · *two clocks*. Add to this list whenever a phrase has to be explained twice.

**B3 · A metaphor is never the explanation. [eye]**
"the two clocks are not the same clock" → "two different jobs, timed separately". A metaphor may decorate a
sentence that already works; it may not carry it.

**B4 · Prefer the ordinary verb in prose; keep exact names for products and objects. [eye]**
*work out what was asked* over *intent classification*; *attach the sources* over *stamp provenance*;
*does the cheap one first* over *spends the cheap operation first*. But **Azure Durable Functions**,
**Unity Catalog**, **Query Library**, **Microsoft Purview**, `gtm_l3.arr_motion_decomp` stay verbatim —
those are objects, not descriptions.

**B5 · Every number carries its unit and its subject. [auto]**
Not "1.2 s" but "answered in 1.2 seconds". Not "41%" but "L2 coverage 41%".

**B6 · Expand any acronym the proposal deck does not itself use. [auto]**
Deck vocabulary — L0–L5, L2, L3, RTM, SMB / CORP / EDU / Channel / X-RTM, ARR, KPI, MCP, RBAC, P95, QBR,
SIEM, BRD — stays; the audience wrote it. Everything invented here is spelled out: *quarter-to-date* not
QTD, *data as of* not as-of, *beyond 2 standard deviations* not 2σ.

**B7 · An invented identifier may stay short only if a legend on the same page decodes its class. [auto]**
`QL-ARR-014`, `BCR-0287`, `req_a4f2-9c81`, `dfo_5c19-8e02` are allowed because the bottom bar says what
that class of identifier is.

---

## C · Naming the concepts

**C1 · `approved_query_id`, never "pattern".**
A *query pattern* is Adobe's own term (BRD: "200+ pre-approved, safe SQL query patterns"), but the bare
word *pattern* denotes nothing, and on pages that also discuss drift and trends it reads as *a pattern found
in the data* — the opposite of a query written before the question was asked. On screen the label is
`approved_query_id`; the legend expands it to *the stored query that ran*.

**C2 · Condensed metadata reads as a sentence, not a code. [eye]**
`window 24 h · age 4 h` became `allowed age ≤ 24 h` / `this one: 4 h` / `USED`. If a nugget needs a footnote
to be understood, rename the nugget instead of adding the footnote.

**C3 · Fixed persona words. [auto]** **EXECUTIVE · ANALYST · CUSTOMER SUCCESS · SELLER · RTM OWNER.**
Never `csm`, never `exec` in a heading, never a made-up person's name where the persona belongs.

**C4 · Fixed persona colours across the whole deck. [eye]**
executive = amber · analyst = indigo · customer success = magenta · seller = green · RTM owner = neutral.
A reader tracks one role across six mockups by colour.

---

## D · Persona and skill semantics

**D1 · Personas and skills are many-to-many. The deck must never imply otherwise. [eye]**
Five personas are supported; four capability skills are built. Mockup 4's capability pages are **one per
skill**, each shown with one persona as an example. Giving each page a different protagonist made a
coincidence look like a rule, and 1:1 pairing quietly contradicts the BRD's own "four skills, five
configurations" argument — if a reviewer believes 1:1, four-to-five months becomes twenty builds.
Every capability page carries `also serves <other personas>` on the ribbon and `shown here:` before the
persona in the header.

**D2 · The persona is resolved from Microsoft Entra ID group membership**, passed through with the caller's
identity — never typed, never chosen in a setting, never inferred by the model. The same group governs the
Unity Catalog grant, so scope and framing come from one identity. Unmapped users get the analyst view, and
the question is logged.

**D3 · Distinguish *permission* from *readiness* whenever data is missing. [eye]**
Channel is absent because L2 coverage is 41% (readiness). Priya's other RTMs are absent because her grant is
SMB (permission). They look identical on screen and mean completely different things; say which.

---

## D4 · Every page says which architecture component it is showing

**D4.1 · One shared reference, four pages, not six bespoke diagrams. [eye]**
Mockup 1 carries the whole architecture: *Adobe's platform today* (redrawn from `adobe-coe-arch.mmd`, their own
picture), *the target state* (same geography, every element badged), *one request traced*, and *the component
index*. Six bespoke diagrams were considered and rejected — they drift apart, force the reader to relearn the
geography on each mockup, and visually contradict the single-platform argument the BRD rests on.

**D4.2 · Component ids are the binding. [auto]**
Every component has a stable id: `L0.1`–`L5.2` for the layers, `CTX.n` context and semantic, `ACC.n` access,
`GW.1` gateway, `AGT.n` agent layer, `HUB.n` domain hubs, `EVA.n` evaluation, `OBS.n` observability. The id
appears on Adobe's page, on the target state, in the index, and in the locator line of the page that shows it.
The registry lives in `scenario-data.json` under `component_registry`.

**D4.3 · Three build states, and the deck never blurs them. [eye]**

| State | Means | Count |
|---|---|---|
| **EXISTS** | Adobe's today. We validate it and leave it alone. | 14 |
| **EXTEND** | Adobe's today. We close a named gap inside their existing effort. | 10 |
| **NEW** | Does not exist today. Ruvu builds it. | 18 |

This is the answer to *"where does the intake queue come from?"* — `CTX.4` Business Context Repository is
**EXTEND** (Adobe's, in build, 160 concepts seeded), while the connectors, the redaction and the review workflow
around it are **NEW**. A reader can tell what they already own from what they are being asked to fund.

**D4.4 · Locator line on every page, same place, same format. [auto]**
Directly under the eyebrow: `shows · <id> <short name> <STATE> · <id> …`. Long names are shortened for the
locator only; the full name lives in the index. The line is single-line and clipped rather than wrapped, because
it must never grow into the title.

---

## E · Deliverable traceability

**E1 · The eyebrow names the deliverable in Adobe's words. [auto]**
`Mockup N · <what this is> · Deliverable X · <BOM item name>`, BOM names lifted verbatim from
`items_to_build_and_mockups.xlsx`. The col-F row number never appears on a slide — that is our bookkeeping.

**E2 · Every page declares `data-d`, and the sidebar shows it as a colour-coded chip. [auto]**
Indigo for Deliverable 1, amber for Deliverable 2. Where a mockup spans two BOM items, the page chip says
which one that page actually demonstrates:

| Mockup | Covers | Per-page |
|---|---|---|
| 1 | D1.1 Architecture & Data Foundation | both pages D1.1 |
| 2 | D1.2 Context & Semantic Repository · D1.3 Privacy & Security Guardrails | p1 → D1.3 · p2 → D1.2 |
| 3 | D1.4 Live Evaluation Harness Engine · D1.5 Business Target & L3 Roadmap | p1 → D1.4 · p2 → D1.5 |
| 4 | D2.1 Packaged Copilot Skills Engine · D2.3 M365 Copilot Single Entry Point | p1 → D2.3 · p2–p5 → D2.1 · p6 → both |
| 5 | D2.2 RTM / Domain Knowledge Hubs | both pages D2.2 |
| 6 | D2.4 Observability & Cost Control · D2.5 Governance & Lifecycle Kit | p1, p2 → D2.4 · p3 → D2.5 |

---

## F · Type, colour, layout

**F1 · Stage is exactly 1600 × 900.** `?shot=1` strips the rail, counter and hint for PNG export.
`--scale 2` gives 3200 × 1800 for print.

**F2 · Type floor 9.5px, and it applies only to metadata. [auto]**
Prose, table cells and headings sit at 11.5px and up; diagram labels at 11.5px; layer names 16.5px.
Only citation chips and column headers go below 11.5px, never below 9.5px. A flat "everything ≥ 11px"
rule was tried first and rejected — it failed 200+ mono chips whose whole job is to be secondary.
Exempt: `.cmark`, `.cav`, `.tick`, and `.qbr` (a slide *thumbnail*, which must read as a miniature).

**F3 · Palette.** Mockups 1, 2, 3, 6 are Ruvu-native dark on the tokens from
`context/context-layer-pitch-deck-v3.html` — `--bg:#0F1318`, `--panel:#171C24`, `--line:#2A3242`,
`--amber:#F5A623`, `--grn:#22C08A`, `--red:#F26D6D`, `--ind:#8B93F8`; Space Grotesk / IBM Plex Sans /
IBM Plex Mono. Mockups 4 and 5 mount a product-faithful light window inside a dark Ruvu device frame,
with **every annotation outside the window chrome** so nothing reads as a faked screenshot.

**F4 · Dead space gets content that carries the argument, or the panel shrinks. [eye]**
Three pages had 150–225px of empty window. Rather than shrink the frames, the space took the
identical/different/why comparison band, the rendered QBR slide thumbnail with its citation footer, the
source-freshness strip, and the to-scale two-job timeline. Each earns its place; none is filler.

**F5 · Bottom bar on any page with citation chips: legend row, then skill primitives. [auto]**

| Swatch | Means |
|---|---|
| blue `gtm_l3.…` | the governed view the figures were read from |
| blue `QL-…` | `approved_query_id` — the stored query that ran |
| grey `data as of` | the age of the data, not of the reply |
| green `confidence` | how well the question matched a definition |
| amber `grant` | which route-to-market partitions the caller may see |

**F6 · The skill-primitive bar is captioned, never bare. [eye]**
*the building blocks every skill is assembled from.* The eight are slide 19's SHARED PRIMITIVES row —
the architecture diagram's bottom layer redrawn at the point of use. Across every page the same eight light
in different combinations and **nothing is ever added**; a ninth primitive would mean a new build, not a
configuration.

---

## G · Structural invariants [auto]

Three bugs shipped past visual review before these existed. None was visible in a screenshot of the page
it broke.

**G1 · No class may be both a positioned component and a modifier.**
`.todo` was a page component (`position:absolute; inset:0`) *and* a nav modifier (`.navitem.todo`). Every
pending nav button stretched to fill the sidebar and covered it.

**G2 · `.frame`, `.ribbon`, `.annocol`, `.strip`, `.palette` are direct children of their `.page`.**
A regex that ate one `</div>` re-parented the bottom bar into an annotation column; it laid out at 368px
instead of 1504px and produced dozens of confusing downstream errors.

**G3 · Per-page tag counts balance.** A nested `<b>` swallowed the page furniture after it.

**G3b · Direct children of a page must not overlap each other.** Adding the locator line at a fixed offset put
it on top of existing content on all 19 pages at once. Nothing else in the audit saw it — no box overflowed, no
text was clipped, it simply drew over. Full containment is exempt: a group frame drawn around the boxes it
groups is deliberate.

**G4 · No content taller than its own box.** One rule covers both clipping and spill-over. Scoping this to
a class allow-list once let an inline-styled comparison band spill over the page footer unnoticed.

---

## H · Fixture discipline

**H1 · `scenario-data.json` is the only source of values. [auto]**
No number, name, identifier or timestamp may be introduced at HTML time. Four async step timings and three
routing confidences were invented in markup and had to be backfilled; the check exists so that stops
happening.

**H2 · Arithmetic must close.** Decompositions sum to their total, waterfalls sum to the stated latency,
stage coverages equal value ÷ quota, verdicts match their own thresholds. 50 assertions run over the fixture.

**H3 · Data class.** RTM names, system names, product families and BRD metrics are real. Account names,
people, ARR figures, risk scores and identifiers are invented and must stay Adobe-plausible. Never assert a
settled Adobe result — all figures are quarter-to-date.

---

## I · Build checklist for Mockups 2, 3, 5, 6

Per page, in order:

1. Read the mockup's section in `mockup-spec.md` and the relevant fixture keys.
2. Add any new values to `scenario-data.json` **first**; re-run the consistency script.
3. Build the page. Eyebrow per E1, `data-d` per E2, persona words per C3, colours per C4.
4. If the page shows citation chips, add the bottom-bar legend (F5).
5. If the page shows a refusal, block, exclusion or failure, apply A3 — reason *and* consequence.
6. `python3 render_mockups.py` until clean.
7. Read the PNG at full size and check the **[eye]** rules: A1, A2, A5, B3, B4, C2, C4, D1, D3, F4, F6.

Specific carry-overs already decided:

- **Mockup 2** — the disabled Approve button is the proof that the vendor never authors a definition. The
  conflict card must show both denominators and name the owner who decides. Purview redaction shows the
  before and after side by side, with the rule stated between them.
- **Mockup 3** — EDU fails at 93.8% with the root cause naming `BCR-0301` and `BCR-0304`. Channel reads
  NOT ELIGIBLE, not FAIL — that is D3, readiness versus permission. Label the scorer generically; DeepEval /
  Arize belong in the annotation layer so the mockup does not pre-commit a procurement.
- **Mockup 5** — `gtm_l2.dim_account` is labelled *read-only, RBAC inherited* wherever it appears, because
  the sharpest BRD concern about Claude Projects is that they become an ungoverned backdoor. Handoff fires
  at routing confidence below 0.55 — the same number used on Mockup 4's closing page.
- **Mockup 6** — the cost guardrail offers three priced alternatives, not just a block; a guardrail that only
  says no teaches users to route around it. The deprecated Tron skill shows the consolidation recommendation
  while stating that the retirement decision is Adobe's.

---

## J · Where each rule came from

| Failure | Rule |
|---|---|
| "No metric named. No scope. No timeframe." — the question named a timeframe | A1 |
| "unresolved on words alone" — asserted, not shown | A2 |
| `WITHHELD` with no reason on the Anaplan card | A3 |
| The "turn / the bar / clock" sentence on the async page | B1, B2, B3 |
| `pattern` as a row label, ambiguous against drift and trends | C1 |
| `window 24 h · age 4 h` needing a footnote to parse | C2 |
| Four capability pages read as one-skill-per-persona | D1 |
| col-F row numbers on the slide; no deliverable named | E1, E2 |
| Diagram type too small to read without zooming | F2 |
| 150–225px of dead window space on three pages | F4 |
| `.todo` collision hiding the entire sidebar | G1 |
| Bottom bar re-parented into an annotation column | G2 |
| Nested `<b>` swallowing page furniture | G3 |
| Comparison band spilling over the footer | G4 |
| Five hub-readiness criteria labelled "required" that Adobe never wrote | A3b |
| CORP 82% / EDU 79% / Channel 41% against a BRD that says ~80% and ~40% | A3c |
| Locator line drawn on top of content on all 19 pages | G3b |
| `.src` component silently restyling every citation chip | G1 (broadened past positioning) |
| Reader unable to place the intake queue in the architecture | D4.1–D4.4 |
| Async timings and routing confidences invented in markup | H1 |
