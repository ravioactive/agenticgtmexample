#!/usr/bin/env python3
"""
Render every built page of adobe-gtm-mockups.html to a slide-ready PNG.

Each page is exported at exactly 1600 x 900 (or a multiple, via --scale) with the
navigation rail, page counter and keyboard hint stripped, so the PNG drops into a
16:9 slide with no cropping.

    pip install playwright && playwright install chromium
    python3 render_mockups.py                 # 1600x900
    python3 render_mockups.py --scale 2       # 3200x1800, for print
    python3 render_mockups.py --only 4        # just Mockup 4's pages

Also runs two checks per page and reports them:
  overflow  — any element extending past the 1600x900 stage, or content clipped
              inside a fixed-height box
  type size — any rendered text below the legibility floor

On the type floor: 9.5px is the hard floor and it applies only to metadata chips,
source citations and column headers — text a reader leans in for, not text the room
reads from the back. Prose, table cells and headings sit at 11.5px and above. A
single flat "everything >= 11px" rule was tried first and rejected: it fails 200+
legitimate mono chips whose whole job is to be secondary.
"""
import argparse
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "adobe-gtm-mockups.html"
OUT = HERE / "png"

W, H = 1600, 900
MIN_TYPE_PX = 9.5

# Legitimately below the floor. .cmark/.cav/.tick are decorative marks with no reading
# content. .qbr is a *thumbnail of a rendered slide* — it is supposed to read as a
# miniature artifact, not as text; enlarging its type would make it stop looking like
# a slide preview, which is the whole point of showing it.
TYPE_EXEMPT = ".cmark, .cav, svg text, .tick, .qbr, .qbr *"


def collect_pages(page):
    return page.evaluate(
        """() => Array.from(document.querySelectorAll('.page'))
                  .map(p => ({ f: p.dataset.f, m: p.dataset.m, t: p.dataset.t }))"""
    )


def audit(page, exempt):
    """Return {overflow: [...], small_type: [...]} for the active page."""
    return page.evaluate(
        """(exempt) => {
            const pg = document.querySelector('.page.active');
            const out = { overflow: [], small_type: [] };
            const R = pg.getBoundingClientRect();
            const exemptEls = new Set(Array.from(pg.querySelectorAll(exempt)));
            for (const el of pg.querySelectorAll('*')) {
                const r = el.getBoundingClientRect();
                if (r.width === 0 && r.height === 0) continue;
                const over = [];
                if (r.right  > R.right  + 1) over.push('right +'  + Math.round(r.right - R.right));
                if (r.bottom > R.bottom + 1) over.push('bottom +' + Math.round(r.bottom - R.bottom));
                if (r.left   < R.left   - 1) over.push('left');
                if (over.length) {
                    out.overflow.push({
                        sel: el.tagName.toLowerCase() + (el.className && typeof el.className === 'string'
                             ? '.' + el.className.trim().split(/\\s+/).join('.') : ''),
                        how: over.join(', '),
                        text: (el.textContent || '').trim().slice(0, 60)
                    });
                }
                // One rule for both failures: content taller than the box it is in.
                // If the box clips, text is cut off; if it does not, text draws over
                // whatever is below. Both are defects and scrollHeight catches both,
                // including flex children with no explicit height of their own — which
                // an earlier class-allow-list version missed.
                if (el.scrollHeight > el.clientHeight + 2 && el.clientHeight > 0) {
                    const clips = getComputedStyle(el).overflow !== 'visible';
                    out.overflow.push({
                        sel: el.tagName.toLowerCase() + '.' +
                             String(el.className).trim().split(/\s+/).join('.'),
                        how: (clips ? 'clipped content +' : 'content spills past its box +') +
                             (el.scrollHeight - el.clientHeight) + 'px',
                        text: (el.textContent || '').trim().slice(0, 60)
                    });
                }
                if (exemptEls.has(el)) continue;
                const hasOwnText = Array.from(el.childNodes)
                    .some(n => n.nodeType === 3 && n.textContent.trim().length > 1);
                if (!hasOwnText) continue;
                const fs = parseFloat(getComputedStyle(el).fontSize);
                if (fs && fs < %f) {
                    out.small_type.push({
                        px: fs,
                        text: (el.textContent || '').trim().slice(0, 50)
                    });
                }
            }
            return out;
        }"""
        % MIN_TYPE_PX,
        exempt,
    )


