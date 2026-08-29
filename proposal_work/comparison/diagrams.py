"""Every figure in the comparison document.

All of them are SVG built from the fixtures in deck_facts.py and model.py, so a
figure cannot disagree with the prose beside it. Text is never smaller than 12px
once rendered: each figure declares style="min-width:Wpx" against its own
viewBox width so the browser can widen it but never shrink it below the size the
geometry was designed at.
"""
import html as H

import deck_facts as D
import model as M

BODY_PX = 15


def esc(s):
    return H.escape(str(s))


def legend(items, title):
    """A colour key. Every fill used in a figure is named here before it is shown."""
    sw = ''.join(f'<span class="lg"><i class="sw {c}"></i>{esc(t)}</span>' for c, t in items)
    return f'<div class="legend"><b>{esc(title)}</b>{sw}</div>'


# ------------------------------------------------------------------ figure 1
def deck_gantt():
    """The deck's own twelve weeks, redrawn from the coordinates on its slide 7.

    Rows are the ten activity bars in the order the deck stacks them. The three
    phase bands sit above; the three gate verticals cut the full height; the four
    deliverable acceptance points sit on the week they are accepted at.
    """
    # The label column is sized to the longest activity name at 12.8px, so no bar
    # is ever drawn over a label.
    x0, colw, rowh = 352, 62, 30
    top = 78
    w = x0 + D.WEEKS * colw + 210
    h = top + len(D.BARS) * rowh + 76
    o = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img" style="min-width:{w}px">']

    # phase bands
    for pid, label, a, b in D.PHASES:
        px = x0 + (a - 1) * colw
        pw = (b - a + 1) * colw
        o.append(f'<rect x="{px}" y="14" width="{pw - 4}" height="22" rx="3" class="band {pid}"/>')
        o.append(f'<text x="{px + pw / 2 - 2:.0f}" y="29" class="bandlab" '
                 f'text-anchor="middle">{esc(label)}</text>')

    # week columns
    for wk in range(1, D.WEEKS + 1):
        cx = x0 + (wk - 1) * colw
        o.append(f'<line x1="{cx}" y1="{top - 26}" x2="{cx}" y2="{h - 54}" class="grid"/>')
        o.append(f'<text x="{cx + colw / 2:.0f}" y="{top - 12}" class="tick" '
                 f'text-anchor="middle">wk {wk}</text>')
    o.append(f'<line x1="{x0 + D.WEEKS * colw}" y1="{top - 26}" '
             f'x2="{x0 + D.WEEKS * colw}" y2="{h - 54}" class="grid"/>')

    o.append(f'<text x="0" y="29" class="colgroup">phase, as the deck names it</text>')
    o.append(f'<text x="0" y="{top - 12}" class="colgroup">activity, and the weeks it runs</text>')

    # gate verticals, drawn first so bars sit on top of them
    for gid, glab, gwk, _ in D.GATES:
        gx = x0 + gwk * colw
        o.append(f'<line x1="{gx}" y1="{top - 30}" x2="{gx}" y2="{h - 54}" class="gateline"/>')
        o.append(f'<circle cx="{gx}" cy="{top - 32}" r="4.5" class="gatedot"/>')

    y = top
    for bid, label, a, b, phase in D.BARS:
        o.append(f'<rect x="0" y="{y}" width="{w}" height="{rowh}" class="rowbg"/>')
        o.append(f'<text x="4" y="{y + 20}" class="rowid">{esc(bid)}</text>')
        o.append(f'<text x="40" y="{y + 20}" class="rowlab">{esc(label)}</text>')
        bx = x0 + (a - 1) * colw + 4
        bw = (b - a + 1) * colw - 8
        span = 'week' if a == b else 'weeks'
        tip = f'{bid} · {label} · {span} {a}' + ('' if a == b else f' to {b}')
        o.append(f'<rect x="{bx}" y="{y + 8}" width="{bw}" height="14" rx="3" '
                 f'class="bar {phase}"><title>{esc(tip)}</title></rect>')
        o.append(f'<text x="{x0 + D.WEEKS * colw + 8}" y="{y + 20}" class="rowwk">'
                 f'{esc(span)} {a}' + ('' if a == b else f' to {b}') + '</text>')
        y += rowh

    # gate and deliverable labels along the foot
    for gid, glab, gwk, _ in D.GATES:
        gx = x0 + gwk * colw
        o.append(f'<text x="{gx - 4}" y="{h - 36}" class="gatelab" '
                 f'text-anchor="end">{esc(glab)}</text>')
    marks = ' · '.join(f'{d[0]} accepted at week {d[2]}' for d in D.DELIVERABLES)
    o.append(f'<text x="0" y="{h - 12}" class="tick">deliverables: {esc(marks)}</text>')
    o.append('</svg>')
    return ('<div class="scrollx">' + ''.join(o) + '</div>'
            + legend([(p[0], p[1]) for p in D.PHASES]
                     + [('gateline', 'a gate: a decision the deck asks Adobe for')],
                     'Bars are coloured by the phase they sit in'))


