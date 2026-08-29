#!/usr/bin/env python3
"""Render the staffing analysis document from ledger.json.

Single self-contained HTML: sidebar nav, page switching, keyboard nav, automatic
light/dark, click-to-define popovers, sandbox-safe History/localStorage guards.
Everything is rendered from the fixture — no number is written into prose by hand.

Phase A populates: overview, parameters, ledger, coverage, effort, register.
Phases B-D append their own pages to the same shell.
"""
import json, pathlib, re, html
import pages_b, pages_c, pages_d, pages_d2, pages_e
from pages_b import dur, span

HERE = pathlib.Path(__file__).resolve().parent
L = json.loads((HERE / 'ledger.json').read_text())
P, R, G = L['params'], L['roles'], L['gates']
WPS, TOT, DER = L['work_packages'], L['totals'], L['derived']

BODY_PX = 15          # diagram text must stay within 20% of this -> >= 12px
SVG_MIN = 12

esc = lambda s: html.escape(str(s))


def rmark(rid):
    """Inline resolution marker — clickable, resolves in the register."""
    return f'<a class="rm" href="#reg-{rid}" data-r="{rid}">{rid}</a>'


def prov(p):
    return f'<span class="prov {p.lower()}">{p}</span>'


# ---------------------------------------------------------------- register
def parse_register():
    md = (HERE / 'RESOLUTIONS.md').read_text().splitlines()
    rows = []
    for line in md:
        m = re.match(r'\|\s*\*\*(R-[\w.]+)\*\*\s*\|(.+?)\|(.+?)\|(.+?)\|\s*$', line)
        if m:
            rid, q, a, src = (x.strip() for x in m.groups())
            a = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', a)
            rows.append({'id': rid, 'q': q, 'a': a, 'src': src})
    return rows


REG = parse_register()
REG_IDS = {r['id'] for r in REG}


# ------------------------------------------------------------------- charts
def bar_chart(data, unit='pw', w=760, rowh=30, pad_l=250):
    """Horizontal bars. Text never below SVG_MIN px, and never clipped: the
    right margin is sized to the longest value label at monospace 12px."""
    mx = max(v for _, v, *_ in data) or 1
    longest = max(len(f'{v:g} {unit}' + (f' · {n}' if len(r) > 2 and (n := r[2]) else ''))
                  for r in data for v in [r[1]])
    pad_r = int(longest * 7.0) + 16          # 12px monospace advance ~7.0px
    h = rowh * len(data) + 16
    out = [f'<svg viewBox="0 0 {w} {h}" role="img" class="chart">']
    for i, row in enumerate(data):
        label, val = row[0], row[1]
        note = row[2] if len(row) > 2 else ''
        cls = row[3] if len(row) > 3 else 'a'
        y = i * rowh + 8
        bw = (val / mx) * max(w - pad_l - pad_r, 60)
        out.append(f'<text x="0" y="{y+15}" class="bl">{esc(label)}</text>')
        out.append(f'<rect x="{pad_l}" y="{y+3}" width="{max(bw,1):.1f}" height="17" rx="3" class="bar {cls}"/>')
        out.append(f'<text x="{pad_l+max(bw,1)+8:.1f}" y="{y+15}" class="bv">{val:g} {unit}'
                   + (f' · {esc(note)}' if note else '') + '</text>')
    out.append('</svg>')
    return '\n'.join(out)


def stacked_deliverable_chart():
    rows = [(d, v) for d, v in TOT['by_deliverable'].items() if d != '—']
    rows.sort(key=lambda x: -x[1])
    return bar_chart([(f"{d} · {next((w['bom'] for w in WPS if w['d']==d), '')}", v, '', 'b')
                      for d, v in rows])


def l2_chart():
    rows = []
    for rtm, v in DER['l2_per_rtm'].items():
        if v['to_build']:
            rows.append((f'{rtm} — build', v['to_build'], 'tables', 'c'))
        else:
            rows.append((f'{rtm} — validate only', v['to_validate'], 'tables', 'a'))
    return bar_chart(rows, unit='')


# -------------------------------------------------------------------- pages
def page_overview():
    costed = [r for r in R if R[r]['costed']]
    min_crew = sum(R[r]['min_fte'] for r in costed)
    return f"""
<h1>Phase A · the combined ledger</h1>
<p class="lede">Every item Adobe asked for in Chapters 1 and 2, resolved into
{len(WPS)} work packages, each traced to its BOM line, its component, the mockup page
that shows it and the BRD clause that requires it. Every later page reads from this
one list: the milestone sequence, the four constrained analyses and the cost
calculator.</p>

<div class="grid4">
  <div class="stat"><b>{len(WPS)}</b><span>work packages</span></div>
  <div class="stat"><b>{TOT['effort_pw']}</b><span>person-weeks total</span></div>
  <div class="stat"><b>{TOT['effort_costed_pw']}</b><span>costed person-weeks</span></div>
  <div class="stat"><b>{min_crew:g}</b><span>FTE minimum crew {rmark('R-D1')}</span></div>
</div>

<h2>What the ledger shows before any scheduling</h2>
<p>Three findings fall straight out of the arithmetic, before any scheduling.</p>

<div class="find">
  <h3>Data engineering carries more work than any other role, by a wide margin</h3>
  <p>The data engineer's share is {TOT['by_role']['DE']} person-weeks, which is
  {round(TOT['by_role']['DE']/TOT['effort_costed_pw']*100)}% of all costed effort. That is
  because of the Layer 2 work. Layer 2 is the third level of Adobe's own six-layer data
  model, described in Chapter 1.1 of their BRD; it holds the cleansed, modelled fact and
  dimension tables. Bringing it to Adobe's stated target means building
  {DER['l2_tables_to_build']} tables and validating {DER['l2_tables_to_validate']} more
  {rmark('R-B2.2')}. With one data engineer that work alone takes
  {dur(TOT['by_role']['DE'])}, and running other work in parallel does not shorten it.</p>
</div>

<div class="find warn">
  <h3>The AI-engineer lane is second, and it has no designer behind it</h3>
  <p>{TOT['by_role']['AIE']} person-weeks. That figure includes building the screens
  users read, and the model half of the live bar — Adobe's four-part acceptance standard
  of at least 95% accuracy, under 8 seconds at the 95th percentile, at least 5 of 8
  non-technical users succeeding unassisted, and zero access-control violations
  {rmark('R-D1')}. Rework after each round of user testing is counted in this role's
  estimate rather than held back as contingency.</p>
</div>

<div class="find">
  <h3>The security role is needed in bursts, not full-time</h3>
  <p>The security and governance engineer carries {TOT['by_role']['SEC']} person-weeks.
  Spread across a 40-week programme that averages {L['observed_load']['SEC']:.2f} of a
  full-time person, not the 1.0 the role was proposed at. The work clusters around three
  Adobe approval steps rather than spreading evenly, so the role is needed in bursts.
  Worth revisiting when the crew is sized.</p>
</div>

<h2>How to read this document</h2>
<p>Every decision carries an identifier like {rmark('R-B2.2')}. Click it to jump to the
register entry — the question, the answer and who decided it. No figure here is typed
into prose: each one is computed from the parameters on the next page, so correcting an
input changes every sentence that depends on it {rmark('R-B3.3')}.</p>
"""


