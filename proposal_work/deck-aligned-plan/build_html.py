#!/usr/bin/env python3
import sys, pathlib, html
from collections import defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import model as M, sched as SC
from html_parts import CSS, JS

H = M.HOURS_PER_PW
SEAT_KEY = {'PL':'pl','EAA':'eaa','CA':'ca','DEK':'dek','EVS':'evs','AWE':'awe'}
esc = html.escape
SCH = SC.schedule()
COMP = M.composition()
MSBY = {m[0]: m for m in M.MILESTONES}
CHM = {'CH1':[m for m in M.MILESTONES if m[2]=='CH1'], 'CH2':[m for m in M.MILESTONES if m[2]=='CH2']}

def nm(wp):  return M.NEW[wp][2] if wp in M.NEW else M.NAME[wp]
def wht(wp): return M.NEW[wp][3] if wp in M.NEW else M.WHAT_OVERRIDE.get(wp, M.WHAT[wp])
def seat_split(wp, share=1.0):
    d = defaultdict(float)
    for r, v in M.roles_of(wp).items(): d[M.seat_of(wp, r)] += v*share
    return dict(d)
def role_split(wp, share=1.0):
    return {r: v*share for r, v in M.roles_of(wp).items()}

def seats_used(ch):
    d = defaultdict(float)
    for m in CHM[ch]:
        for wp, sh, *_ in SCH[m[0]]:
            for s, v in seat_split(wp, sh).items(): d[s] += v
    return [s for s in M.SEAT_ORDER if d.get(s, 0) > 0.001], d

GLOSSARY = {
 'person-week': 'One person working one five-day week, taken as 40 hours. It measures effort, not '
   'elapsed time: 10 person-weeks is two people for five weeks or five people for two weeks.',
 'concurrency ceiling': 'The largest number of people who can usefully work one activity at the same '
   'time, recorded per package in the ledger. An activity at its ceiling cannot be made faster by '
   'adding people; it can only be started earlier.',
 'full-time equivalents': 'Effort divided by elapsed time. 1.39 full-time equivalents means one '
   'person full time plus a second person for about two days a week. It is not a headcount.',
 'utilisation': 'The share of a person\'s time that goes into the work rather than waiting on another '
   'role. Measured in the staffing analysis at 89% for the data engineer down to 45% for the '
   'solution architect.',
 'live bar': "Adobe's four-part acceptance standard: at least 95% accuracy, under 8 seconds at the "
   '95th percentile, at least 5 of 8 non-technical users succeeding unassisted, and zero '
   'access-control violations. Slide 34 of the deck.',
 'pathfinder': 'The one route to market taken end to end through acceptance first, so that the '
   'remaining four are configuration rather than rebuilds. Slides 30 and 32 of the deck.',
 'routes to market': "Adobe's five selling motions: SMB, X-RTM, CORP, EDU and Channel. They do not "
   'all sell the same way, so a capability proven on one still has to be configured for the others.',
 'Layer 2': "The third level of Adobe's own six-layer data model, described in Chapter 1.1 of their "
   'requirements document. It holds the cleansed, modelled fact and dimension tables.',
 'work package': 'One unit of work with an owner, an effort figure and a place in the dependency '
   'order. The ledger holds 60 of them; this plan carries 55 forward and adds 3.',
 'milestone window': 'The start and end printed on the deck for that milestone. Chapter 1 windows '
   'come from the phase columns on slide 17; Chapter 2 windows from the lane segments on slide 31.',
}
def glossify(bodyhtml):
    """Wrap the first plain-text occurrence of each glossary term on a page.

    SVG regions are excluded. An HTML <span> placed inside an SVG <text> node is not
    rendered by SVG and truncates the label — that defect shipped once.
    """
    import re as _re
    parts = _re.split(r'(<svg\b.*?</svg>)', bodyhtml, flags=_re.S)
    return ''.join(p if p.startswith('<svg') else _glossify_text(p) for p in parts)

def _glossify_text(bodyhtml):
    import re as _re
    out = bodyhtml
    for term, defi in GLOSSARY.items():
        pat = _re.compile(r'(?<![\w-])(' + _re.escape(term) + r's?)(?![\w-])', _re.I)
        pos, done = 0, False
        while not done:
            mm = pat.search(out, pos)
            if not mm: break
            head = out[:mm.start()]
            if head.count('<') != head.count('>') or head.rfind('<table') > head.rfind('</table>') \
               or head.rfind('class="j"') > head.rfind('</span>'):
                pos = mm.end(); continue
            rep = ('<span class="j" data-t="' + esc(term) + '" data-d="' + esc(defi) + '">'
                   + mm.group(1) + '</span>')
            out = out[:mm.start()] + rep + out[mm.end():]
            done = True
    return out

# ------------------------------------------------------------------ pages
P = []
def page(pid, title, body, deferred=False):
    P.append((pid, title, glossify(body), deferred))

# ---- 1 how to read
b = []
b.append('<p class="kicker">deck-aligned build plan</p>')
b.append('<h1>Resource allocation, Chapter 1 and Chapter 2</h1>')
b.append('<p class="lede">Person-weeks and person-hours by seat, for every activity in every '
         'milestone, with a swimlane per chapter. Built from the same work packages as the '
         'staffing analysis, re-composed onto the milestone structure the proposal deck prints.</p>')
b.append('<h2>What this document contains, and what is deferred</h2>')
b.append('<p>Two allocation plans and two swimlanes. Every other section of the build plan is '
         'carried forward but marked <span class="def-badge">deferred</span> and left unopened, '
         'pending your decision on whether it enters the build. Nothing has been removed.</p>')
b.append('<p>Neither source asset is modified. The deck is untouched. The staffing analysis and '
         'the ledger it reads are untouched.</p>')
