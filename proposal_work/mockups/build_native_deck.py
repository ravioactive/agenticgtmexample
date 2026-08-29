#!/usr/bin/env python3
"""Transpile the rendered mockup DOM into a native PowerPoint deck.

Every painted element becomes a real PowerPoint shape -- rectangles, rounded
rectangles, ovals, connectors and text boxes -- positioned at the coordinates
Chromium measured. No page images.

    python3 /tmp/extract_dom.py        # writes /tmp/dom.json  (Playwright)
    python3 build_native_deck.py       # writes the .pptx

Scale: the 1600 x 900 CSS-px page maps to a 13.333 x 7.5 in slide, so
1 px = 1/120 in = 0.6 pt = 7620 EMU. Font sizes use the same factor, which is
what keeps type in proportion to the boxes it sits in.
"""
import json, math, pathlib, re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Pt

DIR = pathlib.Path(__file__).resolve().parent
DOM = json.loads(pathlib.Path('/tmp/dom.json').read_text())

PX_EMU = 7620                 # 914400 EMU/in / 120 px/in
PX_PT = 0.6                   # 72 pt/in / 120 px/in

# Office-safe substitutes: the mockup typefaces are not installed on reviewer
# machines, so PowerPoint would substitute them unpredictably. Choosing the
# substitute here keeps every machine identical.
FONT_MAP = [
    ('space grotesk', 'Calibri'),
    ('ibm plex mono', 'Consolas'),
    ('ibm plex sans', 'Calibri'),
    ('menlo', 'Consolas'), ('monaco', 'Consolas'),
    ('consolas', 'Consolas'), ('monospace', 'Consolas'),
    ('segoe', 'Calibri'), ('inter', 'Calibri'),
]
ALIGN = {'l': PP_ALIGN.LEFT, 'ctr': PP_ALIGN.CENTER,
         'r': PP_ALIGN.RIGHT, 'just': PP_ALIGN.JUSTIFY}

MOCKUP = {1: 'Mockup 1 · Foundation blueprint',
          2: 'Mockup 2 · Context curation and privacy',
          3: 'Mockup 3 · Evaluation and acceptance',
          4: 'Mockup 4 · The single front door',
          5: 'Mockup 5 · Domain hubs',
          6: 'Mockup 6 · Observability and guardrails'}


def font_for(css):
    s = (css or '').lower()
    for needle, out in FONT_MAP:
        if needle in s:
            return out
    return 'Calibri'


def rgb(c):
    return RGBColor.from_string(c['hex']) if c else None


def px(v):
    return Emu(int(round(v * PX_EMU)))


def pt(v):
    return Pt(max(1.0, round(v * PX_PT, 1)))


def grad_stops(css):
    """Pull the colour stops out of a linear-gradient(...) string."""
    if not css or 'gradient' not in css:
        return None
    hits = re.findall(r'rgba?\(([^)]+)\)', css)
    out = []
    for h in hits:
        p = [float(x) for x in h.split(',')]
        if len(p) > 3 and p[3] == 0:
            continue
        out.append(RGBColor(int(p[0]), int(p[1]), int(p[2])))
    return out if len(out) >= 2 else None


def no_shadow(shape):
    shape.shadow.inherit = False