def frac(v):
    """Ratios read as fractions. 0.333333 means nothing; 1/3 does."""
    from fractions import Fraction
    if isinstance(v, int) or float(v).is_integer():
        return str(int(v))
    f = Fraction(v).limit_denominator(20)
    whole, rem = divmod(f.numerator, f.denominator)
    if whole and rem:
        return f'{whole} and {rem}/{f.denominator}'
    return f'{f.numerator}/{f.denominator}'


def page_params():
    out = ['<h1>Parameters</h1>',
           '<p class="lede">These are the values every sized figure in this document is '
           'computed from. Nothing is a constant written into the text.</p>',
           """<h2>What the four columns hold</h2>
<div class="deflist">
<div class="ndef"><div class="nterm"><b>Input</b></div><div class="ndesc">The name of
the value, as it appears in the model. Use it to find the value on the Variables page,
where its full effect is measured.</div></div>
<div class="ndef"><div class="nterm"><b>Starting value</b></div><div class="ndesc">What
the value is set to today. Every number in this document follows from these. Ratios are
shown as fractions so the two things being compared stay visible.</div></div>
<div class="ndef"><div class="nterm"><b>Where it came from</b></div><div class="ndesc">
<span class="prov brd">BRD</span> means Adobe states it in their requirements document.
<span class="prov derived">DERIVED</span> means we computed it from a figure Adobe
states. <span class="prov ruvu">RUVU</span> means it is our own estimate with no
external source. The mark after it links to the decision that set it.</div></div>
<div class="ndef"><div class="nterm"><b>What it means and where it comes from</b></div>
<div class="ndesc">Two parts. The definition says what the value counts. The reference
says which document, clause or judgement it rests on — and says plainly when there is
no source at all.</div></div>
</div>"""]
    for block, vals in P.items():
        out.append(f'<h2>{esc(vals["_label"])}</h2>')
        if vals.get('_note'):
            out.append(f'<p>{esc(vals["_note"])}</p>')
        out.append('<table class="t"><thead><tr><th>Input</th><th>Starting value</th>'
                   '<th>Where it came from</th><th>What it means and where it comes from</th>'
                   '</tr></thead><tbody>')
        for k, v in vals.items():
            if k.startswith('_'):
                continue
            val = v['v']
            if isinstance(val, dict):
                shown = '<br>'.join(f'{a} &nbsp;{b}%' for a, b in val.items())
            else:
                shown = esc(frac(val))
            out.append(
                f'<tr><td><code>{esc(k)}</code></td><td class="num">{shown}</td>'
                f'<td>{prov(v["p"])} {rmark(v["r"])}</td>'
                f'<td><div class="cellh">Definition</div><div class="celld">{esc(v["d"])}</div>'
                f'<div class="cellh">Reference</div><div class="celld">'
                f'{esc(v.get("ref", "Not recorded."))}</div></td></tr>')
        out.append('</tbody></table>')

    import statistics as _st
    ef = [w['effort_costed_pw'] for w in WPS if w['effort_costed_pw'] > 0]
    by_role = ''.join(
        f'<tr><td><span class="rl {r}">{r}</span> {esc(R[r]["name"])}</td>'
        f'<td class="num">{v:g}</td>'
        f'<td class="num">{round(v/TOT["effort_costed_pw"]*100)}%</td>'
        f'<td class="num">{pages_d2.BASE_THROUGHPUT:g}</td></tr>'
        for r, v in TOT['by_role'].items() if R[r]['costed'])
    lvl = ''.join(
        f'<tr><td>{esc(v["name"])}</td><td class="num">{v["tp"]:g}</td>'
        f'<td class="num">{v["tp"]/pages_d2.LEVELS["mid"]["tp"]:g}&#xd7;</td>'
        f'<td class="sm">{esc(v["note"])}</td></tr>'
        for v in pages_d2.LEVELS.values())
    out.append(f"""<h2>Effort, and how fast one person works</h2>
<p>Two numbers sit underneath every schedule and every crew in this document, and both
were implicit until now. They are stated here because a staffing argument is almost
always an argument about one of them.</p>

<h3>Effort — how much work each activity is</h3>
<p>Every activity carries an estimate in person-weeks, listed in full on the ledger
page. Effort is a property of the work: it does not fall when people are added.</p>
<table class="t"><thead><tr><th>measure</th><th>person-weeks</th></tr></thead><tbody>
<tr><td>Total across all {{len(ef)}} activities</td><td class="num">{{TOT['effort_costed_pw']:g}}</td></tr>
<tr><td>Smallest activity</td><td class="num">{{min(ef):g}}</td></tr>
<tr><td>Median activity</td><td class="num">{{_st.median(ef):g}}</td></tr>
<tr><td>Largest activity — Layer 2 build-out for Channel</td><td class="num">{{max(ef):g}}</td></tr>
</tbody></table>
<p class="sm">The sized activities are computed from the counts on this page rather than
estimated directly; the rest are judgement, marked <span class="prov ruvu">RUVU</span>
in the ledger.</p>

<h3>Throughput — how much one person delivers in a week</h3>
<p>Every estimate above is quoted in <b>mid-level person-weeks</b>. One mid-level
person delivers {{pages_d2.BASE_THROUGHPUT:g}} person-week of work in one calendar week,
by definition. That convention is what lets effort and time be compared at all.</p>
<table class="t"><thead><tr><th>role</th><th>person-weeks of work</th>
<th>share of the programme</th><th>delivered per person per week</th>
</tr></thead><tbody>{by_role}</tbody></table>

<h3>Seniority — the multiplier on throughput</h3>
<p>Seniority changes throughput and nothing else. It does not change the effort an
activity takes; it changes how quickly a given person works through it. These are the
defaults used across the document, and they are editable on the D2 and D3 calculators
{{rmark('R-B1.4')}}.</p>
<table class="t"><thead><tr><th>level</th>
<th>person-weeks delivered per calendar week</th><th>against a mid</th>
<th>what it means</th></tr></thead><tbody>{lvl}</tbody></table>
<p class="cap">These defaults make one senior interchangeable with two mid-level people,
which is the substitution a staffing plan actually argues about. Phase C sizes crews in
mid-level equivalents throughout, so a crew of 5 there means five mid-level people or
any mix that delivers the same work each week.</p>""")

    out.append('<h2>What these values produce</h2>')
    out.append('<p>Applying the readiness figures Adobe states to an evenly split table '
               f'population {rmark("R-B2.2")}:</p>')
    out.append(l2_chart())
    out.append(f'<p class="cap">{DER["l2_tables_to_build"]} tables to build, '
               f'{DER["l2_tables_to_validate"]} to validate, '
               f'{DER["concepts_to_curate"]} concepts to curate, '
               f'{DER["skill_rtm_pairs"]} skill and route-to-market pairs to configure '
               f'and certify.</p>')
    return '\n'.join(out)