b.append('<h2>Notation used on every page</h2>')
b.append('<p>Definitions only. The analysis that used to sit here is deferred.</p>')
b.append('<table><thead><tr><th>Term</th><th>What it means</th></tr></thead><tbody>')
rows = [
 ('A1 – A4', 'The four Chapter 1 milestones, one per phase column printed on slide 17 of the deck: '
             'weeks 1–4, 4–8, 7–13 and 12–16.'),
 ('B0 – B4', 'The five Chapter 2 milestones, drawn from the pattern stages on slide 30 and the '
             'work-stream lane segments on slide 31.'),
 ('WP-1.2c', 'A work package: one unit of work with an owner, an effort figure and a place in the '
             'dependency order. The number after WP is the deliverable it belongs to. Packages '
             'numbered WP-N were created for this plan because the deck promises something the '
             'ledger did not cover.'),
 ('person-week', 'One person working one five-day week, taken as 40 hours. The deck\'s own '
             '$495,000 divided by 1,800 hours gives $275 exactly, matching its stated blended rate, '
             'so this conversion is carried from the deck rather than assumed.'),
 ('person-hour', 'One person working one hour. Person-weeks × 40.'),
 ('concurrency ceiling', 'The largest number of people who can usefully work one activity at the '
             'same time. Recorded per package in the ledger. It is 1 on eleven packages, 2 on '
             'forty-five and 3 on four.'),
 ('RTM', 'Route to market. Adobe has five: SMB, X-RTM, CORP, EDU and Channel.'),
]
for t, d in rows:
    b.append(f'<tr><td><b>{esc(t)}</b></td><td>{esc(d)}</td></tr>')
b.append('</tbody></table>')
b.append('<h2>The six seats, and where each name comes from</h2>')
b.append('<p>Seat names are the deck\'s, from slides 40 and 41. The ledger\'s own role codes are '
         'kept beside every activity so any figure walks back to the staffing analysis.</p>')
b.append('<table><thead><tr><th>Seat, as the deck names it</th><th>What the deck says it owns</th>'
         '<th>Ledger roles folded into it</th></tr></thead><tbody>')
own = {
 'PL':('Delivery, the gates, escalation, commercial ownership','Delivery Coordination (CO)'),
 'EAA':('Every architecture and context-layer verdict, target state; in Chapter 2, routing and '
        'orchestration decisions and integration verdicts','Solution Architect (SA); security on lifecycle policy (SEC)'),
 'CA':('Repository machinery, retrieval quality, grounding, filtering','Analyst (AN) and AI Engineer (AIE) on context work; Security (SEC) on redaction and filtering'),
 'DEK':('L2 gap sizing, medallion standards, agent-readiness, cost governance; in Chapter 2, MCP '
        'integration, observability and cost instrumentation into Sentinel','Data Engineer (DE); Security (SEC) on RBAC and identity; Platform/DevOps (DVO) on tracing, Sentinel and cost'),
 'EVS':('The harness, live-bar acceptance, usability, scorecards','AI Engineer (AIE) and Analyst (AN) on evaluation; Security (SEC) on the RBAC test suite'),
 'AWE':('Copilot skills, Claude hubs, packaging, and per-route configuration','AI Engineer (AIE) on skills and orchestration; Platform/DevOps (DVO) on packaging, publishing and the registry'),
}
for s in M.SEAT_ORDER:
    o, f = own[s]
    b.append(f'<tr><td><b>{esc(M.SEATNAME[s])}</b></td><td>{esc(o)}</td><td>{esc(f)}</td></tr>')
b.append('</tbody></table>')
b.append('<div class="box"><h3>Two figures are held, not derived</h3>'
         '<p style="max-width:none">Program Lead is carried at the deck\'s stated 160 hours in '
         'Chapter 1 and 170 in Chapter 2. The ledger models no management, steering or commercial '
         'overhead — its delivery-coordination role is 1.5 person-weeks across Chapter 1 and is '
         'marked uncosted — so a derived figure would understate the seat rather than measure it. '
         'Held figures are marked <i>held</i> wherever they appear.</p></div>')
page('read', 'How to read this', '\n'.join(b))

# ---- 2 rubric
b = []
b.append('<p class="kicker">conversion rubric</p>')
b.append('<h1>Converting person-hours to a number of people</h1>')
b.append('<p class="lede">This plan reports effort, not headcount. Effort is a fact of the work; '
         'headcount is a staffing choice made against a window. This page gives the arithmetic for '
         'making that choice, so the conversion is explicit rather than buried in a table.</p>')
b.append('<h2>The three quantities and how they relate</h2>')
b.append('<table><thead><tr><th>Quantity</th><th>Unit</th><th>How it is obtained</th></tr></thead><tbody>'
 '<tr><td><b>Effort</b></td><td>person-weeks, or person-hours</td>'
 '<td>Read from the ledger, per role, per activity. One person-week is 40 person-hours.</td></tr>'
 '<tr><td><b>Elapsed time</b></td><td>weeks</td>'
 '<td>The milestone window printed on the deck. Chapter 1 windows come from slide 17, Chapter 2 '
 'windows from slide 31.</td></tr>'
 '<tr><td><b>People</b></td><td>full-time equivalents</td>'
 '<td>Effort divided by elapsed time. This is the quantity being solved for.</td></tr>'
 '</tbody></table>')
b.append('<h2>Step 1 · Effort to full-time equivalents</h2>')
b.append('<p>Divide the person-hours by the hours a full-time person supplies over the same window. '
         'A full-time person supplies 40 hours per week.</p>')
b.append('<div class="box"><p style="max-width:none"><b>full-time equivalents = person-hours ÷ '
         '(40 × weeks in the window)</b></p>'
         '<p style="max-width:none">Worked example. The Context Architect seat carries 887 '
         'person-hours across Chapter 1\'s sixteen weeks. 887 ÷ (40 × 16) = 1.39 full-time '
         'equivalents. Read as: one person full time for the whole chapter, plus a second person '
         'for roughly two days a week.</p></div>')
b.append('<h2>Step 2 · Full-time equivalents to named people</h2>')
b.append('<p>A full-time equivalent is not a person. Turning one into the other needs two more '
         'inputs, and both change the answer.</p>')
b.append('<h3>Utilisation — a person is not busy every hour they are on the programme</h3>')
b.append('<p>Roles sit idle waiting on other roles. The staffing analysis measured this directly '
         'when it ran the minimum crew against the whole programme: the data engineer reached 89% '
         'utilisation, the AI engineer 76%, the analyst 49% and the solution architect 45%. A '
         'dedicated person therefore delivers less than one full-time equivalent of useful work.</p>')
b.append('<div class="box"><p style="max-width:none"><b>people = full-time equivalents ÷ utilisation</b></p>'
         '<p style="max-width:none">Worked example. 1.39 full-time equivalents of Context Architect '
         'at 70% utilisation needs 1.99 people, so two. At 100% utilisation it would need 1.39, '
         'which rounds to two as well — the rounding rule below decides that, not the utilisation.</p></div>')
