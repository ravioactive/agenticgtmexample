#!/usr/bin/env python3
"""Phase C — the four constrained analyses.

Phase B answered "how fast could this go if people were never the limit". Phase C
puts real crews against the same work.

  C1  fixed crew, free time      how long does the minimum crew take?
  C2  fixed time, free crew      what crew does each deadline demand?
  C3  fixed crew per phase       what finishes inside each headcount envelope?
  C4  fixed weeks per phase      what finishes inside each window at that crew?
  C5  crew shaped to the work     what is the cheapest crew for a given finish date?

The scheduler is a weekly simulation rather than a formula, because a formula
cannot express the thing that actually decides these answers: a role sitting idle
because its next activity is waiting on a different role.

Writes scenarios.json.
"""
import json, pathlib
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent
L = json.loads((HERE / 'ledger.json').read_text())
S = json.loads((HERE / 'schedule.json').read_text())
WPS = {w['id']: w for w in L['work_packages']}
ROLES = L['roles']
SCH = S['schedule']
GATE_MODEL = S['gate_model']
FLOOR = S['floor_weeks']
MS = {m['id']: m for m in S['milestones']}

DT = 0.25                     # simulation step, in weeks
MAX_WEEKS = 200               # a run longer than this is reported as not converging
# Coordination cost has two parts, and conflating them was an error worth keeping
# out of the model. Putting more people on ONE activity has a steep cost. Running
# more activities side by side has a mild one: those people mostly do not talk to
# each other. Taxing every concurrent worker as though they coordinated with every
# other made a 60-person crew no faster than a 20-person crew, which is wrong.
PKG_FREE = 3                  # people on one activity before it starts to cost
PKG_DRAG = 0.08               # lost fraction per extra person on that activity
PROG_FREE = 8                 # programme size before the management tax starts
PROG_DRAG = 0.015             # lost fraction per FTE above that
PROG_CAP = 0.30               # the tax never exceeds this
RAMP = [0.5, 0.75, 1.0]       # productivity in the first weeks after joining

MIN_CREW = {r: ROLES[r]['min_fte'] for r in ROLES if ROLES[r]['costed']}


def gate_clear(gid, done_at):
    """When an Adobe approval clears, in weeks from the start."""
    m = GATE_MODEL[gid]
    if not m['starts_after']:
        return m['weeks']
    src = m['starts_after']
    return None if src not in done_at else done_at[src] + m['weeks']


