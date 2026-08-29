"""The shareable one-page view: what gets built, who is involved, in what order.

This page carries no week ranges, no durations and no person-week figures. It is the
version handed to a reader who needs to understand the shape of the programme and the
mix of people it takes, without being handed a schedule or a cost.

Involvement is expressed as a share of one. A milestone's roles always add to 100%,
so the reader compares roles within a milestone and never across milestones — which is
the only comparison that survives the removal of effort figures.

The same function builds the page inside staffing-analysis.html and the standalone
export, so the two can never drift apart.
"""
import json
import pathlib

from pages_b import MS, MS_COLOUR, esc, legend, roadmap_flow
from pages_d2 import MSROLE, ROLES

HERE = pathlib.Path(__file__).resolve().parent
L = json.loads((HERE / 'ledger.json').read_text())
S = json.loads((HERE / 'schedule.json').read_text())
WPS = {w['id']: w for w in L['work_packages']}
SCH = S['schedule']
MS_ORDER = sorted(MS)

CO_NAME = L['roles']['CO']['name']


def notation():
    """This page's own definitions.

    The shared version describes a work package as carrying an effort figure, which is
    true of the model and untrue of what this page shows. Naming a quantity the reader
    is then not given is worse than not naming it, so the wording is local.
    """
    defs = [
        ('<b>M0</b> to <b>M7</b> — a <b>milestone</b>',
         'A group of activities that together reach a state worth naming. A milestone '
         'is finished when all of its activities are finished.'),
        ('an <b>activity</b>',
         'One unit of work with an owner and a place in the dependency order. Each '
         'milestone lists its own, earliest first.'),
        ('<b>share</b>',
         'A role’s portion of the work inside one milestone, as a percentage of '
         'that milestone. The shares in a milestone always add to 100.'),
    ]
    rows = ''.join(f'<div class="ndef"><div class="nterm">{a}</div>'
                   f'<div class="ndesc">{b}</div></div>' for a, b in defs)
    return f'<div class="notation"><h4>Notation used on this page</h4>{rows}</div>'


def shares(m):
    """Role shares for one milestone, as whole percentages that add to exactly 100.

    Rounding each share on its own does not add to 100. Largest-remainder allocation
    does, so the figures on the page can be read as a partition rather than as eight
    numbers that happen to be near a hundred.
    """
    d = MSROLE.get(m, {})
    tot = sum(d.values())
    if not tot:
        return []
    exact = {r: v / tot * 100 for r, v in d.items()}
    out = {r: int(v) for r, v in exact.items()}
    rem = 100 - sum(out.values())
    order = sorted(exact, key=lambda r: -(exact[r] - int(exact[r])))
    for k in range(rem):
        out[order[k % len(order)]] += 1
    return sorted(out.items(), key=lambda kv: (-kv[1], kv[0]))


def share_order(m):
    """Role codes for one milestone, largest share first."""
    return [r for r, _ in shares(m)]


def share_bar(m, w=430, h=26):
    """One bar per milestone, cut into role segments that fill it exactly."""
    segs, x = [], 0.0
    parts = shares(m)
    for r, pct in parts:
        sw = pct / 100 * w
        segs.append(f'<rect x="{x:.1f}" y="0" width="{sw:.1f}" height="{h}" '
                    f'class="shseg {r.lower()}"><title>{esc(ROLES[r]["name"])} · {pct}% of '
                    f'this milestone</title></rect>')
        if sw >= 30:
            segs.append(f'<text x="{x + sw / 2:.1f}" y="{h / 2 + 4.5:.0f}" class="shtx" '
                        f'text-anchor="middle">{r}</text>')
        x += sw
    return (f'<svg viewBox="0 0 {w} {h}" class="shbar" role="img" '
            f'style="min-width:{w}px">{"".join(segs)}</svg>')