BANNED = [
    (r"\bthe turn\b", "B2 · 'turn' meaning a reply"),
    (r"\bthe bar\b", "B2 · 'the bar' — name the limit"),
    (r"request leg|response leg", "B2 · 'leg'"),
    (r"at that grain\b", "B2 · 'grain'"),
    (r"in-stride", "B2 · 'in-stride'"),
    (r"compound intent", "B2 · 'compound intent'"),
    (r"atomic operation", "B2 · 'atomic operations'"),
    (r"\bprovenance\b", "B2 · 'provenance'"),
    (r"\bharness\b", "B2 · 'harness' in prose"),
    (r"\bSLA\b", "B2 · 'SLA'"),
    (r"load-bearing|the whole trick|two clocks", "B2 · dead metaphor"),
    (r"\bQTD\b", "B6 · spell out quarter-to-date"),
    (r"\bas-of\b", "B6 · write 'data as of'"),
    (r"2σ", "B6 · write '2 standard deviations'"),
    (r"\bquery pattern\b|>pattern<", "C1 · use approved_query_id"),
    (r"\bcol-F\b|BOM D\d", "E1 · internal traceability off the slide"),
    (r"\bcsm\b(?![-_])", "C3 · persona word is CUSTOMER SUCCESS"),
]

# Acronyms the proposal deck itself uses. Anything else must be spelled out (B6).
DECK_VOCAB = {
    "L0", "L1", "L2", "L3", "L4", "L5", "RTM", "RTMs", "SMB", "CORP", "EDU", "ARR", "KPI", "KPIs",
    "MCP", "RBAC", "P95", "QBR", "SIEM", "BRD", "SQL", "PPTX", "PT", "TB", "GB", "ID", "FY26",
    "UNITY", "CATALOG", "USED", "WITHHELD", "DRIFT", "PASS", "FAIL", "NOT", "ELIGIBLE",
    # single-word status verdicts rendered in tables
    "ACTIVE", "DEPRECATED", "COMPLETE", "BLOCKED", "COST", "BUILDING", "FILE",
    "EXECUTIVE", "ANALYST", "CUSTOMER", "SUCCESS", "SELLER", "OWNER", "AND", "THE", "OR", "VS",
    # real names from the BRD's own source list and the estate description
    "GTM", "VIPMP", "NPS", "RevOps", "EDA", "HITL", "CRM", "FX",
    # file-type marks drawn on artifact cards, not prose
    "MAIL", "PPTX", "PBI",
    # Microsoft Purview classification labels, rendered as tags on the redaction diff
    "PERSON", "EMAIL", "ACCOUNT", "REVENUE",
    # file formats named in the BRD's exportability requirement
    "JSON", "YAML",
    # component-id prefixes; the scheme is decoded on the component index page
    "CTX", "HUB", "AGT", "ACC", "OBS", "EVA",
    # provenance labels; the key is on the component index page
    "RUVU", "PROPOSES", "DECK", "PROPOSAL", "NOTE",
    # the three build-status words; the component index page defines them
    "EXISTS", "EXTEND", "NEW",
}


