#!/usr/bin/env python3
"""Phase B pages: the roadmap, the critical path, and the role swimlanes.

Every page follows the same order: say what the thing is, list the items with
plain definitions, show the picture, then draw the conclusion. Identifier schemes
and every visual mark are explained on the page where they first appear.

Imported by render_doc.py. Every figure comes from schedule.json.
"""
import json, pathlib, html

HERE = pathlib.Path(__file__).resolve().parent
S = json.loads((HERE / 'schedule.json').read_text())
L = json.loads((HERE / 'ledger.json').read_text())
WPS = {w['id']: w for w in L['work_packages']}
ROLES = L['roles']
GATES = L['gates']
SCH = S['schedule']
FLOOR = S['floor_weeks']
MS = {m['id']: m for m in S['milestones']}

esc = lambda s: html.escape(str(s))
MS_COLOUR = {m: m.lower() for m in MS}



# --------------------------------------------------------------- time in words
# Never print a decimal week. A week is five working days.
def dur(x, short=False):
    """2.6 -> '2 weeks 3 days'."""
    w = int(x)
    d = int(round((x - w) * 5))
    if d == 5:
        w, d = w + 1, 0
    if short:
        return f'{w}w' + (f' {d}d' if d else '')
    if w and d:
        return f'{w} week{"s" if w != 1 else ""} {d} day{"s" if d != 1 else ""}'
    if w:
        return f'{w} week{"s" if w != 1 else ""}'
    return f'{d} day{"s" if d != 1 else ""}'


def span(a, b, short=False):
    return f'{dur(a, short)} to {dur(b, short)}'


# What each milestone hands to the next. Used as connector labels.
EDGE_LABEL = {
 ('M0','M1'): 'estate walkthrough',   ('M0','M2'): 'working access',
 ('M0','M3'): 'working access',       ('M0','M6'): 'working access',
 ('M1','M2'): 'target architecture',  ('M1','M4'): 'context-layer verdict',
 ('M1','M7'): 'L2 gap estimate',      ('M2','M3'): 'a governed query path',
 ('M2','M5'): 'the connector',        ('M2','M6'): 'traceable requests',
 ('M2','M7'): 'the router',           ('M3','M6'): 'the test harness',
 ('M3','M7'): 'pass or fail scores',  ('M5','M7'): 'the four skills',
 ('M6','M7'): 'session tracing',
}


# ------------------------------------------------------------------ notation
def notation(*keys):
    """A short strip of definitions. Placed at the top of any page that uses them."""
    defs = {
        'wp': ('<b>WP-1.2c</b> — a <b>work package</b>',
               'One unit of work with an owner, an effort figure and a place in the '
               'dependency order. The number after WP is the deliverable it belongs '
               'to, so WP-1.2c is the third package under Deliverable 1, BOM item 2. '
               'Packages starting WP-M are mobilisation work that no BOM line covers.'),
        'ms': ('<b>M0</b> to <b>M7</b> — a <b>milestone</b>',
               'A group of work packages that together reach a state worth naming. '
               'A milestone is finished when all its packages are finished.'),
        'd': ('<b>D1.1</b> to <b>D2.5</b> — a <b>BOM line</b>',
              'One numbered item in the bill of materials Adobe was quoted: '
              'Deliverable 1 or 2, then the item number within it.'),
        'g': ('<b>G1</b> to <b>G6</b> — an <b>Adobe gate</b>',
              'An approval or provisioning step Adobe owns. We cannot shorten a gate; '
              'we can only start it earlier. Gate time is waiting, not work.'),
        'r': ('<b>R-B2.2</b> — a <b>resolution</b>',
              'A decision recorded in the register at the end of this document. Click '
              'any of these marks to read the question it answered.'),
        'pw': ('<b>person-week</b>',
               'One person working for one five-day week. It measures effort, not '
               'elapsed time: 10 person-weeks is two people for five weeks or five '
               'people for two weeks.'),
        'l2': ('<b>Layer 2</b>',
               "The third level of Adobe's own six-layer data model, described in "
               'Chapter 1.1 of their BRD. It holds the cleansed, modelled fact and '
               'dimension tables — curated ARR, pipeline, account and usage data. '
               "Adobe's stated readiness percentages apply to this layer only."),
        'rtm': ('<b>RTM</b> — route to market',
                "Adobe's five sales segments: SMB, CORP, EDU, Channel, and X-RTM "
                'which spans all of them. Each has its own dashboards, pipelines and '
                'owners, and each sits at a different level of readiness.'),
        'lb': ('<b>the live bar</b>',
               'Adobe\'s four-part acceptance standard from the BRD: at least 95% '
               'accuracy, under 8 seconds at the 95th percentile, at least 5 of 8 '
               'non-technical users succeeding unassisted, and zero access-control '
               'violations. A capability is not live until it clears all four.'),
    }
    rows = ''.join(f'<div class="ndef"><div class="nterm">{defs[k][0]}</div>'
                   f'<div class="ndesc">{defs[k][1]}</div></div>' for k in keys)
    return f'<div class="notation"><h4>Notation used on this page</h4>{rows}</div>'


def fixed_width(svg, w, stretch=False):
    """Size a diagram so its text never drops below the legibility floor.

    Scaling a wide drawing down to fit shrinks its text with it, so by default a
    diagram keeps its natural width and the page scrolls sideways. With stretch,
    the drawing instead fills the container and only scrolls once the container
    is narrower than its natural width.
    """
    if w <= 1000 and not stretch:
        return svg
    if stretch:
        # the minimum goes on the drawing itself: a wrapper's padding and scrollbar
        # would otherwise eat into it and pull the text under the legibility floor
        wide = svg.replace('<svg ', f'<svg style="min-width:{w}px" ', 1)
        return (f'<div class="scrollx">{wide}</div>'
                '<p class="cap">Fills the width of the page. On a narrow window, scroll '
                'sideways to see the later weeks.</p>')
    return (f'<div class="scrollx"><div style="width:{w}px">{svg}</div></div>'
            '<p class="cap">Wider than the page — scroll sideways to see the rest.</p>')


