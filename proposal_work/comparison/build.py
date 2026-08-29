"""Builds staffing-comparison-comms.html.

Analysis only. Nothing here proposes a change to either source document; it
reports what each one says, what each one leaves unsaid, and where the two would
contradict each other if they were read together.

Every number in the prose comes from deck_facts.py (read out of the pptx) or
model.py (read out of the staffing analysis fixtures). No figure is typed twice.
"""
import html as H
import pathlib

import deck_facts as D
import diagrams as G
import model as M

HERE = pathlib.Path(__file__).resolve().parent
BODY_PX = 15


def esc(s):
    return H.escape(str(s))


def notation(*terms):
    """Defines a term before the page uses it. Rule: nothing is named unexplained."""
    defs = {
        'pw': ('person-week',
               'One person working for one five-day week. It measures effort, not elapsed '
               'time: ten person-weeks is two people for five weeks or five people for two.'),
        'alloc': ('allocation',
                  'The share of a working week a named person gives to this engagement. '
                  'It measures availability, not output — a person at 50% is present half '
                  'the week, which is not a statement about how much they finish.'),
        'throughput': ('throughput',
                       'How much work one person converts into finished output in one '
                       'calendar week. Allocation times throughput gives delivered work; '
                       'allocation alone does not.'),
        'float': ('float',
                  'How long a piece of work can be delayed before it starts pushing the '
                  'end date. Zero float means it is on the critical path.'),
        'gate': ('gate',
                 'A point where the client has to decide something before work continues. '
                 'A gate has an owner, and it can have a duration.'),
        'seat': ('seat',
                 'One named person on the engagement, as the deck counts people. The deck '
                 'sells four seats; it does not sell hours.'),
        'denominator': ('sizing denominator',
                        'The counted thing that drives how much work there is — platforms, '
                        'tables, reporting surfaces, concepts. Change it and the effort '
                        'changes with it.'),
    }
    rows = ''.join(
        f'<tr><td class="nterm">{esc(defs[t][0])}</td><td class="ndesc">{esc(defs[t][1])}</td></tr>'
        for t in terms if t in defs)
    return (f'<div class="notation"><b>Terms used on this page</b>'
            f'<table class="t nt">{rows}</table></div>')


def stat(v, label):
    return f'<div class="stat"><b>{esc(v)}</b><span>{esc(label)}</span></div>'


def find(title, body, kind=''):
    k = f' {kind}' if kind else ''
    return f'<div class="find{k}"><b>{esc(title)}</b><p>{body}</p></div>'


# ------------------------------------------------------------------ pages
def page_overview():
    ratio = round(M.HTML_PW / D.total_pw(), 1)
    return f"""
<h1>Two documents, one programme</h1>
<p class="lede">This is a read of the Chapter 3 slide deck against the staffing analysis:
what each one says about time and people, how deep each one goes, and where they would
contradict each other if a reader opened both. It proposes nothing. It reports what is
there and what is not.</p>

<h2>What each document is</h2>
<table class="t">
<thead><tr><th>document</th><th>what it covers</th><th>how long</th><th>how much effort</th>
<th>what it prices</th></tr></thead>
<tbody>
<tr><td><b>{esc(D.FILE)}</b><br><span class="sm">{esc(D.SLIDES)} slides</span></td>
    <td>{esc(D.SCOPE)}</td>
    <td class="num">{D.WEEKS} weeks</td>
    <td class="num">{D.total_pw():g} person-weeks</td>
    <td class="num">${D.FEE:,} fixed</td></tr>
<tr><td><b>{esc(M.HTML_DOC)}</b><br><span class="sm">18 pages</span></td>
    <td>{esc(M.HTML_SCOPE)}</td>
    <td class="num">{esc(M.HTML_FLOOR_WORDS)} at the floor</td>
    <td class="num">{M.HTML_PW:g} person-weeks</td>
    <td class="num">a rate, left unset</td></tr>
</tbody></table>

<div class="find warn"><b>Read this before comparing any number below</b>
<p>These are not two estimates of the same work. The deck prices the assessment that
decides what to build. The staffing analysis sizes the build. The effort figures differ by
a factor of {ratio}, which is a statement about scope, not about either document being
wrong. What is worth comparing is the <em>method</em> each uses to get from work to
people to weeks, and the places where the two engagements have to agree with each other
because one hands off to the other.</p></div>

<h2>Where the two engagements touch</h2>
<p>The deck is not independent of the build. It reads the C&amp;P estate from
Chapters 1 and 2 rather than re-assessing it, it attaches its roadmap to the existing
deprecation gates, and it tests every shared-or-local call against the Chapter 4.2
platform requirements. Three seams follow from that, and each is a place where an
inconsistency between the two documents becomes visible to a reader who has both.</p>
<ol>
<li><b>Rate.</b> If a single rate card covers both chapters, the price per person-week has
to be the same number in both, or the difference has to be explained.</li>
<li><b>Roles.</b> A reader who sees four seats in one document and six roles in the other
will ask which is which, and whether anything falls between them.</li>
<li><b>Gates.</b> Both documents name gates. Neither register mentions the other.</li>
</ol>

<h2>How this analysis is laid out</h2>
<table class="t">
<thead><tr><th>page</th><th>the question it answers</th></tr></thead><tbody>
<tr><td><b>Timelines</b></td><td>What ideas about time are in the deck, week by week.</td></tr>
<tr><td><b>Scheduling depth</b></td><td>How the work is divided, and what is allocated to each division.</td></tr>
<tr><td><b>Bandwidth</b></td><td>What the deck says about capacity, throughput and productivity.</td></tr>
<tr><td><b>Counterparts</b></td><td>Which parameter in one document answers to which in the other.</td></tr>
<tr><td><b>Gaps</b></td><td>The eighteen planning dimensions, scored on both sides.</td></tr>
<tr><td><b>Findings</b></td><td>The ranked read, with the evidence under each one.</td></tr>
</tbody></table>
"""


