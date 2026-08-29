---
name: "analysis-doc-standards"
description: "Binding content, diagram and verification standards for building or reviewing an analysis document, technical brief, or interactive HTML report. Use when writing, extending, restructuring or auditing any such document, when building charts, diagrams, roadmaps or swimlanes for one, or before showing a page to the reader."
---

# Analysis document standards

Binding rules for any analysis document, technical brief or interactive HTML report.
Every rule exists because a specific defect shipped and a reader caught it. Apply them
while building, not as a pass at the end — most of them are cheap to honour up front and
expensive to retrofit.

Two parts: **content and language**, then **diagrams and the checks that must pass
before a page is shown**.

---

## Part 1 · Content and language

The failure these prevent: second-order charts and derived findings presented with no
foundation under them. A reader who has not built the document cannot decode an
identifier, a colour, or a term of art from context. Presenting analysis before
definition makes the work unreadable and wastes its content.

### Define before you display

1. **Define every identifier scheme before its first use, on the page where it first
   appears.** Schemes like `WP-*`, `M0`–`M7`, `D1.x`, `R-*` each need a plain sentence
   saying what the scheme is and what one instance means.
2. **Every visual marker needs a legend.** Colour, line style, shape, filled-vs-hollow —
   if it carries meaning, name the meaning on the same page as the mark.
3. **Never use a term of art without defining it at first use, and name its source.** If
   a term comes from the client's own document, say so and say what it holds.
4. **Never define a marker the page does not show.** A notation block that explains an
   identifier the reader never encounters is worse than no notation block. Conversely,
   never show a marker the page has not defined.
5. **Every term or code inside a diagram or table is reachable from where it appears** —
   a legend on the same figure, or a link to the section that defines it.

### Order and structure

6. **Order every page foundations first:** what the thing is → the enumerated items with
   definitions → the diagram → then the derived analysis. Never open a page with a
   finding.
7. **Charts close a section, they do not open it.** The reader must already know what the
   axes, units and marks mean before the chart appears.
8. **Derived insight goes after the thing it is derived from.** A chart summarising across
   a whole roadmap belongs at the foot of the page, not before the reader has seen the
   roadmap it summarises.
9. **A list of identifiers is not content.** Every ID gets one or two plain sentences next
   to it saying what the work actually is. Keep the ID appended to the definition, not
   standing in place of it.
10. **A long list is not an explanation.** When a set of items has a place in a picture
    already drawn, redraw that picture and highlight them there, then keep the table short
    underneath. The audience is a human decision-maker; dense machine-readable blocks are
    an appendix, never the primary presentation.

### Language

11. **Ban ambiguous shorthand nouns for precise quantities.** Words like "floor", "spine",
    "bar", "long pole", "unlimited" mean nothing on their own. Either write the precise
    phrase, or define the shorthand once and attach the definition to it.
12. **No colloquial or directionless headings.** "Where the room is", "What runs beside
    it" — street phrasing clips the meaning and leaves the reader guessing at the subject.
    A heading names its subject in plain, precise words. Where the heading alone cannot
    carry the point, add one sentence of subtext rather than reaching for a colourful
    phrase.
13. **A table column heading says what the column holds.** "Basis" says nothing. Name the
    content. Where a cell carries more than one kind of information, give it labelled
    sections rather than a run-on sentence.
14. **Never print a decimal week.** Write "3 weeks 4 days", not "3.75 weeks". Decimal time
    does not translate to how anyone plans work. The same applies to any unit a human
    schedules in.
15. **Show ratios as fractions, not decimals.** "1/3" and "1/5" carry their meaning;
    0.333333 and 0.2 do not. State what the numerator and the denominator each count.
16. **Use the client's own vocabulary from their own document.** Writing "remediation"
    where their source says "build-out" both misnames the work and implies their platform
    is broken. Check any verb that characterises the reader's own estate.
17. **Write in short, plain sentences.** Do not compress several ideas into one stitched
    phrase — that compression is what causes most of the failures above.
18. **Every sentence describing a mechanism names something checkable:** a concrete type
    or class, a file or module, an exact operation, or a quantity with its unit. No
    metaphor for mechanism. No intensifiers asserting importance. If deleting the emphasis
    leaves nothing, the sentence had no content.

### Layout of text

19. **One consistent line length for all body text.** Cap paragraphs and list items at a
    readable measure so every block wraps the same way. Do not let some paragraphs run the
    full container width while others are capped — it reads as text chopped off mid-line.