def simulate(crew, phase_plan=None, stop_at=None, label='', phase_gates=None,
             phase_windows=None):
    """Run the whole ledger against a crew.

    crew        {role: FTE} held for the whole run, or the opening crew when
                phase_plan is given
    phase_plan  [(until_week, {role: FTE}), ...] to change crew at set points
    stop_at     stop the clock here and report what is unfinished
    phase_gates [(milestones_that_must_finish, {role: FTE}), ...] to raise or lower
                the crew when a phase's milestones are complete rather than on a date

    Priority when capacity is short: least slack first, then earliest start. That
    is what a delivery lead does — protect the chain that sets the end date.
    """
    remaining = {i: dict(WPS[i]['roles']) for i in WPS}
    for i in remaining:
        remaining[i] = {r: v for r, v in remaining[i].items() if ROLES[r]['costed']}
    done_at, started_at = {}, {}
    for i in list(remaining):
        if not remaining[i]:                     # uncosted-only work needs no crew
            done_at[i] = 0.0
    t = 0.0
    used = defaultdict(float)                    # role -> person-weeks actually worked
    idle = defaultdict(float)                    # role -> person-weeks with nothing to do
    timeline = []                                # per-step {role: fte busy}
    joined = {r: 0.0 for r in crew}              # when each role's current crew arrived
    cur = dict(crew)
    phase_marks = {}                             # stage -> week it began

    while t < MAX_WEEKS:
        if stop_at is not None and t >= stop_at:
            break
        if len(done_at) == len(WPS):
            break
        if phase_plan:
            for until, nxt in phase_plan:
                if t < until:
                    for r, v in nxt.items():
                        if abs(cur.get(r, 0) - v) > 1e-6:
                            joined[r] = t        # a change resets the ramp
                            cur[r] = v
                    break
        stage = None
        if phase_gates and phase_windows:
            # Same phase scope, but the clock moves the team on whether or not the
            # phase finished. This is the fixed-time question.
            stage, acc = 0, 0.0
            for k, wkc in enumerate(phase_windows):
                acc += wkc
                if t < acc:
                    stage = k
                    break
                stage = min(k + 1, len(phase_gates) - 1)
            for r, v in phase_gates[stage][1].items():
                if abs(cur.get(r, 0) - v) > 1e-6:
                    joined[r] = t
                    cur[r] = v
            phase_marks.setdefault(stage, round(t, 2))
        elif phase_gates:
            # A phase is finished when its own milestones are. Work outside the
            # current phase is not started, which is what foundations-first means:
            # the team does not run ahead into work whose foundation is unbuilt.
            stage = 0
            for need_ms, _ in phase_gates:
                if all(all(x in done_at for x in MS[m]['wps']) for m in need_ms):
                    stage += 1
                else:
                    break
            stage = min(stage, len(phase_gates) - 1)
            for r, v in phase_gates[stage][1].items():
                if abs(cur.get(r, 0) - v) > 1e-6:
                    joined[r] = t
                    cur[r] = v
            phase_marks.setdefault(stage, round(t, 2))

        ready = []
        for i, need in remaining.items():
            if i in done_at:
                continue
            if any(p not in done_at for p in WPS[i]['pred']):
                continue
            g = WPS[i].get('gate')
            if g and GATE_MODEL[g]['starts_after'] != i:
                gc = gate_clear(g, done_at)
                if gc is None or t < gc:
                    continue
            if stage is not None:
                allowed = set()
                for m in phase_gates[stage][0]:
                    allowed |= set(MS[m]['wps'])
                if i not in allowed:
                    continue
            ready.append(i)
        ready.sort(key=lambda i: (SCH[i]['float'], SCH[i]['es'], i))

        cap = {}
        for r, v in cur.items():
            wk = t - joined.get(r, 0.0)
            f = RAMP[min(int(wk), len(RAMP) - 1)] if wk < len(RAMP) else 1.0
            cap[r] = v * f
        assigned = defaultdict(float)
        alloc = defaultdict(dict)
        for i in ready:
            for r, left in remaining[i].items():
                if left <= 1e-9 or cap.get(r, 0) <= 1e-9:
                    continue
                take = min(cap[r], WPS[i]['conc'], left / DT)
                if take <= 1e-9:
                    continue
                cap[r] -= take
                assigned[r] += take
                alloc[i][r] = take

        heads = sum(assigned.values())
        prog = 1.0 - min(PROG_CAP, PROG_DRAG * max(0.0, heads - PROG_FREE))
        for i, per_role in alloc.items():
            if i not in started_at:
                started_at[i] = t
            on_pkg = sum(per_role.values())
            pkg = 1.0 - min(0.5, PKG_DRAG * max(0.0, on_pkg - PKG_FREE))
            drag = prog * pkg
            for r, fte in per_role.items():
                work = fte * DT * drag
                remaining[i][r] = max(0.0, remaining[i][r] - work)
                used[r] += work
            if all(v <= 1e-9 for v in remaining[i].values()):
                done_at[i] = round(t + DT, 2)
        for r, v in cur.items():
            idle[r] += max(0.0, v - assigned.get(r, 0.0)) * DT
        timeline.append({r: round(assigned.get(r, 0.0), 3) for r in ROLES if ROLES[r]['costed']})
        t = round(t + DT, 4)

    finished = {i: done_at[i] for i in done_at}
    unfinished = [i for i in WPS if i not in done_at]
    ms_done = {}
    for m in MS:
        wps = MS[m]['wps']
        ms_done[m] = round(max((done_at[i] for i in wps), default=0), 2) \
            if all(i in done_at for i in wps) else None

    total_cap = sum(sum(x.values()) for x in [cur]) * t
    return {
        'label': label,
        'crew': dict(cur),
        'crew_fte': round(sum(cur.values()), 2),
        'weeks': round(t, 2),
        'converged': len(done_at) == len(WPS),
        'finished': finished,
        'unfinished': unfinished,
        'milestone_done': ms_done,
        'used_pw': {r: round(v, 1) for r, v in used.items()},
        'idle_pw': {r: round(v, 1) for r, v in idle.items()},
        'utilisation': {r: round(used[r] / max(used[r] + idle[r], 1e-9) * 100, 1)
                        for r in used},
        'timeline': timeline,
        'completed_pw': round(sum(used.values()), 1),
        'total_pw': L['totals']['effort_costed_pw'],
        'phase_marks': phase_marks,
    }