def share_rows(m):
    return ''.join(
        f'<tr><td><span class="rl {r}">{r}</span> {esc(ROLES[r]["name"])}</td>'
        f'<td class="num">{pct}%</td></tr>' for r, pct in shares(m))


def activity_list(m):
    """The milestone's activities, in the order they can be started.

    Same content and same order as the roadmap page's list, minus the schedule: the
    ordering key is the earliest start, which is a position in the dependency order
    rather than a date, so it survives the removal of the calendar.
    """
    items = sorted(MS[m]['wps'], key=lambda i: SCH[i]['es'])
    li = ''.join(
        f'<li><b>{esc(WPS[i]["name"])}</b> — {esc(WPS[i]["what"])}</li>' for i in items)
    n = len(items)
    return (f'<h4>The {n} activities inside it, in the order they can be started</h4>'
            f'<ol class="acts">{li}</ol>')


def milestone_blocks():
    out = []
    for m in MS_ORDER:
        mm = MS[m]
        out.append(f"""
<div class="mscard {MS_COLOUR[m]}">
  <div class="msleft">
    <div class="mshead"><span class="msid">{m}</span><b>{esc(mm['name'])}</b></div>
    <p>{esc(mm['why'])}</p>
    <h4>Finished when</h4>
    <p class="sm">{esc(mm['exit'])}</p>
  </div>
  <div class="msright">
    <h4>Who is involved</h4>
    {share_bar(m)}
    <table class="t shtab"><tbody>{share_rows(m)}</tbody></table>
  </div>
  <div class="msacts">{activity_list(m)}</div>
</div>""")
    return ''.join(out)


def page_shareable(standalone=False):
    roles_line = ''.join(
        f'<tr><td><span class="rl {r}">{r}</span> {esc(v["name"])}</td>'
        f'<td>{esc(ROLE_WHAT[r])}</td></tr>' for r, v in ROLES.items())
    flow = roadmap_flow(timeless=True,
                        share={m: share_order(m)[:4] for m in MS_ORDER})
    intro = ('<p class="lede">Eight milestones, what each one is for, who works on it, '
             'and which ones depend on which. There are no dates, durations or effort '
             'figures on this page — it describes the shape of the work and the mix of '
             'people it takes, not how long it runs or what it costs.</p>')
    return f"""
<h1>What gets built, who builds it, and in what order</h1>
{intro}

{notation()}

<h2>How to read the involvement figures</h2>
<p>Each milestone's roles add up to 100%. A figure is that role's share of the work
inside that milestone, so the comparison that means something is between roles in the
same row. Comparing one milestone's 40% against another's 40% says nothing, because the
milestones are not the same size and this page does not say how big they are.</p>
<p>A seventh role, {esc(CO_NAME).lower()}, runs across all eight. It is real work and it
is done by the people already named, so it has no share of its own and never appears as
a separate person.</p>

<h2>The six roles</h2>
<table class="t"><thead><tr><th>role</th><th>what it does on this programme</th>
</tr></thead><tbody>{roles_line}</tbody></table>

<h2>The eight milestones</h2>
{milestone_blocks()}

<h2>The order they have to happen in</h2>
<p>Each milestone sits below everything it depends on. Two milestones drawn on the same
row have no dependency between them, so they can be worked at the same time by different
people. The labels on the connectors say what one milestone hands to the next.</p>
{legend([(r, ROLES[r]['name']) for r in ROLES],
        'Chips in each box are the roles with the largest shares, in order')}
{flow}
<p class="cap">The rows are a dependency order, not a calendar. Nothing on this diagram
says how long a milestone takes or how many people are on it at once.</p>
"""