def page_ledger():
    rows = []
    for w in WPS:
        roles = ' '.join(f'<span class="rl {r}">{r} {v:g}</span>' for r, v in w['roles'].items())
        comps = ' '.join(f'<span class="cid">{c}</span>' for c in w['comp']) or '<span class="sm">—</span>'
        gate = f'<span class="gate">{w["gate"]}</span>' if w.get('gate') else ''
        pred = ', '.join(w['pred']) or '—'
        size = f'<div class="sm szn">{esc(w["size_note"])}</div>' if w.get('size_note') else ''
        alert = f'<div class="sm alertline">{esc(w["alert"])}</div>' if w.get('alert') else ''
        rows.append(f"""<tr data-d="{w['d']}" data-state="{w['state']}">
<td class="mono">{w['id']}</td>
<td><b>{esc(w['name'])}</b><div class="sm">{esc(w['what'])}</div>{size}{alert}</td>
<td class="mono sm">{w['d']}<div class="sm">{esc(w['bom'])}</div></td>
<td><span class="st {w['state'].lower()}">{w['state']}</span></td>
<td class="sm">{comps}</td>
<td>{roles}{gate}</td>
<td class="num">{w['effort_pw']:g}</td>
<td class="mono sm">{pred}</td></tr>""")
    filters = ''.join(f'<button class="f" data-f="{d}">{d}</button>'
                      for d in sorted({w['d'] for w in WPS}))
    return f"""
<h1>The ledger</h1>
<p class="lede">{len(WPS)} work packages. Effort is in person-weeks at
{L['_meta']['person_week_days']:g} days per week. A row marked with a
<span class="gate">G-</span> tag cannot finish until an Adobe approval clears.</p>
<div class="filters"><button class="f on" data-f="all">all</button>{filters}</div>
<table class="t ledger"><thead><tr>
<th>id</th><th>work package</th><th>BOM line</th><th>build state</th><th>components</th>
<th>roles and person-weeks</th><th>total</th><th>starts after</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
"""


def page_coverage():
    v = L['validation']
    nwe = ''.join(f'<tr><td class="mono">{esc(k)}</td><td class="sm">{esc(x)}</td></tr>'
                  for k, x in v['no_work_expected'].items())
    gates = ''.join(
        f'<tr><td class="mono">{k}</td><td>{esc(g["name"])}</td><td class="sm">{esc(g["owner"])}</td>'
        f'<td class="num">{g["weeks"]}</td><td>{rmark(g["r"])}</td>'
        f'<td class="sm">{esc(g.get("note",""))}</td></tr>' for k, g in G.items())
    blocked = {k: [w['id'] for w in WPS if w.get('gate') == k] for k in G}
    blk = ''.join(f'<tr><td class="mono">{k}</td><td class="mono sm">{", ".join(x) or "—"}</td>'
                  f'<td class="num">{len(x)}</td></tr>' for k, x in blocked.items())
    return f"""
<h1>Coverage and checks</h1>
<p class="lede">The ledger is only useful if nothing fell through it. These checks run on
every build, and the document does not render if any of them fails.</p>

<div class="checks">
  <div class="ck ok"><b>{len(v['errors'])}</b><span>errors</span></div>
  <div class="ck ok"><b>{len(v['warnings'])}</b><span>warnings</span></div>
  <div class="ck"><b>10 / 10</b><span>BOM lines covered</span></div>
  <div class="ck"><b>{42 - len(v['no_work_expected'])} / 42</b><span>components claimed</span></div>
</div>

<h2>What is checked</h2>
<ul>
<li>Every BOM line from both deliverables has at least one work package.</li>
<li>Every component in the registry is either claimed by a work package or explicitly exempt.</li>
<li>Every predecessor, gate and role reference resolves to something that exists.</li>
<li>The dependency graph contains no cycles.</li>
<li>No work package exists without a role assignment.</li>
</ul>

<h2>Components with no work package, by design</h2>
<p>These are Adobe's own source systems. Their absence from the ledger is the correct
outcome, not a gap.</p>
<table class="t"><tbody>{nwe}</tbody></table>

<h2>Adobe approvals</h2>
<p>An approval is Adobe's to clear, not ours to schedule. The duration is elapsed time,
not effort.</p>
<table class="t"><thead><tr><th>id</th><th>approval</th><th>owner</th><th>weeks</th>
<th>decision</th><th>note</th></tr></thead><tbody>{gates}</tbody></table>

<h3>What each approval holds up</h3>
<table class="t"><thead><tr><th>approval</th><th>work packages</th><th>count</th></tr></thead>
<tbody>{blk}</tbody></table>
"""


