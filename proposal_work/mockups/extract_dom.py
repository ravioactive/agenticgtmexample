#!/usr/bin/env python3
"""Measure every painted element on every mockup page and write a display list.

Chromium lays the page out; this reads back the result. One record per painted
thing, in paint order, with geometry in CSS px relative to the 1600 x 900 page:

  box     rectangle with fill / border / radius
  text    one text box per inline-only block, carrying a list of formatted runs
  line    an inline-SVG line or path reduced to a straight segment
  ellipse an inline-SVG circle

The rule that keeps text faithful: an element whose element-descendants are all
`display:inline` becomes a SINGLE text box whose runs preserve the source order
and per-span formatting. Splitting at that level is what produced overlapping
duplicate text in the first pass -- "Foo <b>bar</b> baz" must stay one box.

Writes /tmp/dom.json.
"""
from playwright.sync_api import sync_playwright
import pathlib, json, sys

JS = r"""
() => {
  const R = [];
  const pg = document.querySelector('.page.active') || document.querySelector('.page');
  const pb = pg.getBoundingClientRect();
  let order = 0;

  const rgb = s => {
    if (!s || s === 'none') return null;
    const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(',').map(parseFloat);
    const a = p.length > 3 ? p[3] : 1;
    if (a === 0) return null;
    return { hex: p.slice(0,3).map(v => Math.round(v).toString(16).padStart(2,'0'))
                    .join('').toUpperCase(), a };
  };
  const rel = b => ({ x: b.left - pb.left, y: b.top - pb.top, w: b.width, h: b.height });
  const num = v => parseFloat(v) || 0;

  // A text block contains only `display:inline` elements, so its whole content
  // can safely reflow inside one PowerPoint text box. Anything with a box of
  // its own -- inline-block chips included -- breaks the block, because its
  // background is pinned at the position Chromium measured while substituted
  // text reflows. Pinning each fragment separately keeps the two together.
  const isTextBlock = el => ![...el.querySelectorAll('*')]
    .some(c => { const d = getComputedStyle(c).display;
                 return d !== 'none' && d !== 'inline'; });

  // Translucent fills: PowerPoint's fill alpha is not reachable through
  // python-pptx, so composite against the first opaque thing behind it and
  // emit the resulting solid colour.
  const opaqueBehind = (el) => {
    let n = el.parentElement;
    while (n) {
      const c = rgb(getComputedStyle(n).backgroundColor);
      if (c && c.a >= 1) return c.hex;
      n = n.parentElement;
    }
    return '0F1318';                                  // the page itself
  };
  const flatten = (c, el) => {
    if (!c || c.a >= 1) return c;
    const b = opaqueBehind(el);
    const f = i => parseInt(c.hex.substr(i*2, 2), 16);
    const g = i => parseInt(b.substr(i*2, 2), 16);
    return { hex: [0,1,2].map(i => Math.round(f(i)*c.a + g(i)*(1-c.a))
                    .toString(16).padStart(2,'0')).join('').toUpperCase(), a: 1 };
  };

  // --- run collection ---------------------------------------------------
  // Walk inline content in source order, carrying each span's own formatting.
  const runsOf = (el) => {
    const out = [];
    const rec = (n, cs) => {
      n.childNodes.forEach(c => {
        if (c.nodeType === 3) {
          if (c.textContent.length) out.push({ t: c.textContent, cs });
        } else if (c.nodeType === 1) {
          const s = getComputedStyle(c);
          if (s.display === 'none') return;
          if (c.tagName === 'BR') { out.push({ t: '\n', cs, br: true }); return; }
          rec(c, s);
        }
      });
    };
    rec(el, getComputedStyle(el));
    return out;
  };

  // same, but over an explicit run of sibling nodes (one inline fragment)
  const runsOfNodes = (nodes) => {
    const out = [];
    const rec = (n, cs) => {
      n.childNodes.forEach(c => {
        if (c.nodeType === 3) { if (c.textContent.length) out.push({ t: c.textContent, cs }); }
        else if (c.nodeType === 1) {
          const s = getComputedStyle(c);
          if (s.display === 'none') return;
          if (c.tagName === 'BR') { out.push({ t: '\n', cs, br: true }); return; }
          rec(c, s);
        }
      });
    };
    nodes.forEach(n => {
      if (n.nodeType === 3) { if (n.textContent.length)
        out.push({ t: n.textContent, cs: getComputedStyle(n.parentElement) }); }
      else rec(n, getComputedStyle(n));
    });
    return out;
  };

  const styleOf = (cs) => ({
    font: cs.fontFamily, size: num(cs.fontSize), weight: cs.fontWeight,
    italic: cs.fontStyle === 'italic', color: rgb(cs.color),
    spacing: num(cs.letterSpacing), transform: cs.textTransform,
    under: cs.textDecorationLine.includes('underline'),
  });

  const emitText = (el, cs, geo, nodes) => {
    const raw = nodes ? runsOfNodes(nodes) : runsOf(el);
    if (!raw.some(r => r.t.trim())) return;
    const pre = /^(pre|pre-wrap|break-spaces)/.test(cs.whiteSpace);

    // collapse whitespace across run boundaries the way CSS does
    const runs = [];
    let prevWs = true;
    raw.forEach(r => {
      let t = r.br ? '\n' : (pre ? r.t : r.t.replace(/\s+/g, ' '));
      if (!pre && !r.br) {
        if (prevWs) t = t.replace(/^ /, '');
        if (t === '') return;
        prevWs = / $/.test(t);
      } else { prevWs = false; }
      runs.push(Object.assign({ t }, r.br ? {} : styleOf(r.cs), { br: !!r.br }));
    });
    while (runs.length && !runs[runs.length-1].t.trim()) runs.pop();
    if (!runs.length) return;

    // a fragment rect is already the text's own extent; an element box still
    // has to have its border and padding taken off to reach the content box
    const inset = nodes ? [0, 0, 0, 0] : [
      num(cs.borderTopWidth) + num(cs.paddingTop),
      num(cs.borderRightWidth) + num(cs.paddingRight),
      num(cs.borderBottomWidth) + num(cs.paddingBottom),
      num(cs.borderLeftWidth) + num(cs.paddingLeft)];
    R.push({ order: order++, kind: 'text',
      x: geo.x + inset[3], y: geo.y + inset[0],
      w: Math.max(geo.w - inset[1] - inset[3], 4),
      h: Math.max(geo.h - inset[0] - inset[2], 4),
      runs, pre,
      align: {left:'l',center:'ctr',right:'r',justify:'just',start:'l',end:'r'}[cs.textAlign] || 'l',
      lh: num(cs.lineHeight) || num(cs.fontSize) * 1.3,
      base: styleOf(cs) });
  };

  const emitBox = (el, cs, geo) => {
    const bg = rgb(cs.backgroundColor);
    const bimg = cs.backgroundImage !== 'none' ? cs.backgroundImage : null;
    const bw = ['Top','Right','Bottom','Left'].map(s => num(cs['border'+s+'Width']));
    const bc = ['Top','Right','Bottom','Left'].map(s => rgb(cs['border'+s+'Color']));
    if (!bg && !bimg && !(bw.some(v=>v>0) && bc.some(c=>c))) return;
    R.push({ order: order++, kind:'box', ...geo, fill: flatten(bg, el), gradient: bimg,
      bw, bc: bc.map(c => flatten(c, el)), bstyle: cs.borderTopStyle,
      radius: num(cs.borderTopLeftRadius),
      shadow: cs.boxShadow !== 'none' ? cs.boxShadow : null });
  };

  // Backgrounds of things that live inside a line -- highlights, chips, pills.
  // Emitted before the text so a highlight sits behind its own words. Inline
  // spans use one rect per line fragment; inline-blocks use their single box.
  const emitInlineBgs = (el) => {
    el.querySelectorAll('*').forEach(c => {
      const cs = getComputedStyle(c);
      if (cs.display === 'none') return;
      const bg = rgb(cs.backgroundColor);
      const bimg = cs.backgroundImage !== 'none' ? cs.backgroundImage : null;
      const bw = ['Top','Right','Bottom','Left'].map(s => num(cs['border'+s+'Width']));
      const bc = ['Top','Right','Bottom','Left'].map(s => rgb(cs['border'+s+'Color']));
      if (!bg && !bimg && !(bw.some(v=>v>0) && bc.some(x=>x))) return;
      const rects = cs.display === 'inline'
        ? [...c.getClientRects()] : [c.getBoundingClientRect()];
      rects.forEach(b => {
        if (b.width < 0.5 || b.height < 0.5) return;
        R.push({ order: order++, kind:'box', ...rel(b), fill: flatten(bg, c), gradient: bimg,
          bw, bc: bc.map(x => flatten(x, c)), bstyle: cs.borderTopStyle,
          radius: num(cs.borderTopLeftRadius), inlinebg: true });
      });
    });
  };

  const svg = (el, pbox) => {
    [...el.querySelectorAll('line, path, polyline, rect, circle, text')].forEach(n => {
      const nb = n.getBoundingClientRect(), ns = getComputedStyle(n);
      if (nb.width < 0.3 && nb.height < 0.3) return;
      const base = { order: order++, ...rel(nb) };
      const t = n.tagName.toLowerCase();
      if (t === 'text') {
        R.push(Object.assign(base, { kind:'text', pre:false, align:'l',
          lh: num(ns.fontSize) * 1.2,
          base: { font: ns.fontFamily, size: num(ns.fontSize), weight: ns.fontWeight,
                  italic: false, color: rgb(ns.fill) || rgb(ns.color),
                  spacing: num(ns.letterSpacing), transform: 'none', under: false },
          runs: [{ t: n.textContent.trim(), font: ns.fontFamily, size: num(ns.fontSize),
                   weight: ns.fontWeight, italic: false,
                   color: rgb(ns.fill) || rgb(ns.color), spacing: num(ns.letterSpacing),
                   transform: 'none', under: false, br: false }] }));
      } else if (t === 'circle') {
        R.push(Object.assign(base, { kind:'ellipse', fill: rgb(ns.fill),
          stroke: rgb(ns.stroke), sw: num(ns.strokeWidth) }));
      } else {
        R.push(Object.assign(base, { kind:'line', d: n.getAttribute('d') || '',
          x1: n.getAttribute('x1') !== null ? +n.getAttribute('x1') : null,
          y1: n.getAttribute('y1') !== null ? +n.getAttribute('y1') : null,
          x2: n.getAttribute('x2') !== null ? +n.getAttribute('x2') : null,
          y2: n.getAttribute('y2') !== null ? +n.getAttribute('y2') : null,
          stroke: rgb(ns.stroke), sw: num(ns.strokeWidth) || 1,
          dash: ns.strokeDasharray !== 'none' ? ns.strokeDasharray : null,
          arrow: !!(n.getAttribute('marker-end') || ns.markerEnd !== 'none') }));
      }
    });
  };

  const walk = (el) => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return;
    const b = el.getBoundingClientRect();
    if (b.width < 0.5 || b.height < 0.5) return;
    const geo = rel(b);

    if (el.tagName.toLowerCase() === 'svg') { svg(el, geo); return; }

    emitBox(el, cs, geo);

    if (isTextBlock(el)) {          // one line-flow: one text box, many runs
      emitInlineBgs(el);
      emitText(el, cs, geo);
      return;
    }

    // Mixed content. Split the children into inline fragments and boxes.
    // Each fragment becomes its own text box pinned at the position Chromium
    // measured, so a narrower substituted font shortens the fragment instead
    // of shifting everything after it.
    let frag = [];
    const flush = () => {
      if (!frag.length) return;
      const nodes = frag; frag = [];
      if (!nodes.map(n => n.textContent).join('').trim()) return;
      const rng = document.createRange();
      rng.setStartBefore(nodes[0]); rng.setEndAfter(nodes[nodes.length - 1]);
      const rb = rng.getBoundingClientRect();
      if (rb.width < 0.5 || rb.height < 0.5) return;
      nodes.forEach(n => { if (n.nodeType === 1) emitInlineBgs(n); });
      const g = rel(rb);
      emitText(el, cs, { x: g.x, y: g.y, w: g.w, h: g.h }, nodes);
    };
    [...el.childNodes].forEach(n => {
      if (n.nodeType === 3) { frag.push(n); return; }
      if (n.nodeType !== 1) return;
      const s = getComputedStyle(n);
      if (s.display === 'none') return;
      if (s.display === 'inline' && isTextBlock(n)) { frag.push(n); return; }
      flush(); walk(n);
    });
    flush();
  };

  [...pg.children].forEach(walk);
  return R;
}
"""