def legend(items, title='What the colours mean'):
    sw = ''.join(f'<span class="lg"><i class="sw {c}"></i>{esc(t)}</span>' for c, t in items)
    return f'<div class="legend"><b>{esc(title)}</b>{sw}</div>'


# -------------------------------------------------------------------- charts
def _axis(x0, w, weeks, y, h, step=2):
    out = []
    for wk in range(0, int(weeks) + 1, step):
        x = x0 + wk / weeks * w
        out.append(f'<line x1="{x:.1f}" y1="{y}" x2="{x:.1f}" y2="{y+h}" class="grid"/>')
        out.append(f'<text x="{x:.1f}" y="{y-6}" class="tick" text-anchor="middle">{wk}</text>')
    return '\n'.join(out)


def _milestone_levels():
    """Group milestones into dependency levels, and return the level map."""
    dep = {m: set() for m in MS}
    for i, w in WPS.items():
        mi = SCH[i]['milestone']
        for pr in w['pred']:
            mp = SCH[pr]['milestone']
            if mp != mi:
                dep[mi].add(mp)
    depth = {}

    def dep_depth(m, seen=frozenset()):
        if m in depth:
            return depth[m]
        if m in seen:
            return 0
        d = 0 if not dep[m] else max(dep_depth(x, seen | {m}) for x in dep[m]) + 1
        depth[m] = d
        return d

    for m in MS:
        dep_depth(m)
    rows = {}
    for m, d in depth.items():
        rows.setdefault(d, []).append(m)
    for d in rows:
        rows[d].sort(key=lambda x: MS[x]['start'])
    return dep, rows


def roadmap_flow(mark=None, timeless=False, share=None):
    """Time runs down the page. Milestones on the same row can run together.

    mark, when given, is a pair of sets: activities with under two weeks of slack,
    and the eight with the most. Each milestone then reports its counts.

    timeless drops every week range and person-week figure from the boxes, so the same
    dependency structure can be shown to a reader who should not be given a schedule.
    share, when given, is a milestone-to-role-code mapping used to label those boxes
    with the roles involved instead.
    """
    dep, rows = _milestone_levels()
    boxh = 128 if mark else (112 if timeless else 104)
    boxw, gapx, gapy, pad = 250, 44, 96, 12
    ncol = max(len(v) for v in rows.values())
    nrow = max(rows) + 1
    caption = (('dependency runs downward · milestones on the same row do not depend on '
                'each other and can run in parallel') if timeless else
               ('time runs downward · milestones on the same row have no dependency '
                'between them and can run together'))
    w = max(pad * 2 + ncol * boxw + (ncol - 1) * gapx, int(len(caption) * 7.4) + pad * 2)
    h = pad * 2 + nrow * boxh + (nrow - 1) * gapy + 30
    pos = {}
    for d in sorted(rows):
        n = len(rows[d])
        left = pad + (ncol - n) * (boxw + gapx) / 2
        for k, m in enumerate(rows[d]):
            pos[m] = (left + k * (boxw + gapx), 26 + d * (boxh + gapy))
    out = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">']
    # connectors run downward; the label sits in the vertical gap below the source
    by_src = {}
    for m, ps in dep.items():
        for pm in ps:
            by_src.setdefault(pm, []).append(m)
    for pm, targets in by_src.items():
        targets.sort(key=lambda t: pos[t][0])
        seen, slot = set(), 0
        for m in targets:
            x1, y1 = pos[pm]; x2, y2 = pos[m]
            sx, sy = x1 + boxw / 2, y1 + boxh
            ex, ey = x2 + boxw / 2, y2
            midy = (sy + ey) / 2
            out.append(f'<path d="M{sx} {sy} C{sx} {midy} {ex} {midy} {ex} {ey}" class="flow"/>')
            out.append(f'<path d="M{ex} {ey} l-4.5 -8 h9 z" class="flowhead"/>')
            lab = EDGE_LABEL.get((pm, m))
            if not lab or lab in seen:
                continue
            seen.add(lab)
            nlab = len({EDGE_LABEL.get((pm, t)) for t in targets} - {None})
            half = len(lab) * 3.5 + 7
            lx = min(max(sx, pad + half), w - pad - half)   # never off the canvas
            ly = sy + 20 + slot * 17                        # stacked, never side by side
            slot += 1
            out.append(f'<rect x="{lx-len(lab)*3.4-6:.1f}" y="{ly-11:.1f}" '
                       f'width="{len(lab)*6.8+12:.1f}" height="15" rx="3" class="edgelabbg"/>')
            out.append(f'<text x="{lx:.1f}" y="{ly:.1f}" class="edgelab" '
                       f'text-anchor="middle">{esc(lab)}</text>')
    for m, (x, y) in pos.items():
        mm = MS[m]
        out.append(f'<rect x="{x}" y="{y}" width="{boxw}" height="{boxh}" rx="6" '
                   f'class="msbox {MS_COLOUR[m]}"/>')
        out.append(f'<text x="{x+12}" y="{y+20}" class="msboxid">{m}</text>')
        if not timeless:
            out.append(f'<text x="{x+boxw-12}" y="{y+20}" class="msboxwk" text-anchor="end">'
                       f'{span(mm["start"], mm["finish"], True)}</text>')
        words, line, lines = mm['name'].split(), '', []
        for wd in words:
            if len(line + ' ' + wd) > 32:
                lines.append(line); line = wd
            else:
                line = (line + ' ' + wd).strip()
        lines.append(line)
        for k, ln in enumerate(lines[:2]):
            out.append(f'<text x="{x+12}" y="{y+40+k*16}" class="msboxname">{esc(ln)}</text>')
        if mark:
            near_ids, slack_ids = mark
            yy = y + 78
            for lab, n, cls in (('on the critical path', len(mm['critical_wps']), 'pipcrit'),
                                ('under 2 weeks of slack',
                                 len([i for i in mm['wps'] if i in near_ids]), 'piptight'),
                                ('among the most slack',
                                 len([i for i in mm['wps'] if i in slack_ids]), 'piploose')):
                if not n:
                    continue
                out.append(f'<circle cx="{x+19}" cy="{yy-4}" r="6" class="{cls}"/>')
                out.append(f'<text x="{x+19}" y="{yy}" class="pipn" text-anchor="middle">{n}</text>')
                out.append(f'<text x="{x+33}" y="{yy}" class="pipl">{esc(lab)}</text>')
                yy += 18
        elif timeless:
            out.append(f'<text x="{x+12}" y="{y+boxh-30}" class="msboxmeta">'
                       f'{len(mm["wps"])} activities</text>')
            # Role codes in share order, so the box says who is on it without saying
            # how long it takes or how much effort it holds.
            cx = x + 12
            for r in (share or {}).get(m, []):
                out.append(f'<rect x="{cx}" y="{y+boxh-24}" width="30" height="15" rx="3" '
                           f'class="rolechip {r.lower()}"/>')
                out.append(f'<text x="{cx+15}" y="{y+boxh-13}" '
                           f'class="rolechiptx {r.lower()}" '
                           f'text-anchor="middle">{r}</text>')
                cx += 34
        else:
            out.append(f'<text x="{x+12}" y="{y+boxh-12}" class="msboxmeta">'
                       f'{len(mm["wps"])} activities · {mm["effort_pw"]:g} person-weeks</text>')
    out.append(f'<text x="{pad}" y="14" class="tick">{caption}</text>')
    out.append('</svg>')
    return fixed_width('\n'.join(out), w)


