#!/usr/bin/env python3
import json, pathlib
D = json.load(open('data.json'))
O = []
def w(s=''): O.append(s)
def tbl(items, cap='Person-weeks'):
    w(f'| Component | What it is | {cap} | Hours |'); w('|---|---|---|---|')
    for x in items:
        w(f"| **{x['name']}** | {x['what']} | {x['pw']:.2f} | {x['hrs']:,} |")

w('# What building an agent actually requires')
w()
w('*Framing note for Ravi — this is the reasoning behind the deck, not the deck itself. '
  'Use it to steer the conversation; send the slides.*')
w()
w('## 1. What BV actually asked, and why the deck did not already answer it')
w()
w('BV asked two things in one sentence: what comprises the agent build, and why does something you '
  'are confident about take months. They are not the same question, and the second is the one that '
  'matters.')
w()
w('The existing deck answers the agent as a **runtime artifact**. Slide 19 traces one request through '
  'seven steps with latencies. Slide 15 shows the context layer feeding it. Both are good, and '
  'neither answers BV, because BV is asking about the agent as a **delivered capability inside a '
  'governed enterprise**. Nothing in the deck covers the distance between "the code works" and "four '
  'hundred people across five routes to market trust the answer and Security has signed the release".')
w()
w('That gap is the whole answer. The deck showed anatomy; BV asked about delivery.')
w()
w('## 2. The arithmetic that settles it')
w()
w('Decomposing the plan into BV\'s own terms:')
w()
w('| | Person-weeks | Hours | Share |'); w('|---|---|---|---|')
for k, lab in (('build','**Build — the agent itself**'), ('govern','Govern — access, permissions, enforcement'),
               ('prove','Prove — the evaluation loop'), ('roll','Roll out — five routes to market'),
               ('found','Foundation — context layer, architecture, data readiness')):
    w(f"| {lab} | {D[k+'_pw']:.2f} | {D[k+'_hrs']:,} | {D[k+'_pw']/D['total_pw']*100:.0f}% |")
w(f"| **Total** | **{D['total_pw']:.2f}** | **{D['total_pw']*40:,.0f}** | |")
w()
w(f"**The build is {D['build_pw']/D['total_pw']*100:.0f}% of the programme.** The three paths Ravi "
  f"named come to {D['nonhappy_pw']:.2f} person-weeks — **{D['nonhappy_pw']/D['build_pw']:.2f} times "
  f"the build**. On top of that sit **{D['gate_weeks']} weeks** of approval time owned by Adobe IT, "
  f"Privacy, IT Security and the AI Council, which no amount of Ruvu staffing compresses.")
w()
w('## 3. The reframe to hold in the room')
w()
w('Do not answer "there is hidden work we did not mention". That reads as a walk-back and invites a '
  'line-by-line audit of the price.')
w()
w('Answer instead: **the build was never the long pole — Adobe\'s acceptance bar is.** Four criteria '
  'in Adobe\'s own BRD do the damage:')
w()
w('- at least 95% accuracy, measured against an owner-approved answer key')
w('- under 8 seconds at the 95th percentile')
w('- at least 5 of 8 non-technical users succeeding unassisted')
w('- zero access-control violations')
w()
w('Any one of those turns a four-week build into a programme. Accuracy needs a versioned test set and '
  'an approved key per capability per route. Zero violations needs identity carried into the query and '
  'evidence that it held. Five-of-eight needs a facilitated panel with real users. Adobe wrote the bar; '
  'the bar is what costs the months. That is a scope conversation, not a defensive one.')
w()
w('The sentence to say out loud: *"We could build the four skills in about six weeks. Proving they '
  'meet your bar, on your data, under your governance, for five routes to market, is the other nine '
  'tenths."*')
w()
w('## 4. What the agent is actually made of')
w()
w(f"Twelve components, {D['build_pw']:.2f} person-weeks, {D['build_hrs']:,} hours. This is the part "
  'BV asked about directly and it should be answered directly and with pride — it is real engineering, '
  'not a wrapper.')