20. **Text fills its container.** If a block is capped at a readable measure, cap the
    container to match. Never leave short ragged lines inside a wide box. Watch for a
    global prose measure silently capping a wide element such as a multi-column list —
    override it explicitly where the element is meant to be wide.

### Before shipping

21. **Run a cold-reader pass.** Take each label, colour, ID and term in turn and ask
    whether someone who has read nothing else could understand it. If not, add the minimum
    sentence that fixes it.

---

## Part 2 · Diagrams

These defects are invisible while writing the generator and obvious to a reader in one
second. Only mechanical checking catches them reliably.

1. **Rendered text size, not declared size, is what matters.** An SVG with a viewBox
   scales its text along with the drawing. A 12px label in a chart squeezed to 80% of its
   natural width renders at 9.6px. Always measure
   `declared size × (rendered width / viewBox width)`.
2. **Diagram text sits 10–20% below the page font size, and never lower.** With a 15px
   body that means 12–13.5px. Check it, do not assume it.
3. **Hold every chart between its natural width and 1.125× of it.** Below the floor the
   labels drop under legibility; above it they grow past body text and the chart shouts.
   Apply this centrally to every chart, not per figure.
4. **A wide diagram scrolls sideways, it never shrinks to fit.** Put the minimum width on
   the SVG element itself — a wrapper's padding and scrollbar eat into it and pull the
   text back under the floor.
5. **Text never overflows its box.** Size the box to the label, or shorten the label and
   put the full text in the surrounding prose. Measure after rendering.
6. **Size the gutter to the longest label**, computed from the text, not guessed. Never
   clip a name a reader needs in order to follow a reference.
7. **Labels are names, not codes.** Put a short name first and demote the identifier. Grow
   the box to fit rather than truncating the name.
8. **Every class used inside a figure needs a fill rule.** A class with no rule falls back
   to black and disappears on a dark background. Sweep the generator for classes used in
   markup but absent from the stylesheet.
9. **Every connector carries an arrowhead and a label** naming what passes along it. An
   unlabelled arrow only says "something follows"; that is not worth drawing. When one
   node feeds several others, stack the labels vertically — side-by-side placement cannot
   be made collision-proof.
10. **Time runs top to bottom; roles run across.** In a schedule, horizontal position means
    *when*, so an activity waiting on an upstream one visibly sits further right. List
    activities in chronological order down the page with their bars beside them.
11. **Colour that sits under text must not follow the theme.** A label drawn on a coloured
    fill is not on the page background; pinning the fill and the ink together is the only
    way to hold contrast in both light and dark schemes.
12. **Interactive figures explain themselves on hover.** A bar in a schedule should say
    what it receives, what happens in it, and what it hands downstream.
13. **Give a stacked or apportioned figure an exact total.** Rounding each share
    independently does not sum to the whole. Use largest-remainder allocation so the parts
    add up to the stated total exactly.

---

## Part 3 · The checks that must pass before showing a page

Run headless over every page, in **both colour schemes**, at **several viewport widths**
(2400, 1600, 1280, 1100). Zero tolerance on all of them.

- smallest **rendered** text in any figure is at or above the floor
- no two text nodes in a figure overlap
- no text extends past its viewBox, past its own box, or under a filled shape that is not
  its own background
- no text below a 3:1 contrast ratio against the surface it actually sits on — composite
  translucent backgrounds up the ancestor chain, and for SVG text use the shape underneath
  rather than the page
- no decimal weeks, or other unhelpful decimal durations, anywhere in the prose
- every inline reference marker resolves to a register entry, and no entry is orphaned
- no console errors, and each page's anchor activates the right page

Two further habits that catch a whole class of bug:

- **Prove the checker is live before trusting a zero.** A checker that silently measures
  hidden elements returns a clean result for the wrong reason. Assert that it found a
  non-zero number of nodes, or lower a threshold until it reports something.
- **A defect that only appears at one width or one colour scheme is still a defect.**
  Two shipped exactly that way: a chart scaling under the floor at 1280px, and identifiers
  rendering black in dark mode.

### State and interaction

- **Seed a value once, in one language, and ship it.** Computing a control's initial value
  in the generator and recomputing it in the browser drifts: Python rounds a half to even,
  JavaScript rounds it up. A reset that lands somewhere other than where the page opened
  is a bug the reader will find.
- **Format the seed the way the restore path will write it.** A field opening as `1.0` and
  resetting to `1` looks like a change even though the number is identical.
- **Make the opening state internally consistent.** A page that opens announcing its own
  parts do not add up teaches the reader to distrust it.
- **Test interaction at the extremes**, not just the middle: minimum, maximum, and the
  point where a clamp binds. Assert the invariant holds at each.