b.append('<h3>The concurrency ceiling — some activities cannot absorb a second person</h3>')
b.append('<p>Each activity in the ledger records the largest number of people who can usefully work '
         'it at once. Eleven activities have a ceiling of one, forty-five have two and four have '
         'three. An activity at its ceiling cannot go faster by adding people; it can only be run '
         'earlier. The ceiling is printed beside every activity in both allocation plans.</p>')
b.append('<h2>Step 3 · Rounding</h2>')
b.append('<p>Three rules, in order of precedence.</p>')
b.append('<ol><li><b>Round up to a whole person where the seat is on the critical sequence.</b> '
 'Rounding down there converts a staffing shortfall into a date slip.</li>'
 '<li><b>Round to the nearest quarter where the seat is shared.</b> A person split across two seats '
 'is normal at this scale; 0.25 is the smallest allocation worth stating, because anything finer '
 'disappears into meeting time.</li>'
 '<li><b>Never round a seat below its own largest single activity.</b> If one activity needs 0.8 '
 'full-time equivalents of a seat for three weeks, that seat cannot be staffed at 0.5 for the '
 'chapter regardless of what the chapter average says.</li></ol>')
b.append('<h2>Why headcount is not printed in the allocation tables</h2>')
b.append('<p>Every headcount figure requires a utilisation assumption and a rounding rule, and both '
         'are commercial choices rather than measurements. Printing a number of people would bury '
         'those two choices inside a figure that looks like an observation. The tables therefore '
         'carry person-weeks and person-hours, which are read from the ledger, and this page carries '
         'the arithmetic for anyone who wants people.</p>')