# ------------------------------------------------------------------ figure 2
def fte_profile():
    """Who is on the deck's programme in each of its twelve weeks.

    Each week is a stack of the four seats. The dashed line is the average over
    the twelve weeks; the number above each stack is that week's total.
    """
    x0, colw, base = 214, 68, 250
    w = x0 + D.WEEKS * colw + 30
    h = 330
    peak = D.peak_fte()
    scale = 176 / peak
    o = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img" style="min-width:{w}px">']
    o.append(f'<text x="0" y="20" class="colgroup">people on the programme, by week</text>')

    weekly = D.weekly_fte()
    for wk in range(1, D.WEEKS + 1):
        cx = x0 + (wk - 1) * colw
        yy = base
        for sid, name, alloc, a, b in D.SEATS:
            if not (a <= wk <= b):
                continue
            hgt = alloc * scale
            yy -= hgt
            o.append(f'<rect x="{cx + 7}" y="{yy:.1f}" width="{colw - 18}" height="{hgt:.1f}" '
                     f'class="fte {D.SEAT_COLOUR[sid]}"><title>{esc(name)} · '
                     f'{alloc:.0%} in week {wk}</title></rect>')
        o.append(f'<text x="{cx + colw / 2 - 4:.0f}" y="{yy - 7:.0f}" class="stackval" '
                 f'text-anchor="middle">{weekly[wk - 1]:g}</text>')
        o.append(f'<text x="{cx + colw / 2 - 4:.0f}" y="{base + 17}" class="tick" '
                 f'text-anchor="middle">wk {wk}</text>')

    avg = D.mean_fte()
    ay = base - avg * scale
    o.append(f'<line x1="{x0}" y1="{ay:.1f}" x2="{x0 + D.WEEKS * colw}" y2="{ay:.1f}" '
             f'class="avgline"/>')
    o.append(f'<text x="{x0 - 8}" y="{ay + 4:.0f}" class="axlab" text-anchor="end">'
             f'average {avg:g} people</text>')
    py = base - peak * scale
    o.append(f'<text x="{x0 - 8}" y="{py + 4:.0f}" class="axlab" text-anchor="end">'
             f'peak {peak:g} people</text>')
    o.append(f'<line x1="{x0}" y1="{base}" x2="{x0 + D.WEEKS * colw}" y2="{base}" class="axis"/>')
    o.append(f'<text x="0" y="{h - 30}" class="tick">Each block is one seat at the allocation '
             f'the deck gives it. Stack height is the crew that week.</text>')
    o.append(f'<text x="0" y="{h - 12}" class="tick">'
             f'{D.total_pw():g} person-weeks in total, which is the sum of the twelve stacks.</text>')
    o.append('</svg>')
    return ('<div class="scrollx">' + ''.join(o) + '</div>'
            + legend([(D.SEAT_COLOUR[s[0]], s[1]) for s in D.SEATS],
                     'Blocks are coloured by seat'))