def main():
    src = pathlib.Path(__file__).resolve().parent / 'adobe-gtm-mockups.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = b.new_context(viewport={'width': 1600, 'height': 900},
                           device_scale_factor=1).new_page()
        pg.goto(src.as_uri() + '?shot=1'); pg.wait_for_timeout(900)
        meta = pg.evaluate("()=>[...document.querySelectorAll('.page')]"
                           ".map(p=>({f:p.dataset.f,m:+p.dataset.m,d:p.dataset.d}))")
        recs = []
        for i, mm in enumerate(meta):
            pg.goto(src.as_uri() + '?shot=1#' + mm['f']); pg.reload(); pg.wait_for_timeout(500)
            act = pg.evaluate("()=>{const a=document.querySelector('.page.active');"
                              "return a?a.dataset.f:null}")
            assert act == mm['f'], f"expected {mm['f']}, page showed {act}"
            rs = pg.evaluate(JS)
            for r in rs:
                r['page'] = i
            recs += rs
            print(f"  {i+1:>2}. {mm['f']:<26} {len(rs):>4} records")
        b.close()

    pathlib.Path('/tmp/dom.json').write_text(json.dumps({'meta': meta, 'recs': recs}))
    from collections import Counter
    c = Counter(r['kind'] for r in recs)
    runs = sum(len(r.get('runs', [])) for r in recs if r['kind'] == 'text')
    partial = sum(1 for r in recs if r.get('partial'))
    print(f"\n{len(recs)} records {dict(c)} · {runs} text runs · {partial} mixed-content boxes")


if __name__ == '__main__':
    main()