def add_box(slide, r):
    w, h = max(r['w'], 1), max(r['h'], 1)
    rad = r.get('radius') or 0
    if rad > 0.5:
        shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                     px(r['x']), px(r['y']), px(w), px(h))
        try:
            shp.adjustments[0] = min(0.5, rad / min(w, h))
        except Exception:
            pass
    else:
        shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                     px(r['x']), px(r['y']), px(w), px(h))
    no_shadow(shp)

    stops = grad_stops(r.get('gradient'))
    if stops:
        shp.fill.gradient()
        shp.fill.gradient_angle = 90.0
        gs = shp.fill.gradient_stops
        gs[0].color.rgb, gs[1].color.rgb = stops[0], stops[-1]
    elif r.get('fill'):
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(r['fill'])
        if r['fill'].get('a', 1) < 1:
            shp.fill.transparency = round(1 - r['fill']['a'], 3)
    else:
        shp.fill.background()

    bw, bc = r.get('bw') or [0, 0, 0, 0], r.get('bc') or [None] * 4
    uniform = (len(set(bw)) == 1 and bw[0] > 0 and bc[0]
               and all(c and c['hex'] == bc[0]['hex'] for c in bc))
    if uniform and r.get('bstyle') != 'none':
        shp.line.color.rgb = rgb(bc[0])
        shp.line.width = px(bw[0])
        if r.get('bstyle') == 'dashed':
            from pptx.enum.dml import MSO_LINE_DASH_STYLE
            shp.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    else:
        shp.line.fill.background()
        # a partial border (one or two sides) becomes its own thin rectangle
        sides = [('t', bw[0], bc[0]), ('r', bw[1], bc[1]),
                 ('b', bw[2], bc[2]), ('l', bw[3], bc[3])]
        for side, width, col in sides:
            if width <= 0 or not col:
                continue
            if side == 't':
                gx, gy, gw, gh = r['x'], r['y'], w, width
            elif side == 'b':
                gx, gy, gw, gh = r['x'], r['y'] + h - width, w, width
            elif side == 'l':
                gx, gy, gw, gh = r['x'], r['y'], width, h
            else:
                gx, gy, gw, gh = r['x'] + w - width, r['y'], width, h
            e = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                       px(gx), px(gy), px(max(gw, 0.6)), px(max(gh, 0.6)))
            e.fill.solid(); e.fill.fore_color.rgb = rgb(col)
            e.line.fill.background(); no_shadow(e)
    return shp


def add_ellipse(slide, r):
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, px(r['x']), px(r['y']),
                                 px(max(r['w'], 1)), px(max(r['h'], 1)))
    no_shadow(shp)
    if r.get('fill'):
        shp.fill.solid(); shp.fill.fore_color.rgb = rgb(r['fill'])
    else:
        shp.fill.background()
    if r.get('stroke'):
        shp.line.color.rgb = rgb(r['stroke']); shp.line.width = px(r.get('sw') or 1)
    else:
        shp.line.fill.background()
    return shp


def add_line(slide, r):
    """Reduce an SVG line/path to a straight PowerPoint connector."""
    x, y, w, h = r['x'], r['y'], r['w'], r['h']
    horizontal = w >= h
    if r.get('x1') is not None and r.get('x2') is not None:
        flip_x = r['x2'] < r['x1']
        flip_y = (r.get('y2') or 0) < (r.get('y1') or 0)
    else:                                        # path: infer from the d string
        d = r.get('d') or ''
        flip_x = bool(re.search(r'[hH]\s*-', d))
        flip_y = bool(re.search(r'[vV]\s*-', d))
    if horizontal:
        h = max(h, 0.4)
        y0 = y1 = y + h / 2
        x0, x1 = (x + w, x) if flip_x else (x, x + w)
    else:
        w = max(w, 0.4)
        x0 = x1 = x + w / 2
        y0, y1 = (y + h, y) if flip_y else (y, y + h)
    con = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,
                                     px(x0), px(y0), px(x1), px(y1))
    if r.get('stroke'):
        con.line.color.rgb = rgb(r['stroke'])
    con.line.width = px(max(r.get('sw') or 1, 1))
    if r.get('dash'):
        from pptx.enum.dml import MSO_LINE_DASH_STYLE
        con.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    if r.get('arrow'):                            # marker-end -> real arrowhead
        ln = con.line._get_or_add_ln()
        from pptx.oxml.ns import qn
        tail = ln.makeelement(qn('a:tailEnd'), {'type': 'triangle', 'w': 'med', 'len': 'med'})
        ln.append(tail)
    return con


def cased(t, transform):
    if transform == 'uppercase':
        return t.upper()
    if transform == 'lowercase':
        return t.lower()
    return t