# ------------------------------------------------------------------ figure 3
def concurrency_chart():
    """How many of the deck's ten activities are live in each week."""
    x0, colw, base = 214, 68, 150
    w = x0 + D.WEEKS * colw + 30
    h = 232
    con = D.concurrency()
    scale = 104 / max(con)
    o = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img" style="min-width:{w}px">']
    o.append('<text x="0" y="20" class="colgroup">activities running at once, by week</text>')
    for wk in range(1, D.WEEKS + 1):
        cx = x0 + (wk - 1) * colw
        n = con[wk - 1]
        hgt = n * scale
        cls = 'thin' if n <= 1 else 'norm'
        o.append(f'<rect x="{cx + 7}" y="{base - hgt:.1f}" width="{colw - 18}" '
                 f'height="{hgt:.1f}" class="conbar {cls}"><title>week {wk} · '
                 f'{n} activit{"y" if n == 1 else "ies"} live</title></rect>')
        o.append(f'<text x="{cx + colw / 2 - 4:.0f}" y="{base - hgt - 7:.0f}" '
                 f'class="stackval" text-anchor="middle">{n}</text>')
        o.append(f'<text x="{cx + colw / 2 - 4:.0f}" y="{base + 17}" class="tick" '
                 f'text-anchor="middle">wk {wk}</text>')
    o.append(f'<line x1="{x0}" y1="{base}" x2="{x0 + D.WEEKS * colw}" y2="{base}" class="axis"/>')
    thin = [i + 1 for i, n in enumerate(con) if n <= 1]
    o.append(f'<text x="0" y="{h - 30}" class="tick">Counted from the bar positions on the '
             f'deck\'s own timeline, not from any statement of effort.</text>')
    o.append(f'<text x="0" y="{h - 12}" class="tick">Weeks {esc(", ".join(str(t) for t in thin))} '
             f'carry a single activity. The crew does not fall in those weeks.</text>')
    o.append('</svg>')
    return ('<div class="scrollx">' + ''.join(o) + '</div>'
            + legend([('conthin', 'one activity live'), ('connorm', 'two or more live')],
                     'Bars are coloured by how much is running'))


# ------------------------------------------------------------------ figure 4
def scale_bars():
    """The two engagements on the four measures they both express."""
    rows = [
        ('Elapsed weeks', D.WEEKS, 'weeks', f'{D.WEEKS} weeks',
         M.HTML_FLOOR, f'{M.HTML_FLOOR_WORDS} at the unconstrained floor'),
        ('Effort', D.total_pw(), 'person-weeks', f'{D.total_pw():g} person-weeks',
         M.HTML_PW, f'{M.HTML_PW:g} person-weeks'),
        ('Crew at its peak', D.peak_fte(), 'people', f'{D.peak_fte():g} people',
         M.HTML_C1['crew_fte'], f'{M.HTML_C1["crew_fte"]:g} people, smallest-crew scenario'),
        ('Units of work', len(D.BARS), 'activity bars', f'{len(D.BARS)} activity bars',
         M.HTML_WPS, f'{M.HTML_WPS} work packages'),
    ]
    # w leaves room for the longest value label to sit clear of the longest bar.
    x0, w = 232, 1060
    barw = 420
    rowh = 56
    h = 42 + len(rows) * rowh + 34
    o = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img" style="min-width:{w}px">']
    o.append('<text x="0" y="18" class="colgroup">the deck</text>')
    o.append(f'<text x="{x0}" y="18" class="colgroup">against the staffing analysis, '
             f'on a shared scale per row</text>')
    y = 42
    for label, dv, _du, dlab, hv, hlab in rows:
        top = max(dv, hv)
        o.append(f'<text x="0" y="{y + 16}" class="rowlab">{esc(label)}</text>')
        for i, (v, txt, cls) in enumerate(((dv, dlab, 'deck'), (hv, hlab, 'html'))):
            by = y + 4 + i * 20
            bw = max(4, v / top * barw)
            o.append(f'<rect x="{x0}" y="{by}" width="{bw:.1f}" height="13" rx="2" '
                     f'class="cmp {cls}"/>')
            o.append(f'<text x="{x0 + bw + 8:.0f}" y="{by + 11}" class="cmpval">'
                     f'{esc(txt)}</text>')
        y += rowh
    o.append(f'<text x="0" y="{h - 12}" class="tick">Each row is scaled to its own larger '
             f'value, so bar lengths compare within a row and never across rows.</text>')
    o.append('</svg>')
    return ('<div class="scrollx">' + ''.join(o) + '</div>'
            + legend([('cmpdeck', 'Chapter 3 deck'), ('cmphtml', 'staffing analysis')],
                     'Bars are coloured by document'))