def binding_constraint(run):
    """Name what actually held the run back."""
    u = run['utilisation']
    if not u:
        return 'nothing ran'
    busiest = max(u, key=u.get)
    idlest = min(u, key=u.get)
    if u[busiest] > 92:
        return (f"{ROLES[busiest]['name']} capacity — busy {u[busiest]:g}% of the run, "
                f"so every extra week of that role's work extends the programme")
    return (f"the dependency order, not headcount — the busiest role "
            f"({ROLES[busiest]['name']}) is only {u[busiest]:g}% used, and "
            f"{ROLES[idlest]['name']} is idle {100 - u[idlest]:g}% of the time waiting "
            f"for other work to finish")


# ------------------------------------------------------------------- C1
c1 = simulate(MIN_CREW, label='Minimum crew, no deadline')
c1['binding'] = binding_constraint(c1)

# The practical floor. Phase B's floor assumed coordination was free; this is what
# the same dependency order costs once it is not.
PRACTICAL = simulate({r: v * 20 for r, v in MIN_CREW.items()}, label='Unlimited crew')

# ------------------------------------------------------------------- C2
# Find the smallest crew that meets each deadline. Scale the minimum crew up
# until it fits, keeping the shape of the team rather than inventing a new one.
HORIZONS = [16, 20, 24, 34]


def crew_for(target_weeks):
    lo, hi = 1.0, 12.0
    best = None
    for _ in range(28):
        mid = (lo + hi) / 2
        trial = {r: round(v * mid, 1) for r, v in MIN_CREW.items()}
        run = simulate(trial, label=f'{target_weeks}-week deadline')
        if run['converged'] and run['weeks'] <= target_weeks:
            best, hi = run, mid
        else:
            lo = mid
    return best


c2 = []
for wk in HORIZONS:
    r = crew_for(wk)
    if r is None:
        c2.append({'target': wk, 'feasible': False,
                   'why': 'No crew reaches it. Adding people past the practical floor '
                          'slows the programme rather than speeding it.'})
    else:
        r['target'] = wk
        r['feasible'] = True
        r['binding'] = binding_constraint(r)
        c2.append(r)

# ------------------------------------------------------------------- C3
# Foundations first: a headcount envelope per phase, each phase running until its
# milestones are complete.
ENVELOPES = [5, 7, 9, 6]
PHASE_MILESTONES = [['M0', 'M1'], ['M2', 'M3'], ['M4', 'M5', 'M6'], ['M7']]


def scaled(total_fte):
    k = total_fte / sum(MIN_CREW.values())
    return {r: round(v * k, 2) for r, v in MIN_CREW.items()}


def phased_by_content():
    """One run, four crews. The crew changes when a phase's milestones complete.

    This is the foundations-first reading of the plan: do not enlarge the team
    until the work the enlarged team depends on actually exists.
    """
    gates = [(PHASE_MILESTONES[0], scaled(ENVELOPES[0]))]
    seen = []
    for k in range(1, len(ENVELOPES)):
        seen = seen + PHASE_MILESTONES[k - 1]
        gates.append((seen + PHASE_MILESTONES[k], scaled(ENVELOPES[k])))
    run = simulate(scaled(ENVELOPES[0]), phase_gates=gates, label='Foundations first')
    marks = run['phase_marks']
    phases = []
    for pi, (fte, targets) in enumerate(zip(ENVELOPES, PHASE_MILESTONES), 1):
        want = set()
        for m in targets:
            want |= set(MS[m]['wps'])
        start = marks.get(pi - 1, 0.0)
        end = max((run['finished'].get(i, 0) for i in want), default=start)
        phases.append({
            'phase': pi, 'fte': fte, 'crew': scaled(fte), 'milestones': targets,
            'starts_week': round(start, 2), 'ends_week': round(end, 2),
            'activities': sorted(want),
            'effort_pw': round(sum(WPS[i]['effort_costed_pw'] for i in want), 1)})
    return run, phases


