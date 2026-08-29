#!/usr/bin/env python3
"""Phase B — the unconstrained roadmap spine.

No headcount limit and no deadline. Only three things set the shape: the
dependency graph, the Adobe gates, and how many people a single work package can
usefully absorb. What comes out is the floor — the shortest this programme can be
run at any price — plus the peak concurrent demand each role would have to meet to
achieve it, and the branches that can run beside the critical path.

Duration model: a package's dominant role can be split across at most `conc`
people, so duration = max(role person-weeks) / conc. Other roles' work fits inside
that window. Effort never changes with concurrency; only elapsed time does.

Writes schedule.json.
"""
import json, pathlib
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent
L = json.loads((HERE / 'ledger.json').read_text())
WPS = {w['id']: w for w in L['work_packages']}
GATES = L['gates']
ROLES = L['roles']
P = L['params']

# --------------------------------------------------------------------- gates
# When each gate clears. A gate whose clock starts after a work package is
# blocked by that package's finish, so the package itself is exempt from it.
GATE_MODEL = {
    'G1': {'starts_after': None,      'weeks': GATES['G1']['weeks']},
    'G2': {'starts_after': None,      'weeks': GATES['G2']['weeks']},
    'G3': {'starts_after': 'WP-1.3c', 'weeks': GATES['G3']['weeks']},
    'G4': {'starts_after': None,      'weeks': GATES['G4']['weeks']},
    'G5': {'starts_after': None,      'weeks': 1,
           'note': 'One week of owner-approval lag on each gated package. The '
                   'review queue itself is modelled as a duration floor on the '
                   'curation package, not as a delay on everything it touches.'},
    'G6': {'starts_after': None,      'weeks': GATES['G6']['weeks']},
}

# Review throughput sets a floor on how fast curation can finish, however many
# analysts prepare concepts: Adobe reviewers approve at a fixed rate.
CTX = P['ctx']
REVIEW_FLOOR = round((CTX['concepts_target']['v'] - CTX['concepts_seeded']['v'])
                     / (CTX['review_per_week']['v'] * CTX['reviewers']['v']), 2)
DURATION_FLOOR = {'WP-1.2e': REVIEW_FLOOR}

# ---------------------------------------------------------------- milestones
# Ordered by what each one makes possible, not by BOM number.
MILESTONES = [
 ('M0', 'Access granted and the estate understood',
  'Nothing can be built until the team can reach Adobe systems and has walked the '
  'existing platform. This milestone buys the right to start.',
  'Adobe environment reachable, the estate walked end to end, gate calendar agreed.',
  ['WP-M1', 'WP-M2', 'WP-M3']),
 ('M1', 'Architecture endorsed and target state specified',
  'The verdict Adobe asked for, plus the blueprint everything else builds against.',
  'Endorse-or-critique verdict issued; target-state architecture and L2 gap estimate accepted.',
  ['WP-1.1a', 'WP-1.1b', 'WP-1.1c', 'WP-1.2a', 'WP-2.3a']),
 ('M2', 'One governed answer, end to end',
  'A real question reaches governed data through the front door, under the asking '
  'user\'s own permissions, and comes back with a citation. This is the milestone '
  'that proves the architecture rather than describing it.',
  'One question answered through Copilot via MCP against L2/L3, identity carried '
  'through, RBAC enforced at the data.',
  ['WP-1.3b', 'WP-2.3b', 'WP-2.3c', 'WP-2.3d', 'WP-2.3e', 'WP-1.1i']),
 ('M3', 'The acceptance test exists and can be run',
  'The live bar becomes measurable instead of aspirational. Nothing can be called '
  'done before this exists, because "done" is defined by it.',
  'Harness runs a versioned test set and reports accuracy, P95 latency, cost and '
  'RBAC violations against an approved answer key.',
  ['WP-1.4a', 'WP-1.4b', 'WP-1.4c', 'WP-1.4d', 'WP-1.4e', 'WP-1.5b']),
 ('M4', 'Context layer agent-ready',
  'Concepts carry owners, freshness and conflict state, and nothing sensitive '
  'reaches a draft row.',
  'Redaction runs upstream of drafting; conflict and staleness detection live; '
  'concepts reaching owner-approved status at review throughput.',
  ['WP-1.2b', 'WP-1.2c', 'WP-1.2d', 'WP-1.2e', 'WP-1.2f', 'WP-1.3a', 'WP-1.3d']),
 ('M5', 'Capabilities packaged',
  'Four skills built once behind one entry point, with the artifacts they produce '
  'and the surfaces users actually read.',
  'All four skills invocable through the orchestrator, artifact generators working, '
  'first human-eval round complete.',
  ['WP-2.1a', 'WP-2.1b', 'WP-2.1c', 'WP-2.1d', 'WP-2.1e', 'WP-2.1f', 'WP-2.1g', 'WP-1.4f']),
 ('M6', 'Governed operations',
  'Every session traced, every claim checked against a source, cost bounded, and '
  'the security evidence Adobe needs in order to publish.',
  'Sentinel receiving telemetry, citation validation live, cost ceiling enforced, '
  'agent published through Adobe.',
  ['WP-1.3c', 'WP-2.3f', 'WP-2.3g', 'WP-2.4a', 'WP-2.4b', 'WP-2.4c', 'WP-2.4d',
   'WP-2.4e', 'WP-2.5a', 'WP-2.5b']),
 ('M7', 'Every capability certified on every route to market',
  'Every capability certified on every RTM, hubs replicable from a template, the '
  'data foundation closed out and the consolidation path written.',
  'All skill-RTM pairs pass the live bar; L2 targets met for Channel, CORP and EDU; '
  'hub blueprint portable; consolidation roadmap accepted.',
  ['WP-1.1d', 'WP-1.1e', 'WP-1.1f', 'WP-1.1g', 'WP-1.1h', 'WP-2.1h', 'WP-2.1i',
   'WP-2.2a', 'WP-2.2b', 'WP-2.2c', 'WP-2.2d', 'WP-2.2e', 'WP-1.5a', 'WP-1.5c',
   'WP-2.5c']),
]
MS_OF = {wp: m[0] for m in MILESTONES for wp in m[4]}


