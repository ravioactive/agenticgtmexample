#!/usr/bin/env python3
"""Phase D — the exploded cost calculator.

One page that prices any of the Phase C scenarios, or a crew you type in yourself,
and breaks the cost down four ways: by role, by month, by phase, and by activity.

Two costs are reported side by side throughout, because they are not the same
number and the difference is the point:

  paid    crew x weeks x rate — what leaves the bank
  worked  person-weeks actually worked x rate — what the work was worth

Everything is computed in the browser from a small embedded dataset, so nothing is
hard-coded and a changed rate reflows every figure. Values reset on reload; there is
no stored state.
"""
import json, pathlib, html

from pages_b import dur, notation, legend, esc

HERE = pathlib.Path(__file__).resolve().parent
C = json.loads((HERE / 'scenarios.json').read_text())
L = json.loads((HERE / 'ledger.json').read_text())
S = json.loads((HERE / 'schedule.json').read_text())
WPS = {w['id']: w for w in L['work_packages']}
ROLES = {r: v for r, v in L['roles'].items() if v['costed']}
MS = {m['id']: m for m in S['milestones']}
DT = C['_meta']['step_weeks']

SEED_RATE = 2500          # placeholder, clearly marked: no rate card exists (R-B3.1)
WEEKS_PER_MONTH = 4.33    # R-B4.1


def weekly(timeline):
    """Fold the quarter-week simulation steps into whole weeks of FTE."""
    per = int(round(1 / DT))
    out = []
    for i in range(0, len(timeline), per):
        chunk = timeline[i:i + per]
        out.append({r: round(sum(c.get(r, 0) for c in chunk) / len(chunk), 3)
                    for r in ROLES})
    return out


def scenarios():
    out = []

    def add(sid, label, note, run):
        out.append({
            'id': sid, 'label': label, 'note': note,
            'weeks': run['weeks'], 'crew': {r: run['crew'].get(r, 0) for r in ROLES},
            'used': {r: run['used_pw'].get(r, 0) for r in ROLES},
            'idle': {r: run['idle_pw'].get(r, 0) for r in ROLES},
            'weekly': weekly(run['timeline']),
            'finished': run['finished'],
        })

    add('c1', 'C1 · smallest crew',
        'One person per role, no deadline.', C['c1'])
    for r in C['c2']:
        if r.get('feasible'):
            add(f"c2_{r['target']}", f"C2 · {r['target']}-week deadline",
                'The same team shape scaled until it hits the date.', r)
    add('c3', 'C3 · foundations first',
        'Four phases, each finished before the next begins.', C['c3_run'])
    add('c4', 'C4 · fixed windows',
        'Four fixed windows. Unfinished work is carried, not extended.', C['c4'])
    for r in C['c5']:
        add(f"c5_{r['target']}", f"C5 · shaped for {r['target']} weeks",
            'Each role sized to its own load.', r)
    return out