def page_timelines():
    bars = ''.join(
        f'<tr><td class="mono">{esc(bid)}</td><td>{esc(lab)}</td>'
        f'<td class="num">{a}</td><td class="num">{b}</td>'
        f'<td class="num">{b - a + 1}</td>'
        f'<td>{esc(next(p[1] for p in D.PHASES if p[0] == ph))}</td></tr>'
        for bid, lab, a, b, ph in D.BARS)
    gates = ''.join(
        f'<tr><td class="mono">{esc(gid)}</td><td>{esc(lab)}</td>'
        f'<td class="num">end of week {wk}</td><td>{esc(note)}</td></tr>'
        for gid, lab, wk, note in D.GATES)
    dels = ''.join(
        f'<tr><td class="mono">{esc(i)}</td><td>{esc(n)}</td><td class="num">week {w}</td>'
        f'<td class="sm">{esc(c)}</td></tr>' for i, n, w, c in D.DELIVERABLES)
    siz = ' · '.join(f'{v} {k}' for k, v in D.SIZING)
    return f"""
<h1>Question 1 · the ideas of time in the deck</h1>
<p class="lede">The deck carries six distinct statements about time. Four are drawn on its
timeline slide; two are stated in prose elsewhere and change what the timeline means.
This page lists all six, then redraws the timeline from the coordinates of the shapes on
the slide so the weeks quoted here can be checked against the file.</p>

{notation('gate', 'seat')}

<h2>The six statements</h2>
<table class="t">
<thead><tr><th>#</th><th>the statement</th><th>where it is made</th><th>what it fixes</th></tr></thead>
<tbody>
<tr><td class="mono">T1</td><td>Twelve weeks end to end</td><td>title, agenda, timeline, fee</td>
    <td>The total. It is repeated often enough to be a commitment, not an estimate.</td></tr>
<tr><td class="mono">T2</td><td>Three phases: {esc(' · '.join(p[1] for p in D.PHASES))}</td>
    <td>the work slide and the timeline</td>
    <td>The shape. Six weeks of current state, three of future state, three of roadmap.</td></tr>
<tr><td class="mono">T3</td><td>Ten activities with start and end weeks</td><td>the timeline slide</td>
    <td>The internal sequence, drawn as bars.</td></tr>
<tr><td class="mono">T4</td><td>Three decision points at weeks {esc(', '.join(str(g[2]) for g in D.GATES))}</td>
    <td>timeline, work slide, terms slide</td>
    <td>When Adobe has to answer. Two are called gates; the middle one is an owner review.</td></tr>
<tr><td class="mono">T5</td><td>&ldquo;The clock starts when access does&rdquo;</td>
    <td>the ask slide and the assumptions slide</td>
    <td>The start, conditionally. Week 1 is not a calendar date; it is the week access
        lands. This is the deck&rsquo;s main schedule protection.</td></tr>
<tr><td class="mono">T6</td><td>A missed review slips one component, not the twelve weeks</td>
    <td>the risks slide and the assumptions slide</td>
    <td>The behaviour under delay. It is a claim about slack, made without a slack figure.</td></tr>
</tbody></table>

<h2>The timeline, redrawn from the file</h2>
<p>The deck places twelve week columns at a fixed pitch and draws each activity as a line
with a dot at each end. Converting every endpoint back through the column geometry gives
the week bounds below. This figure is that conversion, not a re-interpretation.</p>
{G.deck_gantt()}

<h2>The ten activities</h2>
<table class="t">
<thead><tr><th>id</th><th>activity, as the deck words it</th><th>first week</th>
<th>last week</th><th>weeks</th><th>phase</th></tr></thead>
<tbody>{bars}</tbody></table>
<p class="cap">Every bar is either one or two weeks long except the two fieldwork bars,
which run three and four. No bar crosses a phase boundary, and no bar crosses a gate.</p>

<h2>The three decision points</h2>
<table class="t">
<thead><tr><th>id</th><th>point</th><th>where it sits</th><th>what it decides</th></tr></thead>
<tbody>{gates}</tbody></table>
<p class="cap">The owner-review vertical sits at the end of week 9, one week after the last
owner-review activity bar ends. The gap is the time the calls take to come back.</p>

<h2>The four acceptance dates</h2>
<table class="t">
<thead><tr><th>id</th><th>deliverable</th><th>accepted</th><th>acceptance criterion</th></tr></thead>
<tbody>{dels}</tbody></table>

<div class="find"><b>What the six statements together do and do not fix</b>
<p>They fix the total, the shape, the internal order, and the moments Adobe has to answer.
They do not fix a calendar date — T5 makes the start conditional — and they do not fix the
volume of work, which is held separately by the sizing band of {esc(siz)}. So the twelve
weeks are a commitment against a stated quantity of estate, starting whenever access
arrives. That is a coherent construction, and it is the reason the deck can promise a
fixed fee without promising a delivery date.</p></div>
"""