def audit_language(html_text):
    """The [auto] rules in HOUSE-RULES.md, checked against rendered copy only.

    Reads text with tags stripped, so a banned word inside a class name or a code
    comment does not trip it — only words a reader would actually see.
    """
    import re

    body = html_text[html_text.index('<div id="stagewrap">'):html_text.index('<div id="hint">')]
    out = []
    for m in re.finditer(r'<section class="page"[^>]*data-f="([^"]+)"[^>]*data-d="([^"]+)"[^>]*>(.*?)</section>',
                         body, re.S):
        page, dtag, seg = m.group(1), m.group(2), m.group(3)
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", seg))

        # The eyebrow's <em> carries the Deliverable / BOM item name verbatim (E1).
        # Those are Adobe's words — "Live Evaluation Harness Engine" is a name, not prose.
        prose = re.sub(r'<div class="eyebrow">.*?</div>', " ", seg, flags=re.S)
        prose = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", prose))

        for pat, why in BANNED:
            for hit in re.finditer(pat, prose, re.I):
                out.append({"page": page, "rule": why,
                            "ctx": prose[max(0, hit.start() - 40):hit.start() + 40].strip()})

        # E1 — the eyebrow must name the deliverable
        eb = re.search(r'<div class="eyebrow">(.*?)</div>', seg, re.S)
        if not eb or "Deliverable" not in re.sub(r"<[^>]+>", " ", eb.group(1)):
            out.append({"page": page, "rule": "E1 · eyebrow does not name the deliverable", "ctx": ""})

        # F5 — a page showing citation chips must decode them
        if 'class="cc src"' in seg and "under every answer" not in txt:
            out.append({"page": page, "rule": "F5 · citation chips with no legend on the page", "ctx": ""})

        # B6 — unexplained acronyms.
        # Skipped: two-letter tokens (avatar initials, VP, UI — universally read), and any
        # token inside a run of consecutive capitalised words, which is a UI label such as
        # "USING THIS" or "BUILDING THE FILE", not an acronym a reader has to decode.
        in_caps_run = set()
        for run in re.findall(r"\b(?:[A-Z][A-Z0-9]+\s+){1,}[A-Z][A-Z0-9]+\b", txt):
            in_caps_run.update(run.split())
        for tok in set(re.findall(r"\b[A-Z]{3,6}\b", txt)):
            if tok in DECK_VOCAB or tok in in_caps_run:
                continue
            if re.search(re.escape(tok) + r"[-_a-z]", txt):   # part of an identifier
                continue
            out.append({"page": page, "rule": f"B6 · acronym '{tok}' is not deck vocabulary",
                        "ctx": txt[max(0, txt.find(tok) - 40):txt.find(tok) + 40].strip()})
    return out


def audit_fixture(html_text, fixture_path):
    """H1 — no value may be introduced in markup that is absent from the fixture."""
    import re

    if not fixture_path.exists():
        return []
    raw = fixture_path.read_text()
    body = html_text[html_text.index('<div id="stagewrap">'):html_text.index('<div id="hint">')]
    txt = re.sub(r"<[^>]+>", " ", body)
    out = []
    for tok in set(re.findall(r"\b(?:QL-[A-Z]+-\d+|req_[a-z0-9-]+|sess_[a-z0-9-]+|dfo_[a-z0-9-]+|"
                              r"BCR-\d+|ACC-\d+|gtm_l\d\.\w+|AGT-[A-Z]+-\d+)\b", txt)):
        if tok not in raw:
            out.append(tok)
    return out


def audit_tag_balance(html_text):
    """Per-page open/close tag counts.

    A stray nested or unclosed inline tag re-parents everything after it — that is
    how a `.palette` ended up inside a `<b>`. Counting is cruder than parsing but it
    localises the fault to one page in one pass, which is what you want at 2am.
    """
    import re

    out = []
    for m in re.finditer(r'<section class="page"[^>]*data-f="([^"]+)"[^>]*>(.*?)</section>',
                         html_text, re.S):
        f, body = m.group(1), m.group(2)
        for tag in ["div", "b", "i", "span", "em", "p", "table", "tr", "td", "th", "svg", "g", "text"]:
            o = len(re.findall(rf"<{tag}[\s>]", body))
            c = len(re.findall(rf"</{tag}>", body))
            if o != c:
                out.append({"page": f, "tag": tag, "delta": o - c})
    return out


