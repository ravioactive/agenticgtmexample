"""Combined Chapter 1 + Chapter 2 dependency flowchart.

Layout follows the roadmap chart in staffing-analysis.html: milestone boxes on a
three-column grid, time running downward, boxes on the same row having no
dependency between them, every connector carrying an arrowhead and a label
naming what passes along it.
"""
import model as M, sched as SC, measure as X
from collections import defaultdict

COMP = M.composition()
ORD = [m[0] for m in M.MILESTONES]
MSBY = {m[0]: m for m in M.MILESTONES}

LOC = {}
for _mid, _rows in COMP.items():
    for _wp, _f in _rows: LOC.setdefault(_wp, _mid)

def edges():
    e = defaultdict(set)
    for wp, mid in LOC.items():
        for p in M.preds_of(wp):
            if p in LOC and LOC[p] != mid: e[(LOC[p], mid)].add((p, wp))
    return e

EDGES = edges()
PRED = defaultdict(set)
for (_a, _b) in EDGES: PRED[_b].add(_a)

def ranks():
    r = {}
    for mid in ORD:
        r[mid] = 0 if not PRED[mid] else max(r[p] for p in PRED[mid]) + 1
    return r
RANK = ranks()

def durations():
    d = {}
    for mid, rows in COMP.items():
        for wp, f in rows: d[wp] = max(d.get(wp, 0), SC.duration_weeks(wp, f))
    return d
DUR = durations()

def longest_activity_chain():
    pred = {w: [p for p in M.preds_of(w) if p in LOC] for w in LOC}
    memo = {}
    def lp(n):
        if n in memo: return memo[n]
        if not pred[n]: memo[n] = (DUR[n], [n])
        else:
            b = max((lp(p) for p in pred[n]), key=lambda x: x[0])
            memo[n] = (b[0] + DUR[n], b[1] + [n])
        return memo[n]
    return max((lp(w) for w in LOC), key=lambda x: x[0])
CHAIN_WEEKS, CHAIN = longest_activity_chain()
ONCHAIN = set(CHAIN)

# What passes along each milestone edge. Written from the packages that create it.
EDGE_LABEL = {
 ('A1','A2'): 'the verdicts and the estate',
 ('A1','A3'): 'the harness',
 ('A1','B0'): 'current-state evidence',
 ('A1','B1'): 'context benchmark and test sets',
 ('A1','B2'): 'the harness, for hub and routing tests',
 ('A2','A3'): 'target architecture and schema',
 ('A3','A4'): 'RBAC proof and scores',
 ('A3','B0'): 'RBAC proof',
 ('A3','B2'): 'scores and the RBAC suite',
 ('A4','B3'): 'security evidence',
 ('B0','B1'): 'the connector and the router',
 ('B0','B2'): 'the router',
 ('B0','B3'): 'the router',
 ('B1','B2'): 'the four skills and the hub template',
 ('B2','B4'): 'a proven pattern',
 ('B3','B4'): 'the skill registry',
}

COLS = {0: 300.0, 1: 600.0, 2: 900.0}   # widened; the margins hold edge labels
BOXW, NAMEW = 250, 226

def wrap(text, size, limit, bold=False):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if X.w(t, size, bold) <= limit or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def layout():
    byr = defaultdict(list)
    for mid in ORD: byr[RANK[mid]].append(mid)
    pos, meta = {}, {}
    for r in sorted(byr):
        row = byr[r]
        cols = [1] if len(row) == 1 else ([0, 2] if len(row) == 2 else [0, 1, 2])
        for mid, c in zip(row, cols): pos[mid] = (r, COLS[c])
    for mid in ORD:
        m = MSBY[mid]
        lines = wrap(M.ms_name(mid), 12.5, NAMEW)
        meta[mid] = {'lines': lines, 'h': 46 + len(lines)*17 + 36}
    return pos, meta, byr


MSCOL = {'A1':'#a65add','A2':'#1d8c88','A3':'#b96a31','A4':'#3283bd','B0':'#be6087',
         'B1':'#488d3a','B2':'#987a1f','B3':'#6b79c2','B4':'#d0594e'}