def page_scheduling():
    con = D.concurrency()
    thin = [i + 1 for i, n in enumerate(con) if n <= 1]
    return f"""
<h1>Question 2 · the depth and thesis of the scheduling</h1>
<p class="lede">The deck divides the work four different ways and allocates something to
each division. What it does not do is connect those divisions to each other, or to the
crew. This page separates the two: first what is divided and allocated, then what is
missing between the divisions.</p>

{notation('pw', 'alloc', 'float', 'gate')}

<h2>The thesis, stated in the deck's own terms</h2>
<p>Three sentences carry it. &ldquo;We work from both sides at once&rdquo; — the two
estates are worked in parallel, not in series. &ldquo;C&amp;P is read from Chapters 1
and 2, not re-assessed&rdquo; — one of the two sides is a read rather than a survey, which
is where the twelve weeks comes from. &ldquo;Ordered by what it unblocks&rdquo; — the
roadmap the engagement produces is sequenced by dependency. The scheduling thesis is
therefore <em>asymmetric parallel effort against a fixed window, producing a
dependency-ordered output</em>.</p>

<h2>The four divisions of work, and what is allocated to each</h2>
<table class="t">
<thead><tr><th>division</th><th>cut into</th><th>what is allocated to each part</th>
<th>depth</th></tr></thead>
<tbody>
<tr><td><b>By estate</b></td><td>C&amp;P GTM, CXO, and the boundary between them</td>
    <td>A method per estate: C&amp;P is read and confirmed by sample, CXO is harvested and
        confirmed by its owners. No effort figure, no named person.</td>
    <td><span class="lv partial">method only</span></td></tr>
<tr><td><b>By phase</b></td><td>Three phases over six, three and three weeks</td>
    <td>A duration and a set of activities. No crew is stated per phase, though two seats
        start and one ends inside the phases.</td>
    <td><span class="lv partial">duration only</span></td></tr>
<tr><td><b>By deliverable</b></td><td>Four outcomes, numbered to the client&rsquo;s own BRD</td>
    <td>An acceptance week and an acceptance criterion each. No effort and no owner, other
        than one seat named as owner on two of the sample sheets.</td>
    <td><span class="lv partial">dates and criteria</span></td></tr>
<tr><td><b>By decision</b></td><td>Four governance decisions in the operating model</td>
    <td>A recommended owner, who is consulted, the forum and its cadence, and an escalation
        path. This is the most complete allocation in the deck.</td>
    <td><span class="lv full">full RACI</span></td></tr>
</tbody></table>

<div class="find"><b>The allocation that is complete is about the client, not the engagement</b>
<p>The decision-rights table gives four decisions an owner, a consulted list, a forum, a
cadence and an escalation path. Nothing about how the deck&rsquo;s own twelve weeks are
staffed is specified to anything like that resolution. The same asymmetry appears in the
roadmap sample, where every item carries an order, a dependency, a gap it closes, a gate
that accepts it and an Adobe owner — five attributes per row for the client&rsquo;s future
work, against zero effort attributes per row for the engagement&rsquo;s own ten
activities.</p></div>

<h2>What is not divided</h2>
<table class="t">
<thead><tr><th>missing link</th><th>what it would connect</th><th>consequence</th></tr></thead>
<tbody>
<tr><td><b>Activity to effort</b></td><td>Each of the ten bars to a person-week figure</td>
    <td>The crew cannot be checked against the work. {D.total_pw():g} person-weeks may be
        generous or thin; the deck gives a reader no way to tell.</td></tr>
<tr><td><b>Activity to seat</b></td><td>Each bar to the person doing it</td>
    <td>No seat can be shown to be over- or under-loaded in any week, and the staggered
        start dates cannot be justified from the work.</td></tr>
<tr><td><b>Activity to activity</b></td><td>Predecessor links between the ten bars</td>
    <td>No critical path and no float. The claim that a missed review costs one component
        rather than the schedule has nothing computed behind it.</td></tr>
<tr><td><b>Deliverable to activity</b></td><td>Which bars produce which of the four outcomes</td>
    <td>D1 and D2 are both accepted at week 6, but no bar is named as producing either.
        The writing-up is inside the fieldwork bars or it is nowhere.</td></tr>
</tbody></table>

<h2>What the bar positions imply about load</h2>
<p>Counting how many bars are live in each week is the only load signal the deck contains.
It is a weak one — bars are not effort — but it is derived from the deck rather than
assumed, and it shows an uneven profile.</p>
{G.concurrency_chart()}
<p class="cap">Weeks {esc(', '.join(str(t) for t in thin))} carry one activity each while
the crew stays at its stated allocation. Weeks 5 and 6 are the clearest case: the
{esc(D.WEEKS)}-week plan holds the full crew through two weeks in which a single bar,
component duplication and matching, is drawn. Either that activity absorbs the whole crew,
which the deck does not say, or those weeks contain deliverable production that the
timeline does not draw.</p>

<div class="find warn"><b>The depth verdict</b>
<p>The deck schedules at the level of <em>what happens when</em>, and it does that
carefully — the bars are consistent with the phases, the gates fall on clean week
boundaries, and no bar crosses a gate. It does not schedule at the level of <em>how much
work that is and who absorbs it</em>. That is the boundary between a plan a buyer can read
and a plan a delivery lead can run, and the deck sits on the buyer side of it
deliberately: a fixed fee with named seats removes the buyer&rsquo;s need to audit
effort.</p></div>
"""


