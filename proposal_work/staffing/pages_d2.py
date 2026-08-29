#!/usr/bin/env python3
"""Phase D, calculators 2 and 3 — effort, throughput and the responsive swimlane.

Two levers decide every staffing answer in this document, and until now both were
buried:

  effort      how many person-weeks each activity takes
  throughput  how much of a person-week one person delivers in one calendar week

The whole document assumes a mid-level person delivers exactly one person-week per
week. That is a convention, not a measurement, and it is the assumption a staffing
decision argues with: a senior delivers more, a junior less, so the mix changes the
answer without changing the work.

D2 varies people and time for one milestone at a time.
D3 does it for the whole programme, with a slider per milestone.
Both drive the same swimlane, which redraws on every keystroke.
"""
import json, pathlib, html

from pages_b import dur, notation, legend, esc, MS_COLOUR

HERE = pathlib.Path(__file__).resolve().parent
L = json.loads((HERE / 'ledger.json').read_text())
S = json.loads((HERE / 'schedule.json').read_text())
WPS = {w['id']: w for w in L['work_packages']}
ROLES = {r: v for r, v in L['roles'].items() if v['costed']}
MS = {m['id']: m for m in S['milestones']}

# One person-week of work per mid-level person per calendar week. Every estimate in
# the ledger is quoted in these units, so this is the number the rest of the model
# is calibrated against.
BASE_THROUGHPUT = 1.0
LEVELS = {
    'junior': {'name': 'Junior', 'tp': 0.5,
               'note': 'Half the work of a mid in the same week. Needs review time '
                       'from someone more senior, which is not counted separately.'},
    'mid':    {'name': 'Mid', 'tp': 1.0,
               'note': 'The unit every estimate in this document is quoted in. '
                       'One person-week of work per calendar week.'},
    'senior': {'name': 'Senior', 'tp': 2.0,
               'note': 'Twice a mid. This is what makes one senior interchangeable '
                       'with two mids, which is the trade a staffing plan actually makes.'},
}
DEFAULT_MIX = {'junior': 0, 'mid': 1, 'senior': 0}


def ms_role_matrix():
    out = {}
    for i, w in WPS.items():
        m = S['schedule'][i]['milestone']
        for r, v in w['roles'].items():
            if r in ROLES:
                out.setdefault(m, {}).setdefault(r, 0.0)
                out[m][r] += v
    return {m: {r: round(v, 2) for r, v in sorted(d.items())} for m, d in out.items()}


MSROLE = ms_role_matrix()
MS_ORDER = sorted(MS)


def seed_weeks(m):
    """The whole-week window a milestone opens with.

    Computed once, here, and shipped in the dataset. The slider's starting value and
    every reset both read this number, so a reset returns to the state the page opened
    in. Recomputing it on the browser side would not: Python rounds a half to even and
    JavaScript rounds it up, which moved M2 and M6 by a week on every reset.
    """
    return max(1, int(round(MS[m]['finish'] - MS[m]['start'])))


def seed_all():
    """The programme length the seeded windows add up to."""
    return sum(seed_weeks(m) for m in MS_ORDER)


def dataset():
    return {
        'roles': {r: {'name': v['name']} for r, v in ROLES.items()},
        'ms': {m: {'name': MS[m]['name'], 'need': MSROLE.get(m, {}),
                   'total': round(sum(MSROLE.get(m, {}).values()), 2),
                   'wps': MS[m]['wps'],
                   'seedWeeks': seed_weeks(m),
                   'baseWeeks': round(MS[m]['finish'] - MS[m]['start'], 2)}
               for m in MS_ORDER},
        'seedAll': seed_all(),
        'slMax': 140,
        'order': MS_ORDER,
        'levels': {k: {'name': v['name'], 'tp': v['tp']} for k, v in LEVELS.items()},
        'defaultMix': DEFAULT_MIX,
        'base': BASE_THROUGHPUT,
        'totalPw': L['totals']['effort_costed_pw'],
        'colour': {m: MS_COLOUR[m] for m in MS_ORDER},
    }