def render(esc):
    pos, meta, byr = layout()
    BOXH = max(v['h'] for v in meta.values())
    ROWH = BOXH + 118
    TOP, W = 26, 1200
    H = TOP + max(byr)*ROWH + BOXH + 26
    def top(mid): return TOP + pos[mid][0]*ROWH
    def bot(mid): return top(mid) + BOXH
    def cx(mid):  return pos[mid][1]
    chain_edges = set()
    for i in range(len(CHAIN)-1):
        a, b = LOC[CHAIN[i]], LOC[CHAIN[i+1]]
        if a != b: chain_edges.add((a, b))

    o = [f'<svg class="chart" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'style="min-width:{W}px" role="img" '
         f'aria-label="Combined Chapter 1 and Chapter 2 dependency flowchart">']

    placed = []                      # label rects already positioned
    def clashes(x0, y0, x1, y1):
        for a, b, c, d in placed:
            if x0 < c and a < x1 and y0 < d and b < y1: return True
        # never sit on top of a milestone box
        for mid in ORD:
            bx0, by0 = cx(mid)-BOXW/2-6, top(mid)-4
            bx1, by1 = cx(mid)+BOXW/2+6, bot(mid)+4
            if x0 < bx1 and bx0 < x1 and y0 < by1 and by0 < y1: return True
        return False

    labels = []
    for (a, b) in sorted(EDGES, key=lambda e: (ORD.index(e[0]), ORD.index(e[1]))):
        x0, y0, x1, y1 = cx(a), bot(a), cx(b), top(b)
        mx, my = (x0+x1)/2, (y0+y1)/2
        lab = EDGE_LABEL.get((a, b), '')
        lw, lh = X.w(lab, 12)+12, 16
        side = -1 if x0 <= W/2 else 1
        placedok = False
        for dx, dy in [(0,0),(0,-20),(0,20),(side*(lw/2+26),0),(side*(lw/2+26),-20),
                       (side*(lw/2+26),20),(-side*(lw/2+26),0),(0,-40),(0,40),
                       (side*(lw/2+70),0),(-side*(lw/2+70),0),(0,-60),(0,60),
                       (side*(lw/2+120),0),(0,-80),(0,80)]:
            cxx, cyy = mx+dx, my+dy
            rx0, ry0, rx1, ry1 = cxx-lw/2, cyy-lh/2, cxx+lw/2, cyy+lh/2
            if rx0 < 4 or rx1 > W-4: continue
            if clashes(rx0, ry0, rx1, ry1): continue
            placed.append((rx0, ry0, rx1, ry1))
            labels.append((a, b, cxx, cyy, lab, lw, (a, b) in chain_edges))
            placedok = True; break
        if not placedok:
            labels.append((a, b, mx, my, lab, lw, (a, b) in chain_edges))
            placed.append((mx-lw/2, my-lh/2, mx+lw/2, my+lh/2))

    # connectors
    for (a, b) in sorted(EDGES, key=lambda e: (ORD.index(e[0]), ORD.index(e[1]))):
        x0, y0, x1, y1 = cx(a), bot(a), cx(b), top(b)
        mid = (y0+y1)/2
        crit = ' crit' if (a, b) in chain_edges else ''
        o.append(f'<path d="M{x0:.1f} {y0} C{x0:.1f} {mid:.1f} {x1:.1f} {mid:.1f} {x1:.1f} {y1}" '
                 f'class="flow{crit}"/>')
        o.append(f'<path d="M{x1:.1f} {y1} l-4.5 -8 h9 z" class="flowhead{crit}"/>')
    # leader lines from an offset label back to its own curve, then the label
    for a, b, lx, ly, lab, lw, crit in labels:
        x0, y0, x1, y1 = cx(a), bot(a), cx(b), top(b)
        mx, my = (x0+x1)/2, (y0+y1)/2
        if abs(lx-mx) > lw/2+4 or abs(ly-my) > 12:
            o.append(f'<path d="M{lx:.1f} {ly:.1f} L{mx:.1f} {my:.1f}" class="leader" '
                     f'stroke="{MSCOL[a]}"/>')
    for a, b, lx, ly, lab, lw, crit in labels:
        o.append(f'<rect x="{lx-lw/2:.1f}" y="{ly-8:.1f}" width="{lw:.1f}" height="16" rx="3" '
                 f'class="edgelabbg"/>')
        o.append(f'<text x="{lx:.1f}" y="{ly+4:.1f}" class="edgelab{" crit" if crit else ""}" '
                 f'fill="{MSCOL[a]}" text-anchor="middle">{esc(lab)}</text>')
    # boxes last
    for mid in ORD:
        m = MSBY[mid]; ch = m[2]
        x, y = cx(mid)-BOXW/2, top(mid)
        rows = COMP[mid]
        seq = sum(1 for w, _f in rows if w in ONCHAIN)
        par = len(rows) - seq
        e = sum(M.pw_of(w)*f for w, f in rows)
        _a, _b, dur = M.window_weeks(m)
        wl = (f'wk {int(m[3])}\u2013{int(m[4])}' if ch == 'CH1' else f'M{m[3]:g}\u2013{m[4]:g}')
        o.append(f'<g><title>{esc(M.ms_name(mid))} ({mid}). {esc(m[7])} '
                 f'Window {wl}, {M.fmt_weeks(dur)}. {len(rows)} activities, {e:.2f} person-weeks. '
                 f'{seq} activities on the critical path; {par} off it.</title>')
        o.append(f'<rect x="{x:.1f}" y="{y}" width="{BOXW}" height="{BOXH}" rx="6" '
                 f'class="msbox {mid.lower()}"/>')
        o.append(f'<text x="{x+12:.1f}" y="{y+20}" class="msboxid">{mid}</text>')
        o.append(f'<text x="{x+BOXW-12:.1f}" y="{y+20}" class="msboxwk" text-anchor="end">'
                 f'{esc(wl)} \u00b7 {esc(M.fmt_weeks(dur))}</text>')
        for i, ln in enumerate(meta[mid]['lines']):
            o.append(f'<text x="{x+12:.1f}" y="{y+42+i*17}" class="msboxname">{esc(ln)}</text>')
        o.append(f'<text x="{x+12:.1f}" y="{y+BOXH-26}" class="msboxmeta">'
                 f'{len(rows)} activities \u00b7 {e:.2f} person-weeks</text>')
        o.append(f'<text x="{x+12:.1f}" y="{y+BOXH-10}" class="msboxmeta">'
                 f'{seq} on critical path \u00b7 {par} off critical path</text>')
        o.append('</g>')
    o.append('</svg>')
    return '\n'.join(o), W, H