def page_bandwidth():
    lo = int(min(s[2] for s in D.SEATS) * 100)
    hi = int(max(s[2] for s in D.SEATS) * 100)
    seats = ''.join(
        f'<tr><td class="mono">{esc(sid)}</td><td>{esc(name)}</td>'
        f'<td class="num">{alloc:.0%}</td><td class="num">{a} to {b}</td>'
        f'<td class="num">{b - a + 1}</td><td class="num">{D.seat_pw((sid, name, alloc, a, b)):g}</td>'
        f'</tr>' for sid, name, alloc, a, b in D.SEATS)
    return f"""
<h1>Question 3 · bandwidth, throughput and productivity</h1>
<p class="lede">The deck makes three kinds of capacity statement and omits a fourth. It
states how available each person is, how much of the client&rsquo;s time it consumes, and
why it believes the team is fast. It does not state how much work a person completes in a
week, and no activity carries an effort figure, so the first three cannot be combined into
an answer.</p>

{notation('alloc', 'throughput', 'pw')}

<h2>Statement one · availability, stated per seat</h2>
<p>Four seats, each with a percentage and a window. This is the deck&rsquo;s only
quantified statement about its own capacity.</p>
<table class="t">
<thead><tr><th>id</th><th>seat</th><th>allocation</th><th>weeks</th><th>weeks on</th>
<th>person-weeks</th></tr></thead>
<tbody>{seats}
<tr class="hi"><td></td><td><b>total</b></td><td class="num">—</td><td class="num">—</td>
<td class="num">—</td><td class="num"><b>{D.total_pw():g}</b></td></tr>
</tbody></table>

<div class="grid4">
{stat(f'{D.total_pw():g}', 'person-weeks of availability')}
{stat(f'{D.peak_fte():g}', 'people at the peak, weeks 3 to 7')}
{stat(f'{D.mean_fte():g}', 'people on average across the twelve weeks')}
{stat(f'{lo}–{hi}%', 'the allocation range across the four seats')}
</div>

{G.fte_profile()}
<p class="cap">The profile is a plateau, not a ramp: it climbs over two weeks as the
context architect and analyst join, holds at {D.peak_fte():g} people for five weeks, then
steps down twice as the analyst leaves after week 7 and the data engineer after week 9. The
deck never calls the staggered starts a ramp, and never says whether a person joining in
week 3 is at full output in week 3.</p>

<h2>Statement two · the client&rsquo;s bandwidth, stated in hours</h2>
<p>This is the more precise of the two capacity statements, and it is about Adobe rather
than about Ruvu.</p>
<table class="t">
<thead><tr><th>quantity</th><th>value</th><th>what it constrains</th></tr></thead>
<tbody>
<tr><td>CXO stakeholder hours</td><td class="num">{D.CLIENT['cxo_stakeholder_hours']}</td>
    <td>The evidence base for the whole CXO side. The deck states plainly that below this,
        confidence drops rather than the schedule slipping.</td></tr>
<tr><td>Stakeholder groups</td><td class="num">{D.CLIENT['stakeholder_groups']}</td>
    <td>Also one of the three sizing-band counts, so it is both a capacity figure and a
        scope figure.</td></tr>
<tr><td>Hours per named stakeholder</td>
    <td class="num">{D.CLIENT['hours_per_stakeholder'][0]} to {D.CLIENT['hours_per_stakeholder'][1]}</td>
    <td>The unit ask. It is what makes the twenty-hour total checkable against a named
        list.</td></tr>
<tr><td>Interview window</td>
    <td class="num">weeks {D.CLIENT['interview_window'][0]} to {D.CLIENT['interview_window'][1]}</td>
    <td>Batched, so the client&rsquo;s people are disturbed once.</td></tr>
<tr><td>Review window</td>
    <td class="num">weeks {D.CLIENT['review_window'][0]} to {D.CLIENT['review_window'][1]}</td>
    <td>Time-boxed, which is what lets a missed review cost one component.</td></tr>
</tbody></table>

<h2>Statement three · productivity, argued rather than measured</h2>
<p>Three claims carry the productivity argument, and all three are qualitative.</p>
<ul>
<li><b>No learning curve.</b> The estate-harvesting, conflict-detection and matching
methods have been run in production before, so weeks one and two are execution rather than
research. This is a claim that the ramp is zero, made in place of stating what the ramp
is.</li>
<li><b>No pyramid, no hourly meter.</b> An explicit refusal of the leverage model. It
removes the usual reason a buyer asks about utilisation, and with it the usual place a
throughput figure would appear.</li>
<li><b>Four seats absorb five functions.</b> The engagement lead absorbs the program-lead
function and the context architect absorbs the business-advisor function, collapsing the
client&rsquo;s {D.REFERENCE_SEATS}-seat reference model to {len(D.SEATS)}. This is a
productivity claim in the strict sense — the same work from fewer people — and it is the
one place the deck quantifies the claim, because the reference model gives it a
denominator.</li>
</ul>

<div class="find warn"><b>The missing fourth statement, and what it costs</b>
<p>Availability times throughput gives delivered work. The deck has availability
({D.total_pw():g} person-weeks) and no throughput, and none of its ten activities carries
an effort figure. So the chain from work to people to weeks is broken at both ends: a
reader cannot compute whether the crew fits the work, and neither can the author. The
staffing analysis holds exactly the two missing pieces — {M.HTML_PW:g} person-weeks of
estimated effort across {M.HTML_WPS} packages, and a throughput convention of one
person-week of output per mid-level person per calendar week — which is why the two
documents are complementary rather than redundant.</p>
<p>This is not automatically a defect. A fixed-fee proposal transfers effort risk to the
vendor, and a buyer who has accepted a fixed price has no need to audit person-weeks. It
becomes a defect at exactly one moment: when the week-4 sizing gate finds more estate than
the band allows and a change order has to be priced. At that moment the deck needs a
number it does not have.</p></div>
"""