def slack_map(near_ids, slack_ids):
    return roadmap_flow(mark=(near_ids, slack_ids))


CHAIN_HANDOVER = {
    'WP-M1': 'a working Databricks and Entra login',
    'WP-M2': 'a map of what already exists',
    'WP-1.1c': 'the table-by-table gap list',
    'WP-1.1d': 'the completed Channel tables',
}


def critical_diagram():
    """Names first, codes second. Boxes sized to hold the name."""
    chain = S['critical_path']
    boxw, boxh, gap, pad = 236, 112, 190, 12
    w = pad * 2 + len(chain) * boxw + (len(chain) - 1) * gap
    h = 190
    y = 46
    out = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">']
    for n, wid in enumerate(chain):
        x = pad + n * (boxw + gap)
        d = SCH[wid]
        out.append(f'<rect x="{x}" y="{y}" width="{boxw}" height="{boxh}" rx="6" class="node crit"/>')
        out.append(f'<text x="{x+11}" y="{y+20}" class="stepno">step {n+1}</text>')
        out.append(f'<text x="{x+boxw-11}" y="{y+20}" class="nid" text-anchor="end">{wid}</text>')
        words, line, lines = WPS[wid]['name'].split(), '', []
        for word in words:
            if len(line + ' ' + word) > 25:
                lines.append(line); line = word
            else:
                line = (line + ' ' + word).strip()
        lines.append(line)
        for k, ln in enumerate(lines[:3]):
            out.append(f'<text x="{x+11}" y="{y+42+k*16}" class="nname">{esc(ln)}</text>')
        out.append(f'<text x="{x+11}" y="{y+boxh-12}" class="ndur">takes {dur(d["dur"])}</text>')
        out.append(f'<text x="{x+boxw/2:.0f}" y="{y-12}" class="nwk" text-anchor="middle">'
                   f'{span(d["es"], d["ef"])}</text>')
        if n < len(chain) - 1:
            ax, ay = x + boxw, y + boxh / 2
            out.append(f'<path d="M{ax} {ay} L{ax+gap-9} {ay}" class="edge"/>')
            out.append(f'<path d="M{ax+gap-9} {ay} l-8 -4.5 v9 z" class="edgehead"/>')
            lab = CHAIN_HANDOVER.get(wid, 'its output')
            out.append(f'<text x="{ax+gap/2:.0f}" y="{ay-24}" class="edgelab" '
                       f'text-anchor="middle">hands over</text>')
            words2, l2, ls2 = lab.split(), '', []
            for word in words2:
                if len(l2 + ' ' + word) > 22:
                    ls2.append(l2); l2 = word
                else:
                    l2 = (l2 + ' ' + word).strip()
            ls2.append(l2)
            for k, ln in enumerate(ls2[:3]):
                out.append(f'<text x="{ax+gap/2:.0f}" y="{ay-8+k*15:.0f}" class="edgelab2" '
                           f'text-anchor="middle">{esc(ln)}</text>')
    out.append(f'<text x="{pad}" y="{h-8}" class="nwk">Each step must finish before the next '
               f'can start, so the five durations add up to {dur(FLOOR)}.</text>')
    out.append('</svg>')
    return fixed_width('\n'.join(out), w)



def load_chart():
    load = S['load']
    weeks = len(next(iter(load.values())))
    w, h, x0, y0 = 980, 292, 46, 26
    plot_h = h - y0 - 66
    mx = max(sum(load[r][i] for r in load) for i in range(weeks)) or 1
    out = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">']
    out.append(_axis(x0, w - x0 - 8, weeks - 1, y0, plot_h))
    for lvl in range(0, int(mx) + 1, 10):
        yy = y0 + plot_h - lvl / mx * plot_h
        out.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{w-8}" y2="{yy:.1f}" class="grid"/>')
        out.append(f'<text x="{x0-8}" y="{yy+4:.1f}" class="tick" text-anchor="end">{lvl}</text>')
    base = [0.0] * weeks
    for r in [x for x in ROLES if x in load]:
        top_pts, bot_pts = [], []
        for i in range(weeks):
            x = x0 + i / (weeks - 1) * (w - x0 - 8)
            top = base[i] + load[r][i]
            top_pts.append(f'{x:.1f},{y0 + plot_h - top / mx * plot_h:.1f}')
            bot_pts.append(f'{x:.1f},{y0 + plot_h - base[i] / mx * plot_h:.1f}')
            base[i] = top
        out.append(f'<polygon points="{" ".join(top_pts + bot_pts[::-1])}" class="area {r}"/>')
    out.append(f'<text x="{x0}" y="{h-30}" class="tick">weeks after the programme starts · '
               f'height is people working at the same time</text>')
    lx = w - 8
    for r in reversed([x for x in ROLES if x in load]):
        lab = f'{r} peak {S["peak_fte"][r]:g}'
        lx -= len(lab) * 7 + 22
        out.append(f'<rect x="{lx}" y="{h-13}" width="10" height="10" rx="2" class="area {r}"/>')
        out.append(f'<text x="{lx+15}" y="{h-4}" class="tick">{lab}</text>')
    out.append('</svg>')
    return '\n'.join(out)


