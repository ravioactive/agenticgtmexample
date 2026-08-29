#!/usr/bin/env python3
"""Chapter 2 deliverables: the repeatable pattern, then one per route to market,
then the rollout and post-deployment work. Sequenced from the deck-aligned plan."""
import json, pathlib, sys
sys.path.insert(0,'/sessions/gracious-hopeful-thompson/mnt/ruvu/proposal_work/deck-aligned-plan')
import model as M, sched as SC
SCH=SC.schedule(); COMP=M.composition()
def nm(i): return M.NEW[i][2] if i in M.NEW else M.NAME[i]

CH2=[m for m in M.MILESTONES if m[2]=='CH2']
stages=[]
for m in CH2:
    acts=[{'name':nm(w),'pw':round(M.pw_of(w)*f,2)} for w,f,*_ in SCH[m[0]]]
    stages.append({'name':M.ms_name(m[0]),'window':f'months {m[3]:g}-{m[4]:g}',
                   'pw':round(sum(a['pw'] for a in acts),2),'acts':acts})

# The end-to-end pattern every route repeats
PATTERN = [
 ('1','Data Binding','Bind the route to the governed surface',
  'Confirm the route\'s conformed tables are readable, its permission model resolves, and its approved queries return.',
  'Governed access surface · Unity Catalog · Entra',
  'A question from this route reaches data under the asking user\'s own permissions.'),
 ('2','Context Load','Load the route\'s meaning',
  'Curate and get owner approval for the definitions, KPI lineage and query mapping this route argues about.',
  'Business context repository · named route reviewer',
  'Every metric this route uses has one approved definition with an owner.'),
 ('3','Capability Configuration','Configure the four named capabilities',
  'Pipeline and Bookings, Retention Risk, Account Briefing and Analyst Operations are configured for this route. Context, personas, routing weights and test deltas move; the skills are not rewritten.',
  'Capability skills · intent router · persona framing',
  'All four named capabilities answer for this route.'),
 ('4','Hub Standup','Stand up the route\'s knowledge hub',
  'Scope the hub to this route on the template, with the same freshness, citation and confidence controls.',
  'Knowledge hubs · handoff boundary',
  'Deeper reasoning available behind the front door, not beside it.'),
 ('5','Answer Key Authoring','Author the answer keys and test set',
  'One hundred test questions per capability, with keys the route owner approves.',
  'Evaluation harness · route owner',
  'The bar for this route is defined before anything is judged against it.'),
 ('6','Live-Bar Certification','Run the four named acceptance criteria',
  'Accuracy at 95%, Response time under 8 seconds at P95, Unassisted success for 5 of 8 users, and zero Access violations.',
  'Evaluation harness · access boundary suite · user panel',
  'Pass or fail on evidence, not opinion.'),
 ('7','Security Sign-off','Produce the security evidence and publish',
  'Audit logging, access evidence and the verification pack, then the publishing handoff.',
  'Security evidence · registry · Adobe IT Security',
  'The release is signed and reaches users.'),
 ('8','Audience Release','Open the audience and watch',
  'Widen the user group behind a qualification gate, with tracing, cost and routing quality live.',
  'Observability · cost guardrail · routing quality',
  'The route is live, measured, and safe to build the next wave on.'),
]