def level_inputs(prefix):
    """One row per role: a count at each level, and the throughput it buys."""
    rows = ''
    for r, v in ROLES.items():
        cells = ''.join(
            f'<td class="num"><input class="inp tiny {prefix}mix" data-role="{r}" '
            f'data-lvl="{lv}" type="number" min="0" max="20" step="1" '
            f'value="{DEFAULT_MIX[lv]}"></td>' for lv in LEVELS)
        rows += (f'<tr><td><span class="rl {r}">{r}</span> {esc(v["name"])}</td>{cells}'
                 f'<td class="num sm" id="{prefix}tp-{r}">—</td></tr>')
    heads = ''.join(f'<th>{LEVELS[lv]["name"]}</th>' for lv in LEVELS)
    return (f'<table class="t"><thead><tr><th>role</th>{heads}'
            f'<th>work per week</th></tr></thead><tbody>{rows}</tbody></table>')


def throughput_block(prefix):
    rows = ''.join(
        f'<tr><td>{esc(v["name"])}</td>'
        f'<td class="num"><input class="inp tiny {prefix}tp" data-lvl="{k}" '
        # :g so the seeded text matches what a reset writes back. Rendering 1.0 here
        # and restoring 1 from the dataset made a reset look like a change.
        f'type="number" min="0.1" max="5" step="0.1" value="{v["tp"]:g}"></td>'
        f'<td class="sm">{esc(v["note"])}</td></tr>' for k, v in LEVELS.items())
    return (f'<table class="t"><thead><tr><th>level</th>'
            f'<th>person-weeks delivered per calendar week</th><th>what it means</th>'
            f'</tr></thead><tbody>{rows}</tbody></table>')