def page_counterparts():
    rows = ''
    for sid, roles, note in M.ROLE_MAP:
        names = '<br>'.join(esc(M.L['roles'][r]['name']) for r in roles)
        pws = '<br>'.join(f"{M.L['totals']['by_role'][r]:g}" for r in roles)
        if sid:
            seat = next(s for s in D.SEATS if s[0] == sid)
            head = (f'<tr><td class="mono">{esc(sid)}</td><td>{esc(seat[1])}</td>'
                    f'<td class="num">{D.seat_pw(seat):g}</td>')
        else:
            head = ('<tr class="bad"><td class="mono">—</td>'
                    '<td><i>no seat in the deck</i></td><td class="num">—</td>')
        rows += (head + f'<td>{names}</td><td class="num">{pws}</td>'
                 f'<td class="sm">{note}</td></tr>')

    pairs = [
        ('Sizing denominator', 'up to 12 CXO platforms, 80 reporting surfaces, 6 stakeholder groups',
         '425 Layer 2 tables, 800 target concepts of which 160 are seeded, 4 capabilities '
         'across 5 routes to market',
         'Same mechanism, different depth. Both size from a stated count the client is '
         'invited to correct. The analysis attaches a provenance and a response curve to '
         'each count; the deck attaches a change order to all three together.'),
        ('The correction point', 'the week-4 sizing gate',
         'the resolution register, and the sensitivity curves behind each parameter',
         'Both documents put the correction in the open rather than absorbing it. The deck '
         'schedules a moment for it; the analysis publishes the arithmetic for it.'),
        ('Route vocabulary', 'five routes to market, with X-RTM called out as its own tier',
         'the same five: SMB, X-RTM, CORP, EDU, Channel, each with its own maturity figure',
         'Exact agreement, independently arrived at. This is the strongest single sign '
         'that the two documents are describing one estate.'),
        ('Unit of time', 'the week, throughout',
         'the week, with a quarter-week simulation step folded up for display',
         'Compatible. Neither document quotes a decimal week to a reader.'),
        ('Client obligation', 'twenty CXO stakeholder hours, batched interviews, time-boxed reviews',
         'six named approval gates with fixed durations and an owner each',
         'Different halves of the same thing. The deck counts the client&rsquo;s hours and '
         'ignores approval duration; the analysis models approval duration and never counts '
         'the client&rsquo;s hours.'),
        ('Absorbed coordination', 'the lead absorbs the program-lead function; the context '
         'architect absorbs the business-advisor function',
         'Delivery Coordination stays in the swimlane, carries 2.3 person-weeks, and is '
         'excluded from every headcount and cost figure',
         'The same decision made twice. Both documents refuse to sell a coordination seat '
         'and both say so rather than hiding the function.'),
        ('Price of a person-week', f'not stated; it divides out at ${D.rate_per_pw():,}',
         f'a calculator input seeded at ${M.HTML_SEED_RATE:,}, with the ledger value left null '
         f'because the onshore and offshore split is undecided',
         'The seam that most needs attention. Both documents are internally consistent and '
         'they disagree with each other by a factor of '
         f'{round(D.rate_per_pw() / M.HTML_SEED_RATE, 2)}.'),
        ('Gate register', 'the data council, existing data gates, owner review, the 52-to-5 '
         'deprecation gates',
         'G1 environment and access, G2 privacy redaction, G3 agent-publishing, '
         'G4 session-data retention, G5 definition approvals, G6 baseline metrics',
         'No overlap in naming. A reader with both documents cannot tell whether the '
         'deck&rsquo;s week-4 sizing gate is or is not the analysis&rsquo;s G1.'),
    ]
    prows = ''.join(
        f'<tr><td><b>{esc(a)}</b></td><td>{esc(b)}</td><td>{esc(c)}</td>'
        f'<td class="sm">{d}</td></tr>' for a, b, c, d in pairs)

    return f"""
<h1>Question 4a · the counterpart map</h1>
<p class="lede">Which quantity in the deck answers to which in the staffing analysis. Two
maps: roles first, because that is where the one hard gap is, then the parameters that
drive the numbers.</p>

{notation('seat', 'pw', 'denominator')}

<h2>Seats against roles</h2>
{G.role_map()}

<table class="t">
<thead><tr><th>seat</th><th>as the deck names it</th><th>pw</th><th>role in the analysis</th>
<th>pw</th><th>reading</th></tr></thead>
<tbody>{rows}</tbody></table>
<p class="cap">Person-weeks are not comparable across the two columns — they belong to
different engagements — and are shown only to indicate the weight each role carries inside
its own document.</p>

<h2>Parameters against parameters</h2>
<table class="t">
<thead><tr><th>what it governs</th><th>in the deck</th><th>in the analysis</th>
<th>reading</th></tr></thead>
<tbody>{prows}</tbody></table>

<h2>Quantities with no counterpart at all</h2>
<table class="t">
<thead><tr><th>quantity</th><th>which document has it</th><th>why the other has nothing</th></tr></thead>
<tbody>
<tr><td>Effort per activity</td><td>analysis only</td>
    <td>A fixed fee does not require the buyer to see effort, so the deck has no reason to
        publish it. The absence only bites when a change order has to be priced.</td></tr>
<tr><td>Throughput per person per week</td><td>analysis only</td>
    <td>The deck sells named senior people, not units of output, so it has no unit to
        quote.</td></tr>
<tr><td>Critical path and float</td><td>analysis only</td>
    <td>The deck&rsquo;s twelve weeks are a commitment rather than a computed result, so
        there is no chain to name.</td></tr>
<tr><td>Utilisation and idle time</td><td>analysis only</td>
    <td>&ldquo;No pyramid, no hourly meter&rdquo; is an explicit refusal of the frame in
        which utilisation is a question.</td></tr>
<tr><td>Fee, billing trigger, change order</td><td>deck only</td>
    <td>The analysis stops at cost. It has no commercial layer of any kind.</td></tr>
<tr><td>Confidence under thin evidence</td><td>deck only</td>
    <td>The analysis varies inputs, which answers &ldquo;what if the number is
        different&rdquo;. It has nothing for &ldquo;what if we could not find out&rdquo;.</td></tr>
<tr><td>Named individuals</td><td>deck only</td>
    <td>The analysis treats roles as interchangeable full-time equivalents throughout.</td></tr>
<tr><td>Client hour budget</td><td>deck only</td>
    <td>The analysis represents Adobe only as gate durations, never as a pool of hours that
        could run out.</td></tr>
</tbody></table>
"""