RTM = [
 ('SMB','Wave 01 · the pathfinder','~95%','85 tables, validation only','0 tables to build',
  'Proves the whole pattern end to end. Pipeline and Bookings, Retention Risk, Account Briefing and Analyst Operations, plus one hub, taken through full live-bar acceptance in this route before any other route starts.',
  ['Chosen because its Layer 2 foundation is the most mature, so the pattern is tested rather than the data.',
   'Carries the full eight-user panel and both evaluation rounds, satisfying Unassisted success — later routes inherit the protocol.',
   'Every defect found here changes the pattern; defects found later change only a configuration.',
   'Renewals-manager and SMB seller personas are the primary readers.'],
  'This is the only route where the pattern itself is on trial. Everything after it is configuration.'),
 ('X-RTM','Wave 02 · the nearest neighbour','~95%','85 tables, validation only','0 tables to build',
  'The first proof the pattern travels. Cross-route aggregation semantics are the new problem, not the data.',
  ['Layer 2 is already at target, so the work is definition reconciliation rather than table building.',
   'Introduces cross-route roll-up questions where one metric must aggregate over routes that count differently.',
   'Tests whether the context repository can hold two correct definitions and name which one it used.',
   'Runs with a reduced panel, since the protocol is already proven.'],
  'The risk here is semantic, not structural: an answer that is right for one route and wrong when summed.'),
 ('CORP','Wave 02 · alongside X-RTM','~80% to 95%','85 tables in scope','about 13 tables to build',
  'Enterprise deal shapes. Longer cycles, larger deals, and a forecast that behaves differently.',
  ['Layer 2 closure runs in parallel and is owned by Adobe data engineering, not by this build.',
   'Capability configuration cannot certify until the tables it reads reach the readiness target.',
   'Deal-stage and forecast-category definitions differ from SMB and need their own approved keys.',
   'Enterprise seller and GTM operations personas dominate.'],
  'This route is the first where the build waits on someone else\'s data work — the dependency is visible here.'),
 ('EDU','Wave 03 · the longer tail','~80% to 95%','85 tables in scope','about 13 tables to build',
  'Heavier definition variance, sequenced behind its own owner reviews rather than behind the build.',
  ['Academic-year seasonality means period comparisons cannot reuse the standard calendar logic.',
   'More contested definitions per concept, so the review queue is the pacing constraint.',
   'Sequenced after CORP so the reviewer capacity freed by CORP can be applied here.',
   'Requires its own freshness cadence because term-based cycles drift differently.'],
  'The constraint on this route is reviewer throughput, not engineering.'),
 ('Channel','Wave 04 · on its own clock','~40% to 95%','85 tables in scope','about 47 tables to build',
  'A reseller motion that reports differently. Last on purpose, not last by neglect.',
  ['The largest Layer 2 gap in the estate, and the only one on the programme critical path.',
   'Sell-in and sell-through are different events; a single bookings definition does not hold.',
   'Partner hierarchy adds an access dimension — some rows are withheld from some sellers by design.',
   'Until Layer 2 reaches target, Channel is explicitly excluded in the answer itself rather than footnoted.'],
  'This route is gated on Adobe data engineering reaching the readiness target, which the plan treats as a named external dependency.'),
]

ROLLOUT = [
 ('The Evaluation Loop','From a production defect to a verified fix',
  ['A wrong or withheld answer surfaces in production, where the behaviour actually exists.',
   'The session trace behind it is retrieved — which requires tracing to be switched on.',
   'The route owner decides whether it is a defect or a definition dispute. Most are the latter.',
   'The trace is promoted to an evaluation case and an answer key is authored and approved.',
   'The fix is made, the versioned test set is re-run, and the release is republished and verified.'],
  'Only one of these five steps is build work. The rest need an Adobe counterpart.'),
 ('The Publishing Gate','Enforcement, evidence and the release approval',
  ['Identity is carried into the query so access applies at the data, not the prompt.',
   'An automated boundary suite runs over the whole test set on every release.',
   'Audit logging and access evidence are produced as a verification pack.',
   'Adobe IT Security reviews the pack and approves publishing.',
   'Telemetry streams to the SIEM continuously, not at review time.'],
  'Publishing runs through this gate on every release, not once at the start.'),
 ('The Rollout Harness','Qualification gates before an audience grows',
  ['Each wave configures, tests, clears the bar, then widens the audience.',
   'A gate is a pass on all four acceptance criteria, evidenced by the harness.',
   'Observability must be ahead of the audience, not catching up with it.',
   'A failed gate returns the route to configuration; it does not widen and hope.',
   'Rollback to the previous release is a registry operation, targeted within the hour.'],
  'The pattern is never rebuilt. The proof is redone for every route, and that is what scales with routes.'),
 ('The Measurement Frame','What is recorded, and what it governs',
  ['Accuracy, Response time, cost per query and citation resolution, per named capability per route.',
   'Routing precision and clarification rate, to tell a routing defect from a skill defect.',
   'Access violations, which must be zero to publish.',
   'Unassisted success from the panel, then adoption from live use.',
   'Cost per active user, reviewed quarterly against the ceiling.'],
  'These numbers decide whether the next wave opens. They are the rollout control, not a report.'),
]
CAPS=[('Pipeline and Bookings','coverage, stalled deals, forecast variance, leadership email draft'),
      ('Retention Risk','risk-ranked accounts, QBR health slide, outreach draft'),
      ('Account Briefing','account briefing, call-prep notes, top accounts, risk flags'),
      ('Analyst Operations','RTB review deck, QBR pack, drift and anomaly flags')]
BARS=[('Accuracy','at least 95% correct or defensible'),('Response time','under 8 seconds at the 95th percentile'),
      ('Unassisted success','5 of 8 non-technical users, without help'),('Access violations','zero, on every release')]
pathlib.Path('deliver.json').write_text(json.dumps(
 {'stages':stages,'pattern':PATTERN,'rtm':RTM,'rollout':ROLLOUT,'caps':CAPS,'bars':BARS},
 ensure_ascii=False, indent=1))
print('ch2 stages',len(stages),'| pattern steps',len(PATTERN),'| routes',len(RTM),'| rollout blocks',len(ROLLOUT))
for s in stages: print('   ',s['name'][:52],s['window'],s['pw'],'pw',len(s['acts']),'activities')