def swimlane_matrix():
    """Time runs down the page for the activity order, and across each role's
    column for when the work happens.

    Every role column carries the same 0-to-end week scale, so a bar's left edge
    is the week the activity starts. An activity whose predecessor finishes late
    has its bar pushed right, which is the dependency made visible.
    """
    order = [m['id'] for m in sorted(S['milestones'], key=lambda z: (z['start'], z['id']))]
    lanes = list(ROLES)
    colw, x0, rowh, hdr, inset = 152, 430, 30, 78, 8
    w = x0 + len(lanes) * colw + 10
    tw = colw - inset * 2                      # drawable width of one week scale
    rows = []
    for mid in order:
        for i in sorted(MS[mid]['wps'], key=lambda q: (SCH[q]['es'], q)):
            rows.append(('wp', mid, i))
        rows.insert(len(rows) - len(MS[mid]['wps']), ('band', mid, None))
    h = hdr + len(rows) * rowh + 30

    def tx(col, week):
        return x0 + col * colw + inset + week / FLOOR * tw

    out = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">']
    for k, r in enumerate(lanes):
        cx = x0 + k * colw
        out.append(f'<rect x="{cx+2}" y="{hdr-44}" width="{colw-6}" height="20" rx="3" '
                   f'class="colhdr {r}"/>')
        out.append(f'<text x="{cx+colw/2:.0f}" y="{hdr-30}" class="colname" '
                   f'text-anchor="middle">{r}</text>')
        out.append(f'<line x1="{cx}" y1="{hdr-8}" x2="{cx}" y2="{h-26}" class="colsep"/>')
        for wk in range(0, int(FLOOR) + 1, 4):          # a week scale in every column
            gx = tx(k, wk)
            out.append(f'<line x1="{gx:.1f}" y1="{hdr-8}" x2="{gx:.1f}" y2="{h-26}" class="grid"/>')
            out.append(f'<text x="{gx:.1f}" y="{hdr-12}" class="tick" '
                       f'text-anchor="middle">{wk}</text>')
    out.append(f'<text x="0" y="{hdr-44}" class="colgroup">activity, earliest first — '
               f'identifier, name, length and timeline</text>')
    out.append(f'<text x="{x0}" y="{hdr-44}" class="colgroup">when each role works · '
               f'numbers below are weeks from the start</text>')

    y = hdr
    for kind, mid, i in rows:
        if kind == 'band':
            mm = MS[mid]
            out.append(f'<rect x="0" y="{y}" width="{w}" height="{rowh}" class="bandbg {MS_COLOUR[mid]}"/>')
            out.append(f'<text x="6" y="{y+13}" class="bandtx">{esc(mid)} · {esc(mm["name"])}</text>')
            out.append(f'<text x="6" y="{y+26}" class="bandwk">'
                       f'{span(mm["start"], mm["finish"])} · {len(mm["wps"])} activities · '
                       f'{mm["effort_pw"]:g} person-weeks</text>')
        else:
            d = SCH[i]
            out.append(f'<line x1="0" y1="{y+rowh}" x2="{w}" y2="{y+rowh}" class="rowline"/>')
            out.append(f'<text x="16" y="{y+13}" class="wpid">{i}</text>')
            out.append(f'<text x="92" y="{y+13}" class="{"wplc" if d["critical"] else "wpl"}">'
                       f'{esc(WPS[i]["name"])}</text>')
            out.append(f'<text x="92" y="{y+26}" class="wkcell">Length {dur(d["dur"], True)}'
                       f' · timeline {span(d["es"], d["ef"], True)}</text>')
            for k, r in enumerate(lanes):
                pwk = WPS[i]['roles'].get(r)
                if not pwk:
                    continue
                cx = x0 + k * colw
                bx = tx(k, d['es'])
                bw = max(d['dur'] / FLOOR * tw, 6.0)
                ups = [f'{WPS[q]["name"]} ({q})' for q in WPS[i]['pred']] \
                      or ['nothing — it can start immediately']
                downs = [f'{WPS[q]["name"]} ({q})' for q in WPS if i in WPS[q]['pred']] \
                        or ['nothing — it is an end point']
                tip = ('<b>' + esc(WPS[i]['name']) + f'</b> · {i}'
                       + f'<div class=tprole>{ROLES[r]["name"]} · {pwk:g} person-weeks · '
                       + esc(span(d['es'], d['ef'])) + '</div>'
                       + '<div class=tph>Receives from</div><div class=tpl>'
                       + esc('; '.join(ups[:3])) + '</div>'
                       + '<div class=tph>Work in this bar</div><div class=tpl>'
                       + esc(WPS[i]['what']) + '</div>'
                       + '<div class=tph>Hands on to</div><div class=tpl>'
                       + esc('; '.join(downs[:3])) + '</div>')
                out.append(f'<rect x="{bx:.1f}" y="{y+8}" width="{bw:.1f}" height="12" rx="2" '
                           f'class="cellbar {r}{" crit" if d["critical"] else ""}" '
                           f'data-tip="{html.escape(tip, quote=True)}"/>')
                lab = f'{pwk:g}'
                lw = len(lab) * 7 + 5
                lx = bx + bw + 4
                if lx + lw > cx + colw - 2:                  # keep the label in its column
                    out.append(f'<text x="{bx - 4:.1f}" y="{y+18}" class="cellval" '
                               f'text-anchor="end">{lab}</text>')
                else:
                    out.append(f'<text x="{lx:.1f}" y="{y+18}" class="cellval">{lab}</text>')
        y += rowh
    out.append(f'<text x="0" y="{h-8}" class="tick">a bar starts in the week the activity '
               f'starts, so work waiting on an upstream activity sits further right · '
               f'the number beside each bar is that role\'s person-weeks</text>')
    out.append('</svg>')
    return fixed_width('\n'.join(out), w, stretch=True)