def audit_structure(page):
    """Page-level furniture must be a DIRECT child of its .page.

    `.frame`, `.ribbon`, `.annocol`, `.strip` and `.palette` are all positioned
    absolutely against the page. If an editing slip nests one inside another
    positioned element, it silently re-anchors to that element's box and lays out
    at the wrong size — the geometry checks then report dozens of confusing
    downstream overflows instead of the one real cause.
    """
    return page.evaluate(
        """() => {
            const out = [];
            for (const pg of document.querySelectorAll('.page')) {
                for (const sel of ['.frame', '.ribbon', '.annocol', '.strip', '.palette']) {
                    for (const el of pg.querySelectorAll(sel)) {
                        if (el.parentElement !== pg) {
                            out.push({
                                page: pg.dataset.f, sel: sel,
                                parent: el.parentElement.className || el.parentElement.tagName,
                                w: Math.round(el.getBoundingClientRect().width)
                            });
                        }
                    }
                }
            }
            return out;
        }"""
    )


def audit_page_overlap(page):
    """Direct children of a .page must not overlap each other.

    Page furniture is all absolutely positioned, so a new element placed at a fixed
    offset can silently sit on top of existing content on every page at once — which
    is what happened when the locator line was added at top:88px. Nothing else in the
    audit sees this: no box overflows, no text is clipped, it just draws over.
    """
    return page.evaluate(
        """() => {
            const out = [];
            for (const pg of document.querySelectorAll('.page')) {
                pg.classList.add('active');
                const kids = [...pg.children].filter(e => {
                    const r = e.getBoundingClientRect();
                    return r.height > 0 && e.tagName !== 'svg';
                });
                for (let i = 0; i < kids.length; i++) {
                    for (let j = i + 1; j < kids.length; j++) {
                        const a = kids[i].getBoundingClientRect();
                        const b = kids[j].getBoundingClientRect();
                        const hits = a.bottom > b.top + 1 && a.top < b.bottom - 1 &&
                                     a.right > b.left + 1 && a.left < b.right - 1;
                        // Full containment is deliberate — a group frame drawn around
                        // the boxes it groups. Only partial overlap is a defect.
                        const contains = (x, y) => x.left <= y.left + 1 && x.right >= y.right - 1 &&
                                                   x.top <= y.top + 1 && x.bottom >= y.bottom - 1;
                        if (hits && !contains(a, b) && !contains(b, a)) {
                            out.push({
                                page: pg.dataset.f,
                                a: (kids[i].className || kids[i].tagName) + '',
                                b: (kids[j].className || kids[j].tagName) + ''
                            });
                        }
                    }
                }
                pg.classList.remove('active');
            }
            return out.slice(0, 20);
        }"""
    )