def duration(w):
    """Elapsed weeks at unlimited headcount."""
    dom = max(w['roles'].values())
    d = dom / max(w['conc'], 1)
    return round(max(d, DURATION_FLOOR.get(w['id'], 0)), 2)


def gate_ready(gid, ef):
    m = GATE_MODEL[gid]
    base = ef[m['starts_after']] if m['starts_after'] else 0.0
    return base + m['weeks']


def schedule():
    es, ef = {}, {}
    order, seen = [], set()

    def visit(i):
        if i in seen:
            return
        seen.add(i)
        for p in WPS[i]['pred']:
            visit(p)
        order.append(i)

    for i in WPS:
        visit(i)

    for i in order:
        w = WPS[i]
        start = max([ef[p] for p in w['pred']] or [0.0])
        g = w.get('gate')
        if g and GATE_MODEL[g]['starts_after'] != i:
            start = max(start, gate_ready(g, ef))
        es[i] = round(start, 2)
        ef[i] = round(start + duration(w), 2)
    return es, ef, order


ES, EF, ORDER = schedule()
FLOOR = round(max(EF.values()), 2)

# Backward pass. A package's latest finish is the earliest LATEST START among its
# successors — using their early start instead would mark every binding
# predecessor as critical, which is most of the graph.
SUCC = {i: [s for s in WPS if i in WPS[s]['pred']] for i in WPS}
LF, LS = {}, {}
for i in reversed(ORDER):
    LF[i] = round(min([LS[s] for s in SUCC[i]] or [FLOOR]), 2)
    LS[i] = round(LF[i] - duration(WPS[i]), 2)
FLOAT = {i: round(LS[i] - ES[i], 2) for i in WPS}
CRITICAL = {i for i in WPS if FLOAT[i] <= 0.01}


def critical_chain():
    """The longest dependency chain, as an actual walk rather than a filter."""
    ends = [i for i in CRITICAL if abs(EF[i] - FLOOR) < 0.01]
    if not ends:
        ends = [max(EF, key=EF.get)]
    node, chain = ends[0], []
    while node:
        chain.append(node)
        preds = [p for p in WPS[node]['pred'] if p in CRITICAL
                 and abs(EF[p] - ES[node]) < 0.01]
        node = preds[0] if preds else None
    return list(reversed(chain))