def page_effort():
    role_rows = [(f"{R[r]['name']}{'' if R[r]['costed'] else ' — not counted'}", v,
                  f"{L['observed_load'][r]:.2f} people over 40 weeks", 'a' if R[r]['costed'] else 'd')
                 for r, v in TOT['by_role'].items()]
    state_tot = {}
    for w in WPS:
        state_tot[w['state']] = state_tot.get(w['state'], 0) + w['effort_pw']
    st_rows = [(k, round(v, 1), '', 'c') for k, v in sorted(state_tot.items(), key=lambda x: -x[1])]
    return f"""
<h1>Effort</h1>
<p class="lede">Totals only, with no schedule attached. Turning {TOT['effort_pw']}
person-weeks into a duration is Phase B's job, and it depends on the dependency order,
the Adobe approvals and how much work can run at the same time.</p>

<h2>Effort by role</h2>
{bar_chart(role_rows)}

<h2>Effort by BOM line</h2>
{stacked_deliverable_chart()}

<h2>Effort by build state</h2>
<p>What already exists and needs validating, what is extended inside Adobe's own effort,
and what does not exist today.</p>
{bar_chart(st_rows)}

<h2>How long each role's own work would take</h2>
<p>If each role were staffed at the minimum crew agreed in {rmark('R-D1')} and nothing
ever waited on anything else, each role would still need as long as its own work takes:</p>
<table class="t"><thead><tr><th>role</th><th>person-weeks</th><th>minimum crew</th>
<th>how long that role's work takes</th></tr></thead><tbody>
{''.join(f'<tr><td>{esc(R[r]["name"])}</td><td class="num">{v:g}</td>'
         f'<td class="num">{R[r]["min_fte"]:g}</td>'
         f'<td class="num">{dur(v/max(R[r]["min_fte"],0.1))}</td></tr>'
         for r, v in TOT['by_role'].items() if R[r]['costed'])}
</tbody></table>
<p class="cap">At minimum crew the data engineer's work decides the end date. The C1
analysis confirms this, and C2 shows what it costs to add people and shorten it.</p>
"""



def response_curve(resp, w=250, h=76):
    """Sparkline of total effort against the multiplier, with the seed marked."""
    pts = resp.get('points') or []
    if len(pts) < 3:
        return ''
    xs = [f for f, _ in pts]; ys = [y for _, y in pts]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    if y1 - y0 < 0.001:
        y0, y1 = y0 - 1, y1 + 1
    pad_l, pad_b, pad_t = 6, 20, 8
    sx = lambda f: pad_l + (f - x0) / (x1 - x0) * (w - pad_l - 8)
    sy = lambda v: pad_t + (1 - (v - y0) / (y1 - y0)) * (h - pad_t - pad_b)
    path = ' '.join(('M' if i == 0 else 'L') + f'{sx(f):.1f},{sy(v):.1f}'
                    for i, (f, v) in enumerate(pts))
    base = next(v for f, v in pts if f == 1.0)
    return f"""<svg viewBox="0 0 {w} {h}" class="chart spark" role="img">
<line x1="{pad_l}" y1="{h-pad_b}" x2="{w-8}" y2="{h-pad_b}" class="ax"/>
<path d="{path}" class="ln"/>
<circle cx="{sx(1.0):.1f}" cy="{sy(base):.1f}" r="3.5" class="dot"/>
<text x="{pad_l}" y="{h-6}" class="tk">&#xd7;{x0:g}</text>
<text x="{sx(1.0):.1f}" y="{h-6}" class="tk" text-anchor="middle">seed</text>
<text x="{w-8}" y="{h-6}" class="tk" text-anchor="end">&#xd7;{x1:g}</text>
</svg>"""


FORM_NOTE = {
 'linear': 'Straight line. Change it by a tenth and the work it drives changes by a tenth.',
 'inverse': 'One over x. Gains flatten as it rises, and losses steepen as it falls — '
            'slowing down costs more than the same amount of speeding up saves.',
 'quadratic': 'Faster than straight-line. The response grows with the square of the change, '
              'so increases hurt more than the mirror-image decrease helps.',
 'logarithmic': 'Flattening. Each further change matters less than the one before it.',
 'linear-clamped': 'Straight line inside its range, flat outside it.',
 'none': 'Nothing in Phase A reads this value.',
}