def audit_css_collisions(html_text):
    """Find class names used both as a standalone component and as a modifier.

    This is the exact signature of the bug that shipped: `.todo` was defined once as
    a page-level component (`position:absolute; inset:0`) and once as a nav modifier
    (`.navitem.todo`). Every pending nav button inherited the absolute positioning and
    covered the whole sidebar. Geometry checks catch the symptom; this catches the cause.
    """
    import re

    style = re.search(r"<style>(.*?)</style>", html_text, re.S)
    if not style:
        return []
    css = re.sub(r"/\*.*?\*/", "", style.group(1), flags=re.S)  # comments would leak into selectors
    standalone, modifier, decls = {}, {}, {}
    for rule in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        sel, body = rule.group(1).strip(), rule.group(2)
        for part in sel.split(","):
            part = part.strip()
            if not part:
                continue
            last = re.split(r"[\s>+~]+", part)[-1]
            classes = re.findall(r"\.([A-Za-z0-9_-]+)", last)
            if not classes:
                continue
            # "Standalone component" means a BARE class rule (`.src{`), not one scoped
            # by an ancestor (`.wfrow .n{`). A scoped rule cannot leak onto an unrelated
            # element, so treating it as a component produced four false positives.
            if len(classes) == 1 and last == "." + classes[0] and part == last:
                standalone.setdefault(classes[0], []).append(part)
                decls.setdefault(classes[0], []).append(body)
            elif len(classes) > 1:
                # In `.navitem.todo` the FIRST class is the base component and the rest
                # are modifiers. Only a modifier can be accidentally inheriting layout
                # from an unrelated component of the same name, so only flag those.
                # Without this, `.abox` / `.abox.hi` and `.page` / `.page.active` — both
                # correct base+modifier pairs — report as collisions.
                for c in classes[1:]:
                    modifier.setdefault(c, []).append(part)

    hits = []
    for cls in sorted(set(standalone) & set(modifier)):
        # Any layout- or paint-affecting declaration, not just positioning. The first
        # version of this check only looked for position/inset and therefore missed
        # `.src`, a hub source card whose padding and white background silently
        # restyled every `.cc.src` citation chip in Mockup 4.
        risky = [d for d in decls[cls]
                 if re.search(r"(^|;)\s*(position|inset|display|padding|margin|width|height|"
                              r"background|border|font-size|flex)\s*:", d)]
        if risky:
            hits.append({
                "cls": cls,
                "standalone": standalone[cls],
                "modifier": modifier[cls],
            })
    return hits