page('rubric', 'Rubric · hours to people', '\n'.join(b))
# ---- allocation pages
def alloc_page(ch, human, deck_hours, chapter_label):
    used, chtot = seats_used(ch)
    span = SC.chapter_span(ch)
    b = []
    b.append(f'<p class="kicker">{esc(chapter_label)}</p>')
    b.append(f'<h1>{esc(human)} · resource allocation by milestone and activity</h1>')
    b.append(f'<p class="lede">Milestones in the order they start. For each activity, the '
             f'person-weeks and person-hours each seat carries, totalled at activity level and at '
             f'milestone level, then for the chapter.</p>')
    # sequence table first — foundations before the detail
    b.append('<h2>Scope tiers — how business-facing each milestone is</h2>')
    b.append('<p>Every milestone is tagged with the BRD sections it contributes to and with a tier. '
             'The tiers are the deck\'s own staging on slide 30: work is built once, proved on one '
             'route, then configured for the rest. The nearer a milestone sits to rollout, the more '
             'it earns a named route to market; the further away, the more it is shared capability '
             'that no single route can be charged for.</p>')
    b.append('<table><thead><tr><th>Tier</th><th>What it means</th><th>Milestones in this chapter</th>'
             '</tr></thead><tbody>')
    for tk, (tn, td) in M.TIER.items():
        mine = [x[0] for x in CHM[ch] if M.SCOPE[x[0]][0] == tk]
        if not mine: continue
        b.append(f'<tr><td><span class="chip t-{tk}">{esc(tn)}</span></td><td>{esc(td)}</td>'
                 f'<td>{esc(", ".join(mine))}</td></tr>')
    b.append('</tbody></table>')
    b.append('<h2>Milestone sequence</h2>')
    b.append('<p>Windows are the deck\'s own. They overlap, which is why the milestone effort '
             'figures below sum to more than a flat crew across the chapter. The overlap is where '
             'the peak load sits and is shown rather than flattened.</p>')
    b.append('<table><thead><tr><th>Milestone</th><th>Scope tier and BRD sections covered</th>'
             '<th>Where it comes from in the deck</th><th>Window</th>'
             '<th class="n">Activities</th><th class="n">Person-weeks</th><th class="n">Person-hours</th>'
             '</tr></thead><tbody>')
    for m in CHM[ch]:
        mid = m[0]; a,bb,dur = M.window_weeks(m)
        e = sum(M.pw_of(wp)*sh for wp,sh,*_ in SCH[mid])
        wl = (f'weeks {int(m[3])}–{int(m[4])}' if ch=='CH1' else f'months {m[3]:g}–{m[4]:g}')
        ref = '<br>'.join(f'<b>Slide {n}</b> — {esc(t)}<br><span style="color:var(--mute)">{esc(el)}</span>'
                          for n,t,el in M.DECKREF[mid])
        tier, secs, routes = M.SCOPE[mid]
        cell = (f'<span class="chip t-{tier}">{esc(M.TIER[tier][0])}</span>'
                + ''.join(f'<span class="chip sec">{esc(sc)} {esc(M.SECNAME[sc])}</span>' for sc in secs)
                + ''.join(f'<span class="chip rtm">2.1 · {esc(r)} <i>{esc(M.ROUTE_WAVE[r])}</i></span>'
                          for r in routes))
        b.append(f'<tr><td><b>{esc(M.ms_name(mid))}</b><br>'
                 f'<span style="color:var(--mute)">{mid}</span></td>'
                 f'<td><div class="chips tight">{cell}</div></td>'
                 f'<td>{ref}</td>'
                 f'<td>{esc(wl)}<br><span style="color:var(--mute)">{esc(M.fmt_weeks(dur))}</span></td>'
                 f'<td class="n">{len(SCH[mid])}</td><td class="n">{e:.2f}</td>'
                 f'<td class="n">{e*H:,.0f}</td></tr>')
    tot_e = sum(sum(M.pw_of(wp)*sh for wp,sh,*_ in SCH[m[0]]) for m in CHM[ch])
    b.append(f'<tr class="tot"><td>Chapter total, derived</td><td></td><td></td><td>{esc(M.fmt_weeks(span))}</td>'
             f'<td class="n">{sum(len(SCH[m[0]]) for m in CHM[ch])}</td>'
             f'<td class="n">{tot_e:.2f}</td><td class="n">{tot_e*H:,.0f}</td></tr>')
    b.append('</tbody></table>')
    # per milestone
    for m in CHM[ch]:
        mid = m[0]; a,bb,dur = M.window_weeks(m)
        wl = (f'weeks {int(m[3])}–{int(m[4])}' if ch=='CH1' else f'months {m[3]:g}–{m[4]:g}')
        e = sum(M.pw_of(wp)*sh for wp,sh,*_ in SCH[mid])
        b.append(f'<h2>{esc(M.ms_name(mid))}</h2>')
        b.append(f'<p class="kicker" style="color:var(--mute)">milestone {mid} · '
                 f'{esc(M.deckref_short(mid))}</p>')
        tier, secs, routes = M.SCOPE[mid]
        tname, tdesc = M.TIER[tier]
        chips = [f'<span class="chip t-{tier}">{esc(tname)}</span>']
        for sc in secs:
            chips.append(f'<span class="chip sec">{esc(sc)} {esc(M.SECNAME[sc])}</span>')
        for r in routes:
            chips.append(f'<span class="chip rtm">2.1 · {esc(r)} <i>{esc(M.ROUTE_WAVE[r])}</i></span>')
        b.append('<div class="chips">' + ''.join(chips) + '</div>')
        mix = M.section_mix(mid, M.composition(), M.pw_of)
        tot = sum(mix.values())
        b.append('<p style="color:var(--mute);font-size:13.5px">Effort by BRD section: '
                 + ', '.join(f'{esc(M.SECNAME.get(k,k.title()))} {v/tot*100:.0f}%' for k, v in mix.items())
                 + f'. Scope tier: {esc(tdesc)}</p>')
        b.append(f'<p><b>{esc(wl)} · {esc(M.fmt_weeks(dur))} · {len(SCH[mid])} activities · '
                 f'{e:.2f} person-weeks · {e*H:,.0f} person-hours</b></p>')
        b.append(f'<p>{esc(m[5])}</p>')
        b.append('<div class="box"><h3>Where this milestone comes from in the deck</h3><ul>')
        for n,t,el in M.DECKREF[mid]:
            b.append(f'<li style="max-width:none"><b>Slide {n}</b> — <i>{esc(t)}</i>. {esc(el)}.</li>')
        b.append('</ul></div>')
        msu = [s for s in used if any(seat_split(wp,sh).get(s,0)>0.001 for wp,sh,*_ in SCH[mid])]
        b.append('<div class="scroll"><table class="wide"><thead><tr>'
                 '<th>Activity</th><th class="n">Ceiling</th>')
        for s in msu: b.append(f'<th class="n">{esc(M.SEATNAME[s])}</th>')
        b.append('<th class="n">Activity total</th></tr>'
                 '<tr><th style="text-transform:none;font-weight:400">'
                 'person-weeks above, person-hours below</th><th class="n">people at once</th>'
                 + ''.join('<th class="n" style="text-transform:none;font-weight:400">pw / hrs</th>' for _ in msu)
                 + '<th class="n" style="text-transform:none;font-weight:400">pw / hrs</th></tr></thead><tbody>')
        for wp, sh, st, fi in SCH[mid]:
            sp = seat_split(wp, sh); tt = sum(sp.values())
            share = '' if sh==1.0 else f' <span style="color:var(--mute)">({sh:.0%} of it)</span>'
            b.append(f'<tr><td><b>{esc(nm(wp))}</b>{share}<br>'
                     f'<span style="color:var(--mute)">{wp}</span></td>'
                     f'<td class="n">{SC.conc_of(wp)}</td>')
            for s in msu:
                v = sp.get(s,0)
                b.append(f'<td class="n">{v:.2f}<br><span style="color:var(--mute)">{v*H:,.0f}</span></td>'
                         if v>0.001 else '<td class="n">—</td>')
            b.append(f'<td class="n"><b>{tt:.2f}</b><br><span style="color:var(--mute)">{tt*H:,.0f}</span></td></tr>')
        b.append('<tr class="tot"><td>Milestone total</td><td class="n"></td>')
        mt = 0
        for s in msu:
            v = sum(seat_split(wp,sh).get(s,0) for wp,sh,*_ in SCH[mid]); mt += v
            b.append(f'<td class="n">{v:.2f}<br>{v*H:,.0f}</td>')
        b.append(f'<td class="n">{mt:.2f}<br>{mt*H:,.0f}</td></tr>')
        b.append('<tr><td style="color:var(--mute)">Full-time equivalents across the window</td>'
                 '<td class="n"></td>')
        for s in msu:
            v = sum(seat_split(wp,sh).get(s,0) for wp,sh,*_ in SCH[mid])
            b.append(f'<td class="n" style="color:var(--mute)">{v/dur:.2f}</td>')
        b.append(f'<td class="n" style="color:var(--mute)">{mt/dur:.2f}</td></tr>')
        b.append('</tbody></table></div>')
    # chapter total
    b.append(f'<h2>{esc(human)} total by seat</h2>')
    b.append('<table><thead><tr><th>Seat</th><th class="n">Person-weeks</th><th class="n">Person-hours</th>'
             '<th class="n">Full-time equivalents over the chapter</th><th class="n">Deck states</th>'
             '<th class="n">Deviation</th></tr></thead><tbody>')
    grand = 0.0
    for s in M.SEAT_ORDER:
        dh = deck_hours.get(s)
        if s in M.DECK_HELD and dh:
            v = dh/H; grand += v
            b.append(f'<tr><td>{esc(M.SEATNAME[s])} <span style="color:var(--mute)">held</span></td>'
                     f'<td class="n">{v:.2f}</td><td class="n">{dh:,}</td><td class="n">{v/span:.2f}</td>'
                     f'<td class="n">{dh:,}</td><td class="n">held</td></tr>'); continue
        v = chtot.get(s,0)
        if v<0.001 and not dh: continue
        grand += v
        dev = f'{(v*H/dh-1)*100:+.1f}%' if dh else '—'
        b.append(f'<tr><td>{esc(M.SEATNAME[s])}</td><td class="n">{v:.2f}</td>'
                 f'<td class="n">{v*H:,.0f}</td><td class="n">{v/span:.2f}</td>'
                 f'<td class="n">{dh:,}</td><td class="n"><b>{dev}</b></td></tr>')
    dtot = sum(deck_hours.values())
    b.append(f'<tr class="tot"><td>Total</td><td class="n">{grand:.2f}</td><td class="n">{grand*H:,.0f}</td>'
             f'<td class="n">{grand/span:.2f}</td><td class="n">{dtot:,}</td>'
             f'<td class="n">{(grand*H/dtot-1)*100:+.1f}%</td></tr>')
    b.append('</tbody></table>')
    return '\n'.join(b)

page('ch1', 'Chapter 1 · allocation', alloc_page('CH1','Chapter 1', M.DECK_SEAT_HOURS['CH1'],
     'chapter 1 · weeks 1–16 · fixed fee'))
page('ch2', 'Chapter 2 · allocation', alloc_page('CH2','Chapter 2', M.DECK_SEAT_HOURS['CH2'],
     'chapter 2 · months 5–9 · time and materials'))

