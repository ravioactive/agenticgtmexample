#!/usr/bin/env python3
"""Decomposition of the agent programme into build + the three lifecycle paths.
Every figure is read from the staffing ledger via the deck-aligned plan's model."""
import sys, json, pathlib
sys.path.insert(0, '/sessions/gracious-hopeful-thompson/mnt/ruvu/proposal_work/deck-aligned-plan')
import model as M
COMP = M.composition()
def pw(i): return sum(M.pw_of(i)*f for _m, rows in COMP.items() for w, f in rows if w == i)
def nm(i):  return M.NEW[i][2] if i in M.NEW else M.NAME[i]
def wht(i): return M.NEW[i][3] if i in M.NEW else M.WHAT_OVERRIDE.get(i, M.WHAT[i])

BUILD = [
 ('WP-2.1a', 'The shared scaffold every skill reuses: packaging format, invocation contract, '
             'deployment path.'),
 ('WP-2.3b', 'The connector from Copilot into governed Databricks data, on an approved MCP pattern.'),
 ('WP-2.3c', 'The router: an intent taxonomy and classifier that decides which skill answers.'),
 ('WP-2.1b', 'Capability one: coverage, stalled deals, forecast variance, leadership email draft.'),
 ('WP-2.1c', 'Capability two: risk-ranked accounts, QBR health slide, outreach draft.'),
 ('WP-2.1d', 'Capability three: account briefing, call-prep notes, top-account list, risk flags.'),
 ('WP-2.1e', 'Capability four: RTB review deck, QBR pack, drift and anomaly flags.'),
 ('WP-2.1f', 'The generators that turn an answer into a Power BI view, a deck or an email draft.'),
 ('WP-2.1g', 'The surfaces a user actually reads: answer layout, refusal and withholding behaviour.'),
 ('WP-2.3d', 'Persona framing: the same governed answer, shaped for who asked.'),
 ('WP-2.2a', 'The hub template: source types, owner model, access pattern, refresh cadence.'),
 ('WP-2.2b', 'The boundary deciding which questions belong in a hub and which at the front door.'),
]
GOVERN = ['WP-1.3a','WP-1.3b','WP-1.3d','WP-2.3e','WP-1.4e','WP-1.3c','WP-2.3f','WP-2.4c','WP-2.5a','WP-2.5b']
PROVE  = ['WP-1.4a','WP-1.4b','WP-1.4c','WP-1.4d','WP-1.4f','WP-1.5b','WP-2.3g','WP-2.4a','WP-2.4b']
ROLL   = ['WP-2.1h','WP-2.1i','WP-2.2c','WP-2.2d','WP-2.2e','WP-2.4d','WP-2.4e','WP-2.5c']
seen = set(x[0] for x in BUILD) | set(GOVERN) | set(PROVE) | set(ROLL)
FOUND = [w for m, rows in COMP.items() for w, _f in rows if w not in seen]
FOUND = sorted(set(FOUND))

GATES = [
 ('Adobe IT', 'Environment and access provisioning', 2,
  'Workspace, Unity Catalog roles, Entra identities, repo and CI onboarding inside the tenancy.',
  'Nothing starts. This gate heads the critical path.'),
 ('Adobe Privacy', 'Redaction policy approval', 3,
  'What counts as sensitive, and what the redaction rule is. Adobe owns the definition; we build '
  'the detection, the filtering and the tests.',
  'No context row can be written, so the context layer stalls.'),
 ('Adobe CoE', 'Baseline metrics provision', 2,
  'The current adoption, analyst-hours and cycle-time numbers every target is set against.',
  'Targets cannot be proposed, so the measurement framework has nothing to hold.'),
 ('RTM owners', 'Definition approvals', 0,
  'Sign-off that a concept, metric or answer key is correct for that route to market.',
  'Throughput-bound rather than a fixed wait: paced by how fast reviewers clear the queue. '
  'This is the one that scales with rollout.'),
 ('Adobe IT Security', 'Agent-publishing approval', 3,
  'Audit logging, access evidence and the verification pack behind each release.',
  'The agent cannot be published, so nothing reaches a user.'),
 ('Adobe AI Council', 'Session-data retention', 4,
  'Whether turn-by-turn session data may be captured and kept.',
  'Tracing stays off, so the evaluation loop has nothing to learn from.'),
]

EVAL_LOOP = [
 ('A user asks something and the answer is wrong or withheld',
  'Adobe user, on Adobe’s platform',
  'The behaviour only exists in production. It cannot be reproduced from a spec.'),
 ('Find the trace behind that answer',
  'Ruvu, using session and tool-call tracing',
  'Requires the tracer to be live, which requires the AI Council gate to have cleared.'),
 ('Decide whether it is a real defect or a definition dispute',
  'Adobe RTM owner with Ruvu',
  'Most “wrong answers” at this layer are two teams meaning different things by one metric.'),
 ('Promote the trace to an evaluation case and author the answer key',
  'Ruvu proposes, Adobe RTM owner approves',
  'An eval without an owner-approved key proves nothing.'),
 ('Fix the skill, the context or the routing',
  'Ruvu',
  'The only step in the loop that is purely build work.'),
 ('Re-run the versioned test set and confirm no regression',
  'Ruvu, on the harness',
  'Confirms the fix and that nothing else broke.'),
 ('Redeploy and verify in production',
  'Ruvu, published through Adobe',
  'Publishing runs through the IT Security gate each time.'),
]

WAVES = [('Wave 01','SMB','the pathfinder — all four capabilities and one hub, end to end through acceptance'),
         ('Wave 02','X-RTM, CORP','the first proof it travels; context, personas and routing weights move'),
         ('Wave 03','EDU','heavier definition variance, sequenced behind its own owner reviews'),
         ('Wave 04','Channel','sequenced to its own Layer 2 readiness and a reseller motion that reports differently')]

def block(ids, extra=None):
    out = []
    for i in ids:
        d = (extra or {}).get(i) or wht(i)
        out.append({'id': i, 'name': nm(i), 'what': d, 'pw': round(pw(i), 2),
                    'hrs': round(pw(i)*40)})
    return sorted(out, key=lambda x: -x['pw'])

D = {'build': block([x[0] for x in BUILD], {x[0]: x[1] for x in BUILD}),
     'govern': block(GOVERN), 'prove': block(PROVE), 'roll': block(ROLL),
     'found': block(FOUND), 'gates': GATES, 'loop': EVAL_LOOP, 'waves': WAVES}
for k in ('build','govern','prove','roll','found'):
    D[k+'_pw'] = round(sum(x['pw'] for x in D[k]), 2)
    D[k+'_hrs'] = round(D[k+'_pw']*40)
D['total_pw'] = round(sum(D[k+'_pw'] for k in ('build','govern','prove','roll','found')), 2)
D['nonhappy_pw'] = round(D['govern_pw']+D['prove_pw']+D['roll_pw'], 2)
D['gate_weeks'] = sum(g[2] for g in GATES)
pathlib.Path('data.json').write_text(json.dumps(D, ensure_ascii=False, indent=1))
print('build %.2f pw (%d h) · govern %.2f · prove %.2f · roll %.2f · foundation %.2f · total %.2f'
      % (D['build_pw'], D['build_hrs'], D['govern_pw'], D['prove_pw'], D['roll_pw'],
         D['found_pw'], D['total_pw']))
print('build share %.0f%% · non-happy %.2f pw = %.2fx the build · gate weeks %d'
      % (D['build_pw']/D['total_pw']*100, D['nonhappy_pw'],
         D['nonhappy_pw']/D['build_pw'], D['gate_weeks']))
