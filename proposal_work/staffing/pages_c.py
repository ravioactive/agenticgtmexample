#!/usr/bin/env python3
"""Phase C pages: the smallest crew, the cost of a deadline, and two phased plans.

Same page order as everywhere else: say what the question is, define the terms,
list the result, then show the picture, then draw the conclusion.
"""
import json, pathlib, html

from pages_b import dur, span, notation, legend, fixed_width, esc, MS_COLOUR

HERE = pathlib.Path(__file__).resolve().parent
C = json.loads((HERE / 'scenarios.json').read_text())
L = json.loads((HERE / 'ledger.json').read_text())
S = json.loads((HERE / 'schedule.json').read_text())
WPS = {w['id']: w for w in L['work_packages']}
ROLES = L['roles']
MS = {m['id']: m for m in S['milestones']}
FLOOR = S['floor_weeks']


def crew_line(crew):
    return ' · '.join(f'<span class="rl {r}">{r} {v:g}</span>' for r, v in crew.items())


def util_chart(run, w=760):
    """How much of each role's paid time is actually used."""
    rows = [(ROLES[r]['name'], run['utilisation'][r], run['used_pw'][r], run['idle_pw'][r])
            for r in ROLES if r in run['utilisation']]
    rows.sort(key=lambda x: -x[1])
    rowh, pad_l, pad_r = 30, 250, 210
    h = rowh * len(rows) + 16
    out = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">']
    for i, (name, pct, used, idle) in enumerate(rows):
        y = i * rowh + 8
        full = w - pad_l - pad_r
        bw = pct / 100 * full
        out.append(f'<text x="0" y="{y+15}" class="bl">{esc(name)}</text>')
        out.append(f'<rect x="{pad_l}" y="{y+3}" width="{full}" height="17" rx="3" class="bar d"/>')
        out.append(f'<rect x="{pad_l}" y="{y+3}" width="{max(bw,1):.1f}" height="17" rx="3" '
                   f'class="bar {"c" if pct > 85 else "a"}"/>')
        out.append(f'<text x="{pad_l+full+8}" y="{y+15}" class="bv">{pct:g}% busy · '
                   f'{idle:g} pw idle</text>')
    out.append('</svg>')
    return out and '\n'.join(out)


def deadline_chart(w=760):
    """Crew needed against the deadline it buys."""
    pts = [(r['target'], r['crew_fte']) for r in C['c2'] if r['feasible']]
    bad = [r['target'] for r in C['c2'] if not r['feasible']]
    h, x0, y0 = 268, 56, 22
    plot_h, plot_w = h - y0 - 64, w - x0 - 16
    xs = [t for t, _ in pts] + bad
    lo, hi = min(xs) - 2, max(xs) + 2
    mx = max(v for _, v in pts) * 1.15
    sx = lambda t: x0 + (t - lo) / (hi - lo) * plot_w
    sy = lambda v: y0 + plot_h - v / mx * plot_h
    out = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">']
    for lvl in range(0, int(mx) + 1, 5):
        yy = sy(lvl)
        out.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{w-16}" y2="{yy:.1f}" class="grid"/>')
        out.append(f'<text x="{x0-8}" y="{yy+4:.1f}" class="tick" text-anchor="end">{lvl}</text>')
    fx = sx(C['_meta']['practical_floor_weeks'])
    out.append(f'<rect x="{x0}" y="{y0}" width="{max(fx-x0,0):.1f}" height="{plot_h}" class="nogo"/>')
    out.append(f'<line x1="{fx:.1f}" y1="{y0}" x2="{fx:.1f}" y2="{y0+plot_h}" class="floorline"/>')
    # below the plot, clear of the data labels that sit above each point
    out.append(f'<text x="{fx+7:.1f}" y="{y0+plot_h+36:.1f}" class="tick">no crew '
               f'finishes to the left of this line</text>')
    path = ' '.join(('M' if i == 0 else 'L') + f'{sx(t):.1f},{sy(v):.1f}'
                    for i, (t, v) in enumerate(sorted(pts)))
    out.append(f'<path d="{path}" class="ln"/>')
    for t, v in pts:
        out.append(f'<circle cx="{sx(t):.1f}" cy="{sy(v):.1f}" r="4.5" class="dot"/>')
        out.append(f'<text x="{sx(t):.1f}" y="{sy(v)-11:.1f}" class="tick" '
                   f'text-anchor="middle">{v:g} people</text>')
        out.append(f'<text x="{sx(t):.1f}" y="{y0+plot_h+18:.1f}" class="tick" '
                   f'text-anchor="middle">{t} wks</text>')
    for t in bad:
        out.append(f'<text x="{sx(t):.1f}" y="{y0+plot_h+18:.1f}" class="tickbad" '
                   f'text-anchor="middle">{t} wks</text>')
    out.append(f'<text x="{x0}" y="{h-8}" class="tick">deadline · vertical axis is '
               f'people working at once</text>')
    out.append('</svg>')
    return '\n'.join(out)