# --------------------------------------------------------------------- pages
def page_milestones(rmark, bar_chart):
    ms = S['milestones']
    ranked = sorted(ms, key=lambda m: -m['value_density'])
    chart = bar_chart([(f"{m['id']} · {m['name'][:40]}", m['value_density'],
                        f"{m['effort_pw']:g} pw", 'b') for m in ranked], unit='')
    blocks = []
    for m in ms:
        gates = ' '.join(f'<span class="gate">{g}</span>' for g in m['gated'])
        items = ''.join(
            f'<li><span class="{"cwp" if i in m["critical_wps"] else "owp"}">{i}</span> '
            f'<b>{esc(WPS[i]["name"])}.</b> {esc(WPS[i]["what"])} '
            f'<span class="sm">{WPS[i]["effort_pw"]:g} person-weeks, '
            f'{span(SCH[i]["es"], SCH[i]["ef"])}.</span></li>'
            for i in sorted(m['wps'], key=lambda i: SCH[i]['es']))
        blocks.append(f"""<div class="ms {MS_COLOUR[m['id']]}">
<div class="mshead"><span class="msid">{m['id']}</span><b>{esc(m['name'])}</b>
<span class="msw">{span(m['start'], m['finish'])}</span>
<span class="sm">{m['effort_pw']:g} person-weeks · {len(m['wps'])} packages</span>{gates}</div>
<div class="msbody">
<p>{esc(m['why'])}</p>
<h4>Finished when</h4><p class="sm">{esc(m['exit'])}</p>
<h4>The work inside it</h4><ul class="wplist">{items}</ul>
</div></div>""")
    return f"""
<h1>Phase B · milestones</h1>
<p class="lede">A milestone is a group of work packages that together reach a state
worth naming. There are eight. They are ordered by what each one makes possible, not
by the order the items appear in the bill of materials.</p>

{notation('ms', 'wp', 'pw', 'g')}

{legend([('cwp', 'on the critical path — a delay here delays the whole programme'),
         ('owp', 'has slack — it can start late or run slowly without moving the end date')],
        'What the two package colours mean')}

<h2>The eight milestones</h2>
{''.join(blocks)}

<h2>Value delivered per person-week, by milestone</h2>
<p>Each package carries a value tier from 1 to 4, where 1 is the most valuable. Adding
those up for a milestone and dividing by its effort gives a rough measure of how much
argument each person-week buys. Higher is better.</p>
{chart}
<p class="cap">This ranking is not the delivery order. Dependencies decide that. It
says where the cheap proof is. M0 and M1 are small and unlock everything after them.
M7 is a third of the programme and mostly repeats patterns proven earlier.</p>

<div class="find">
<h3>M2 is the milestone that proves the design works</h3>
<p>Everything before it is analysis. Everything after it is scale. A question that
travels from Copilot, through the connector, to governed data under the asking user's
own permissions, and returns with a citation, is the whole architecture in a single
request. With unlimited people it completes at {dur(MS['M2']['finish'])}.</p>
</div>

<h3>The one question chosen to prove it, and why</h3>
<p>M2 is judged on a single named request rather than a general capability. The chosen
question is:</p>
<div class="chosen">
  <div class="q">&ldquo;How does net ARR look this quarter?&rdquo;</div>
  <div class="qmeta">asked by a sales leader &middot; answered from the approved query
  <span class="mono">QL-ARR-014</span> &middot; the same request traced through Mockups 1,
  3, 4 and 6 of the proposal deck</div>
</div>
<p>Four reasons this question and not another one.</p>
<ol class="why">
<li><b>It touches every layer that has to work.</b> Answering it needs Layer 2 fact
tables, a Layer 3 definition of what net ARR means, an approved query from the library,
the connector into Databricks, access control applied at the data, and a citation on the
way back. A simpler question would leave part of the chain untested.</li>
<li><b>It has a contested definition.</b> Net ARR is defined differently by different
teams, so answering it correctly forces the context layer to do real work rather than
echo a number from a dashboard.</li>
<li><b>It returns restricted rows.</b> Some accounts behind the number sit outside a
given user's permissions. That makes the answer prove access control by withholding
something, which is the hardest part to demonstrate convincingly.</li>
<li><b>Adobe already recognises it.</b> It is a question their sales leaders ask every
quarter, and it is the request already threaded through the proposal mockups, so the
demonstration lands against something familiar rather than a contrived example.</li>
</ol>
<p class="cap">If this question passes the live bar, the architecture is proven for the
whole class of questions behind it. If it fails, no amount of work on the other
milestones rescues the design.</p>
"""


def page_roadmap(rmark):
    order = sorted(S['milestones'], key=lambda m: m['id'])
    phases = []
    for m in order:
        items = sorted(m['wps'], key=lambda i: SCH[i]['es'])
        li = ''.join(
            f'<li><b>{esc(WPS[i]["name"])}</b> <span class="mono sm">{i}</span> — '
            f'{esc(WPS[i]["what"])}</li>' for i in items)
        phases.append(f"""<div class="phase">
<h3><span class="msid">{m['id']}</span> {esc(m['name'])}
<span class="msw">{span(m['start'], m['finish'])}</span></h3>
<p class="sm">{esc(m['why'])}</p>
<ol class="acts">{li}</ol></div>""")
    return f"""
<h1>Phase B · the roadmap</h1>
<p class="lede">This page lays out the whole programme: every activity, grouped into
milestones, in the order they can happen. It assumes unlimited people and no deadline,
so the only things setting the order are what depends on what and when Adobe's
approvals clear.</p>

{notation('wp', 'ms', 'g', 'pw')}

<h2>How the roadmap fits together</h2>
<p>Each box below is one milestone. An arrow means the work in the earlier box has to
finish before the work in the later box can start. Boxes drawn in the same column have
no dependency between them, so they can run at the same time if people are available.</p>
{roadmap_flow()}
{legend([(MS_COLOUR[m['id']], f"{m['id']} · {m['name'][:34]}") for m in order],
        'Milestone colours, used on every chart in this document')}

<h2>The activities, in order</h2>
<p>The same roadmap written out. Milestones appear in their numbered order, which is
the order they were designed to be reached. Their week ranges overlap, because with
unlimited people several milestones progress at the same time. Within each milestone,
activities are listed earliest first.</p>
{''.join(phases)}
"""