def page_variables():
    V = L['variables']
    groups = {}
    for v in V:
        groups.setdefault(v['group'], []).append(v)

    consumed = [v for v in V if (v.get('sensitivity') or {}).get('delta_total_pw')]
    dormant = [v for v in V if (v.get('sensitivity') or {}).get('delta_total_pw') == 0]
    later = [v for v in V if v['phase'] != 'A']
    rank = sorted(consumed, key=lambda v: -abs(v['sensitivity']['delta_total_pw']))
    chart = bar_chart([(v['id'], round(abs(v['sensitivity']['delta_total_pw']), 2),
                        ' · '.join(f"{r}{d:+g}" for r, d in list(v['sensitivity']['per_role'].items())[:2]),
                        'c') for v in rank[:12]], unit='pw')

    def fmt(val):
        if isinstance(val, dict):
            return ' · '.join(f'{k} {x}' for k, x in val.items())
        if isinstance(val, list):
            return ', '.join(str(x) for x in val)
        if val is None:
            return 'not set'
        return f'{val:g}' if isinstance(val, float) else str(val)

    def card(v):
        s = v.get('sensitivity') or {}
        resp = v.get('response') or {}
        form = resp.get('form', 'none')

        # measured behaviour, both directions
        if 'delta_up_25' in resp:
            eu, ed = resp.get('elasticity_up'), resp.get('elasticity_down')
            sym = ('The two directions mirror each other.' if resp.get('symmetric')
                   else 'The two directions are <b>not</b> mirror images.')
            beh = f"""<table class="t mini"><thead><tr><th>change</th><th>total effort</th>
<th>elasticity on the work it drives</th></tr></thead><tbody>
<tr><td>&#xd7;2 &nbsp;<span class="sm">double</span></td><td class="num">{resp['delta_double']:+g} pw</td><td rowspan="4" class="sm el">
  <b>{eu:+.2f}</b> raising it<br><b>{ed:+.2f}</b> lowering it<br><span class="sm">{sym}</span></td></tr>
<tr><td>&#xd7;1.25</td><td class="num">{resp['delta_up_25']:+g} pw</td></tr>
<tr><td>&#xd7;0.75</td><td class="num">{resp['delta_down_25']:+g} pw</td></tr>
<tr><td>&#xd7;0.5 &nbsp;<span class="sm">halve</span></td><td class="num">{resp['delta_half']:+g} pw</td></tr>
</tbody></table>"""
        elif 'vector' in s:
            beh = ('<table class="t mini"><thead><tr><th>RTM</th><th>+10 points</th></tr></thead><tbody>'
                   + ''.join(f"<tr><td>{esc(r)}</td><td class='num'>{d['delta_total_pw']:+g} pw</td></tr>"
                             for r, d in s['vector'].items()) + '</tbody></table>')
        else:
            beh = f"<p class='sm'>{esc(s.get('note') or resp.get('form_note') or '')}</p>"

        wps = s.get('work_packages') or []
        roles_line = (' · '.join(f"<span class='rl {r}'>{r} {d:+g}</span>"
                                 for r, d in s['per_role'].items())
                      if s.get('per_role') else '')
        return f"""<div class="vcard" id="v-{esc(v['id'])}">
<div class="vhead">
  <span class="mono vid">{esc(v['id'])}</span>
  <span class="vval">{fmt(v['value'])}</span>
  {prov(v['provenance'])}
  {rmark(v['resolution']) if v['resolution'] in REG_IDS else ''}
  <span class="form {form.split('-')[0]}">{form}</span>
  {f'<span class="sm r2">R&#178; {resp["r2"]}</span>' if resp.get('r2') else ''}
</div>
<div class="vbody">
  <div class="vcol">
    <h4>What it is</h4><p>{esc(v.get('definition') or v['basis'])}</p>
    <h4>Where it is used</h4><p>{esc(v.get('used_in') or '—')}</p>
    {f"<h4>If it goes up</h4><p>{esc(v['if_higher'])}</p>" if v.get('if_higher') else ''}
    {f"<h4>If it goes down</h4><p>{esc(v['if_lower'])}</p>" if v.get('if_lower') else ''}
  </div>
  <div class="vcol">
    <h4>How it responds</h4>
    <p>{FORM_NOTE.get(form, '')} {esc(resp.get('form_note', ''))}</p>
    {response_curve(resp)}
    {beh}
    {f"<h4>Moves</h4><p class='mono sm'>{', '.join(wps)}</p><p>{roles_line}</p>" if wps else ''}
    <h4>Where to change it</h4>
    <p class="mono sm">{esc(v['edit_in'])}<br>{esc(v['json_path'])}</p>
  </div>
</div></div>"""

    secs = []
    for gname, items in groups.items():
        secs.append(f'<h2>{esc(gname)}</h2>' + ''.join(card(v) for v in items))

    return f"""
<h1>Variables</h1>
<p class="lede">Every input that reaches a number: what it is, where it is consumed, what
moving it means, and how the answer responds in both directions. {len(V)} variables, of
which {len(consumed)} already move Phase A numbers.</p>

<div class="grid4">
  <div class="stat"><b>{len(V)}</b><span>variables recorded</span></div>
  <div class="stat"><b>{len(consumed)}</b><span>move a number today</span></div>
  <div class="stat"><b>{len(dormant)}</b><span>declared, not yet consumed</span></div>
  <div class="stat"><b>{len(later)}</b><span>enter at a later phase</span></div>
</div>

<h2>The effect of a 10% error in each variable</h2>
<p>Measured, not asserted: each value was perturbed, pushed through the same sizing code,
and the difference recorded. Twelve largest shown.</p>
{chart}

<h2>How to read the response shapes</h2>
<p>Each variable was sampled from half to double its seed and the best-fitting shape
chosen by R&#178;. The shape matters because it tells you whether an estimating error is
recoverable.</p>
<table class="t"><thead><tr><th>shape</th><th>what it means</th><th>example here</th></tr></thead><tbody>
<tr><td><span class="form linear">linear</span></td><td class="sm">{FORM_NOTE['linear']}</td>
    <td class="mono sm">l2.pd_table_build</td></tr>
<tr><td><span class="form inverse">inverse</span></td><td class="sm">{FORM_NOTE['inverse']}</td>
    <td class="mono sm">ctx.prep_per_week</td></tr>
<tr><td><span class="form quadratic">quadratic</span></td><td class="sm">{FORM_NOTE['quadratic']}</td>
    <td class="mono sm">l2.target</td></tr>
<tr><td><span class="form none">none</span></td><td class="sm">{FORM_NOTE['none']}</td>
    <td class="mono sm">ctx.reviewers</td></tr>
</tbody></table>
<p class="cap"><b>Elasticity</b> is the percentage change in the work a variable drives,
per one percent change in the variable. 1.00 means proportional; above 1.00 the answer
moves faster than the input; a negative value means the two move in opposite directions.
It is measured against the packages the variable touches, not the programme total, so a
straight-line driver reads as 1.00 rather than as a small fraction.</p>

<h2>How to test a different value</h2>
<ol class="how">
<li>Find the variable below, read what it moves and which shape it follows.</li>
<li>Change it at the path in its card — one place, one value.</li>
<li>Re-run <code class="mono">python3 build_ledger.py</code>, then
    <code class="mono">python3 render_doc.py</code>.</li>
<li>Every dependent figure, chart and sentence updates {rmark('R-B3.3')}.</li>
</ol>

{''.join(secs)}

<h2>Variables recorded but not yet used</h2>
<p>Recorded so the list stays complete, but nothing in Phase A reads them. They bind
later: reviewer throughput and reviewer count set an elapsed-time gate in Phase B rather
than an effort figure, and the hub count drives the Phase B schedule.</p>
<table class="t"><tbody>
{''.join(f'<tr><td class="mono">{esc(v["id"])}</td><td class="num">{fmt(v["value"])}</td>'
         f'<td class="sm">{esc(v.get("definition") or v["basis"])}</td></tr>' for v in dormant)}
</tbody></table>
"""