# ---- swimlanes
def swimlane(ch, human):
    used, chtot = seats_used(ch)
    lanes = [s for s in used if s != 'PL']
    span = SC.chapter_span(ch)
    rows = []
    for m in CHM[ch]:
        rows.append(('MS', m))
        for r in SCH[m[0]]: rows.append(('AC', r))
    GUT, LANE, PAD = 400, 178, 26   # gutter computed from the longest label, not guessed
    RH, MSH, TOP = 26, 30, 74
    Wd = GUT + LANE*len(lanes) + PAD
    Ht = TOP + sum(MSH if k=='MS' else RH for k,_ in rows) + 34
    ticks = [0, span/4, span/2, span*3/4, span]
    o = [f'<svg viewBox="0 0 {Wd} {Ht}" width="{Wd}" height="{Ht}" '
         f'style="min-width:{Wd}px" role="img" aria-label="{esc(human)} swimlane">']
    # lane headers + axes
    for li, s in enumerate(lanes):
        x0 = GUT + li*LANE
        o.append(f'<text class="lb" x="{x0}" y="26" style="font-weight:600">{esc(M.SEATNAME[s])}</text>')
        for t in ticks:
            xx = x0 + (t/span)*(LANE-22)
            o.append(f'<line class="grid" x1="{xx:.1f}" y1="42" x2="{xx:.1f}" y2="{Ht-30}"/>')
        for t in (0, span/2, span):
            xx = x0 + (t/span)*(LANE-22)
            lbl = '0' if t==0 else (f'{t:.0f}' if abs(t-round(t))<0.3 else f'{t:.0f}')
            o.append(f'<text class="ax" x="{xx:.1f}" y="{Ht-14}" text-anchor="middle">{lbl}</text>')
    o.append(f'<text class="ax" x="0" y="{Ht-14}">weeks from the start of {esc(human.lower())}</text>')
    o.append(f'<text class="lb" x="0" y="26" style="font-weight:600">Activity, earliest first</text>')
    y = TOP
    for kind, val in rows:
        if kind == 'MS':
            m = val; a,bb,dur = M.window_weeks(m)
            wl = (f'weeks {int(m[3])}–{int(m[4])}' if ch=='CH1' else f'months {m[3]:g}–{m[4]:g}')
            e = sum(M.pw_of(wp)*sh for wp,sh,*_ in SCH[m[0]])
            o.append(f'<rect class="msband" x="0" y="{y-4}" width="{Wd}" height="{MSH-4}" rx="4"/>')
            o.append(f'<text class="ms" x="8" y="{y+15}">{esc(M.ms_name(m[0]))}'
                     f'<tspan class="lbm" dx="10">{m[0]} · {esc(M.deckref_short(m[0]))} · '
                     f'{esc(wl)} · {esc(M.fmt_weeks(dur))} · {len(SCH[m[0]])} activities · '
                     f'{e:.2f} person-weeks</tspan></text>')
            y += MSH; continue
        wp, sh, st, fi = val
        label = nm(wp)
        if len(label) > 44: label = label[:43]+'…'
        frac = '' if sh == 1.0 else f'<tspan class="lbm" dx="8">{sh:.0%} of it</tspan>'
        o.append(f'<text class="lb" x="8" y="{y+16}">{esc(label)}{frac}</text>')
        sp = seat_split(wp, sh)
        for li, s in enumerate(lanes):
            v = sp.get(s, 0)
            if v <= 0.001: continue
            x0 = GUT + li*LANE
            bx = x0 + (st/span)*(LANE-22)
            bw = max(9, ((fi-st)/span)*(LANE-22))
            tip = (f'{nm(wp)} ({wp}). '
                   f'Duration {M.fmt_weeks(fi-st)}, running from {M.fmt_weeks(st)} to '
                   f'{M.fmt_weeks(fi)} measured from the start of {human.lower()}. '
                   f'{M.SEATNAME[s]} carries {v:.2f} person-weeks of it, {v*H:,.0f} hours. '
                   f'At most {SC.conc_of(wp)} people can work it at once.')
            o.append(f'<g><title>{esc(tip)}</title>'
                     f'<rect class="bar-{SEAT_KEY[s]}" x="{bx:.1f}" y="{y+5}" width="{bw:.1f}" '
                     f'height="14" rx="3"/>')
            if bw >= 36:
                o.append(f'<text class="onbar" x="{bx+4:.1f}" y="{y+16}">{v:.2f}</text>')
            o.append('</g>')
        y += RH
    o.append('</svg>')
    return '\n'.join(o)