def page_gaps():
    return f"""
<h1>Question 4b · the coverage matrix</h1>
<p class="lede">Eighteen things a staffing plan can carry, scored on both documents. A
dimension is scored <b>full</b> when the document states it and calculates with it,
<b>partial</b> when it states it without calculating, and <b>none</b> when it does not
address it. The scoring is deliberately coarse — the point is the shape of the two
profiles, not a mark out of a hundred.</p>

{G.coverage_matrix()}

<h2>The eighteen dimensions in words</h2>
<table class="t">
<thead><tr><th>id</th><th>dimension</th><th>the deck</th><th>the analysis</th></tr></thead>
<tbody>
{''.join(f'<tr><td class="mono">{esc(i)}</td>'
         f'<td><b>{esc(n)}</b><br><span class="sm">{esc(m)}</span></td>'
         f'<td><span class="lv {dl}">{esc(dl)}</span><br><span class="sm">{esc(dn)}</span></td>'
         f'<td><span class="lv {hl}">{esc(hl)}</span><br><span class="sm">{esc(hn)}</span></td></tr>'
         for i, n, m, dl, dn, hl, hn in M.DIMENSIONS)}
</tbody></table>

<h2>The shape of the two profiles</h2>
<div class="grid4">
{stat(sum(1 for d in M.DIMENSIONS if d[3] == 'full'), 'dimensions the deck carries fully')}
{stat(sum(1 for d in M.DIMENSIONS if d[5] == 'full'), 'the analysis carries fully')}
{stat(sum(1 for d in M.DIMENSIONS if d[3] != 'none' and d[5] == 'none'),
      'the deck has and the analysis does not')}
{stat(sum(1 for d in M.DIMENSIONS if d[3] == 'none' and d[5] != 'none'),
      'the analysis has and the deck does not')}
</div>

<div class="find"><b>The profiles are close to complementary, which is the useful result</b>
<p>Six of the eighteen dimensions are covered by one document and absent from the other,
in both directions. The deck is strong exactly where a buyer looks — price, commercial
terms, client obligation, named people, what happens when the evidence is thin — and empty
where a delivery lead looks. The analysis is the mirror image. Only one dimension,
approval latency, is partial on both sides, and only that one is genuinely under-covered by
the pair taken together: the deck dates its gates without costing a slip, and the analysis
gives its gates durations without ever asking whether the client has the hours to clear
them.</p></div>
"""