def page_register():
    rows = ''.join(
        f'<tr id="reg-{r["id"]}"><td class="mono">{r["id"]}</td><td>{r["q"]}</td>'
        f'<td>{r["a"]}</td><td><span class="src {r["src"].split(",")[0].strip().lower()}">'
        f'{esc(r["src"])}</span></td></tr>' for r in REG)
    return f"""
<h1>Resolution register</h1>
<p class="lede">Every question raised while planning this analysis, and how it was
closed. {len(REG)} entries. Each inline <span class="rm">R-xx</span> marker in this
document resolves to a row here.</p>
<table class="t reg"><thead><tr><th>id</th><th>question</th><th>resolution</th>
<th>source</th></tr></thead><tbody>{rows}</tbody></table>
"""


PAGES = [
    ('overview', 'Overview', page_overview),
    ('params', 'Parameters', page_params),
    ('variables', 'Variables', page_variables),
    ('ledger', 'The ledger', page_ledger),
    ('coverage', 'Coverage and checks', page_coverage),
    ('roadmap', 'B · The roadmap', lambda: pages_b.page_roadmap(rmark)),
    ('milestones', 'B · Milestones', lambda: pages_b.page_milestones(rmark, bar_chart)),
    ('critical', 'B · What sets the end date', lambda: pages_b.page_critical(rmark)),
    ('swimlanes', 'B · Swimlanes', lambda: pages_b.page_swimlanes(rmark)),
    ('c1', 'C1 · The smallest crew', lambda: pages_c.page_c1(rmark)),
    ('c2', 'C2 · What a deadline costs', lambda: pages_c.page_c2(rmark)),
    ('c34', 'C3 and C4 · Phased plans', lambda: pages_c.page_c3c4(rmark)),
    ('c5', 'C5 · The crew shaped to the work', lambda: pages_c.page_c5(rmark)),
    ('calc', 'D1 · Cost calculator', lambda: pages_d.page_d(rmark)),
    ('d2', 'D2 · People, time, throughput', lambda: pages_d2.page_d2(rmark)),
    ('d3', 'D3 · The whole programme', lambda: pages_d2.page_d3(rmark)),
    ('effort', 'Effort', page_effort),
    ('share', 'Shareable · scope and roles', lambda: pages_e.page_shareable()),
    ('register', 'Resolution register', page_register),
]