SHARED_JS = """
window.CALC = (function(){
  function fmt1(n){ return (Math.round(n*10)/10).toLocaleString(); }
  function durWords(x){
    var w=Math.floor(x), d=Math.round((x-w)*5);
    if(d===5){ w+=1; d=0; }
    var s = w ? w+' wk'+(w!==1?'s':'') : '';
    if(d) s += (s?' ':'')+d+'d';
    return s || '0d';
  }
  // Weeks a role needs inside a milestone = its person-weeks divided by the work
  // its people deliver each week. Zero people means the work never finishes.
  function weeksFor(pw, perWeek){
    if(pw<=0) return 0;
    if(perWeek<=0) return Infinity;
    return pw/perWeek;
  }
  function perWeek(mix, tp){
    var s=0; Object.keys(mix).forEach(function(l){ s += (mix[l]||0)*(tp[l]||0); });
    return s;
  }
  // The swimlane: milestones down the page, roles across, one bar per role per
  // milestone. A bar longer than its milestone window is drawn in red — that role
  // cannot finish its share in the time allowed.
  function clip(s, n){ return s.length<=n ? s : s.slice(0, n-1)+'…'; }
  // opts.metric is 'weeks' (D2: how long each role's share takes) or 'people'
  // (D3: how many people that role needs to fit its share into the window). The
  // geometry is identical; only the quantity on the axis changes.
  function swimlane(el, D, rows, opts){
    opts = opts || {};
    var metric = opts.metric || 'weeks';
    var roleIds = Object.keys(D.roles);
    var colw=124, x0=330, rowh=38, hdr=62, inset=8;
    var w = x0 + roleIds.length*colw + 12;
    var total = Math.max(1, rows.reduce(function(a,r){
      return roleIds.reduce(function(b,k){ var v=r.val[k];
        return (isFinite(v)&&v>b)?v:b; }, a); }, 0));
    var h = hdr + rows.length*rowh + 34;
    var tw = colw - inset*2;
    var o = ['<svg viewBox="0 0 '+w+' '+h+'" class="chart" role="img" '
             +'style="min-width:'+w+'px">'];
    // Header bands sit on three fixed baselines so nothing can collide: the group
    // captions on the first, the role chips on the second, the week ticks on the third.
    o.push('<text x="0" y="11" class="colgroup">milestone · effort · window allowed</text>');
    o.push('<text x="'+x0+'" y="11" class="colgroup">'+(metric==='people'
           ? 'people of each role needed, on a shared 0 to '+Math.ceil(total)+' person scale'
           : 'weeks each role needs, on a shared 0 to '+Math.ceil(total)+' week scale')+'</text>');
    roleIds.forEach(function(r,k){
      var cx = x0 + k*colw;
      o.push('<rect x="'+(cx+2)+'" y="18" width="'+(colw-6)+'" height="19" rx="3" class="colhdr '+r+'"/>');
      o.push('<text x="'+(cx+colw/2)+'" y="31" class="colname" text-anchor="middle">'+r+'</text>');
      o.push('<line x1="'+cx+'" y1="'+(hdr-6)+'" x2="'+cx+'" y2="'+(h-26)+'" class="colsep"/>');
      var step = Math.max(1, Math.round(total/4));
      for(var t=0;t<=total;t+=step){
        var gx = cx+inset+t/total*tw;
        o.push('<line x1="'+gx.toFixed(1)+'" y1="'+(hdr-6)+'" x2="'+gx.toFixed(1)+'" y2="'+(h-26)+'" class="grid"/>');
        o.push('<text x="'+gx.toFixed(1)+'" y="52" class="tick" text-anchor="middle">'+t+'</text>');
      }
    });
    var y = hdr;
    rows.forEach(function(row){
      o.push('<rect x="0" y="'+(y+1)+'" width="'+w+'" height="'+(rowh-2)+'" class="bandbg '+row.colour+'"/>');
      o.push('<text x="6" y="'+(y+15)+'" class="bandtx">'+row.id+' · '+clip(row.name, 44)+'</text>');
      o.push('<text x="6" y="'+(y+29)+'" class="bandwk">'+fmt1(row.pw)+' pw · '
             + durWords(row.window)+' allowed'+(metric==='people' ? ''
               : ' · needs '+durWords(row.needWeeks))+'</text>');
      roleIds.forEach(function(r,k){
        var need = row.need[r]||0;
        if(!need) return;
        var cx = x0+k*colw;
        var v = row.val[r], over = !!(row.over||{})[r];
        var bx = cx+inset;
        var bw = isFinite(v) ? Math.max(4, Math.min(v, total)/total*tw) : tw;
        var lab = isFinite(v)
          ? (metric==='people' ? fmt1(v)+' people' : durWords(v))
          : 'nobody staffed';
        o.push('<rect x="'+bx.toFixed(1)+'" y="'+(y+7)+'" width="'+bw.toFixed(1)
               +'" height="10" rx="2" class="cellbar '+(over?'overrun':r)+'">'
               +'<title>'+D.roles[r].name+' · '+fmt1(need)+' person-weeks of work · '
               + lab + (over?' — longer than the window allows':'')+'</title></rect>');
        // The label sits under its bar, so a long bar never pushes text off the column.
        o.push('<text x="'+(cx+inset).toFixed(1)+'" y="'+(y+30)+'" class="cellval'
               +(over?' bad':'')+'">'+lab+'</text>');
      });
      y += rowh;
    });
    o.push('<text x="0" y="'+(h-8)+'" class="tick">'+(opts.foot || 'a bar longer than its '
           +'milestone window is drawn in red: that role cannot finish its share in the '
           +'time allowed')+'</text>');
    o.push('</svg>');
    el.innerHTML = '<div class="scrollx">'+o.join('')+'</div>';
  }
  return {fmt1:fmt1, durWords:durWords, weeksFor:weeksFor, perWeek:perWeek,
          swimlane:swimlane};
})();
"""