def merge_point(i):
    """Where an offshoot rejoins the spine.

    The critical chain runs entirely inside the Layer 2 lane, so "nearest
    critical descendant" would be empty for almost everything. The spine that
    matters to a reader is the milestone sequence: a branch rejoins at the first
    downstream package belonging to a different milestone. A branch with no such
    successor ends at its own milestone's exit.
    """
    seen, frontier = set(), [i]
    mine = MS_OF.get(i)
    while frontier:
        cur = frontier.pop(0)
        for nxt in WPS:
            if cur in WPS[nxt]['pred'] and nxt not in seen:
                seen.add(nxt)
                if MS_OF.get(nxt) != mine:
                    return f"{nxt} · {MS_OF.get(nxt)}"
                frontier.append(nxt)
    return f"{mine} exit"


# ------------------------------------------------------------- role loading
WEEKS = int(FLOOR) + 1
load = {r: [0.0] * WEEKS for r in ROLES}
for i, w in WPS.items():
    d = duration(w) or 0.01
    for r, pwk in w['roles'].items():
        rate = pwk / d                      # FTE while the package is running
        a, b = ES[i], EF[i]
        for wk in range(int(a), min(int(b) + 1, WEEKS)):
            overlap = max(0.0, min(b, wk + 1) - max(a, wk))
            load[r][wk] += rate * overlap

peak = {r: round(max(v), 2) for r, v in load.items()}

# ------------------------------------------------------------------ output
ms_rows = []
for mid, name, why, exit_c, wps in MILESTONES:
    eff = sum(WPS[i]['effort_pw'] for i in wps)
    score = sum(5 - WPS[i]['value'] for i in wps)      # value tier 1 scores 4
    ms_rows.append({
        'id': mid, 'name': name, 'why': why, 'exit': exit_c, 'wps': wps,
        'effort_pw': round(eff, 1),
        'value_score': score,
        'value_density': round(score / eff, 3),
        'start': round(min(ES[i] for i in wps), 2),
        'finish': round(max(EF[i] for i in wps), 2),
        'critical_wps': [i for i in wps if i in CRITICAL],
        'gated': sorted({WPS[i]['gate'] for i in wps if WPS[i].get('gate')}),
    })

branches = []
for i in sorted(WPS, key=lambda x: ES[x]):
    if i in CRITICAL:
        continue
    branches.append({'id': i, 'name': WPS[i]['name'], 'milestone': MS_OF.get(i),
                     'start': ES[i], 'finish': EF[i], 'float': FLOAT[i],
                     'merges_into': merge_point(i)})

out = {
    '_meta': {
        'phase': 'B — unconstrained spine',
        'model': 'Dependency order and Adobe gates only. No headcount ceiling, no deadline.',
        'duration_rule': 'max(role person-weeks) / max useful concurrency',
        'review_floor_weeks': REVIEW_FLOOR,
    },
    'floor_weeks': FLOOR,
    'critical_path': critical_chain(),
    'zero_float': [i for i in ORDER if i in CRITICAL],
    'milestones': ms_rows,
    'branches': branches,
    'peak_fte': peak,
    'load': {r: [round(x, 2) for x in v] for r, v in load.items()},
    'gate_model': GATE_MODEL,
    'schedule': {i: {'es': ES[i], 'ef': EF[i], 'dur': duration(WPS[i]),
                     'float': FLOAT[i], 'critical': i in CRITICAL,
                     'milestone': MS_OF.get(i)} for i in WPS},
}
(HERE / 'schedule.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))

print(f"floor duration      {FLOOR} weeks  ({FLOOR/4.33:.1f} months)")
print(f"critical chain      {len(out['critical_path'])} packages · zero float: {len(out['zero_float'])} of {len(WPS)}")
print(f"parallel branches   {len(branches)}")
print(f"review floor        {REVIEW_FLOOR} weeks on WP-1.2e")
print('\npeak concurrent FTE, unconstrained:')
for r, v in sorted(peak.items(), key=lambda x: -x[1]):
    print(f"  {r:<4} {ROLES[r]['name']:<32} {v:>5.2f}")
print(f"  {'':4} {'TOTAL':<32} {sum(peak.values()):>5.2f}")
print('\nmilestones by value density (value score per person-week):')
for m in sorted(ms_rows, key=lambda x: -x['value_density']):
    print(f"  {m['id']} {m['name'][:42]:<44} {m['value_density']:>6.3f}"
          f"  {m['effort_pw']:>6.1f} pw   wk {m['start']:>5.1f}-{m['finish']:<5.1f}")
print('\ncritical path:')
print('  ' + ' → '.join(out['critical_path']))