c3_run, c3 = phased_by_content()
c3_run['binding'] = binding_constraint(c3_run)

# ------------------------------------------------------------------- C4
# Same envelopes, but each phase is cut off at a fixed number of weeks.
WINDOWS = [6, 8, 8, 4]
gates_c4 = [(PHASE_MILESTONES[0], scaled(ENVELOPES[0]))]
_seen = []
for _k in range(1, len(ENVELOPES)):
    _seen = _seen + PHASE_MILESTONES[_k - 1]
    gates_c4.append((_seen + PHASE_MILESTONES[_k], scaled(ENVELOPES[_k])))

c4_run = simulate(scaled(ENVELOPES[0]), phase_gates=gates_c4, phase_windows=WINDOWS,
                  stop_at=sum(WINDOWS), label='Fixed weeks per phase')
c4_run['binding'] = binding_constraint(c4_run)
c4_phases = []
cut = 0.0
for pi, (fte, wkc, targets) in enumerate(zip(ENVELOPES, WINDOWS, PHASE_MILESTONES), 1):
    lo, cut = cut, cut + wkc
    want = set()
    for m in targets:
        want |= set(MS[m]['wps'])
    inside = [i for i, w in c4_run['finished'].items() if lo < w <= cut]
    # carried over means not finished by the end of THIS window, not by the
    # end of the whole run — otherwise late work looks like it was on time
    left = sorted(i for i in want if c4_run['finished'].get(i, 1e9) > cut)
    c4_phases.append({
        'phase': pi, 'fte': fte, 'weeks': wkc, 'from_week': lo, 'to_week': cut,
        'milestones': targets,
        'completed': sorted(inside),
        'completed_pw': round(sum(WPS[i]['effort_costed_pw'] for i in inside), 1),
        'in_scope': sorted(want),
        'scope_pw': round(sum(WPS[i]['effort_costed_pw'] for i in want), 1),
        'unfinished_in_scope': left,
        'unfinished_pw': round(sum(WPS[i]['effort_costed_pw'] for i in left), 1)})

# ------------------------------------------------------------------- C5
# C1 fixes the shape of the crew and asks how long it takes. C2 scales that shape
# up and down as one block. Neither asks the question a delivery lead actually
# asks: given a date, how many of EACH role do I need so that nobody is idle?
#
# Coordinate descent. Start from each role's own workload spread over the target,
# then repeatedly add to whichever role is saturated and take away from whichever
# role has the most idle time, keeping every change that still meets the date.
SHAPE_TARGETS = [30, 40, 55, 70]
STEP = 0.2
FLOOR_FTE = 0.2


def shape_crew(target, rounds=40):
    role_pw = {r: L['totals']['by_role'][r] for r in MIN_CREW}
    crew = {r: max(FLOOR_FTE, round(v / target, 1)) for r, v in role_pw.items()}
    best = None
    frozen = set()
    for _ in range(rounds):
        run = simulate(crew, label=f'shaped for {target} weeks')
        if run['converged'] and run['weeks'] <= target:
            if best is None or sum(crew.values()) < best['crew_fte'] - 1e-9:
                best = dict(run)
            # trim the least-used role that is not already at its floor
            cands = [r for r in crew
                     if r not in frozen and crew[r] - STEP >= FLOOR_FTE]
            if not cands:
                break
            r = min(cands, key=lambda x: run['utilisation'].get(x, 0))
            crew[r] = round(crew[r] - STEP, 2)
        else:
            # the date was missed: reinforce whichever role was busiest
            if run['utilisation']:
                r = max(run['utilisation'], key=run['utilisation'].get)
            else:
                r = max(role_pw, key=role_pw.get)
            crew[r] = round(crew[r] + STEP, 2)
            frozen.add(r)
    if best is not None:
        best['target'] = target
        best['binding'] = binding_constraint(best)
        # what the same date costs when every role is scaled by one factor
        k = 1.0
        for _ in range(30):
            u = simulate({r: round(v * k, 2) for r, v in MIN_CREW.items()})
            if u['converged'] and u['weeks'] <= target:
                break
            k += 0.1
        best['uniform_fte'] = round(sum(MIN_CREW.values()) * k, 1)
        best['saving_fte'] = round(best['uniform_fte'] - best['crew_fte'], 1)
    return best