# ------------------------------------------------------------------ figure 5
def coverage_matrix():
    """The eighteen planning dimensions, and how far each document carries them."""
    x0, cw, rowh = 300, 128, 30
    w = x0 + cw * 2 + 470
    h = 66 + len(M.DIMENSIONS) * rowh + 34
    o = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img" style="min-width:{w}px">']
    o.append('<text x="0" y="16" class="colgroup">what a staffing plan can carry</text>')
    for i, name in enumerate(('the deck', 'the analysis')):
        cx = x0 + i * cw
        o.append(f'<rect x="{cx + 2}" y="24" width="{cw - 8}" height="20" rx="3" '
                 f'class="colhdr"/>')
        o.append(f'<text x="{cx + cw / 2 - 3:.0f}" y="38" class="colname" '
                 f'text-anchor="middle">{esc(name)}</text>')
    o.append(f'<text x="{x0 + cw * 2 + 10}" y="38" class="colgroup">what that means here</text>')

    y = 66
    for did, name, meaning, dl, dnote, hl, hnote in M.DIMENSIONS:
        o.append(f'<rect x="0" y="{y}" width="{w}" height="{rowh - 2}" class="rowbg"/>')
        o.append(f'<text x="4" y="{y + 19}" class="rowid">{esc(did)}</text>')
        o.append(f'<text x="44" y="{y + 19}" class="rowlab">{esc(name)}</text>')
        for i, (lvl, note) in enumerate(((dl, dnote), (hl, hnote))):
            cx = x0 + i * cw
            o.append(f'<rect x="{cx + 12}" y="{y + 6}" width="{cw - 30}" height="15" rx="3" '
                     f'class="cov {lvl}"><title>{esc(note)}</title></rect>')
            o.append(f'<text x="{cx + cw / 2 - 3:.0f}" y="{y + 18}" class="covlab {lvl}" '
                     f'text-anchor="middle">{esc(lvl)}</text>')
        gap = ('both' if dl == 'full' and hl == 'full' else
               'deck only' if hl == 'none' and dl != 'none' else
               'analysis only' if dl == 'none' and hl != 'none' else
               'neither' if dl == 'none' and hl == 'none' else 'partial on one side')
        o.append(f'<text x="{x0 + cw * 2 + 10}" y="{y + 19}" class="rowwk">{esc(gap)}</text>')
        y += rowh
    o.append(f'<text x="0" y="{h - 12}" class="tick">Hover a cell for the sentence in the '
             f'source document that earns it that score.</text>')
    o.append('</svg>')
    return ('<div class="scrollx">' + ''.join(o) + '</div>'
            + legend([('covfull', 'full — stated and calculated with'),
                      ('covpartial', 'partial — stated but not calculated with'),
                      ('covnone', 'none — not addressed')],
                     'Cells are coloured by how far the document carries the dimension'))