def page_d(rmark):
    data = {
        'roles': {r: {'name': v['name']} for r, v in ROLES.items()},
        'scenarios': scenarios(),
        'wps': {i: {'name': w['name'], 'ms': S['schedule'][i]['milestone'],
                    'roles': {r: v for r, v in w['roles'].items() if r in ROLES},
                    'pw': w['effort_costed_pw']}
                for i, w in WPS.items()},
        'milestones': {m: {'name': MS[m]['name'], 'wps': MS[m]['wps']} for m in MS},
        'seedRate': SEED_RATE,
        'weeksPerMonth': WEEKS_PER_MONTH,
        'totalPw': L['totals']['effort_costed_pw'],
    }
    blob = json.dumps(data, separators=(',', ':'))
    rate_rows = ''.join(
        f'<tr><td><span class="rl {r}">{r}</span> {esc(v["name"])}</td>'
        f'<td class="num"><input class="inp rate" data-role="{r}" type="number" '
        f'min="0" step="50" value="{SEED_RATE}"></td></tr>' for r, v in ROLES.items())
    crew_rows = ''.join(
        f'<tr><td><span class="rl {r}">{r}</span> {esc(v["name"])}</td>'
        f'<td class="num"><input class="inp crew" data-role="{r}" type="number" '
        f'min="0" max="20" step="0.1" value="1"></td>'
        f'<td class="num sm" id="pw-{r}">—</td></tr>' for r, v in ROLES.items())
    opts = ''.join(f'<option value="{s["id"]}">{esc(s["label"])}</option>'
                   for s in data['scenarios'])
    return f"""
<h1>Phase D · the cost calculator</h1>
<p class="lede">Price any scenario from Phase C, or type in a crew of your own, and
break the result down four ways. Every figure is computed here in the page; nothing is
written in by hand. Change a rate and every number below it moves.</p>

{notation('pw', 'ms', 'wp')}

<h2>The two costs, and why both are shown</h2>
<div class="deflist">
<div class="ndef"><div class="nterm"><b>Paid</b></div>
<div class="ndesc">Crew size × weeks × rate. What actually leaves the bank. A person on
the payroll with nothing ready to work on is still paid.</div></div>
<div class="ndef"><div class="nterm"><b>Worked</b></div>
<div class="ndesc">Person-weeks actually worked × rate. What the delivered work was
worth. Always the smaller of the two.</div></div>
<div class="ndef"><div class="nterm"><b>Idle</b></div>
<div class="ndesc">The difference. Not waste in itself — some waiting is structural,
caused by Adobe's approvals and by activities waiting on each other — but it is real
money and it belongs in a price.</div></div>
</div>

<h2>Inputs</h2>
<p>Rates are placeholders, uniform across roles, because no rate card exists
{rmark('R-B3.1')}. They are prices rather than costs {rmark('R-B3.2')}, in whatever
currency you are working in. Crew is editable to a tenth of a person; time is editable
to the week.</p>

<div class="calcgrid">
  <div class="calcbox">
    <h4>Rate per person per week</h4>
    <table class="t"><tbody>{rate_rows}</tbody></table>
    <p class="sm">Placeholder values {rmark('R-B3.1')}. Set one rate per role, or the
    same rate for all — the split by location is not decided yet {rmark('R-B3.3')}.</p>
  </div>
  <div class="calcbox">
    <h4>Scenario</h4>
    <select id="scen" class="inp wide">{opts}<option value="custom">Custom — my own crew</option></select>
    <p class="sm" id="scen-note"></p>
    <h4>Duration</h4>
    <label class="lab">weeks <input class="inp" id="weeks" type="number" min="1" max="200"
      step="1" value="83"></label>
    <p class="sm" id="dur-words"></p>
  </div>
  <div class="calcbox">
    <h4>Crew, in tenths of a person</h4>
    <table class="t"><thead><tr><th>role</th><th>people</th><th>works</th></tr></thead>
    <tbody>{crew_rows}</tbody></table>
  </div>
</div>
<p><button class="btn" id="reset">Reset everything to the seeded values</button>
<span class="sm">Values also reset on reload — nothing is stored.</span></p>

<h2>The total</h2>
<div class="grid4">
  <div class="stat"><b id="t-paid">—</b><span>paid</span></div>
  <div class="stat"><b id="t-worked">—</b><span>worked</span></div>
  <div class="stat"><b id="t-idle">—</b><span>idle</span></div>
  <div class="stat"><b id="t-eff">—</b><span>of paid time used</span></div>
</div>
<p class="sm" id="cap-note"></p>

<h2>Broken down four ways</h2>
<div class="tabs">
  <button class="tb on" data-t="role">By role</button>
  <button class="tb" data-t="month">By month</button>
  <button class="tb" data-t="phase">By milestone</button>
  <button class="tb" data-t="wp">By activity</button>
</div>

<div class="tp on" id="tp-role">
  <p>Every role, its crew, and what that crew costs across the whole run.</p>
  <table class="t"><thead><tr><th>role</th><th>people</th><th>weeks</th>
  <th>paid person-weeks</th><th>worked</th><th>idle</th><th>rate</th>
  <th>paid</th><th>worked cost</th></tr></thead><tbody id="tb-role"></tbody></table>
</div>

<div class="tp" id="tp-month">
  <p>The same money spread across calendar months. One month is taken as
  {dur(WEEKS_PER_MONTH)} — twelve of them make a 52-week year
  {rmark('R-B4.1')}. Tick roles to include only those.</p>
  <div id="rolepicks" class="picks"></div>
  <table class="t"><thead><tr><th>month</th><th>weeks covered</th>
  <th>people working, on average</th><th>worked person-weeks</th>
  <th>paid</th><th>worked cost</th></tr></thead><tbody id="tb-month"></tbody></table>
</div>

<div class="tp" id="tp-phase">
  <p>Cost attributed to the milestone the work belongs to. This is a worked-cost view:
  idle time belongs to the programme, not to any one milestone.</p>
  <table class="t"><thead><tr><th>milestone</th><th>name</th><th>activities</th>
  <th>person-weeks</th><th>worked cost</th><th>share</th></tr></thead>
  <tbody id="tb-phase"></tbody></table>
</div>

<div class="tp" id="tp-wp">
  <p>Every activity priced on its own. Tick any subset to price a partial scope — the
  running total is below the table.</p>
  <p><button class="btn sm" id="all-on">select all</button>
     <button class="btn sm" id="all-off">clear</button>
     <span class="sm" id="wp-sum"></span></p>
  <table class="t"><thead><tr><th></th><th>id</th><th>activity</th><th>milestone</th>
  <th>person-weeks</th><th>worked cost</th></tr></thead><tbody id="tb-wp"></tbody></table>
</div>

<script id="calcdata" type="application/json">{blob}</script>
<script>
(function(){{
  var D = JSON.parse(document.getElementById('calcdata').textContent);
  var $ = function(id){{ return document.getElementById(id); }};
  var fmt = function(n){{ return Math.round(n).toLocaleString(); }};
  var pw = function(n){{ return (Math.round(n*10)/10).toLocaleString(); }};
  var durWords = function(x){{
    var w = Math.floor(x), d = Math.round((x-w)*5);
    if(d===5){{ w+=1; d=0; }}
    var s = w ? w+' week'+(w!==1?'s':'') : '';
    if(d) s += (s?' ':'')+d+' day'+(d!==1?'s':'');
    return s || '0 days';
  }};
  var roleIds = Object.keys(D.roles);
  var picked = {{}}; roleIds.forEach(function(r){{ picked[r]=true; }});
  var wpOn = {{}}; Object.keys(D.wps).forEach(function(i){{ wpOn[i]=true; }});

  function rates(){{
    var o={{}};
    document.querySelectorAll('input.rate').forEach(function(el){{
      o[el.dataset.role] = parseFloat(el.value)||0; }});
    return o;
  }}
  function crew(){{
    var o={{}};
    document.querySelectorAll('input.crew').forEach(function(el){{
      o[el.dataset.role] = parseFloat(el.value)||0; }});
    return o;
  }}
  function scen(){{
    var id = $('scen').value;
    return D.scenarios.filter(function(s){{ return s.id===id; }})[0] || null;
  }}
  function applyScenario(){{
    var s = scen();
    if(!s){{
      $('scen-note').textContent = 'Type any crew and any number of weeks. Worked time '
        + 'cannot be simulated here, so this view prices paid time and compares it with '
        + 'the ' + D.totalPw + ' person-weeks the programme needs.';
      return;
    }}
    $('scen-note').textContent = s.note;
    $('weeks').value = Math.round(s.weeks);
    document.querySelectorAll('input.crew').forEach(function(el){{
      el.value = (s.crew[el.dataset.role]||0).toFixed(1); }});
  }}

  function calc(){{
    var s = scen(), R = rates(), Cw = crew(), wk = parseFloat($('weeks').value)||0;
    $('dur-words').textContent = durWords(wk);
    var paid=0, worked=0, rows='';
    roleIds.forEach(function(r){{
      var people = Cw[r]||0;
      var paidPw = people*wk;
      var workPw = s ? (s.used[r]||0) : Math.min(paidPw, 0);
      var idlePw = Math.max(0, paidPw-workPw);
      var p = paidPw*(R[r]||0), wc = workPw*(R[r]||0);
      paid+=p; worked+=wc;
      $('pw-'+r).textContent = pw(workPw)+' pw';
      rows += '<tr><td><span class="rl '+r+'">'+r+'</span> '+D.roles[r].name+'</td>'
        + '<td class="num">'+people.toFixed(1)+'</td><td class="num">'+wk+'</td>'
        + '<td class="num">'+pw(paidPw)+'</td><td class="num">'+pw(workPw)+'</td>'
        + '<td class="num">'+pw(idlePw)+'</td><td class="num">'+fmt(R[r]||0)+'</td>'
        + '<td class="num">'+fmt(p)+'</td><td class="num">'+fmt(wc)+'</td></tr>';
    }});
    $('tb-role').innerHTML = rows;
    $('t-paid').textContent = fmt(paid);
    $('t-worked').textContent = fmt(worked);
    $('t-idle').textContent = fmt(paid-worked);
    $('t-eff').textContent = paid ? Math.round(worked/paid*100)+'%' : '—';
    var cap = 0; roleIds.forEach(function(r){{ cap += (Cw[r]||0)*wk; }});
    $('cap-note').textContent = s
      ? 'This scenario finishes all ' + D.totalPw + ' person-weeks of work.'
      : 'This crew over this many weeks buys ' + pw(cap) + ' person-weeks of capacity, '
        + 'against ' + D.totalPw + ' the programme needs — '
        + (cap >= D.totalPw ? 'enough, if the sequence allows it.'
                            : 'short by ' + pw(D.totalPw-cap) + '.');
    monthly(s, R, Cw, wk); phases(R); activities(R);
  }}

  function monthly(s, R, Cw, wk){{
    var per = D.weeksPerMonth, out='', n = Math.ceil(wk/per);
    for(var m=0;m<n;m++){{
      var from=m*per, to=Math.min(wk,(m+1)*per), span=to-from;
      var workPw=0, fte=0, paid=0, worked=0;
      roleIds.forEach(function(r){{
        if(!picked[r]) return;
        paid += (Cw[r]||0)*span*(R[r]||0);
        if(s){{
          for(var w=Math.floor(from); w<Math.ceil(to) && w<s.weekly.length; w++){{
            var v = s.weekly[w][r]||0; workPw += v; fte += v;
          }}
        }}
      }});
      worked = 0;
      roleIds.forEach(function(r){{
        if(!picked[r]||!s) return;
        for(var w=Math.floor(from); w<Math.ceil(to) && w<s.weekly.length; w++){{
          worked += (s.weekly[w][r]||0)*(R[r]||0);
        }}
      }});
      out += '<tr><td class="num">'+(m+1)+'</td><td class="num">'+durWords(span)+'</td>'
        + '<td class="num">'+(span?(fte/span).toFixed(1):'0')+'</td>'
        + '<td class="num">'+pw(workPw)+'</td>'
        + '<td class="num">'+fmt(paid)+'</td><td class="num">'+fmt(worked)+'</td></tr>';
    }}
    $('tb-month').innerHTML = out;
  }}

  function wpCost(i, R){{
    var w = D.wps[i], c = 0;
    Object.keys(w.roles).forEach(function(r){{ c += w.roles[r]*(R[r]||0); }});
    return c;
  }}

  function phases(R){{
    var tot=0, rows=[];
    Object.keys(D.milestones).forEach(function(m){{
      var list = D.milestones[m].wps, pwSum=0, cost=0;
      list.forEach(function(i){{ if(!D.wps[i]) return; pwSum += D.wps[i].pw; cost += wpCost(i,R); }});
      tot += cost; rows.push([m, D.milestones[m].name, list.length, pwSum, cost]);
    }});
    $('tb-phase').innerHTML = rows.map(function(x){{
      return '<tr><td class="mono">'+x[0]+'</td><td>'+x[1]+'</td>'
        + '<td class="num">'+x[2]+'</td><td class="num">'+pw(x[3])+'</td>'
        + '<td class="num">'+fmt(x[4])+'</td>'
        + '<td class="num">'+(tot?Math.round(x[4]/tot*100):0)+'%</td></tr>';
    }}).join('');
  }}

  function activities(R){{
    var rows='', sum=0, n=0;
    Object.keys(D.wps).forEach(function(i){{
      var c = wpCost(i,R);
      if(wpOn[i]){{ sum+=c; n++; }}
      rows += '<tr><td><input type="checkbox" class="wpck" data-i="'+i+'"'
        + (wpOn[i]?' checked':'') + '></td><td class="mono">'+i+'</td>'
        + '<td>'+D.wps[i].name+'</td><td class="mono sm">'+D.wps[i].ms+'</td>'
        + '<td class="num">'+pw(D.wps[i].pw)+'</td>'
        + '<td class="num">'+fmt(c)+'</td></tr>';
    }});
    $('tb-wp').innerHTML = rows;
    $('wp-sum').textContent = n + ' of ' + Object.keys(D.wps).length
      + ' activities selected · ' + fmt(sum) + ' worked cost';
    document.querySelectorAll('.wpck').forEach(function(cb){{
      cb.onchange = function(){{ wpOn[cb.dataset.i] = cb.checked; activities(rates()); }};
    }});
  }}

  // role pickers for the month view
  $('rolepicks').innerHTML = roleIds.map(function(r){{
    return '<label class="pick"><input type="checkbox" class="rp" data-r="'+r+'" checked> '
      + '<span class="rl '+r+'">'+r+'</span> '+D.roles[r].name+'</label>';
  }}).join('');
  document.querySelectorAll('.rp').forEach(function(cb){{
    cb.onchange = function(){{ picked[cb.dataset.r] = cb.checked; calc(); }};
  }});
  document.querySelectorAll('.tb').forEach(function(b){{
    b.onclick = function(){{
      document.querySelectorAll('.tb').forEach(function(x){{ x.classList.toggle('on', x===b); }});
      document.querySelectorAll('.tp').forEach(function(x){{
        x.classList.toggle('on', x.id === 'tp-'+b.dataset.t); }});
    }};
  }});
  $('all-on').onclick = function(){{ Object.keys(wpOn).forEach(function(i){{ wpOn[i]=true; }}); activities(rates()); }};
  $('all-off').onclick = function(){{ Object.keys(wpOn).forEach(function(i){{ wpOn[i]=false; }}); activities(rates()); }};
  $('scen').onchange = function(){{ applyScenario(); calc(); }};
  document.querySelectorAll('.inp').forEach(function(el){{ el.oninput = calc; }});
  $('reset').onclick = function(){{
    document.querySelectorAll('input.rate').forEach(function(el){{ el.value = D.seedRate; }});
    $('scen').selectedIndex = 0; applyScenario(); calc();
  }};
  applyScenario(); calc();
}})();
</script>
"""