c5 = [r for r in (shape_crew(t) for t in SHAPE_TARGETS) if r]

out = {
    '_meta': {
        'phase': 'C — constrained analyses',
        'step_weeks': DT,
        'priority_rule': 'least slack first, then earliest start',
        'coordination': (f'two costs: {PKG_DRAG:.0%} per extra person on one activity '
                         f'above {PKG_FREE}, and a programme-wide {PROG_DRAG:.1%} per '
                         f'FTE above {PROG_FREE}, capped at {PROG_CAP:.0%}'),
        'ramp': 'a newly added person delivers half in week one and three quarters in week two',
        'unconstrained_floor_weeks': FLOOR,
        'practical_floor_weeks': PRACTICAL['weeks'],
    },
    'min_crew': MIN_CREW,
    'practical_floor': PRACTICAL,
    'c1': c1,
    'c2': c2,
    'c3_envelopes': ENVELOPES,
    'c3_phase_milestones': PHASE_MILESTONES,
    'c3': c3,
    'c3_run': c3_run,
    'c5_targets': SHAPE_TARGETS,
    'c5': c5,
    'c4_windows': WINDOWS,
    'c4': c4_run,
    'c4_phases': c4_phases,
}
(HERE / 'scenarios.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))

print(f"unconstrained floor      {FLOOR} weeks (coordination assumed free)")
print(f"practical floor          {PRACTICAL['weeks']} weeks at "
      f"{PRACTICAL['crew_fte']:g} FTE, once coordination is charged for")
print(f"\nC1 minimum crew {c1['crew_fte']} FTE -> {c1['weeks']} weeks "
      f"({'all work done' if c1['converged'] else 'did not finish'})")
print(f"   binding: {c1['binding']}")
print('   utilisation:', ', '.join(f"{r} {v:g}%" for r, v in c1['utilisation'].items()))
print('\nC2 deadlines:')
for r in c2:
    if not r['feasible']:
        print(f"   {r['target']:>3} weeks  INFEASIBLE — {r['why']}")
    else:
        print(f"   {r['target']:>3} weeks  needs {r['crew_fte']:>5.1f} FTE "
              f"-> finishes {r['weeks']:g} · " +
              ', '.join(f"{k} {v:g}" for k, v in r['crew'].items()))
print(f"\nC3 foundations first — {c3_run['weeks']} weeks total:")
for p in c3:
    print(f"   phase {p['phase']}  {p['fte']} FTE  {'+'.join(p['milestones']):<12} "
          f"weeks {p['starts_week']:>5.1f}-{p['ends_week']:<5.1f} "
          f"{len(p['activities']):>2} activities  {p['effort_pw']:>6.1f} pw")
print('\nC4 fixed windows:')
for p in c4_phases:
    print(f"   phase {p['phase']}  {p['fte']} FTE x {p['weeks']} wks  "
          f"weeks {p['from_week']:>2g}-{p['to_week']:<2g}  "
          f"finished {len(p['completed']):>2}/{len(p['in_scope']):<2} in scope  "
          f"{p['completed_pw']:>5.1f}/{p['scope_pw']:<6.1f} pw  "
          f"carried over {len(p['unfinished_in_scope'])}")
print('\nC5 crew shaped to each role\'s own load:')
for r in c5:
    print(f"   {r['target']:>3} weeks  {r['crew_fte']:>5.1f} FTE shaped vs "
          f"{r['uniform_fte']:>5.1f} uniform (saves {r['saving_fte']:g}) · "
          + ', '.join(f'{k} {v:g}' for k, v in r['crew'].items()))
    print(f"            utilisation " + ', '.join(f'{k} {v:g}%' for k, v in r['utilisation'].items()))
print(f"   after {sum(WINDOWS)} weeks: {len(c4_run['finished'])}/{len(WPS)} activities done, "
      f"{c4_run['completed_pw']}/{c4_run['total_pw']} person-weeks delivered")