w()
tbl(D['build'])
w()
w('Two things to draw out. First, only four of the twelve are the capabilities themselves; the other '
  'eight are the scaffold, the router, the connector, the generators and the surfaces — built once and '
  'reused, which is the anti-multiplication argument the deck already makes on slide 30. Second, none '
  'of these twelve can be demonstrated to anyone until the governance path has cleared, which is why '
  'build effort and build calendar are different numbers.')
w()
w('## 5. The three paths, and why each one holds velocity')
w()
w(f"### (a) Govern — {D['govern_pw']:.2f} person-weeks")
w()
w('Access and permissions have to be provisioned, deployed, enforced **and verifiably evidenced** by '
  'the team that owns governance. The work is not requesting access; it is proving enforcement holds '
  'under agent access and producing the pack that lets Security sign a release.')
w()
tbl(D['govern'])
w()
w('The dependency: four separate Adobe bodies each own a decision here, and three of them gate work '
  'that cannot start without them.')
w()
w(f"### (b) Prove — {D['prove_pw']:.2f} person-weeks")
w()
w('This is the path Ravi described in most detail and it is the one most likely to be underestimated '
  'by a reader, because it looks like testing and it is not. It is a round trip through production '
  'behaviour, and every hop needs an Adobe counterpart who knows the platform.')
w()
w('| Step | Who does it | Why it is not instant |'); w('|---|---|---|')
for a, b, c in D['loop']: w(f'| {a} | {b} | {c} |')
w()
tbl(D['prove'])
w()
w('The velocity risk is specific: **the loop cannot run faster than Adobe can identify the right trace '
  'and confirm the right answer.** A defect found on Monday that waits nine days for an RTM owner to '
  'confirm what the metric should have said is a nine-day defect regardless of how fast the fix is.')
w()
w(f"### (c) Roll out — {D['roll_pw']:.2f} person-weeks")
w()
w('Reaching hundreds of users across five routes is not a turn-key deployment. It needs a sequence, '
  'qualification gates before each audience grows, and enough observability to tell whether the last '
  'wave is safe to build on.')
w()
w('| Wave | Routes | What it is |'); w('|---|---|---|')
for a, b, c in D['waves']: w(f'| **{a}** | {b} | {c} |')
w()
tbl(D['roll'])
w()
w('Each wave repeats a qualification cycle: configure the context and personas for that route, run the '
  'test set, clear the bar, then widen the audience. The pattern is not rebuilt, but the proof is '
  'redone — that is the cost that scales with routes.')
w()
w('## 6. The joint operating model')
w()
w('Two of the three paths depend on Adobe responding. State that as a shared obligation with named '
  'owners, not as a caveat. The point is not to pre-allocate blame; it is that these turnarounds are '
  'what makes the timeline achievable, and they belong in the plan rather than in a risk register.')
w()
w('| Adobe owner | Decision they own | Assumed turnaround | What stalls without it |')
w('|---|---|---|---|')
for own, dec, wk, det, stall in D['gates']:
    t = f'{wk} weeks' if wk else 'throughput-bound'
    w(f'| **{own}** | {dec} — {det} | {t} | {stall} |')
w()
w(f"Fixed approval time totals **{D['gate_weeks']} weeks**. The RTM-owner queue is the one that does "
  'not have a fixed duration: it is paced by reviewer capacity, and it is the only Adobe dependency '
  'that grows as rollout widens. If one thing is worth negotiating in the next session, it is named '
  'reviewers per route with an agreed response window.')
w()
w('## 7. What to ask for at the end')
w()
w('Close on three asks, all small and all specific:')
w()
w('1. **Named counterparts per route to market**, with an agreed turnaround for definition and '
   'answer-key approvals. This is the single largest lever on velocity.')
w('2. **The AI Council decision on session-data retention, brought forward.** Tracing is the input to '
   'the entire evaluation loop; every week it is deferred is a week the loop cannot learn.')
w('3. **A standing security review slot** rather than a per-release submission, so publishing is a '
   'scheduled event rather than a queue.')
w()
w('---')
w()
w('*Every figure here is computed from the staffing ledger. Build components and effort come from the '
  'work-package model; approval durations from the gate model; wave structure from slide 32 of the '
  'proposal deck.*')
pathlib.Path('framing-analysis.md').write_text('\n'.join(O))
print('written', len('\n'.join(O)), 'chars')