# What each role does, in terms a reader outside the delivery team can act on.
ROLE_WHAT = {
    'DE': 'Builds and validates the governed tables and the pipelines that fill them, '
          'across all five routes to market.',
    'AIE': 'Builds the context layer, the connector surface and the model-side of '
           'evaluation, and the front-end surfaces that sit on top of them.',
    'AN': 'Authors the question sets and the definitions, runs the evaluation rounds, '
          'and works with the route owners on what each term means.',
    'SA': 'Owns the target architecture, the interface contracts between layers, and '
          'the decisions that later work is not allowed to break.',
    'SEC': 'Owns access control, redaction policy, retention and the audit trail, and '
           'carries the approvals through Privacy, IT Security and the AI Council.',
    'DVO': 'Owns the environments, the deployment path, observability and the '
           'operational guardrails once capabilities are live.',
}

CSS = """
.mscard{display:grid;grid-template-columns:1fr 470px;gap:22px;background:var(--panel);
  border:1px solid var(--line);border-left:3px solid var(--line);border-radius:9px;
  padding:15px 18px;margin:12px 0;max-width:1080px}
.mscard .msleft p{margin:6px 0 0;max-width:none}
.mscard h4{margin:12px 0 3px;font-size:11px;letter-spacing:.1em;text-transform:uppercase;
  color:var(--dim)}
.mscard .msright h4{margin-top:0}
.mscard .mshead{display:flex;align-items:baseline;gap:9px;flex-wrap:wrap}
.mscard .mshead b{font-size:15.5px}
/* The activity list runs the width of the card. M7 holds fifteen of them, which does
   not fit a column beside the involvement bar. */
.mscard .msacts{grid-column:1 / -1;border-top:1px solid var(--line);padding-top:10px}
.mscard .msacts h4{margin-top:0}
/* max-width:none overrides the document's 74ch measure for body lists. The measure is
   right for prose; here it would leave the second column stacked under the first and
   half the card empty. */
.mscard ol.acts{margin:0;padding-left:22px;font-size:13px;color:var(--ink);
  max-width:none;columns:2;column-gap:34px}
.mscard ol.acts li{padding:3px 0;break-inside:avoid}
@media (max-width:900px){.mscard ol.acts{columns:1}}
svg.shbar{max-width:100%;height:auto;display:block;margin:2px 0 8px}
/* The segment ink is pinned rather than themed. A label sits on a role fill, not on the
   page, so following the page background would drop it to 2.9:1 in light mode. */
svg.shbar .shtx{font-size:12px;fill:#0F1318;font-weight:700;
  font-family:ui-monospace,Menlo,monospace}
table.t.shtab{margin:0;font-size:13px}
table.t.shtab td{padding:4px 8px;border-bottom:1px solid var(--line)}
table.t.shtab tr:last-child td{border-bottom:none}
svg.chart .rolechip{fill:none;stroke-width:1.2}
svg.chart .rolechiptx{font-size:11.5px;fill:var(--ink);font-weight:700;
  font-family:ui-monospace,Menlo,monospace}
@media (max-width:1180px){.mscard{grid-template-columns:1fr}}
"""

# Two colour sets, because the two places a role colour appears have different
# backgrounds behind them.
#
# BAR_FILL is used where dark ink sits on top of the colour, so it must stay a mid tone
# in both schemes and is therefore pinned. CHIP follows the theme, because a chip's
# stroke and text sit on the page and have to keep their distance from it.
_BAR_FILL = {'DE': '#5AA9E6', 'AIE': '#22C08A', 'AN': '#E0A020',
             'SA': '#8B93F8', 'SEC': '#E86B6B', 'DVO': '#3FA7A0'}
_CHIP = {'DE': 'var(--blue)', 'AIE': 'var(--grn)', 'AN': 'var(--amber)',
         'SA': 'var(--ind)', 'SEC': 'var(--red)', 'DVO': 'var(--teal)'}
CSS += ''.join(
    f'svg.shbar .shseg.{r.lower()}{{fill:{_BAR_FILL[r]}}}\n'
    f'svg.chart .rolechip.{r.lower()}{{stroke:{h}}}\n'
    f'svg.chart .rolechiptx.{r.lower()}{{fill:{h}}}\n'
    for r, h in _CHIP.items())