CSS = """
.calcgrid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;margin:12px 0;max-width:1080px}
.calcbox{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:11px 14px}
.calcbox h4{margin:0 0 6px;font-size:11px;letter-spacing:.09em;text-transform:uppercase;
  color:var(--dim);font-weight:600}
.calcbox h4:not(:first-child){margin-top:12px}
.calcbox p{margin:6px 0 0}
.inp{background:var(--bg);border:1px solid var(--line);color:var(--ink);border-radius:5px;
  padding:4px 7px;font-family:ui-monospace,Menlo,monospace;font-size:13px;width:92px}
.inp.wide{width:100%;font-family:inherit}
.inp:focus{outline:none;border-color:var(--amber)}
.lab{font-size:13px;color:var(--dim)}
.btn{background:var(--panel);border:1px solid var(--line);color:var(--ink);border-radius:6px;
  padding:6px 12px;font-size:13px;cursor:pointer;font-family:inherit}
.btn:hover{border-color:var(--amber)}
.btn.sm{padding:3px 9px;font-size:12px}
.tabs{margin:14px 0 8px}
.tb{background:transparent;border:1px solid var(--line);color:var(--dim);border-radius:6px;
  padding:5px 12px;margin-right:6px;font-size:13px;cursor:pointer;font-family:inherit}
.tb.on{border-color:var(--amber);color:var(--amber)}
.tp{display:none}
.tp.on{display:block}
.picks{margin:6px 0 10px}
.pick{display:inline-flex;align-items:center;gap:5px;margin:3px 14px 3px 0;font-size:12.5px;
  color:var(--dim)}
@media (max-width:1100px){.calcgrid{grid-template-columns:1fr}}
"""