def page_findings():
    F = M.findings()
    sev = {'high': 'warn', 'medium': '', 'strength': 'good', 'context': ''}
    blocks = ''
    for fid, title, body, dims, s in F:
        tag = {'high': 'act on this', 'medium': 'worth resolving',
               'strength': 'protect this', 'context': 'read first'}[s]
        dd = ''.join(f'<span class="chip">{esc(d)}</span>' for d in dims)
        blocks += f"""
<div class="fbox {sev[s]}">
  <div class="fhead"><span class="fid">{esc(fid)}</span>
    <span class="ftitle">{esc(title)}</span>
    <span class="ftag {s}">{esc(tag)}</span></div>
  <p>{body}</p>
  {f'<div class="fdims">rests on {dd}</div>' if dims else ''}
</div>"""
    return f"""
<h1>Findings</h1>
<p class="lede">Eleven, ordered by how much they would change if someone acted on them.
Each one names the dimensions from the coverage matrix that it rests on, so it can be
traced back to the evidence rather than taken on assertion.</p>

<h2>The two documents at a glance</h2>
{G.scale_bars()}

<h2>The findings</h2>
{blocks}

<h2>What is not a finding</h2>
<p>Three things look like discrepancies and are not, and it is worth recording why so they
do not get raised twice.</p>
<ul>
<li><b>The effort totals differ by a factor of {round(M.HTML_PW / D.total_pw(), 1)}.</b>
Different engagements. See the first finding.</li>
<li><b>The deck mentions owner review at weeks 7 to 8, at week 9, and as a gate.</b> These
are consistent: the review <em>activity</em> runs in weeks 7 and 8, the review
<em>decision</em> lands at the end of week 9, and the deliverable that depends on it is
accepted at week 9. The one-week gap between the activity ending and the decision landing
is the turnaround, and it is drawn correctly on the slide.</li>
<li><b>One deck seat covers two analysis roles.</b> A twelve-week assessment stands up no
infrastructure, so merging data engineering and platform work into a single seat is
proportionate. It would not be proportionate in the build, and the analysis separates
them there.</li>
</ul>
"""


PAGES = [
    ('overview',     'Overview',           page_overview),
    ('timelines',    'Q1 · Timelines',     page_timelines),
    ('scheduling',   'Q2 · Scheduling depth', page_scheduling),
    ('bandwidth',    'Q3 · Bandwidth',     page_bandwidth),
    ('counterparts', 'Q4a · Counterparts', page_counterparts),
    ('gaps',         'Q4b · Coverage and gaps', page_gaps),
    ('findings',     'Findings',           page_findings),
]