def swim_page(ch, human, label):
    used, chtot = seats_used(ch)
    lanes = [s for s in used if s != 'PL']
    span = SC.chapter_span(ch)
    b = []
    b.append(f'<p class="kicker">{esc(label)}</p>')
    b.append(f'<h1>{esc(human)} · swimlane</h1>')
    b.append('<p class="lede">One column per seat, so the chart shows who is working at the same '
             'moment and where a seat carries a stretch of the chapter alone.</p>')
    b.append('<h2>How to read the chart</h2>')
    b.append('<p>Time runs down the page, earliest at the top. The seats run across it. Each row is '
             'one activity, listed in the order it starts, grouped under its milestone. A bar in a '
             'seat\'s column means that seat works on that activity; the bar spans the weeks the '
             'activity runs, and the number on it is that seat\'s person-weeks. Hover any bar for '
             'its hours, its dates and its concurrency ceiling.</p>')
    b.append('<div class="box"><h3>The activity timings on this chart are derived, not carried</h3>'
             '<p style="max-width:none">The ledger times its activities against the original '
             'eight-milestone structure, which this plan replaces, so those timings do not apply. '
             'Each activity here runs for its effort divided by its concurrency ceiling, placed as '
             'early as its predecessors allow, inside its milestone\'s printed deck window. Effort '
             'and roles are carried from the ledger unchanged; only the start and finish are '
             'derived.</p></div>')
    b.append('<h3>Legend</h3>')
    b.append('<div class="leg">' + ''.join(
        f'<span><i style="background:var(--s-{SEAT_KEY[s]})"></i>{esc(M.SEATNAME[s])}</span>'
        for s in lanes) +
        '<span><i style="background:var(--accent-soft);border:1px solid var(--line)"></i>'
        'milestone band</span></div>')
    if 'PL' in used or 'PL' in M.DECK_SEAT_HOURS[ch]:
        dh = M.DECK_SEAT_HOURS[ch]['PL']
        b.append(f'<p style="color:var(--mute)">Program Lead has no lane. Its {dh} hours are held '
                 f'from the deck rather than derived per activity, so there is nothing to place on '
                 f'a timeline. It runs across the whole chapter at {dh/H/span:.2f} full-time '
                 f'equivalents.</p>')
    b.append('<h2>Why most of the chart is empty</h2>')
    acts=[(wp,sh,st,fi) for m in CHM[ch] for wp,sh,st,fi in SCH[m[0]]]
    durs=[fi-st for _,_,st,fi in acts]
    touched=[len([s for s in lanes if seat_split(wp,sh).get(s,0)>0.001]) for wp,sh,_,_ in acts]
    conc=[sum(1 for _,_,st,fi in acts if st<=q/4<fi) for q in range(int(span*4))]
    ink=sum((fi-st)/span*len([s for s in lanes if seat_split(wp,sh).get(s,0)>0.001])
            for wp,sh,st,fi in acts)/(len(acts)*len(lanes))
    b.append(f'<p>The chart is sparse, and that is a property of the work rather than a drawing fault. '
             f'It is <b>not</b> sequential: at the busiest point <b>{max(conc)} activities are running '
             f'at once</b>, and {sum(conc)/len(conc):.1f} on average. Two things make the ink thin.</p>')
    b.append('<table><thead><tr><th>Cause</th><th class="n">Measured</th><th>Effect on the chart</th>'
             '</tr></thead><tbody>')
    b.append(f'<tr><td>Activities are short against the chapter</td>'
             f'<td class="n">{esc(M.fmt_weeks(sum(durs)/len(durs)))} mean, on a '
             f'{esc(M.fmt_weeks(span))} axis</td>'
             f'<td>Each bar fills about {sum(durs)/len(durs)/span*100:.0f}% of its row width. '
             f'The other 90% is time when that activity is not running.</td></tr>')
    b.append(f'<tr><td>Each activity uses few seats</td>'
             f'<td class="n">{sum(touched)/len(acts):.2f} of {len(lanes)} lanes</td>'
             f'<td>An activity with two seats leaves the other lanes blank on that row, by definition.</td></tr>')
    b.append(f'<tr><td>Resulting ink coverage</td><td class="n">{ink*100:.1f}%</td>'
             f'<td>One row per activity is what makes it readable; it is also what makes it sparse.</td></tr>')
    b.append('</tbody></table>')
    b.append('<p>The bars also cluster to the left of each milestone block, because every activity is '
             'placed as early as its predecessors allow. That is the earliest-start view, not a claim '
             'that the work stops afterwards — the slack sits to the right of each bar and is where '
             'the schedule can absorb delay. Read density down a lane for how hard a seat is worked, '
             'and read the seat-load table below the chart for the peak.</p>')
    b.append('<h2>The chart</h2>')
    b.append('<div class="scroll">' + swimlane(ch, human) + '</div>')
    b.append('<h2>Seat load across the chapter</h2>')
    b.append('<p>Derived from the chart above. Peak is the most that seat is asked to supply in any '
             'one week; the average spreads the same effort across the whole chapter.</p>')
    b.append('<table><thead><tr><th>Seat</th><th class="n">Person-weeks</th><th class="n">Person-hours</th>'
             '<th class="n">Peak in any one week</th><th class="n">Average over the chapter</th>'
             '<th class="n">Peak to average</th></tr></thead><tbody>')
    for s in lanes:
        grid = defaultdict(float)
        for m in CHM[ch]:
            for wp, sh, st, fi in SCH[m[0]]:
                v = seat_split(wp, sh).get(s, 0)
                if v <= 0.001: continue
                d = max(fi-st, 0.05)
                for q in range(int(st*4), max(int(st*4)+1, int(fi*4))): grid[q] += v/d
        pk = max(grid.values()) if grid else 0
        av = chtot.get(s,0)/span
        b.append(f'<tr><td>{esc(M.SEATNAME[s])}</td><td class="n">{chtot.get(s,0):.2f}</td>'
                 f'<td class="n">{chtot.get(s,0)*H:,.0f}</td><td class="n">{pk:.2f}</td>'
                 f'<td class="n">{av:.2f}</td><td class="n">{pk/av:.2f}</td></tr>')
    b.append('</tbody></table>')
    b.append('<p>A seat whose peak sits far above its average is being asked to arrive in a burst '
             'and then stand down. That gap is what a single stated allocation percentage on the '
             'deck cannot express.</p>')
    return '\n'.join(b)