def page_critical(rmark):
    chain = S['critical_path']
    near = sorted([b for b in S['branches'] if b['float'] <= 2.0], key=lambda b: b['float'])
    slack = sorted(S['branches'], key=lambda b: -b['float'])[:8]

    def rows(bs):
        return ''.join(
            f"<tr><td class='mono'>{b['id']}</td><td>{esc(WPS[b['id']]['name'])}"
            f"<div class='sm'>{esc(WPS[b['id']]['what'][:88])}…</div></td>"
            f"<td class='mono sm'>{b['milestone']}</td><td class='num'>{dur(b['float'])}</td>"
            f"<td class='mono sm'>{esc(b['merges_into'] or '—')}</td></tr>" for b in bs)

    gm = ''.join(
        f"<tr><td class='mono'>{g}</td><td>{esc(GATES[g]['name'])}"
        f"<div class='sm'>owned by {esc(GATES[g]['owner'])}</div></td>"
        f"<td class='sm'>{'after ' + m['starts_after'] if m['starts_after'] else 'the programme starts'}</td>"
        f"<td class='num'>{m['weeks']}</td>"
        f"<td class='sm'>{esc(m.get('note',''))}</td></tr>"
        for g, m in S['gate_model'].items())
    return f"""
<h1>Phase B · what sets the end date</h1>
<p class="lede">The roadmap on the previous page has an earliest possible finish: the
soonest the last activity can end if people are never the limit. That date is
<b>week {FLOOR:g}</b>, about {FLOOR/4.33:.1f} months. This page explains which chain of
work produces it, and which work has room to move.</p>

{notation('wp', 'l2', 'rtm', 'pw')}

<h2>Two terms used on this page</h2>
<div class="deflist">
<div class="ndef"><div class="nterm"><b>Earliest possible finish</b></div>
<div class="ndesc">The end date when every person needed is available the moment they
are wanted. Hiring more people cannot beat it, because the remaining work has to happen
in sequence. Phase C shows what happens with real crew sizes.</div></div>
<div class="ndef"><div class="nterm"><b>Slack</b></div>
<div class="ndesc">How many weeks an activity could be delayed before it starts pushing
the end date. An activity with zero slack is on the critical path.</div></div>
</div>

<h2>The chain that sets the date</h2>
<p>These {len(chain)} activities run strictly one after another. Each one needs the
previous one finished before it can start, so their durations add up.</p>
{critical_diagram()}

<div class="find warn">
<h3>The end date is decided by the Layer 2 data work, and nothing else</h3>
<p>Layer 2 is the third level of Adobe's own six-layer data model, described in Chapter
1.1 of their BRD. It holds the cleansed, modelled fact and dimension tables — curated
ARR, pipeline, account and usage data — and Adobe's readiness percentages apply to that
layer only. Channel sits at about 40% against a 95% target, which makes it the largest
single piece of work in the programme.</p>
<p>The chain is: get access, walk the estate, size the gap, build out Channel, then
build the pipelines those tables need. None of the agent, evaluation or governance work
appears on it — all of that has slack. The practical consequence is that adding AI
engineers does not move the end date. Only three things do: the number of tables, how
long one table takes, and how many engineers can work on one route to market at
once {rmark('R-B2.2')}.</p>
</div>

<h2>How much slack each milestone has</h2>
<p>{len(S['branches'])} of {len(WPS)} activities have slack. Rather than read that as a
list, here is the roadmap again with each milestone marked: how many of its activities
sit on the critical path, how many are nearly there, and how many have plenty of room.</p>
{slack_map({b['id'] for b in near}, {b['id'] for b in slack})}
{legend([('pipcrit', 'on the critical path — no room at all'),
         ('piptight', 'under two weeks of slack'),
         ('piploose', 'among the eight with the most slack')],
        'What the marks on each milestone mean')}
<p class="cap">M7 carries the critical work because the Layer 2 build-out lives
there. M4, M5 and M6 are where a constrained plan finds room to move.</p>

<h3>Activities with less than two weeks of slack</h3>
<p>These become the critical path as soon as anything slips.</p>
<table class="t"><thead><tr><th>id</th><th>activity</th><th>milestone</th>
<th>slack</th><th>feeds into</th></tr></thead><tbody>{rows(near)}</tbody></table>

<h3>Activities with the most slack</h3>
<p>These can wait a long time. They are the first candidates to defer when people are short.</p>
<table class="t"><thead><tr><th>id</th><th>activity</th><th>milestone</th>
<th>slack</th><th>feeds into</th></tr></thead><tbody>{rows(slack)}</tbody></table>

<h2>How Adobe's approvals were modelled</h2>
<p>A gate is time spent waiting for Adobe, not effort spent by us. A gate whose clock
starts after one of our activities cannot also block that activity — the evidence has to
be produced before anyone can review it.</p>
<table class="t"><thead><tr><th>gate</th><th>what it is</th><th>clock starts</th>
<th>weeks</th><th>note</th></tr></thead><tbody>{gm}</tbody></table>
<p class="cap">Concept review is the exception. It is limited by how fast Adobe
reviewers approve concepts, so it sets a minimum duration of
{dur(S['_meta']['review_floor_weeks'])} on the curation activity rather than a fixed
delay {rmark('R-S1.3')}.</p>
"""