def page_d2(rmark):
    D = json.dumps(dataset(), separators=(',', ':'))
    opts = ''.join(f'<option value="{m}">{m} · {esc(MS[m]["name"])}</option>'
                   for m in MS_ORDER)
    return f"""
<h1>Phase D2 · people, time and throughput, one milestone at a time</h1>
<p class="lede">Pick a milestone, set who is on it and how many weeks it gets, and read
back whether that crew can finish that milestone's work in that window. Nothing here is
scheduled against the rest of the programme — this is the question a lead asks about one
block of work in isolation.</p>

{notation('pw', 'ms', 'wp')}

<h2>The two numbers this page turns</h2>
<div class="deflist">
<div class="ndef"><div class="nterm"><b>Effort</b></div>
<div class="ndesc">Person-weeks an activity takes, from the ledger. It does not change
when you add people; it is a property of the work.</div></div>
<div class="ndef"><div class="nterm"><b>Throughput</b></div>
<div class="ndesc">Person-weeks one person delivers in one calendar week. A mid-level
person delivers {BASE_THROUGHPUT:g}, which is the unit every estimate in this document
is quoted in. Seniority moves this number, and that is the whole of its effect.</div></div>
</div>

<h2>Throughput by level</h2>
<p>Edit these to change what a person of each level delivers. They apply to every
calculation on this page.</p>
{throughput_block('d2')}

<h2>The crew for this milestone</h2>
<p>Counts of whole people at each level. The last column is what that mix delivers each
calendar week, which is what actually divides the work.</p>
<div class="calcgrid2">
  <div class="calcbox">
    <h4>Milestone</h4>
    <select id="d2ms" class="inp wide">{opts}</select>
    <p class="sm" id="d2note"></p>
    <h4>Weeks allowed</h4>
    <label class="lab">weeks <input class="inp" id="d2weeks" type="number" min="1"
      max="120" step="1" value="8"></label>
    <p class="sm" id="d2words"></p>
  </div>
  <div class="calcbox wide2">
    <h4>People on this milestone</h4>
    {level_inputs('d2')}
  </div>
</div>
<p><button class="btn" id="d2reset">Reset to the seeded values</button></p>

<h2>Can this crew finish this milestone in this window?</h2>
<div class="grid4">
  <div class="stat"><b id="d2-pw">—</b><span>person-weeks of work</span></div>
  <div class="stat"><b id="d2-need">—</b><span>weeks the crew needs</span></div>
  <div class="stat"><b id="d2-slack">—</b><span>against the window</span></div>
  <div class="stat"><b id="d2-worst">—</b><span>role that decides it</span></div>
</div>
<table class="t"><thead><tr><th>role</th><th>person-weeks needed</th>
<th>people</th><th>work delivered per week</th><th>weeks required</th>
<th>fits the window</th></tr></thead><tbody id="d2rows"></tbody></table>

<h2>The same answer on the swimlane</h2>
<p>Every milestone is drawn, not only the one being edited, so a change to throughput
can be read across the whole programme at once. The milestone you are editing uses the
window you set; the others use their unconstrained duration from Phase B.</p>
{legend([('overrun', 'this role cannot finish its share inside the window')] +
        [(r, ROLES[r]['name']) for r in ROLES], 'Bars are coloured by role')}
<div id="d2lane"></div>

<script id="d2data" type="application/json">{D}</script>
<script>{SHARED_JS}</script>
<script>
(function(){{
  var D = JSON.parse(document.getElementById('d2data').textContent);
  var $ = function(i){{ return document.getElementById(i); }};
  function tp(){{
    var o={{}};
    document.querySelectorAll('.d2tp').forEach(function(e){{ o[e.dataset.lvl]=parseFloat(e.value)||0; }});
    return o;
  }}
  function mixes(){{
    var o={{}};
    document.querySelectorAll('.d2mix').forEach(function(e){{
      o[e.dataset.role] = o[e.dataset.role] || {{}};
      o[e.dataset.role][e.dataset.lvl] = parseInt(e.value)||0;
    }});
    return o;
  }}
  function run(){{
    var T=tp(), M=mixes(), m=$('d2ms').value, wk=parseFloat($('d2weeks').value)||0;
    var need = D.ms[m].need, rows='', worstWk=0, worstRole='—', anyMissing=false;
    $('d2note').textContent = D.ms[m].name + ' · ' + D.ms[m].wps.length + ' activities';
    $('d2words').textContent = CALC.durWords(wk) + ' allowed';
    Object.keys(D.roles).forEach(function(r){{
      var pw = need[r]||0;
      var pwk = CALC.perWeek(M[r]||{{}}, T);
      $('d2tp-'+r).textContent = CALC.fmt1(pwk) + ' pw/wk';
      if(!pw) return;
      var req = CALC.weeksFor(pw, pwk);
      if(!isFinite(req)) anyMissing = true;
      if(isFinite(req) && req > worstWk){{ worstWk=req; worstRole=D.roles[r].name; }}
      var ok = isFinite(req) && req <= wk + 1e-9;
      var heads = Object.keys(M[r]||{{}}).map(function(l){{ return (M[r][l]||0)+' '+l; }})
                   .filter(function(s){{ return s.indexOf('0 ')!==0; }}).join(', ') || 'nobody';
      rows += '<tr'+(ok?'':' class="bad"')+'><td><span class="rl '+r+'">'+r+'</span> '
        + D.roles[r].name+'</td><td class="num">'+CALC.fmt1(pw)+'</td>'
        + '<td class="sm">'+heads+'</td><td class="num">'+CALC.fmt1(pwk)+'</td>'
        + '<td class="num">'+(isFinite(req)?CALC.durWords(req):'never')+'</td>'
        + '<td class="num">'+(ok?'yes':'no')+'</td></tr>';
    }});
    $('d2rows').innerHTML = rows;
    $('d2-pw').textContent = CALC.fmt1(D.ms[m].total);
    $('d2-need').textContent = anyMissing ? 'never' : CALC.durWords(worstWk);
    $('d2-slack').textContent = anyMissing ? 'a role has nobody'
      : (worstWk<=wk ? CALC.durWords(wk-worstWk)+' spare' : CALC.durWords(worstWk-wk)+' over');
    $('d2-worst').textContent = worstRole;
    lane(T, M, m, wk);
  }}
  function lane(T, M, editing, wk){{
    var rows = D.order.map(function(mm){{
      var need = D.ms[mm].need, val={{}}, over={{}}, worst=0;
      var win = (mm===editing) ? wk : D.ms[mm].baseWeeks;
      Object.keys(D.roles).forEach(function(r){{
        var pw = need[r]||0;
        if(!pw) return;
        var v = CALC.weeksFor(pw, CALC.perWeek(M[r]||{{}}, T));
        val[r]=v; over[r] = !(v <= win + 1e-9);
        if(isFinite(v)&&v>worst) worst=v;
      }});
      return {{id:mm, name:D.ms[mm].name, colour:D.colour[mm], need:need, val:val,
              over:over, window:win, needWeeks:worst, pw:D.ms[mm].total}};
    }});
    CALC.swimlane($('d2lane'), D, rows, {{metric:'weeks'}});
  }}
  $('d2reset').onclick = function(){{
    document.querySelectorAll('.d2tp').forEach(function(e){{ e.value = D.levels[e.dataset.lvl].tp; }});
    document.querySelectorAll('.d2mix').forEach(function(e){{ e.value = D.defaultMix[e.dataset.lvl]; }});
    $('d2weeks').value = 8; $('d2ms').selectedIndex = 0; run();
  }};
  document.querySelectorAll('.d2tp,.d2mix,#d2weeks').forEach(function(e){{ e.oninput = run; }});
  $('d2ms').onchange = run;
  run();
}})();
</script>
"""