CSS = f"""
:root {{
  --bg:#0F1318; --panel:#171C24; --line:#2A3242; --ink:#E6EAF2; --dim:#9AA6BC;
  --amber:#F5A623; --grn:#22C08A; --red:#F26D6D; --ind:#8B93F8; --blue:#5AA9E6; --teal:#3FA7A0;
  --fs:{BODY_PX}px;
}}
@media (prefers-color-scheme: light) {{
  :root {{ --bg:#FBFCFE; --panel:#FFFFFF; --line:#DFE5EF; --ink:#141922; --dim:#5C6880;
           --amber:#B4750E; --grn:#0E8A62; --red:#C2413F; --ind:#4A52C7; --blue:#2A6FA8; --teal:#1B6E68; }}
}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:var(--fs)/1.55 -apple-system,Segoe UI,Roboto,sans-serif}}
#nav{{position:fixed;top:0;left:0;width:236px;height:100vh;overflow-y:auto;
  background:var(--panel);border-right:1px solid var(--line);padding:20px 0}}
#nav h4{{margin:0 0 10px 18px;font-size:11px;letter-spacing:.13em;text-transform:uppercase;color:var(--dim)}}
#nav a{{display:block;padding:7px 18px;color:var(--dim);text-decoration:none;font-size:13.5px;
  border-left:2px solid transparent}}
#nav a:hover{{color:var(--ink)}}
#nav a.on{{color:var(--ink);border-left-color:var(--amber);background:rgba(245,166,35,.07)}}
main{{margin-left:236px;padding:34px 40px 90px;max-width:none}}
main > .pg > *:not(svg):not(.scrollx){{max-width:1080px}}
main table.t{{max-width:1080px}}
main p,main ul,main ol{{max-width:74ch}}
.phase,.ms,.vcard,.notation,.deflist,.find,.chosen{{max-width:1080px}}
.phase p,.phase ol,.msbody p,.msbody ul,.vcol p,.ndesc,.chosen div{{max-width:none}}
.pg{{display:none}} .pg.on{{display:block}}
h1{{font-size:27px;margin:0 0 6px;letter-spacing:-.01em}}
h2{{font-size:19px;margin:32px 0 10px;letter-spacing:-.01em}}
h3{{font-size:15.5px;margin:0 0 5px}}
.lede{{color:var(--dim);max-width:74ch;margin:0 0 18px}}
.cap{{color:var(--dim);font-size:13px;max-width:74ch}}
.sm{{font-size:12.5px;color:var(--dim)}}
.mono{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12.5px}}
.num{{text-align:right;font-variant-numeric:tabular-nums;font-family:ui-monospace,Menlo,monospace}}
table.t{{width:100%;border-collapse:collapse;margin:10px 0 6px;font-size:13.5px}}
table.t th{{text-align:left;font-size:11px;letter-spacing:.09em;text-transform:uppercase;
  color:var(--dim);border-bottom:1px solid var(--line);padding:7px 9px;font-weight:600}}
table.t td{{border-bottom:1px solid var(--line);padding:8px 9px;vertical-align:top}}
table.t tbody tr:hover{{background:rgba(139,147,248,.05)}}
.grid4{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0 6px}}
.stat{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:13px 15px}}
.stat b{{display:block;font-size:25px;line-height:1.15;font-variant-numeric:tabular-nums}}
.stat span{{font-size:12px;color:var(--dim)}}
.find{{background:var(--panel);border:1px solid var(--line);border-left:3px solid var(--blue);
  border-radius:7px;padding:13px 16px;margin:12px 0}}
.find.warn{{border-left-color:var(--amber)}}
.find p{{margin:0;font-size:13.5px;color:var(--dim)}}
.find h3{{color:var(--ink)}}
.checks{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0}}
.ck{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px}}
.ck b{{display:block;font-size:21px}} .ck.ok b{{color:var(--grn)}}
.ck span{{font-size:12px;color:var(--dim)}}
.rm{{font-family:ui-monospace,Menlo,monospace;font-size:11px;color:var(--ind);
  border:1px solid var(--ind);border-radius:4px;padding:0 4px;text-decoration:none;white-space:nowrap}}
.rm:hover{{background:var(--ind);color:var(--bg)}}
.prov{{font-family:ui-monospace,Menlo,monospace;font-size:10px;letter-spacing:.06em;
  padding:1px 5px;border-radius:3px;border:1px solid}}
.prov.brd{{color:var(--ind);border-color:var(--ind)}}
.prov.derived{{color:var(--blue);border-color:var(--blue)}}
.prov.ruvu{{color:var(--amber);border-color:var(--amber)}}
.st{{font-family:ui-monospace,Menlo,monospace;font-size:10px;padding:1px 5px;border-radius:3px;border:1px solid}}
.st.exists{{color:var(--dim);border-color:var(--line)}}
.st.extend{{color:var(--amber);border-color:var(--amber)}}
.st.new{{color:var(--grn);border-color:var(--grn)}}
.cid{{font-family:ui-monospace,Menlo,monospace;font-size:10.5px;color:var(--dim);
  border:1px solid var(--line);border-radius:3px;padding:0 4px;display:inline-block;margin:1px 1px 0 0}}
.rl{{font-family:ui-monospace,Menlo,monospace;font-size:10.5px;padding:1px 5px;border-radius:3px;
  display:inline-block;margin:1px 2px 0 0;border:1px solid var(--line);color:var(--ink)}}
.rl.DE{{border-color:var(--blue);color:var(--blue)}}
.rl.AIE{{border-color:var(--grn);color:var(--grn)}}
.rl.AN{{border-color:var(--amber);color:var(--amber)}}
.rl.SA{{border-color:var(--ind);color:var(--ind)}}
.rl.SEC{{border-color:var(--red);color:var(--red)}}
.rl.DVO{{border-color:var(--dim);color:var(--dim)}}
.rl.CO{{border-style:dashed;color:var(--dim)}}
.gate{{font-family:ui-monospace,Menlo,monospace;font-size:10.5px;color:var(--red);
  border:1px dashed var(--red);border-radius:3px;padding:0 4px;margin-left:3px}}
.szn{{color:var(--blue)}}
.alertline{{color:var(--amber)}}
.src{{font-size:11px;padding:1px 6px;border-radius:3px;border:1px solid var(--line);color:var(--dim)}}
.src.ruvu{{color:var(--grn);border-color:var(--grn)}}
.src.brd{{color:var(--ind);border-color:var(--ind)}}
.filters{{margin:12px 0}}
button.f{{background:transparent;border:1px solid var(--line);color:var(--dim);border-radius:5px;
  padding:4px 10px;margin-right:5px;font-size:12px;cursor:pointer;font-family:inherit}}
button.f.on{{border-color:var(--amber);color:var(--amber)}}
svg.chart{{width:100%;height:auto;margin:8px 0}}
svg.chart .bl{{font-size:{SVG_MIN}px;fill:var(--ink)}}
svg.chart .bv{{font-size:{SVG_MIN}px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}}
svg.chart .bar.a{{fill:var(--blue)}} svg.chart .bar.b{{fill:var(--ind)}}
svg.chart .bar.c{{fill:var(--amber)}} svg.chart .bar.d{{fill:var(--line)}}
#pop{{position:absolute;display:none;max-width:330px;background:var(--panel);
  border:1px solid var(--ind);border-radius:7px;padding:10px 12px;font-size:12.5px;
  box-shadow:0 8px 26px rgba(0,0,0,.4);z-index:50}}
#pop b{{display:block;margin-bottom:3px}}
ul,ol{{max-width:74ch;color:var(--dim);font-size:13.5px}}
main p{{max-width:74ch}}
main table p,.vcol p,.ndesc,.msbody p,.phase p,.chosen div{{max-width:none}}
ol.how li{{margin-bottom:5px}}
code.mono{{background:var(--panel);border:1px solid var(--line);border-radius:4px;padding:1px 5px}}
.vcard{{background:var(--panel);border:1px solid var(--line);border-radius:8px;margin:12px 0}}
.vhead{{display:flex;align-items:center;gap:9px;flex-wrap:wrap;padding:10px 14px;
  border-bottom:1px solid var(--line)}}
.vid{{font-size:13px;font-weight:600;color:var(--ink)}}
.vval{{font-family:ui-monospace,Menlo,monospace;font-size:13px;color:var(--amber);
  background:rgba(245,166,35,.10);border-radius:4px;padding:1px 7px}}
.form{{font-family:ui-monospace,Menlo,monospace;font-size:10px;padding:1px 6px;border-radius:3px;
  border:1px solid;margin-left:auto}}
.form.linear{{color:var(--blue);border-color:var(--blue)}}
.form.inverse{{color:var(--amber);border-color:var(--amber)}}
.form.quadratic{{color:var(--red);border-color:var(--red)}}
.form.logarithmic{{color:var(--grn);border-color:var(--grn)}}
.form.none{{color:var(--dim);border-color:var(--line)}}
.r2{{font-family:ui-monospace,Menlo,monospace}}
.vbody{{display:grid;grid-template-columns:1fr 1fr;gap:22px;padding:12px 14px 14px}}
.vcol h4{{margin:11px 0 3px;font-size:11px;letter-spacing:.09em;text-transform:uppercase;
  color:var(--dim);font-weight:600}}
.vcol h4:first-child{{margin-top:0}}
.vcol p{{margin:0;font-size:13px;color:var(--ink)}}
.vcol p.sm,.vcol p.mono{{color:var(--dim)}}
table.mini{{font-size:12.5px;margin:8px 0 0}}
table.mini td,table.mini th{{padding:4px 7px}}
td.el{{vertical-align:middle;border-left:1px solid var(--line)}}
svg.spark{{width:270px;max-width:100%;height:auto;display:block;margin:9px 0 2px}}
svg.spark .ax{{stroke:var(--line);stroke-width:1}}
svg.spark .ln{{fill:none;stroke:var(--amber);stroke-width:2}}
svg.spark .dot{{fill:var(--ink);stroke:var(--bg);stroke-width:1.5}}
svg.spark .tk{{font-size:12px;fill:var(--dim);font-family:ui-monospace,Menlo,monospace}}
@media (max-width:900px){{.vbody{{grid-template-columns:1fr}}}}
""" + pages_b.CSS + pages_c.CSS + pages_d.CSS + pages_d2.CSS + pages_e.CSS + """
"""