def page_swimlanes(rmark):
    peaks = sorted(S['peak_fte'].items(), key=lambda x: -x[1])
    rrows = ''.join(
        f"<tr><td><span class='rl {r}'>{r}</span> {esc(ROLES[r]['name'])}"
        + ('' if ROLES[r]['costed'] else " <span class='sm'>— not counted in any headcount or cost</span>")
        + f"</td><td class='num'>{L['totals']['by_role'][r]:g}</td>"
          f"<td class='num'>{v:g}</td>"
          f"<td class='num'>{L['totals']['by_role'][r]/FLOOR:.2f}</td></tr>"
        for r, v in peaks)
    return f"""
<h1>Phase B · swimlanes</h1>
<p class="lede">A swimlane is one column of the chart, belonging to one role. Putting
the roles side by side shows who is doing what at the same moment, and where one role
is carrying a stretch of the programme alone.</p>

{notation('wp', 'ms', 'pw')}

<h2>The seven lanes</h2>
<p>Six roles are counted in headcount and cost. The seventh, delivery coordination, is
work that has to happen but is absorbed by the people already on the programme, so it
is shown and never counted {rmark('R-D1')}.</p>
<table class="t"><thead><tr><th>lane</th><th>total person-weeks</th>
<th>most people needed at once</th><th>average people over {dur(FLOOR)}</th>
</tr></thead><tbody>{rrows}</tbody></table>
<p class="cap">The gap between the peak and the average is the cost of compressing:
a role whose peak is far above its average is being asked to arrive in a burst and then
stand down.</p>

<h2>The swimlane chart</h2>
<p>Time runs down the page, earliest at the top. The seven roles run across it. Each row
is one activity, listed in the order it starts, grouped under its milestone. A bar in a
role's column means that role works on that activity, and the bar is as long as that
role's share of the work.</p>
{legend([('crit', 'activity on the critical path'),
         ('DE', 'data engineer'), ('AIE', 'AI engineer'), ('AN', 'analyst'),
         ('SA', 'solution architect'), ('SEC', 'security and governance'),
         ('DVO', 'platform and DevOps'), ('CO', 'delivery coordination, uncosted')],
        'Bars are coloured by role')}
{swimlane_matrix()}

<h2>Total people working in each week</h2>
<p>Now that the activities are visible, the same schedule can be summed. This chart
stacks the seven lanes. The height at any week is the total number of people working
that week, assuming anyone needed can be hired the moment they are wanted.</p>
{load_chart()}

<div class="find warn">
<h3>Unlimited headcount is not a staffing plan</h3>
<p>To finish in {dur(FLOOR)} the busiest week needs
{sum(S['peak_fte'].values()):.0f} people at once, including
{S['peak_fte']['DE']:g} data engineers. No one staffs a programme that way. The number
is useful as a ceiling: it shows the {dur(FLOOR)} finish is real but unreachable, and
that every scenario in Phase C is a trade between that ceiling and the
{L['totals']['effort_pw']:g} person-weeks of work underneath it.</p>
</div>
"""