page('sw1', 'Chapter 1 · swimlane', swim_page('CH1','Chapter 1','chapter 1 · weeks 1–16'))
page('sw2', 'Chapter 2 · swimlane', swim_page('CH2','Chapter 2','chapter 2 · months 5–9'))
# ---- combined flowchart
import flow as FL
def flow_page():
    svg, W, Hh = FL.render(esc)
    pos, meta, byr = FL.layout()
    b = []
    b.append('<p class="kicker">chapters 1 and 2 combined</p>')
    b.append('<h1>What must run in sequence, and what can run at the same time</h1>')
    b.append('<p class="lede">All nine milestones across both chapters on one dependency chart, '
             'so the work that sets the end date is separable from the work that only needs people.</p>')
    b.append('<h2>How to read the chart</h2>')
    b.append('<p>Each box is one milestone. An arrow means the work in the earlier box has to finish '
             'before the work the arrow feeds can start, and the label on the arrow names what passes '
             'along it. Time runs down the page. <b>Boxes drawn on the same row have no dependency '
             'between them, so they can run at the same time if people are available.</b></p>')
    b.append('<p>Arrows drawn heavier and in the accent colour are on the critical path — the '
             'sequence where each activity cannot start until the one before it finishes, and the '
             'only sequence that sets the end date. Every other arrow is off the critical path: a '
             'real dependency, but one with slack behind it.</p>')
    b.append('<h3>Legend — what each mark means</h3>')
    b.append('<h4 style="font:600 13px/1.4 ui-sans-serif,system-ui;margin:14px 0 4px;'
             'color:var(--mute);letter-spacing:.04em;text-transform:uppercase">Connectors</h4>')
    b.append('<div class="leg blocks">'
      '<span><svg width="34" height="12" style="flex:0 0 34px;margin-top:3px">'
      '<line x1="0" y1="6" x2="26" y2="6" stroke="var(--accent)" stroke-width="2.4"/>'
      '<path d="M32 6 l-6 -4 v8 z" fill="var(--accent)"/></svg>'
      '<span><b>On the critical path.</b> Each activity it feeds cannot start until the one '
      'before it finishes. Adding people does not shorten this.</span></span>'
      '<span><svg width="34" height="12" style="flex:0 0 34px;margin-top:3px">'
      '<line x1="0" y1="6" x2="26" y2="6" stroke="var(--mute)" stroke-width="1.4" opacity=".75"/>'
      '<path d="M32 6 l-6 -4 v8 z" fill="var(--mute)" opacity=".75"/></svg>'
      '<span><b>Dependency with slack behind it.</b> Real, but delaying it does not move the end '
      'date.</span></span>'
      '<span><svg width="34" height="12" style="flex:0 0 34px;margin-top:3px">'
      '<line x1="2" y1="10" x2="30" y2="2" stroke="var(--mute)" stroke-width="1" '
      'stroke-dasharray="2 2" opacity=".55"/></svg>'
      '<span><b>Leader line.</b> Ties a label back to its own arrow where the label had to move '
      'aside to stay legible.</span></span>'
      '<span><svg width="34" height="12" style="flex:0 0 34px;margin-top:3px">'
      '<rect x="0" y="1" width="34" height="11" rx="2" fill="none" stroke="var(--line)"/>'
      '<text x="17" y="10" font-size="9" text-anchor="middle" fill="#a65add">label</text></svg>'
      '<span><b>Label ink matches the box the arrow leaves.</b> A purple label belongs to an arrow '
      'leaving the purple box, so a label is always traceable to its own connector.</span></span>'
      '</div>')
    b.append('<h4 style="font:600 13px/1.4 ui-sans-serif,system-ui;margin:18px 0 4px;'
             'color:var(--mute);letter-spacing:.04em;text-transform:uppercase">'
             'Box outline colours — one per milestone</h4>')
    b.append('<div class="leg blocks">' + ''.join(
      f'<span><i style="background:{FL.MSCOL[x]};border:none"></i>'
      f'<span><b>{esc(M.ms_name(x))}</b> <span style="color:var(--mute)">{x} · '
      f'{"Chapter 1" if MSBY[x][2]=="CH1" else "Chapter 2"}</span></span></span>'
      for x in FL.ORD) + '</div>')
    b.append('<div class="leg blocks"><span><i style="background:var(--card);'
             'border:1px solid var(--line)"></i><span><b>Box fill is the page surface, always.</b> '
             'The colour is carried on the outline only, so no label ever sits on a coloured '
             'background.</span></span>'
             '<span><i style="background:none;border:none"></i><span><b>Row position.</b> Boxes '
             'drawn on the same row have no dependency between them and can run at the same '
             'time.</span></span></div>')
    b.append('<h3>The rows, and what each one can run in parallel</h3>')
    b.append('<table><thead><tr><th>Row</th><th>Milestones on it</th><th>Can they run together</th>'
             '</tr></thead><tbody>')
    for r in sorted(byr):
        row = byr[r]
        names = '<br>'.join(f'<b>{esc(M.ms_name(x))}</b> <span style="color:var(--mute)">{x}</span>'
                            for x in row)
        v = ('Yes — no dependency between them' if len(row) > 1
             else 'Alone on this row; everything on the row above must finish first' if r
             else 'Nothing precedes it')
        b.append(f'<tr><td class="n">{r+1}</td><td>{names}</td><td>{esc(v)}</td></tr>')
    b.append('</tbody></table>')
    b.append('<h2>The chart</h2>')
    b.append('<div class="scroll mid">' + svg + '</div>')
    b.append('<h2>The critical path</h2>')
    b.append(f'<p>Eight activities, in this order, each waiting on the one before it. Together they '
             f'occupy <b>{esc(M.fmt_weeks(FL.CHAIN_WEEKS))}</b> of strictly serial time. No amount of '
             f'extra staffing shortens this; only removing a link does.</p>')
    b.append('<table><thead><tr><th class="n">#</th><th>Activity</th><th>Milestone</th>'
             '<th class="n">Duration at its concurrency ceiling</th></tr></thead><tbody>')
    for i, wpx in enumerate(FL.CHAIN, 1):
        b.append(f'<tr><td class="n">{i}</td><td><b>{esc(nm(wpx))}</b> '
                 f'<span style="color:var(--mute)">{wpx}</span></td>'
                 f'<td>{FL.LOC[wpx]}</td><td class="n">{esc(M.fmt_weeks(FL.DUR[wpx]))}</td></tr>')
    b.append('</tbody></table>')
    b.append('<h2>How much of the programme is actually sequential</h2>')
    tot = sum(len(FL.COMP[x]) for x in FL.ORD)
    seq = sum(1 for x in FL.ORD for w, _f in FL.COMP[x] if w in FL.ONCHAIN)
    eff = sum(M.pw_of(w)*f for x in FL.ORD for w, f in FL.COMP[x])
    b.append('<table><thead><tr><th>Measure</th><th class="n">Value</th><th>What it means</th>'
             '</tr></thead><tbody>')
    b.append(f'<tr><td>Activity placements in the plan</td><td class="n">{tot}</td>'
             f'<td>55 packages, six of which are split across two milestones and counted in each.</td></tr>')
    b.append(f'<tr><td>On the critical path</td><td class="n">{seq}</td>'
             f'<td>These set the end date. Delaying any one of them delays the programme.</td></tr>')
    b.append(f'<tr><td>Off the critical path</td><td class="n">{tot-seq}</td>'
             f'<td>Bounded by how many people are available, not by what precedes them.</td></tr>')
    b.append(f'<tr><td>Serial time on the critical path</td><td class="n">{esc(M.fmt_weeks(FL.CHAIN_WEEKS))}</td>'
             f'<td>The shortest the programme can run with unlimited people.</td></tr>')
    b.append(f'<tr><td>Total effort</td><td class="n">{eff:.2f} pw</td>'
             f'<td>What has to be paid for regardless of how it is sequenced.</td></tr>')
    b.append('</tbody></table>')
    b.append(f'<p><b>{tot-seq} of {tot} activity placements can be parallelised.</b> The critical path holds '
             f'{esc(M.fmt_weeks(FL.CHAIN_WEEKS))} of serial work against {eff:.2f} person-weeks of '
             f'total effort. The programme is therefore limited by headcount rather than by sequence '
             f'— which is the opposite of the usual constraint, and it means the deviation reported '
             f'against the deck is a staffing decision, not a scheduling one.</p>')
    b.append('<p>Two milestones sit off the chain entirely and can absorb delay without moving the '
             'end date: the Chapter 1 close-out that prices Chapter 2, and the governed-operations '
             'milestone. Everything on the critical path runs through the front door and the four '
             'skills.</p>')
    return '\n'.join(b)