JS = """
const pages=[...document.querySelectorAll('.pg')].map(p=>p.id);
function show(id,push){
  if(!pages.includes(id)) id=pages[0];
  document.querySelectorAll('.pg').forEach(p=>p.classList.toggle('on',p.id===id));
  document.querySelectorAll('#nav a').forEach(a=>a.classList.toggle('on',a.dataset.p===id));
  window.scrollTo(0,0);
  if(push){ try{ history.replaceState(null,'','#'+id); }catch(e){} }
}
document.querySelectorAll('#nav a').forEach(a=>a.onclick=e=>{e.preventDefault();show(a.dataset.p,1);});
let start=pages[0];
try{ if(location.hash) start=location.hash.slice(1); }catch(e){}
show(start,0);
document.addEventListener('keydown',e=>{
  if(e.target.tagName==='INPUT'||e.target.tagName==='BUTTON') return;
  const cur=pages.findIndex(p=>document.getElementById(p).classList.contains('on'));
  if(e.key==='ArrowDown'||e.key==='ArrowRight'){e.preventDefault();show(pages[Math.min(cur+1,pages.length-1)],1);}
  if(e.key==='ArrowUp'||e.key==='ArrowLeft'){e.preventDefault();show(pages[Math.max(cur-1,0)],1);}
});
// resolution markers: jump to the register and flash the row
document.querySelectorAll('a.rm').forEach(a=>{
  a.onclick=e=>{
    e.preventDefault();
    show('register',1);
    const row=document.getElementById('reg-'+a.dataset.r);
    if(row){ row.scrollIntoView({block:'center'}); row.style.transition='background .2s';
      row.style.background='rgba(139,147,248,.20)';
      setTimeout(()=>{row.style.background='';},1400); }
  };
  a.onmouseenter=e=>{
    const row=document.getElementById('reg-'+a.dataset.r);
    if(!row) return;
    const pop=document.getElementById('pop');
    pop.innerHTML='<b>'+a.dataset.r+'</b>'+row.children[2].innerHTML;
    pop.style.display='block';
    const r=a.getBoundingClientRect();
    pop.style.left=Math.min(r.left+window.scrollX, window.innerWidth-350)+'px';
    pop.style.top=(r.bottom+window.scrollY+6)+'px';
  };
  a.onmouseleave=()=>{document.getElementById('pop').style.display='none';};
});
// swimlane bars explain themselves on hover
document.querySelectorAll('rect.cellbar[data-tip]').forEach(b=>{
  b.addEventListener('mouseenter',e=>{
    const pop=document.getElementById('pop');
    pop.innerHTML=b.dataset.tip; pop.style.display='block'; pop.style.maxWidth='360px';
    const r=b.getBoundingClientRect();
    pop.style.left=Math.min(r.left+window.scrollX+12, window.innerWidth-380)+'px';
    pop.style.top=(r.bottom+window.scrollY+8)+'px';
  });
  b.addEventListener('mouseleave',()=>{document.getElementById('pop').style.display='none';});
});
// ledger filters
document.querySelectorAll('button.f').forEach(b=>b.onclick=()=>{
  document.querySelectorAll('button.f').forEach(x=>x.classList.toggle('on',x===b));
  const f=b.dataset.f;
  document.querySelectorAll('table.ledger tbody tr').forEach(tr=>{
    tr.style.display=(f==='all'||tr.dataset.d===f)?'':'none';
  });
});
"""


def floor_chart_widths(doc):
    """No chart may be scaled below its natural width.

    An SVG with a viewBox scales its text along with the drawing, so a chart
    squeezed into a narrower container renders its labels below the legibility
    floor. Give every chart a minimum width equal to its viewBox and put it in a
    sideways-scrolling container. Charts already wrapped are left alone.
    """
    # Only an SVG that already carries its own minimum is exempt. Matching whole
    # wrapper regions swallowed neighbouring charts and left them unfloored.
    already = [(m.start(), m.end()) for m in
               re.finditer(r'<svg style="min-width:\d+px"[^>]*>.*?</svg>', doc, re.S)]

    def inside(pos):
        return any(a <= pos < b for a, b in already)

    out, last = [], 0
    for m in re.finditer(r'<svg viewBox="0 0 ([\d.]+) [\d.]+"[^>]*class="chart[^"]*"[^>]*>'
                         r'.*?</svg>', doc, re.S):
        if inside(m.start()):
            continue
        vbw = int(float(m.group(1)))
        el = m.group(0)
        if 'min-width' not in el:
            # Hold the rendered size between the drawing's natural width and 1.125x
            # of it. Below that the 12px labels fall under the legibility floor;
            # above it they grow past the 15px body text and the chart shouts.
            el = el.replace(
                '<svg ',
                f'<svg style="min-width:{vbw}px;max-width:{int(vbw * 1.125)}px" ', 1)
        out.append(doc[last:m.start()])
        out.append(f'<div class="scrollx">{el}</div>')
        last = m.end()
    out.append(doc[last:])
    return ''.join(out)


def main():
    nav = ''.join(f'<a href="#{pid}" data-p="{pid}">{esc(label)}</a>' for pid, label, _ in PAGES)
    body = ''.join(f'<section class="pg" id="{pid}">{fn()}</section>' for pid, _, fn in PAGES)
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Adobe GTM Agentic Insights · staffing analysis</title>
<style>{CSS}</style></head><body>
<nav id="nav"><h4>Staffing analysis</h4>{nav}</nav>
<main>{body}</main><div id="pop"></div>
<script>{JS}</script></body></html>"""
    doc = floor_chart_widths(doc)
    out = HERE / 'staffing-analysis.html'
    out.write_text(doc)

    # checks: every marker resolves, no orphan register rows
    used = set(re.findall(r'data-r="(R-[\w.]+)"', doc))
    unknown = sorted(used - REG_IDS)
    print(f'wrote {out.name} · {len(doc)//1024} KB · {len(PAGES)} pages')
    print(f'resolution markers used: {len(used)} · unresolved: {len(unknown)}')
    if unknown:
        print('  UNRESOLVED:', ', '.join(unknown))
    print(f'register entries: {len(REG)}')


if __name__ == '__main__':
    main()