def page_d3(rmark):
    D = json.dumps(dataset(), separators=(',', ':'))
    sliders = ''.join(
        f'<div class="slrow"><label class="sllab"><span class="msid">{m}</span> '
        f'{esc(MS[m]["name"])}</label>'
        f'<input class="sl d3sl" data-ms="{m}" type="range" min="1" max="140" step="1" '
        f'value="{seed_weeks(m)}">'
        f'<span class="slval" id="d3v-{m}">—</span></div>' for m in MS_ORDER)
    return f"""
<h1>Phase D3 · the whole programme, milestone by milestone</h1>
<p class="lede">The same two levers across every milestone at once. Set the overall
length, split it between milestones with one slider each, and read back how many people
of each role each milestone then needs. Sliders move a week at a time.</p>

{notation('pw', 'ms')}

<h2>How this differs from D2</h2>
<p>D2 asks whether a crew you choose can finish one milestone. D3 asks the reverse for
all of them: given the weeks you allow, how many people does each role need? The answer
is a crew per milestone rather than a single number for the programme.</p>

<h2>Throughput by level</h2>
{throughput_block('d3')}
<p class="sm">These are the same defaults used everywhere in this document
{rmark('R-B1.4')}. Editing them here changes only this page.</p>

<h2>Time</h2>

<h3>Two ways the sliders can behave</h3>
<p>A milestone slider can move on its own, or it can move against the others. The two
answer different questions and neither is a better default, so the mode is a choice.</p>
<table class="t"><thead><tr><th>mode</th><th>what happens when you move one slider</th>
<th>the question it answers</th></tr></thead><tbody>
<tr><td><b>Untethered</b></td>
    <td>Nothing else moves. The eight windows are independent and their sum is free to
        drift away from the overall length.</td>
    <td>What does this one milestone cost in people if I give it this long, holding
        everything else where it is?</td></tr>
<tr><td><b>Tethered</b></td>
    <td>The other seven absorb the change between them, in proportion to their
        unconstrained durations from Phase B. The eight always add up to the overall
        length, and moving the overall length rescales all eight.</td>
    <td>The programme is this long. If I want this milestone to have more of it, who
        gives up the weeks, and what does that do to their crews?</td></tr>
</tbody></table>
<p class="cap">The shares are taken from each milestone's unconstrained duration, not from
the person-weeks inside it. Duration already contains the waiting — a milestone where one
role has to finish before another can start is long for reasons that its effort figure does
not show — so it is the honest basis for splitting calendar time.</p>

<div class="calcbox">
  <div class="modes">
    <label class="mode"><input type="radio" name="d3mode" value="off" checked>
      <span><b>Untethered</b> · each slider moves alone</span></label>
    <label class="mode"><input type="radio" name="d3mode" value="on">
      <span><b>Tethered</b> · the eight share the overall length</span></label>
  </div>
  <div class="slrow big"><label class="sllab"><b>Whole programme</b></label>
    <input class="sl" id="d3all" type="range" min="8" max="140" step="1" value="{seed_all()}">
    <span class="slval" id="d3allv">—</span></div>
  <p class="sm" id="d3sum"></p>
  <div class="slgrid">{sliders}</div>
  <p><button class="btn" id="d3fit">Split the overall length across the milestones</button>
     <button class="btn" id="d3slreset">Reset the time sliders</button>
     <button class="btn" id="d3reset">Reset the whole page to its seeded values</button></p>
  <p class="sm">Splitting divides the overall length in proportion to the unconstrained
  durations, which is the same rule tethered mode applies continuously. In untethered mode
  it is a one-off you have to ask for; in tethered mode it is already true.</p>
</div>

<h2>People needed, by milestone and role</h2>
<p>Each figure is the number of people of that level required to finish that
milestone's share inside the weeks allowed. Fractions are shown because a person can be
shared across milestones.</p>
<div class="calcbox">
  <h4>Count people as</h4>
  <select id="d3lvl" class="inp wide">
    <option value="mid">Mid-level people</option>
    <option value="senior">Senior people</option>
    <option value="junior">Junior people</option>
  </select>
</div>
<table class="t"><thead><tr><th>milestone</th><th>weeks</th><th>person-weeks</th>
<th id="d3head">people needed by role</th><th>total people</th></tr></thead>
<tbody id="d3rows"></tbody></table>

<div class="grid4">
  <div class="stat"><b id="d3-weeks">—</b><span>overall length</span></div>
  <div class="stat"><b id="d3-pw">—</b><span>person-weeks of work</span></div>
  <div class="stat"><b id="d3-peak">—</b><span>largest crew in any milestone</span></div>
  <div class="stat"><b id="d3-avg">—</b><span>average crew across the run</span></div>
</div>

<h2>The same answer on the swimlane</h2>
<p>Every role finishes inside its window here — that is what the crew was solved for — so
drawing time would give eight identical rows. The bar length is the crew instead: how many
people of that role the milestone needs to fit its share into the weeks its slider allows.
Reading down a column shows when a role is wanted in force and when it is barely wanted at
all, which is the shape a hiring plan has to follow.</p>
{legend([(r, ROLES[r]['name']) for r in ROLES], 'Bars are coloured by role')}
<div id="d3lane"></div>

<script id="d3data" type="application/json">{D}</script>
<script>
(function(){{
  var D = JSON.parse(document.getElementById('d3data').textContent);
  var $ = function(i){{ return document.getElementById(i); }};
  function tp(){{
    var o={{}};
    document.querySelectorAll('.d3tp').forEach(function(e){{ o[e.dataset.lvl]=parseFloat(e.value)||0; }});
    return o;
  }}
  function windows(){{
    var o={{}};
    document.querySelectorAll('.d3sl').forEach(function(e){{ o[e.dataset.ms]=parseInt(e.value)||1; }});
    return o;
  }}
  function sliders(){{ return [].slice.call(document.querySelectorAll('.d3sl')); }}
  function tethered(){{
    var r = document.querySelector('input[name=d3mode]:checked');
    return !!r && r.value === 'on';
  }}

  // Largest-remainder apportionment. Splits an integer total across ids in proportion
  // to their weights, gives every id at least one week, and sums to the total exactly.
  // Proportional rounding on its own does not: rounding each share independently left
  // the eight sliders one or two weeks short of the overall length.
  function apportion(total, ids, weight){{
    var out = {{}}, n = ids.length;
    if(!n) return out;
    if(total <= n){{ ids.forEach(function(k){{ out[k] = 1; }}); return out; }}
    var sw = 0;
    ids.forEach(function(k){{ sw += Math.max(weight[k], 1e-9); }});
    var rem = total, frac = [];
    ids.forEach(function(k){{
      var exact = Math.max(weight[k], 1e-9) / sw * total;
      var lo = Math.max(1, Math.floor(exact));
      out[k] = lo; rem -= lo;
      frac.push({{k: k, f: exact - Math.floor(exact)}});
    }});
    frac.sort(function(a, b){{ return b.f - a.f; }});
    var i = 0;
    while(rem > 0){{ out[frac[i % n].k] += 1; rem--; i++; }}
    // Flooring at one week can overshoot when the total is tight. Take the excess back
    // from the largest windows first, never below one week.
    while(rem < 0){{
      var order = ids.slice().sort(function(a, b){{ return out[b] - out[a]; }});
      var moved = false;
      for(var j = 0; j < order.length && rem < 0; j++){{
        if(out[order[j]] > 1){{ out[order[j]] -= 1; rem++; moved = true; }}
      }}
      if(!moved) break;
    }}
    return out;
  }}

  // Re-splits the overall length so the eight windows add up to it again. If a slider
  // was just moved, that one is held and the other seven absorb the difference.
  function retether(movedMs){{
    var all = parseInt($('d3all').value) || 8;
    var els = sliders();
    var wt = {{}};
    if(movedMs){{
      var moved = els.filter(function(e){{ return e.dataset.ms === movedMs; }})[0];
      var rest = els.filter(function(e){{ return e.dataset.ms !== movedMs; }});
      // The held slider cannot take so much that another milestone drops below a week.
      var cap = Math.max(1, all - rest.length);
      moved.value = Math.min(Math.max(parseInt(moved.value) || 1, 1), cap);
      var ids = rest.map(function(e){{ return e.dataset.ms; }});
      ids.forEach(function(k){{ wt[k] = D.ms[k].baseWeeks; }});
      var got = apportion(all - parseInt(moved.value), ids, wt);
      rest.forEach(function(e){{ e.value = got[e.dataset.ms]; }});
    }} else {{
      var ids2 = els.map(function(e){{ return e.dataset.ms; }});
      ids2.forEach(function(k){{ wt[k] = D.ms[k].baseWeeks; }});
      var got2 = apportion(all, ids2, wt);
      els.forEach(function(e){{ e.value = got2[e.dataset.ms]; }});
    }}
  }}
  function run(){{
    var T=tp(), W=windows(), lvl=$('d3lvl').value, per=T[lvl]||1;
    var all=parseInt($('d3all').value)||1, sum=0;
    D.order.forEach(function(m){{ sum += W[m]; $('d3v-'+m).textContent = W[m]+' wk'; }});
    $('d3allv').textContent = all+' wk';
    $('d3sum').textContent = tethered()
      ? 'Tethered: the eight windows add up to ' + sum + ' weeks, which is the overall '
        + 'length. Moving one takes weeks from the other seven in proportion to their '
        + 'unconstrained durations.'
      : ('Untethered: the milestone sliders add up to ' + sum + ' weeks against '
        + all + ' set for the programme. '
        + (sum===all ? 'They agree.'
           : (sum>all ? 'They overrun by '+(sum-all)+'. Milestones can overlap, so this is '
                      + 'only a warning, not an error.'
                    : 'There are '+(all-sum)+' weeks unallocated.')));
    $('d3head').textContent = 'people needed by role, counted as ' + D.levels[lvl].name.toLowerCase();
    var rows='', peak=0, weighted=0, totalPw=0;
    D.order.forEach(function(m){{
      var need=D.ms[m].need, wk=W[m], cells='', tot=0;
      Object.keys(D.roles).forEach(function(r){{
        var pw=need[r]||0;
        if(!pw) return;
        var people = pw/(wk*per);
        tot += people;
        cells += '<span class="rl '+r+'">'+r+' '+(Math.round(people*10)/10)+'</span> ';
      }});
      peak = Math.max(peak, tot); weighted += tot*wk; totalPw += D.ms[m].total;
      rows += '<tr><td><span class="msid">'+m+'</span> '+D.ms[m].name+'</td>'
        + '<td class="num">'+wk+'</td><td class="num">'+CALC.fmt1(D.ms[m].total)+'</td>'
        + '<td>'+cells+'</td><td class="num">'+(Math.round(tot*10)/10)+'</td></tr>';
    }});
    $('d3rows').innerHTML = rows;
    $('d3-weeks').textContent = CALC.durWords(all);
    $('d3-pw').textContent = CALC.fmt1(totalPw);
    $('d3-peak').textContent = (Math.round(peak*10)/10) + ' people';
    $('d3-avg').textContent = (Math.round(weighted/Math.max(sum,1)*10)/10) + ' people';
    lane(T, W, per);
  }}
  function lane(T, W, per){{
    // Every role finishes inside its window by construction here, so the quantity
    // worth drawing is the crew each role needs, not the time it takes.
    var rows=[], lvl=$('d3lvl').value;
    D.order.forEach(function(m){{
      var need=D.ms[m].need, wk=W[m], val={{}};
      Object.keys(D.roles).forEach(function(r){{
        var pw=need[r]||0;
        if(!pw) return;
        val[r] = pw/(wk*per);
      }});
      rows.push({{id:m, name:D.ms[m].name, colour:D.colour[m], need:need, val:val,
                 over:{{}}, window:wk, needWeeks:wk, pw:D.ms[m].total}});
    }});
    CALC.swimlane($('d3lane'), D, rows, {{metric:'people',
      foot:'each bar is the crew that role needs to finish its share inside the window '
          +'that milestone is given, counted in '+lvl+'-level people'}});
  }}
  function seedSliders(){{
    // Back to the values the page opened with, read from the dataset rather than
    // recomputed, so a reset lands exactly where it started.
    sliders().forEach(function(e){{ e.value = D.ms[e.dataset.ms].seedWeeks; }});
    $('d3all').value = D.seedAll;
  }}
  $('d3fit').onclick = function(){{ retether(null); run(); }};
  $('d3slreset').onclick = function(){{ seedSliders(); run(); }};
  $('d3reset').onclick = function(){{
    document.querySelectorAll('.d3tp').forEach(function(e){{ e.value = D.levels[e.dataset.lvl].tp; }});
    seedSliders();
    $('d3lvl').selectedIndex = 0;
    document.querySelector('input[name=d3mode][value=off]').checked = true;
    run();
  }};
  sliders().forEach(function(e){{
    e.oninput = function(){{ if(tethered()) retether(e.dataset.ms); run(); }};
  }});
  $('d3all').oninput = function(){{ if(tethered()) retether(null); run(); }};
  document.querySelectorAll('input[name=d3mode]').forEach(function(e){{
    // Switching into tethered mode reconciles first, so the invariant holds from the
    // moment the mode is on rather than from the first drag.
    e.onchange = function(){{ if(tethered()) retether(null); run(); }};
  }});
  document.querySelectorAll('.d3tp').forEach(function(e){{ e.oninput = run; }});
  $('d3lvl').onchange = run;
  run();
}})();
</script>
"""