CSS = """
svg.chart .grid{stroke:var(--line);stroke-width:1}
svg.chart .tick{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}
svg.chart .node{fill:var(--panel);stroke:var(--line)}
svg.chart .node.crit{stroke:var(--red);stroke-width:1.5}
svg.chart .nid{font-size:12.5px;fill:var(--ink);font-family:ui-monospace,Menlo,monospace;font-weight:600}
svg.chart .ndur{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}
svg.chart .nname{font-size:12.5px;fill:var(--ink)}
svg.chart .nwk{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}
svg.chart .edge{stroke:var(--red);stroke-width:1.5;fill:none}
svg.chart .edgehead{fill:var(--red)}
svg.chart .flow{stroke:var(--dim);stroke-width:1.4;fill:none;opacity:.7}
svg.chart .flowhead{fill:var(--dim)}
svg.chart .msbox{fill:var(--panel);stroke-width:1.5}
svg.chart .msboxid{font-size:12.5px;font-weight:700;fill:var(--ink);font-family:ui-monospace,Menlo,monospace}
svg.chart .msboxwk{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}
svg.chart .msboxname{font-size:12.5px;fill:var(--ink)}
svg.chart .msboxmeta{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}
svg.chart .colhdr{opacity:.22}
svg.chart .colname{font-size:12px;fill:var(--ink);font-family:ui-monospace,Menlo,monospace;font-weight:700}
svg.chart .colgroup{font-size:12px;fill:var(--dim)}
svg.chart .bandbg{opacity:.16}
svg.chart .bandtx{font-size:12.5px;fill:var(--ink);font-weight:700}
svg.chart .bandwk{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}
svg.chart .wpl{font-size:12px;fill:var(--ink)}
svg.chart .wpid{font-size:12px;fill:var(--amber);font-family:ui-monospace,Menlo,monospace}
svg.chart .bar{fill:var(--dim)}
svg.chart .colsep{stroke:var(--line);stroke-width:1.5}
svg.chart .rowline{stroke:var(--line);stroke-width:1;opacity:.45}
svg.chart .wplc{font-size:12px;fill:var(--red)}
svg.chart .wkcell{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}
svg.chart .cellval{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}
svg.chart .cellbar.crit{stroke:var(--red);stroke-width:1}
svg.chart .area{opacity:.85}
svg.chart .m0,svg.chart .bandbg.m0{fill:var(--dim);stroke:var(--dim)}
svg.chart .m1,svg.chart .bandbg.m1{fill:var(--ind);stroke:var(--ind)}
svg.chart .m2,svg.chart .bandbg.m2{fill:var(--grn);stroke:var(--grn)}
svg.chart .m3,svg.chart .bandbg.m3{fill:var(--blue);stroke:var(--blue)}
svg.chart .m4,svg.chart .bandbg.m4{fill:var(--amber);stroke:var(--amber)}
svg.chart .m5,svg.chart .bandbg.m5{fill:#9C6ADE;stroke:#9C6ADE}
svg.chart .m6,svg.chart .bandbg.m6{fill:#3FA7A0;stroke:#3FA7A0}
svg.chart .m7,svg.chart .bandbg.m7{fill:#C77D3A;stroke:#C77D3A}
svg.chart .msbox.m0,svg.chart .msbox.m1,svg.chart .msbox.m2,svg.chart .msbox.m3,
svg.chart .msbox.m4,svg.chart .msbox.m5,svg.chart .msbox.m6,svg.chart .msbox.m7{fill:var(--panel)}
svg.chart .DE,svg.chart .area.DE,svg.chart .cellbar.DE,svg.chart .colhdr.DE{fill:var(--blue)}
svg.chart .AIE,svg.chart .area.AIE,svg.chart .cellbar.AIE,svg.chart .colhdr.AIE{fill:var(--grn)}
svg.chart .AN,svg.chart .area.AN,svg.chart .cellbar.AN,svg.chart .colhdr.AN{fill:var(--amber)}
svg.chart .SA,svg.chart .area.SA,svg.chart .cellbar.SA,svg.chart .colhdr.SA{fill:var(--ind)}
svg.chart .SEC,svg.chart .area.SEC,svg.chart .cellbar.SEC,svg.chart .colhdr.SEC{fill:var(--red)}
svg.chart .DVO,svg.chart .area.DVO,svg.chart .cellbar.DVO,svg.chart .colhdr.DVO{fill:#3FA7A0}
svg.chart .CO,svg.chart .area.CO,svg.chart .cellbar.CO,svg.chart .colhdr.CO{fill:var(--line)}
.notation{background:var(--panel);border:1px solid var(--line);border-radius:8px;
  padding:11px 15px 13px;margin:14px 0}
.notation h4{margin:0 0 7px;font-size:11px;letter-spacing:.09em;text-transform:uppercase;
  color:var(--dim);font-weight:600}
.ndef{display:grid;grid-template-columns:210px 1fr;gap:14px;padding:5px 0;
  border-top:1px solid var(--line)}
.ndef:first-of-type{border-top:none}
.nterm{font-size:13px;color:var(--ink)}
.ndesc{font-size:13px;color:var(--dim)}
.deflist{background:var(--panel);border:1px solid var(--line);border-radius:8px;
  padding:11px 15px;margin:10px 0}
.legend{margin:8px 0 14px;font-size:12.5px;color:var(--dim)}
.legend b{color:var(--ink);margin-right:10px}
.lg{display:inline-flex;align-items:center;margin:3px 14px 3px 0}
i.sw{width:11px;height:11px;border-radius:3px;display:inline-block;margin-right:6px;
  border:1px solid var(--line)}
i.sw.crit{background:var(--red);border-color:var(--red)}
i.sw.cwp{background:transparent;border-color:var(--red)}
i.sw.owp{background:transparent;border-color:var(--dim)}
i.sw.DE{background:var(--blue)} i.sw.AIE{background:var(--grn)}
i.sw.AN{background:var(--amber)} i.sw.SA{background:var(--ind)}
i.sw.SEC{background:var(--red)} i.sw.DVO{background:#3FA7A0}
i.sw.CO{background:var(--line)}
i.sw.m0{background:var(--dim)} i.sw.m1{background:var(--ind)}
i.sw.m2{background:var(--grn)} i.sw.m3{background:var(--blue)}
i.sw.m4{background:var(--amber)} i.sw.m5{background:#9C6ADE}
i.sw.m6{background:#3FA7A0} i.sw.m7{background:#C77D3A}
.ms{background:var(--panel);border:1px solid var(--line);border-left:3px solid var(--line);
  border-radius:7px;margin:10px 0}
.ms.m0{border-left-color:var(--dim)} .ms.m1{border-left-color:var(--ind)}
.ms.m2{border-left-color:var(--grn)} .ms.m3{border-left-color:var(--blue)}
.ms.m4{border-left-color:var(--amber)} .ms.m5{border-left-color:#9C6ADE}
.ms.m6{border-left-color:#3FA7A0} .ms.m7{border-left-color:#C77D3A}
.mshead{display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding:9px 14px;
  border-bottom:1px solid var(--line)}
.msid{font-family:ui-monospace,Menlo,monospace;font-size:12px;color:var(--ink);
  border:1px solid var(--line);border-radius:4px;padding:1px 6px}
.msw{font-family:ui-monospace,Menlo,monospace;font-size:12px;color:var(--amber)}
.msbody{padding:10px 14px 12px}
.msbody p{margin:0;font-size:13.5px}
.msbody h4{margin:11px 0 4px;font-size:11px;letter-spacing:.09em;text-transform:uppercase;
  color:var(--dim);font-weight:600}
ul.wplist{margin:0;padding-left:0;list-style:none;color:var(--ink)}
ul.wplist li{font-size:13px;padding:5px 0;border-top:1px solid var(--line)}
ul.wplist li:first-child{border-top:none}
.cwp{color:var(--red);border:1px solid var(--red);border-radius:3px;padding:0 4px;
  display:inline-block;font-family:ui-monospace,Menlo,monospace;font-size:11px}
.owp{color:var(--dim);border:1px solid var(--line);border-radius:3px;padding:0 4px;
  display:inline-block;font-family:ui-monospace,Menlo,monospace;font-size:11px}
.phase{background:var(--panel);border:1px solid var(--line);border-radius:7px;
  padding:11px 15px;margin:10px 0}
.phase h3{display:flex;align-items:center;gap:9px;flex-wrap:wrap;margin:0 0 4px;font-size:15px}
svg.chart .stepno{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}
svg.chart .edgelab{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}
svg.chart .edgelab2{font-size:12px;fill:var(--ink)}
svg.chart .edgelabbg{fill:var(--bg);opacity:.9}
svg.chart .pipcrit{fill:var(--red)}
svg.chart .piptight{fill:var(--amber)}
svg.chart .piploose{fill:var(--dim)}
svg.chart .pipn{font-size:12px;fill:var(--bg);font-family:ui-monospace,Menlo,monospace;font-weight:700}
svg.chart .pipl{font-size:12.5px;fill:var(--ink)}
svg.chart .cellbar{cursor:help}
.scrollx{overflow-x:auto;overflow-y:hidden;padding-bottom:4px}
.scrollx svg.chart{width:100%}
i.sw.pipcrit{background:var(--red)} i.sw.piptight{background:var(--amber)}
i.sw.piploose{background:var(--dim)}
.chosen{background:var(--panel);border:1px solid var(--amber);border-radius:8px;
  padding:12px 16px;margin:10px 0}
.chosen .q{font-size:17px;color:var(--ink);margin-bottom:5px}
.chosen .qmeta{font-size:12.5px;color:var(--dim)}
ol.why{max-width:74ch;font-size:13.5px;color:var(--ink);padding-left:20px}
ol.why li{padding:4px 0}
.tprole{color:var(--amber);font-family:ui-monospace,Menlo,monospace;font-size:11.5px;margin:3px 0 6px}
.tph{font-size:10px;letter-spacing:.09em;text-transform:uppercase;color:var(--dim);margin-top:6px}
.tpl{font-size:12.5px;color:var(--ink)}
.phase p{margin:0 0 6px}
ol.acts{margin:0;padding-left:20px;font-size:13px;color:var(--ink)}
ol.acts li{padding:3px 0}
"""