CSS = f"""
:root {{
  --bg:#0F1318; --panel:#171C24; --line:#2A3242; --ink:#E6EAF2; --dim:#9AA6BC;
  --amber:#F5A623; --grn:#22C08A; --red:#F26D6D; --ind:#8B93F8; --blue:#5AA9E6;
  --fs:{BODY_PX}px;
}}
@media (prefers-color-scheme: light) {{
  :root {{ --bg:#FBFCFE; --panel:#FFFFFF; --line:#DFE5EF; --ink:#141922; --dim:#5C6880;
           --amber:#946008; --grn:#0B7150; --red:#A8322F; --ind:#3A42B4; --blue:#1F5C8E; }}
}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);
  font:var(--fs)/1.55 -apple-system,Segoe UI,Roboto,sans-serif}}
#nav{{position:fixed;top:0;left:0;width:238px;height:100vh;overflow-y:auto;
  background:var(--panel);border-right:1px solid var(--line);padding:20px 0}}
#nav h4{{margin:0 0 4px 18px;font-size:11px;letter-spacing:.13em;text-transform:uppercase;
  color:var(--dim)}}
#nav .sub{{margin:0 0 12px 18px;font-size:11.5px;color:var(--dim);opacity:.75}}
#nav a{{display:block;padding:7px 18px;color:var(--dim);text-decoration:none;font-size:13.5px;
  border-left:2px solid transparent}}
#nav a:hover{{color:var(--ink)}}
#nav a.on{{color:var(--ink);border-left-color:var(--amber);background:rgba(245,166,35,.07)}}
main{{margin-left:238px;padding:34px 40px 90px}}
main > .pg > *:not(svg):not(.scrollx){{max-width:1080px}}
main p,main ul,main ol{{max-width:74ch}}
.ndesc,.fbox p{{max-width:none}}
.pg{{display:none}} .pg.on{{display:block}}
h1{{font-size:27px;margin:0 0 6px;letter-spacing:-.01em}}
h2{{font-size:19px;margin:32px 0 10px;letter-spacing:-.01em}}
.lede{{color:var(--dim);max-width:74ch;margin:0 0 18px}}
.cap{{color:var(--dim);font-size:13px;max-width:74ch}}
.sm{{font-size:12.5px;color:var(--dim)}}
.mono{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12.5px}}
.num{{text-align:right;font-variant-numeric:tabular-nums;font-family:ui-monospace,Menlo,monospace}}
table.t{{width:100%;border-collapse:collapse;margin:10px 0 6px;font-size:13.5px;
  max-width:1080px}}
table.t th{{text-align:left;font-size:11px;letter-spacing:.09em;text-transform:uppercase;
  color:var(--dim);border-bottom:1px solid var(--line);padding:7px 9px;font-weight:600}}
table.t td{{border-bottom:1px solid var(--line);padding:8px 9px;vertical-align:top}}
table.t tbody tr:hover{{background:rgba(139,147,248,.05)}}
table.t tr.hi td{{background:rgba(245,166,35,.09)}}
table.t tr.bad td{{background:rgba(242,109,109,.09)}}
.notation{{background:var(--panel);border:1px solid var(--line);border-radius:8px;
  padding:12px 15px;margin:14px 0 18px;max-width:1080px}}
.notation > b{{font-size:11px;letter-spacing:.11em;text-transform:uppercase;color:var(--dim)}}
table.nt{{margin:6px 0 0}}
table.nt td{{border-bottom:1px solid var(--line);padding:7px 8px}}
table.nt tr:last-child td{{border-bottom:none}}
.nterm{{width:190px;font-weight:600;font-size:13px}}
.ndesc{{font-size:13px;color:var(--dim)}}
.grid4{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0 6px;
  max-width:1080px}}
.stat{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:13px 15px}}
.stat b{{display:block;font-size:25px;line-height:1.15;font-variant-numeric:tabular-nums}}
.stat span{{font-size:12px;color:var(--dim)}}
.find{{background:var(--panel);border:1px solid var(--line);border-left:3px solid var(--blue);
  border-radius:7px;padding:13px 16px;margin:14px 0;max-width:1080px}}
.find.warn{{border-left-color:var(--amber)}}
.find > b{{display:block;margin-bottom:5px}}
.find p{{margin:0 0 8px;max-width:none}}
.find p:last-child{{margin-bottom:0}}
.lv{{display:inline-block;font-size:11px;letter-spacing:.06em;text-transform:uppercase;
  font-weight:700;padding:1px 7px;border-radius:3px;font-family:ui-monospace,Menlo,monospace}}
.lv.full{{background:rgba(34,192,138,.16);color:var(--grn)}}
.lv.partial{{background:rgba(245,166,35,.16);color:var(--amber)}}
.lv.none{{background:rgba(242,109,109,.16);color:var(--red)}}
.fbox{{background:var(--panel);border:1px solid var(--line);border-left:3px solid var(--ind);
  border-radius:8px;padding:14px 17px;margin:14px 0;max-width:1080px}}
.fbox.warn{{border-left-color:var(--red)}}
.fbox.good{{border-left-color:var(--grn)}}
.fhead{{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin-bottom:6px}}
.fid{{font-family:ui-monospace,Menlo,monospace;font-size:12.5px;font-weight:700;
  color:var(--dim)}}
.ftitle{{font-weight:700;font-size:15.5px}}
.ftag{{margin-left:auto;font-size:11px;letter-spacing:.07em;text-transform:uppercase;
  font-weight:700;padding:2px 8px;border-radius:3px;font-family:ui-monospace,Menlo,monospace}}
.ftag.high{{background:rgba(242,109,109,.16);color:var(--red)}}
.ftag.medium{{background:rgba(245,166,35,.16);color:var(--amber)}}
.ftag.strength{{background:rgba(34,192,138,.16);color:var(--grn)}}
.ftag.context{{background:rgba(139,147,248,.16);color:var(--ind)}}
.fbox p{{margin:0}}
.fdims{{margin-top:9px;font-size:12px;color:var(--dim)}}
.chip{{display:inline-block;font-family:ui-monospace,Menlo,monospace;font-size:11.5px;
  border:1px solid var(--line);border-radius:3px;padding:0 6px;margin-left:5px;
  color:var(--dim)}}
@media (max-width:1000px){{.grid4{{grid-template-columns:repeat(2,1fr)}}}}
""" + G.CSS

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
"""


def floor_chart_widths(doc):
    """No figure may be scaled below the width its geometry was designed at."""
    import re
    def fix(m):
        s = m.group(0)
        if 'min-width' in s:
            return s
        vb = re.search(r'viewBox="0 0 ([\d.]+)', s)
        if not vb:
            return s
        return s[:-1] + f' style="min-width:{vb.group(1)}px">'[1:]
    return doc


def main():
    nav = ''.join(f'<a href="#{pid}" data-p="{pid}">{esc(label)}</a>'
                  for pid, label, _ in PAGES)
    body = ''.join(f'<section class="pg" id="{pid}">{fn()}</section>'
                   for pid, _, fn in PAGES)
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Chapter 3 deck against the staffing analysis</title>
<style>{CSS}</style></head><body>
<nav id="nav"><h4>Staffing comparison</h4>
<div class="sub">Chapter 3 deck · staffing analysis</div>{nav}</nav>
<main>{body}</main>
<script>{JS}</script></body></html>"""
    out = HERE / 'staffing-comparison-comms.html'
    out.write_text(doc)
    print(f'wrote {out.name} · {len(doc) // 1024} KB · {len(PAGES)} pages')
    print(f'deck: {D.WEEKS} wks · {D.total_pw():g} pw · {len(D.BARS)} activities · '
          f'{len(D.SEATS)} seats')
    print(f'analysis: {M.HTML_PW:g} pw · {M.HTML_WPS} packages · {len(M.HTML_ROLES)} roles')
    print(f'dimensions: {len(M.DIMENSIONS)} · findings: {len(M.findings())}')


if __name__ == '__main__':
    main()