CSS = """
.calcgrid2{display:grid;grid-template-columns:280px 1fr;gap:14px;margin:12px 0;max-width:1080px}
.calcbox.wide2{overflow-x:auto}
.inp.tiny{width:62px}
.slrow{display:grid;grid-template-columns:250px 1fr 70px;gap:10px;align-items:center;
  padding:3px 0}
.slrow.big{padding-bottom:8px;border-bottom:1px solid var(--line);margin-bottom:8px}
.sllab{font-size:13px;color:var(--ink)}
.slval{font-family:ui-monospace,Menlo,monospace;font-size:12.5px;color:var(--amber);
  text-align:right}
.sl{width:100%;accent-color:var(--amber)}
.slgrid{margin-top:4px}
.modes{display:flex;flex-wrap:wrap;gap:10px 22px;align-items:center;margin:2px 0 12px;
  padding-bottom:11px;border-bottom:1px solid var(--line)}
.mode{display:inline-flex;align-items:center;gap:7px;font-size:13px;color:var(--dim);
  cursor:pointer}
.mode input{accent-color:var(--amber);margin:0}
.mode b{color:var(--ink);font-weight:600}
svg.chart .cellbar.overrun{fill:var(--red)}
svg.chart .cellval.bad{fill:var(--red)}
i.sw.overrun{background:var(--red)}
@media (max-width:1100px){.calcgrid2{grid-template-columns:1fr}}
"""