def style_run(run, st):
    f = run.font
    f.name = font_for(st.get('font'))
    f.size = pt(st.get('size') or 12)
    f.bold = int(st.get('weight') or 400) >= 600
    f.italic = bool(st.get('italic'))
    f.underline = bool(st.get('under'))
    if st.get('color'):
        f.color.rgb = rgb(st['color'])
    sp = st.get('spacing') or 0
    if isinstance(sp, str):
        m = re.match(r'-?[\d.]+', sp)
        sp = float(m.group()) if m else 0.0
    if sp:                                        # letter-spacing, in 1/100 pt
        run.font._rPr.set('spc', str(int(round(sp * PX_PT * 100))))


def add_text(slide, r):
    """One text box carrying the block's runs, in source order."""
    w, h = max(r['w'], 4), max(r['h'], 4)
    base = r.get('base') or {}
    lh = r.get('lh') or (base.get('size') or 12) * 1.3

    tb = slide.shapes.add_textbox(px(r['x']), px(r['y']), px(w), px(h))
    tf = tb.text_frame
    tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0

    single = h <= lh * 1.55
    tf.word_wrap = not single         # one-liners run on rather than wrap badly
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE if single else MSO_ANCHOR.TOP

    # split the run list into paragraphs on explicit breaks / newlines
    paras, cur = [], []
    for run in r['runs']:
        if run.get('br'):
            paras.append(cur); cur = []
            continue
        parts = run['t'].split('\n') if r.get('pre') else [run['t']]
        for j, part in enumerate(parts):
            if j:
                paras.append(cur); cur = []
            if part:
                cur.append((part, run))
    paras.append(cur)
    paras = [p for p in paras] or [[]]

    align = ALIGN.get(r.get('align'), PP_ALIGN.LEFT)
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if not single:
            p.line_spacing = Pt(round(lh * PX_PT, 1))
        p.space_before = p.space_after = Pt(0)
        for text, st in runs:
            rr = p.add_run()
            rr.text = cased(text, st.get('transform'))
            style_run(rr, st)
        if not runs:                              # keep blank lines measurable
            rr = p.add_run(); rr.text = ' '; style_run(rr, base)
    return tb


def main():
    meta, recs = DOM['meta'], DOM['recs']
    by_page = {}
    for r in recs:
        by_page.setdefault(r['page'], []).append(r)

    order = sorted(range(len(meta)), key=lambda i: (meta[i]['m'], i))

    prs = Presentation()
    prs.slide_width, prs.slide_height = px(1600), px(900)
    blank = prs.slide_layouts[6]

    total = 0
    for n, i in enumerate(order, 1):
        mm = meta[i]
        slide = prs.slides.add_slide(blank)
        bg = slide.background.fill
        bg.solid(); bg.fore_color.rgb = RGBColor.from_string('0F1318')

        rs = sorted(by_page.get(i, []), key=lambda r: r['order'])
        for r in rs:
            k = r['kind']
            if k == 'box':
                add_box(slide, r)
            elif k == 'text':
                add_text(slide, r)
            elif k == 'line':
                add_line(slide, r)
            elif k == 'ellipse':
                add_ellipse(slide, r)
        total += len(rs)
        slide.notes_slide.notes_text_frame.text = (
            f"Slide {n} of {len(meta)} — {MOCKUP[mm['m']]}\n"
            f"Deliverable: {mm['d']}\n"
            f"Source: adobe-gtm-mockups.html #{mm['f']}\n"
            f"Native shapes: {len(rs)}")
        print(f"  {n:>2}. {mm['f']:<26} {len(rs):>4} shapes")

    cp = prs.core_properties
    cp.title = 'Adobe GTM Agentic Insights — mockups'
    cp.author = 'Ruvu'
    cp.subject = 'Agent conversation and architecture mockups (native shapes)'

    out = DIR / 'Adobe-GTM-Agentic-Insights-Mockups-native.pptx'
    prs.save(str(out))
    print(f'\nwrote {out} · {len(order)} slides · {total} shapes')


if __name__ == '__main__':
    main()