# ------------------------------------------------------------------ figure 6
def role_map():
    """Which seat in the deck answers to which role in the staffing analysis."""
    lw, rw, gap = 300, 386, 190
    rowh = 74
    w = lw + gap + rw + 20
    h = 46 + len(M.ROLE_MAP) * rowh + 34
    o = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img" style="min-width:{w}px">']
    o.append('<text x="0" y="18" class="colgroup">seat in the deck</text>')
    o.append(f'<text x="{lw + gap}" y="18" class="colgroup">role in the staffing analysis, '
             f'with its person-weeks</text>')
    y = 46
    for sid, roles, note in M.ROLE_MAP:
        boxh = 40
        if sid:
            seat = next(s for s in D.SEATS if s[0] == sid)
            o.append(f'<rect x="0" y="{y}" width="{lw}" height="{boxh}" rx="5" '
                     f'class="mapbox {D.SEAT_COLOUR[sid]}"/>')
            o.append(f'<text x="12" y="{y + 18}" class="maptx">{esc(seat[1])}</text>')
            o.append(f'<text x="12" y="{y + 33}" class="mapsub">{seat[2]:.0%} of a week · '
                     f'weeks {seat[3]} to {seat[4]} · {D.seat_pw(seat):g} pw</text>')
            o.append(f'<line x1="{lw + 6}" y1="{y + boxh / 2}" x2="{lw + gap - 12}" '
                     f'y2="{y + boxh / 2}" class="maparrow" marker-end="url(#mapar)"/>')
            o.append(f'<text x="{lw + gap / 2:.0f}" y="{y + boxh / 2 - 8:.0f}" '
                     f'class="maprel" text-anchor="middle">answers to</text>')
        else:
            o.append(f'<rect x="0" y="{y}" width="{lw}" height="{boxh}" rx="5" '
                     f'class="mapbox absent"/>')
            o.append(f'<text x="12" y="{y + 25}" class="maptx absent">no seat in the deck</text>')
            o.append(f'<line x1="{lw + 6}" y1="{y + boxh / 2}" x2="{lw + gap - 12}" '
                     f'y2="{y + boxh / 2}" class="maparrow gapline" marker-end="url(#mapgap)"/>')
            o.append(f'<text x="{lw + gap / 2:.0f}" y="{y + boxh / 2 - 8:.0f}" '
                     f'class="maprel bad" text-anchor="middle">unmatched</text>')
        ry = y
        for r in roles:
            pw = M.L['totals']['by_role'][r]
            nm = M.L['roles'][r]['name']
            costed = M.L['roles'][r]['costed']
            tail = f'{pw:g} pw' + ('' if costed else ' · not in headcount')
            o.append(f'<rect x="{lw + gap}" y="{ry}" width="{rw}" height="19" rx="4" '
                     f'class="mapbox {r.lower()}{"" if costed else " uncosted"}"/>')
            o.append(f'<text x="{lw + gap + 10}" y="{ry + 13}" class="mapsub">'
                     f'{esc(nm)} · {esc(tail)}</text>')
            ry += 21
        y += rowh
    o.append(f'<text x="0" y="{h - 12}" class="tick">The unmatched row is the finding: '
             f'the deck commits to data-handling work that no seat owns.</text>')
    o.append('<defs>'
             '<marker id="mapar" markerWidth="8" markerHeight="8" refX="7" refY="3.2" '
             'orient="auto"><path d="M0,0 L7,3.2 L0,6.4 z" class="arrowfill"/></marker>'
             '<marker id="mapgap" markerWidth="8" markerHeight="8" refX="7" refY="3.2" '
             'orient="auto"><path d="M0,0 L7,3.2 L0,6.4 z" class="arrowfill bad"/></marker>'
             '</defs>')
    o.append('</svg>')
    return '<div class="scrollx">' + ''.join(o) + '</div>'