def phase_bars(phases, key_from, key_to, w=760):
    """Four phases on one timeline, sized by the weeks each one takes."""
    end = max(p[key_to] for p in phases)
    h, x0, rowh = len(phases) * 44 + 46, 120, 44
    lab_w = max(len('+'.join(p['milestones']) + ' · ' +
                    dur(p[key_to] - p[key_from])) for p in phases) * 7 + 20
    plot_w = w - x0 - lab_w
    out = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">']
    for wk in range(0, int(end) + 1, max(2, int(end // 10))):
        gx = x0 + wk / end * plot_w
        out.append(f'<line x1="{gx:.1f}" y1="26" x2="{gx:.1f}" y2="{h-28}" class="grid"/>')
        out.append(f'<text x="{gx:.1f}" y="20" class="tick" text-anchor="middle">{wk}</text>')
    for i, p in enumerate(phases):
        y = 30 + i * rowh
        bx = x0 + p[key_from] / end * plot_w
        bw = max((p[key_to] - p[key_from]) / end * plot_w, 3)
        out.append(f'<text x="0" y="{y+16}" class="bl">phase {p["phase"]} · {p["fte"]} people</text>')
        out.append(f'<rect x="{bx:.1f}" y="{y+2}" width="{bw:.1f}" height="20" rx="3" '
                   f'class="bar {MS_COLOUR[p["milestones"][0]]}"/>')
        out.append(f'<text x="{bx+bw+8:.1f}" y="{y+16}" class="bv">'
                   f'{"+".join(p["milestones"])} · {dur(p[key_to]-p[key_from])}</text>')
    out.append(f'<text x="{x0}" y="{h-8}" class="tick">weeks from the start</text>')
    out.append('</svg>')
    return '\n'.join(out)


# --------------------------------------------------------------------- pages
def page_c1(rmark):
    r = C['c1']
    ms = ''.join(
        f'<tr><td class="mono">{m}</td><td>{esc(MS[m]["name"])}</td>'
        f'<td class="num">{dur(v) if v else "not reached"}</td>'
        f'<td class="num">{dur(MS[m]["finish"])}</td></tr>'
        for m, v in sorted(r['milestone_done'].items()))
    return f"""
<h1>Phase C1 · the smallest crew that can do the work</h1>
<p class="lede">One person in each role that needs one, and no deadline. This answers
the first question a client asks: what is the least we can staff this with, and what
does that cost in time?</p>

{notation('pw', 'ms', 'wp')}

<h2>The crew</h2>
<p>{crew_line(C['min_crew'])} — {sum(C['min_crew'].values()):g} people in total
{rmark('R-D1')}. The architect and the platform engineer are half-time because their
work does not fill a week; the rest are full-time.</p>

<h2>The answer</h2>
<div class="grid4">
  <div class="stat"><b>{dur(r['weeks'])}</b><span>to finish everything</span></div>
  <div class="stat"><b>{r['crew_fte']:g}</b><span>people</span></div>
  <div class="stat"><b>{r['completed_pw']:g}</b><span>person-weeks delivered</span></div>
  <div class="stat"><b>{round(r['weeks']/FLOOR, 1)}&#xd7;</b><span>the unconstrained floor</span></div>
</div>
<p>That is {dur(r['weeks'])}, against {dur(FLOOR)} if people were never the limit. The
difference is not waste. It is what happens when {r['crew_fte']:g} people work through
{r['total_pw']:g} person-weeks of work.</p>

<h2>How much of the crew's time is actually used</h2>
<p>Paid time is not worked time. A role with nothing ready to work on still costs money.</p>
{util_chart(r)}
{legend([('c', 'busy more than 85% of the run — this role sets the pace'),
         ('a', 'has spare capacity'), ('d', 'the rest of the paid time, unused')],
        'What the bars show')}

<div class="find warn">
<h3>The crew is the wrong shape for this work</h3>
<p>The data engineer is busy {r['utilisation']['DE']:g}% of the run. The security engineer is
busy {r['utilisation']['SEC']:g}% and idle for {r['idle_pw']['SEC']:g} person-weeks — most of a
year of paid time with nothing to do, because that role's work clusters around three
Adobe approvals rather than spreading out. At this crew size the honest answer is to
buy the security role in bursts rather than hold it for the whole run.</p>
</div>

<div class="find">
<h3>What actually holds this run back</h3>
<p>{esc(r['binding'])}</p>
</div>

<h2>When each milestone is reached</h2>
<table class="t"><thead><tr><th>milestone</th><th>name</th>
<th>reached at this crew</th><th>reached with unlimited people</th>
</tr></thead><tbody>{ms}</tbody></table>
<p class="cap">Work with slack is scheduled last, so a milestone made of low-priority
activities finishes later here than its position in the roadmap suggests
{rmark('R-D3')}.</p>
"""


def page_c2(rmark):
    rows = ''
    for r in C['c2']:
        if not r['feasible']:
            rows += (f'<tr class="bad"><td class="num">{r["target"]} weeks</td>'
                     f'<td colspan="3">Not reachable at any crew size. {esc(r["why"])}</td></tr>')
        else:
            rows += (f'<tr><td class="num">{r["target"]} weeks</td>'
                     f'<td class="num">{r["crew_fte"]:g} people</td>'
                     f'<td>{crew_line(r["crew"])}</td>'
                     f'<td class="sm">{esc(r["binding"][:96])}…</td></tr>')
    feas = [r for r in C['c2'] if r['feasible']]
    return f"""
<h1>Phase C2 · what each deadline costs</h1>
<p class="lede">The opposite question. Fix the finish date, let the crew be whatever it
needs to be, and read off the price in people.</p>

{notation('pw', 'ms')}

<h2>Two floors, and the difference between them</h2>
<div class="deflist">
<div class="ndef"><div class="nterm"><b>{dur(FLOOR)}</b> — the dependency floor</div>
<div class="ndesc">What Phase B measured. The longest chain of work that must happen in
order, with coordination assumed to be free.</div></div>
<div class="ndef"><div class="nterm"><b>{dur(C['_meta']['practical_floor_weeks'])}</b> —
the practical floor</div>
<div class="ndesc">The same chain once coordination is charged for: {esc(C['_meta']['coordination'])}.
This is the real limit. Below it, no amount of money buys a faster programme, because
the extra people spend their time talking to each other.</div></div>
</div>

<h2>What each deadline demands</h2>
<table class="t"><thead><tr><th>deadline</th><th>crew needed</th><th>by role</th>
<th>what limits it</th></tr></thead><tbody>{rows}</tbody></table>

{deadline_chart()}
{legend([('nogo', 'no crew finishes inside this range')], 'The shaded band')}

<div class="find warn">
<h3>Ten weeks of deadline is worth twelve people</h3>
<p>Moving the finish from {feas[-1]['target']} weeks to {feas[0]['target']} weeks costs
{feas[0]['crew_fte'] - feas[-1]['crew_fte']:.1f} extra people —
{feas[0]['crew_fte']:g} instead of {feas[-1]['crew_fte']:g}. The work does not shrink;
{L['totals']['effort_costed_pw']:g} person-weeks still have to happen. Compressing only
changes how many people are standing idle between their dependencies, which is why the
crew nearly doubles for a saving of ten weeks.</p>
</div>

<div class="find">
<h3>A deadline under {dur(C['_meta']['practical_floor_weeks'])} cannot be bought</h3>
<p>The 16-week and 20-week options are not expensive; they are impossible. If a date
inside that range is required, the only levers are the ones inside the Layer 2 work
{rmark('R-B2.2')} or a smaller first release — not a bigger team.</p>
</div>
"""


def page_c3c4(rmark):
    c3, c3r = C['c3'], C['c3_run']
    c4, c4r = C['c4_phases'], C['c4']
    rows3 = ''.join(
        f'<tr><td class="num">{p["phase"]}</td><td class="num">{p["fte"]} people</td>'
        f'<td class="mono sm">{"+".join(p["milestones"])}</td>'
        f'<td class="num">{dur(p["ends_week"] - p["starts_week"])}</td>'
        f'<td class="num">{dur(p["ends_week"])}</td>'
        f'<td class="num">{len(p["activities"])}</td>'
        f'<td class="num">{p["effort_pw"]:g}</td></tr>' for p in c3)
    rows4 = ''.join(
        f'<tr><td class="num">{p["phase"]}</td><td class="num">{p["fte"]} people</td>'
        f'<td class="num">{dur(p["weeks"])}</td>'
        f'<td class="mono sm">{"+".join(p["milestones"])}</td>'
        f'<td class="num">{len(p["completed"])} of {len(p["in_scope"])}</td>'
        f'<td class="num">{p["completed_pw"]:g} of {p["scope_pw"]:g}</td>'
        f'<td class="num">{len(p["unfinished_in_scope"])}</td></tr>' for p in c4)
    pct = round(c4r['completed_pw'] / c4r['total_pw'] * 100)
    return f"""
<h1>Phase C3 and C4 · two phased plans</h1>
<p class="lede">Both plans use the same four crew sizes,
{' → '.join(str(x) for x in C['c3_envelopes'])} people, and the same grouping of
milestones into phases. They differ in what decides when a phase ends. In C3 a phase
ends when its work is finished. In C4 it ends when its weeks run out.</p>

{notation('ms', 'wp', 'pw')}

<h2>What foundations-first means here</h2>
<p>The team does not start work whose foundation is unbuilt, even when people are free
and a later activity is technically ready. That discipline is the point of phasing, and
it has a price, measured below.</p>

<h2>C3 · each phase runs until its work is done</h2>
<table class="t"><thead><tr><th>phase</th><th>crew</th><th>milestones</th>
<th>how long it takes</th><th>finishes at</th><th>activities</th><th>person-weeks</th>
</tr></thead><tbody>{rows3}</tbody></table>
{phase_bars(c3, 'starts_week', 'ends_week')}

<div class="find warn">
<h3>Strict phasing costs {dur(c3r['weeks'] - C['c1']['weeks'])} against the same total work</h3>
<p>C3 finishes at {dur(c3r['weeks'])}. C1, with a smaller crew and no phase discipline,
finishes at {dur(C['c1']['weeks'])}. The larger crew is slower because it is not allowed
to pull work forward: while phase one runs, the people who would otherwise start the
evaluation harness or the connectors have nothing in scope to do. Phasing buys a clean
sequence and pays for it in idle time.</p>
</div>

<h2>C4 · each phase gets a fixed number of weeks</h2>
<p>Same crews, same scope, but the clock moves the team on whether the work is finished
or not. The question is what is actually done when
{dur(sum(C['c4_windows']))} have passed.</p>
<table class="t"><thead><tr><th>phase</th><th>crew</th><th>window</th><th>milestones</th>
<th>activities finished</th><th>person-weeks delivered</th><th>carried over</th>
</tr></thead><tbody>{rows4}</tbody></table>
{phase_bars(c4, 'from_week', 'to_week')}

<div class="grid4">
  <div class="stat"><b>{len(c4r['finished'])} of {len(WPS)}</b><span>activities finished</span></div>
  <div class="stat"><b>{pct}%</b><span>of the work delivered</span></div>
  <div class="stat"><b>{c4r['completed_pw']:g}</b><span>person-weeks done</span></div>
  <div class="stat"><b>{c4r['total_pw'] - c4r['completed_pw']:.0f}</b><span>person-weeks left</span></div>
</div>

<div class="find warn">
<h3>A {dur(sum(C['c4_windows']))} programme at these crew sizes delivers about {pct}% of the work</h3>
<p>The first window is the worst offender: {c4[0]['fte']} people for
{dur(c4[0]['weeks'])} produce {c4[0]['completed_pw']:g} person-weeks of finished work,
because Adobe's access provisioning takes two weeks {rmark('R-S4.1')} and almost nothing
is ready to start behind it. Most of that crew is paid to wait.</p>
<p>If a fixed {dur(sum(C['c4_windows']))} is the real constraint, the honest response is
to cut scope to what fits rather than to staff for a plan that finishes a quarter of it.
Phase D prices both.</p>
</div>
"""


def shape_chart(w=760):
    """Shaped crew against uniform crew, at each finish date."""
    rows = C['c5']
    rowh, pad_l = 34, 250
    h = rowh * len(rows) + 30
    mx = max(r['uniform_fte'] for r in rows) * 1.02
    full = w - pad_l - 210
    out = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">']
    for i, r in enumerate(rows):
        y = i * rowh + 10
        uw = r['uniform_fte'] / mx * full
        sw = r['crew_fte'] / mx * full
        out.append(f'<text x="0" y="{y+15}" class="bl">finish in {dur(r["target"])}</text>')
        out.append(f'<rect x="{pad_l}" y="{y+2}" width="{uw:.1f}" height="9" rx="2" class="bar d"/>')
        out.append(f'<rect x="{pad_l}" y="{y+13}" width="{sw:.1f}" height="9" rx="2" class="bar c"/>')
        out.append(f'<text x="{pad_l+max(uw,sw)+8:.1f}" y="{y+16}" class="bv">'
                   f'{r["crew_fte"]:g} shaped vs {r["uniform_fte"]:g} uniform</text>')
    out.append(f'<text x="0" y="{h-6}" class="tick">upper bar: one factor for every role · '
               f'lower bar: each role sized to its own work</text>')
    out.append('</svg>')
    return '\n'.join(out)


def page_c5(rmark):
    rows = C['c5']
    pick = rows[1] if len(rows) > 1 else rows[0]
    tbl = ''.join(
        f'<tr><td class="num">{dur(r["target"])}</td>'
        f'<td class="num">{r["crew_fte"]:g} people</td>'
        f'<td class="num">{r["uniform_fte"]:g} people</td>'
        f'<td class="num">{r["saving_fte"]:g} fewer</td>'
        f'<td>{crew_line(r["crew"])}</td></tr>' for r in rows)
    util = ''.join(
        f'<tr><td>{esc(ROLES[k]["name"])}</td>'
        f'<td class="num">{L["totals"]["by_role"][k]:g}</td>'
        f'<td class="num">{v:g}</td>'
        f'<td class="num">{pick["utilisation"][k]:g}%</td>'
        f'<td class="num">{pick["idle_pw"][k]:g}</td></tr>'
        for k, v in pick['crew'].items())
    c1 = C['c1']
    return f"""
<h1>Phase C5 · the crew shaped to the work</h1>
<p class="lede">C1 fixes the shape of the team and asks how long it takes. C2 scales
that same shape up and down as one block. Neither asks the question a delivery lead
actually asks: given a finish date, how many of <em>each</em> role are needed so that
nobody sits idle waiting for someone else?</p>

{notation('pw', 'ms')}

<h2>How the crew is chosen</h2>
<p>Each role starts at its own workload spread across the target date. The search then
repeats two moves: add a fifth of a person to whichever role is saturated, and take a
fifth away from whichever role has the most idle time. Any change that still meets the
date is kept. What remains is the smallest crew that holds the date.</p>

<h2>What shaping saves</h2>
<table class="t"><thead><tr><th>finish date</th><th>shaped crew</th>
<th>one factor for all roles</th><th>difference</th><th>by role</th>
</tr></thead><tbody>{tbl}</tbody></table>
{shape_chart()}
{legend([('c', 'each role sized to its own work'), ('d', 'one factor applied to every role')],
        'The two bars')}

<div class="find">
<h3>Shaping saves between one and three people at every date</h3>
<p>The saving comes from the roles whose work does not scale with the programme. The
architect and the platform engineer carry fixed advisory and deployment work, so
doubling everyone else does nothing for them except add cost. Sizing each role
separately removes that waste without moving the date.</p>
</div>

<h2>A worked example at {dur(pick['target'])}</h2>
<table class="t"><thead><tr><th>role</th><th>person-weeks of work</th>
<th>people in the shaped crew</th><th>how busy they are</th><th>idle person-weeks</th>
</tr></thead><tbody>{util}</tbody></table>
{util_chart(pick)}
{legend([('c', 'busy more than 85% of the run — this role sets the pace'),
         ('a', 'has spare capacity'), ('d', 'the rest of the paid time, unused')],
        'What the bars show')}

<div class="find warn">
<h3>Utilisation settles near {round(sum(pick['utilisation'].values())/len(pick['utilisation']))}%, and that is the honest ceiling</h3>
<p>No crew reaches full utilisation on this programme. Work arrives in bursts behind
Adobe's approvals and behind each other, so some waiting is structural rather than
wasteful. The shaped crew removes the waiting that comes from the wrong mix of people;
it cannot remove the waiting that comes from the dependency order.</p>
</div>

<div class="find">
<h3>What still limits this run</h3>
<p>{esc(pick['binding'])}</p>
</div>

<h2>How the five scenarios compare</h2>
<table class="t"><thead><tr><th>scenario</th><th>crew</th><th>finish</th>
<th>what it answers</th></tr></thead><tbody>
<tr><td>C1</td><td class="num">{c1['crew_fte']:g} people</td><td class="num">{dur(c1['weeks'])}</td>
<td class="sm">The least we can staff with, and what it costs in time.</td></tr>
<tr><td>C2</td><td class="num">{C['c2'][-1]['crew_fte']:g} people</td>
<td class="num">{dur(C['c2'][-1]['target'])}</td>
<td class="sm">The same team shape scaled to hit a date.</td></tr>
<tr><td>C3</td><td class="num">{'-'.join(str(x) for x in C['c3_envelopes'])} people</td>
<td class="num">{dur(C['c3_run']['weeks'])}</td>
<td class="sm">Foundations first, each phase finished before the next begins.</td></tr>
<tr><td>C4</td><td class="num">{'-'.join(str(x) for x in C['c3_envelopes'])} people</td>
<td class="num">{dur(sum(C['c4_windows']))}</td>
<td class="sm">A fixed calendar, and what fits inside it.</td></tr>
<tr class="hi"><td>C5</td><td class="num">{pick['crew_fte']:g} people</td>
<td class="num">{dur(pick['weeks'])}</td>
<td class="sm">Each role sized to its own load — the cheapest crew for a chosen date.</td></tr>
</tbody></table>
<p class="cap">C5 is the one to quote when a date is agreed. C1 remains the answer to
"what is the minimum we can put on this", and C3 to "how do we keep the sequence
clean".</p>
"""


CSS = """
svg.chart .bar.d{fill:var(--line)}
svg.chart .nogo{fill:var(--red);opacity:.10}
svg.chart .floorline{stroke:var(--red);stroke-width:1.5;stroke-dasharray:4 3}
svg.chart .ln{fill:none;stroke:var(--amber);stroke-width:2}
svg.chart .dot{fill:var(--amber);stroke:var(--bg);stroke-width:1.5}
svg.chart .tickbad{font-size:12px;fill:var(--red);font-family:ui-monospace,Menlo,monospace}
i.sw.nogo{background:var(--red);opacity:.35}
i.sw.c{background:var(--amber)} i.sw.a{background:var(--blue)} i.sw.d{background:var(--line)}
table.t tr.bad td{color:var(--red)}
table.t tr.hi td{background:rgba(245,166,35,.09)}
"""