def audit_chrome(page):
    """Audit the app shell (nav rail, hud, hint) — never visible in ?shot=1 mode,
    and therefore never checked by the per-page audit."""
    return page.evaluate(
        """() => {
            const rail = document.getElementById('rail');
            const out = { oversized: [], overlaps: [] };
            const R = rail.getBoundingClientRect();
            const els = [...rail.querySelectorAll('*')].filter(e => {
                const r = e.getBoundingClientRect();
                return r.width > 0 && r.height > 0;
            });
            for (const e of els) {
                const r = e.getBoundingClientRect();
                // Only nav rows and groups — the unclassed wrapper that holds every
                // group is legitimately as tall as the rail.
                const isRow = e.classList.contains('navitem') ||
                              e.classList.contains('navgrp') ||
                              e.tagName === 'H4';
                if (!isRow) continue;
                // no single nav row or group should be more than half the rail tall
                if (r.height > R.height * 0.5 && e !== rail) {
                    out.oversized.push({
                        sel: e.tagName.toLowerCase() + '.' + String(e.className).trim().split(/\s+/).join('.'),
                        h: Math.round(r.height),
                        text: (e.textContent || '').trim().slice(0, 40)
                    });
                }
            }
            for (let i = 0; i < els.length; i++) {
                for (let j = i + 1; j < els.length; j++) {
                    const a = els[i], c = els[j];
                    if (a.contains(c) || c.contains(a)) continue;
                    const x = a.getBoundingClientRect(), y = c.getBoundingClientRect();
                    if (x.bottom > y.top + 1 && x.top < y.bottom - 1 &&
                        x.right > y.left + 1 && x.left < y.right - 1) {
                        out.overlaps.push([
                            (a.textContent || '').trim().slice(0, 26),
                            (c.textContent || '').trim().slice(0, 26)
                        ]);
                    }
                }
            }
            out.overlaps = out.overlaps.slice(0, 12);
            return out;
        }"""
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", type=int, default=1, help="device scale factor")
    ap.add_argument("--only", type=str, default=None, help="only this mockup number")
    ap.add_argument("--no-audit", action="store_true")
    ap.add_argument("--lint", action="store_true",
                    help="language + traceability checks only, no rendering")
    args = ap.parse_args()

    if not SRC.exists():
        sys.exit(f"not found: {SRC}")
    OUT.mkdir(exist_ok=True)

    problems = 0
    html = SRC.read_text()

    lang = audit_language(html)
    for h in lang:
        problems += 1
        print(f"  LANGUAGE  {h['page']:<24} {h['rule']}" + (f"   …{h['ctx']}…" if h["ctx"] else ""))
    stray = audit_fixture(html, HERE / "scenario-data.json")
    for tok in stray:
        problems += 1
        print(f"  FIXTURE   identifier {tok!r} appears on a page but not in scenario-data.json")
    if not lang and not stray:
        print("  language + fixture                OK")
    if args.lint:
        print(f"\n{problems} violation(s)." if problems else "\nClean.")
        sys.exit(1 if problems else 0)

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage"])
        ctx = browser.new_context(
            viewport={"width": W, "height": H}, device_scale_factor=args.scale
        )
        page = ctx.new_page()

        # --- shell checks, before any page rendering ---
        css_hits = audit_css_collisions(SRC.read_text())
        for h in css_hits:
            problems += 1
            print(f"  CSS COLLISION  .{h['cls']}  component {h['standalone']}"
                  f"  also used as modifier {h['modifier']}")

        for t_ in audit_tag_balance(SRC.read_text()):
            problems += 1
            print(f"  TAG IMBALANCE  {t_['page']} · <{t_['tag']}> {t_['delta']:+d}")

        page.goto(SRC.as_uri())          # no ?shot=1 — the rail must be visible
        page.wait_for_timeout(1200)      # webfonts
        for o in audit_page_overlap(page):
            problems += 1
            print(f"  OVERLAP        {o['page']} · .{o['a']} sits on .{o['b']}")
        for m in audit_structure(page):
            problems += 1
            print(f"  MIS-NESTED     {m['page']} · {m['sel']} sits inside .{m['parent']}"
                  f" (width {m['w']}px, should be page-width)")
        ch = audit_chrome(page)
        for o in ch["oversized"]:
            problems += 1
            print(f"  RAIL oversized  {o['sel']}  height {o['h']}px  {o['text']!r}")
        for a, b_ in ch["overlaps"]:
            problems += 1
            print(f"  RAIL overlap    {a!r} <-> {b_!r}")
        if not css_hits and not ch["oversized"] and not ch["overlaps"] and problems == 0:
            print("  app shell (nav rail, css)         OK")

        page.goto(SRC.as_uri() + "?shot=1")
        page.wait_for_timeout(900)

        for meta in collect_pages(page):
            if args.only and meta["m"] != args.only:
                continue
            # Changing only the hash does not re-run the page's boot code, so force
            # a real load for each page rather than trusting the deep link.
            page.goto(SRC.as_uri() + "?shot=1#" + meta["f"])
            page.reload()
            page.wait_for_timeout(600)
            active = page.evaluate(
                "() => document.querySelector('.page.active').dataset.f"
            )
            assert active == meta["f"], f"expected {meta['f']} active, got {active}"
            dest = OUT / f"{meta['f']}.png"
            page.locator(".page.active").screenshot(path=str(dest))

            line = f"  {meta['f']:<32} Mockup {meta['m']} · {meta['t']}"
            if not args.no_audit:
                a = audit(page, TYPE_EXEMPT)
                bad = len(a["overflow"]) + len(a["small_type"])
                problems += bad
                line += "   OK" if bad == 0 else f"   {bad} ISSUE(S)"
                print(line)
                for o in a["overflow"]:
                    print(f"      overflow  {o['sel']}  [{o['how']}]  {o['text']!r}")
                for t in a["small_type"]:
                    print(f"      type      {t['px']:.1f}px  {t['text']!r}")
            else:
                print(line)

        browser.close()

    print(f"\nPNGs written to {OUT}")
    if problems:
        print(f"{problems} layout issue(s) — fix before the deck build.")
        sys.exit(1)
    print("No overflow, no type below %.0fpx." % MIN_TYPE_PX)


if __name__ == "__main__":
    main()