CSS = """
svg.chart{max-width:100%;height:auto;display:block;margin:14px 0 4px}
svg.chart .grid{stroke:var(--line);stroke-width:1}
svg.chart .axis{stroke:var(--line);stroke-width:1.5}
svg.chart .tick{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}
svg.chart .colgroup{font-size:12.5px;fill:var(--dim)}
svg.chart .colname{font-size:12.5px;fill:var(--ink);font-weight:700;
  font-family:ui-monospace,Menlo,monospace}
svg.chart .colhdr{fill:var(--panel);stroke:var(--line)}
svg.chart .rowbg{fill:rgba(139,147,248,.05)}
svg.chart .rowid{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace;
  font-weight:700}
svg.chart .rowlab{font-size:12.8px;fill:var(--ink)}
svg.chart .rowwk{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}
svg.chart .bandlab{font-size:12px;fill:var(--ink);font-weight:700}
svg.chart .band.understand{fill:rgba(90,169,230,.28);stroke:var(--blue)}
svg.chart .band.envision{fill:rgba(34,192,138,.26);stroke:var(--grn)}
svg.chart .band.plan{fill:rgba(139,147,248,.28);stroke:var(--ind)}
svg.chart .bar.understand{fill:var(--blue)}
svg.chart .bar.envision{fill:var(--grn)}
svg.chart .bar.plan{fill:var(--ind)}
svg.chart .gateline{stroke:var(--amber);stroke-width:1.6;stroke-dasharray:4 3}
svg.chart .gatedot{fill:var(--amber)}
svg.chart .gatelab{font-size:12px;fill:var(--amber);font-weight:700}
svg.chart .avgline{stroke:var(--dim);stroke-width:1.4;stroke-dasharray:5 4}
svg.chart .axlab{font-size:12px;fill:var(--dim)}
svg.chart .stackval{font-size:12px;fill:var(--ink);font-family:ui-monospace,Menlo,monospace}
svg.chart .fte.sa{fill:var(--ind)} svg.chart .fte.de{fill:var(--blue)}
svg.chart .fte.aie{fill:var(--grn)} svg.chart .fte.an{fill:var(--amber)}
svg.chart .conbar.norm{fill:var(--blue)} svg.chart .conbar.thin{fill:var(--amber)}
svg.chart .cmp.deck{fill:var(--amber)} svg.chart .cmp.html{fill:var(--ind)}
svg.chart .cmpval{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}
svg.chart .cov.full{fill:var(--grn)} svg.chart .cov.partial{fill:var(--amber)}
svg.chart .cov.none{fill:var(--red)}
svg.chart .covlab{font-size:12px;fill:var(--bg);font-weight:700;
  font-family:ui-monospace,Menlo,monospace}
svg.chart .mapbox{fill:var(--panel);stroke:var(--line)}
svg.chart .mapbox.sa{stroke:var(--ind)} svg.chart .mapbox.de{stroke:var(--blue)}
svg.chart .mapbox.aie{stroke:var(--grn)} svg.chart .mapbox.an{stroke:var(--amber)}
svg.chart .mapbox.sec{stroke:var(--red)} svg.chart .mapbox.dvo{stroke:var(--blue)}
svg.chart .mapbox.co,svg.chart .mapbox.uncosted{stroke-dasharray:4 3}
svg.chart .mapbox.absent{stroke:var(--red);stroke-dasharray:4 3;fill:none}
svg.chart .maptx{font-size:12.8px;fill:var(--ink);font-weight:600}
svg.chart .maptx.absent{fill:var(--red)}
svg.chart .mapsub{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}
svg.chart .maprel{font-size:12px;fill:var(--dim)}
svg.chart .maprel.bad{fill:var(--red)}
svg.chart .maparrow{stroke:var(--dim);stroke-width:1.4}
svg.chart .maparrow.gapline{stroke:var(--red);stroke-dasharray:4 3}
svg.chart .arrowfill{fill:var(--dim)} svg.chart .arrowfill.bad{fill:var(--red)}
.scrollx{overflow-x:auto;max-width:100%}
.legend{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;margin:4px 0 16px;
  font-size:12.5px;color:var(--dim)}
.legend b{font-weight:600;color:var(--ink);font-size:12.5px}
.lg{display:inline-flex;align-items:center;gap:6px}
i.sw{width:12px;height:12px;border-radius:3px;display:inline-block;flex:0 0 auto}
i.sw.understand{background:var(--blue)} i.sw.envision{background:var(--grn)}
i.sw.plan{background:var(--ind)}
i.sw.gateline{background:var(--amber)}
i.sw.sa{background:var(--ind)} i.sw.de{background:var(--blue)}
i.sw.aie{background:var(--grn)} i.sw.an{background:var(--amber)}
i.sw.conthin{background:var(--amber)} i.sw.connorm{background:var(--blue)}
i.sw.cmpdeck{background:var(--amber)} i.sw.cmphtml{background:var(--ind)}
i.sw.covfull{background:var(--grn)} i.sw.covpartial{background:var(--amber)}
i.sw.covnone{background:var(--red)}
"""