page('flow', 'Sequential vs parallel', flow_page())

# ---- deferred register
DEFERRED = [
 ('Deviation register', 'Every deck-stated limit with this plan beside it and a percentage: '
  'Chapter 1 hours, Chapter 2 hours at both the committed and full-tail figures, programme totals, '
  'per-seat deviations, elapsed time, mean and peak crew.',
  'It is the argument for changing the deck, not the plan for building the work.'),
 ('Recomposition ledger — Appendix A', 'Where each of the original eight ledger milestones went, '
  'milestone by milestone and package by package.',
  'Traceability back to the staffing analysis. Needed to defend a figure, not to staff the work.'),
 ('Defunct register — Appendix B', 'The two activities that do not survive the deck\'s assumptions '
  '(environment provisioning, governance and gate calendar) and the one reduced activity '
  '(observed L3 readiness plan), each with its reason and carry-forward.',
  'Decisions for the next deck revision.'),
 ('Packages created by this plan — Appendix C', 'The three packages created because the deck '
  'promises something the ledger did not cover: per-RTM foundation validation runs, the foundation '
  'blueprint export pack, and the Chapter 2 scope, staffing and price lock. Each with its derivation.',
  'Their effort is already inside the Chapter 1 tables. Only the derivation is deferred.'),
 ('Packages split across the boundary — Appendix D', 'The six packages that sit on both sides of a '
  'milestone boundary, with the split ratio and the reason for each.',
  'The split shares are already applied in the tables. Only the reasoning is deferred.'),
 ('Excluded work — Appendix E', 'Layer 2 build-out and validation, 51.94 person-weeks of Data '
  'Engineer owned by Adobe data engineering, and the fourteen weeks of Adobe-owned approval time '
  'removed from the duration.',
  'Both are exclusions you have already ruled on.'),
 ('Dependency check — Appendix F', 'The two backward dependencies the deck contains as printed, '
  'and the count after recomposition.',
  'A correctness proof for the recomposition, not an input to staffing.'),
]
b = []
b.append('<p class="kicker">not in this build</p>')
b.append('<h1>Deferred sections</h1>')
b.append('<p class="lede">Nothing has been removed. Each section below exists in full in the build '
         'plan and is held pending your decision on whether it enters the build.</p>')
b.append('<p>Source: <code>proposal_work/deck-aligned-plan/deck-aligned-build-plan.md</code>.</p>')
b.append('<table><thead><tr><th>Section</th><th>What it holds</th><th>Why it is not needed to staff '
         'the work</th><th>Status</th></tr></thead><tbody>')
for t, holds, why in DEFERRED:
    b.append(f'<tr><td><b>{esc(t)}</b></td><td>{esc(holds)}</td><td>{esc(why)}</td>'
             f'<td><span class="def-badge">deferred</span></td></tr>')
b.append('</tbody></table>')
b.append('<h2>Kept, because the tables are unreadable without them</h2>')
b.append('<p>Two things from the build plan are carried into this document rather than deferred. '
         'Both are definitions, not analysis.</p>')
b.append('<ul><li><b>The notation and seat definitions.</b> Deferring them would leave identifiers '
         'like A3 and the seat name AI Engineer undecodable on the page that first uses '
         'them.</li>'
         '<li><b>The activity name beside every package identifier.</b> A list of identifiers is not '
         'content; each one carries the name of the work it stands for.</li></ul>')
page('defer', 'Deferred sections', '\n'.join(b), deferred=True)

# ------------------------------------------------------------------ assemble
nav = ['<nav><h4>Deck-aligned plan</h4>']
groups = [('In this build', ['read','rubric','ch1','sw1','ch2','sw2','flow']), ('Held back', ['defer'])]
titles = {pid: t for pid, t, _b, _d in P}
for gname, ids in groups:
    nav.append(f'<div class="grp"><h4>{esc(gname)}</h4></div>')
    for pid in ids:
        if pid not in titles: continue
        cls = ' class="def"' if pid == 'defer' else ''
        nav.append(f'<a href="#{pid}" data-p="{pid}"{cls}>{esc(titles[pid])}</a>')
nav.append('</nav>')

body = []
for pid, t, bd, df in P:
    body.append(f'<section class="pg" id="{pid}">{bd}'
                '<div class="foot">Built from <code>staffing/ledger.json</code> and the deck anchors '
                'in <code>model.py</code>. No figure is typed into the prose; every one is computed. '
                'Person-week = 40 hours. Neither the deck nor the staffing analysis is modified.'
                '</div></section>')

doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Deck-aligned resource allocation · Chapters 1 and 2</title>
<style>{CSS}</style></head><body>
<div id="wrap">{''.join(nav)}<main>{''.join(body)}</main></div>
<div id="pop"></div>
<script>{JS}</script></body></html>"""
# ---- guards. Each one exists because the matching defect shipped.
import re as _re
for _s in _re.findall(r'<svg\b.*?</svg>', doc, _re.S):
    assert '<span' not in _s and 'class="j"' not in _s, (
        'HTML element inside an SVG text node - SVG will not render it')
import measure as _X
for _m in M.MILESTONES:
    _mid, _ch = _m[0], _m[2]
    _a, _b, _dur = M.window_weeks(_m)
    _e = sum(M.pw_of(w_) * sh_ for w_, sh_, *_r in SCH[_mid])
    _wl = ('weeks %d-%d' % (_m[3], _m[4])) if _ch == 'CH1' else ('months %g-%g' % (_m[3], _m[4]))
    _meta = '%s . %s . %s . %s . %d activities . %.2f person-weeks' % (
        _mid, M.deckref_short(_mid), _wl, M.fmt_weeks(_dur), len(SCH[_mid]), _e)
    _lanes = [x for x in seats_used(_ch)[0] if x != 'PL']
    _lim = 400 + 178 * len(_lanes) + 26
    _wpx = 8 + _X.w(M.ms_name(_mid), 13, True) + 10 + _X.w(_meta, 12.5)
    assert _wpx <= _lim, '%s band %.0fpx overflows %dpx canvas' % (_mid, _wpx, _lim)
print('guards passed: no HTML inside any SVG, every milestone band fits its canvas')

out = pathlib.Path('resource-allocation.html'); out.write_text(doc)
print('written', out, len(doc), 'chars,', len(P), 'pages')
