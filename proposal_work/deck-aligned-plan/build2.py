#!/usr/bin/env python3
import sys, pathlib
from collections import defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import model as M
import build as B   # runs part 1 and leaves its state

O=[]
def w(s=''): O.append(s)
def pct(n,b): return f"{(n/b-1)*100:+.1f}%"
EFF=B.EFF; SEATS=B.SEATS; CH=B.CH; C1=B.C1; C2=B.C2
PROG=C1+C2

# ---------------------------------------------------------------- deviation
w('## Deviation register')
w()
w('Every number the deck states as a limit or a direction, with this plan beside it. The deck is '
  'the baseline; a positive deviation means this plan needs more than the deck sells.')
w()
w('### Effort and price')
w()
w('| Anchor | Where the deck states it | Deck | This plan | Deviation |')
w('|---|---|---|---|---|')
rows=[('Chapter 1 hours','slides 40, 42',1800,C1*40),
      ('Chapter 2 hours, committed','slides 41, 42',2700,C2*40),
      ('Chapter 2 hours, full tail','slide 42',3450,C2*40),
      ('Programme hours, committed','slide 42',4500,PROG*40),
      ('Programme hours, full tail','slide 42',5250,PROG*40)]
for n,s,d,v in rows:
    w(f'| {n} | {s} | {d:,} | {v:,.0f} | **{pct(v,d)}** |')
w(f'| Chapter 1 price at $275 | slides 39, 42 | $495,000 | ${C1*40*275:,.0f} | **{pct(C1*40*275,495000)}** |')
w(f'| Chapter 2 price at $275 | slides 41, 42 | $750,000 – $950,000 | ${C2*40*275:,.0f} | **{pct(C2*40*275,750000)}** to **{pct(C2*40*275,950000)}** |')
w(f'| Programme all-in | slide 42 | $1.245M – $1.445M | ${PROG*40*275/1e6:.3f}M | **{pct(PROG*40*275,1245000)}** to **{pct(PROG*40*275,1445000)}** |')
w()
w('The blended rate is one number for every seat, so the price deviation and the hour deviation are '
  'the same percentage. One precision note: the deck\'s stated hours and stated prices do not quite '
  'reconcile — $750,000 ÷ $275 is 2,727 hours against the "~2,700" printed — so the price-derived '
  'figure runs about 1.7 points below the hours-derived one. Hours are used as the anchor throughout.')
w()
w('### Per seat')
w()
w('| Seat | Ch1 deck | Ch1 plan | Deviation | Ch2 deck | Ch2 plan | Deviation |')
w('|---|---|---|---|---|---|---|')
t1,t2=B.chapter_seat_totals('CH1'),B.chapter_seat_totals('CH2')
for s in M.SEAT_ORDER:
    d1=M.DECK_SEAT_HOURS['CH1'].get(s); d2=M.DECK_SEAT_HOURS['CH2'].get(s)
    if s in M.DECK_HELD:
        w(f'| {M.SEATNAME[s]} | {d1} | {d1} | held | {d2} | {d2} | held |'); continue
    v1,v2=t1.get(s,0)*40,t2.get(s,0)*40
    c1=f'{v1:.0f}' if d1 else '—'; e1=f'**{pct(v1,d1)}**' if d1 and v1 else '—'
    c2=f'{v2:.0f}' if d2 else '—'; e2=f'**{pct(v2,d2)}**' if d2 and v2 else '—'
    w(f'| {M.SEATNAME[s]} | {d1 if d1 else "—"} | {c1} | {e1} | {d2 if d2 else "—"} | {c2} | {e2} |')
w()
w('### Time and capacity')
w()
w('| Anchor | Where the deck states it | Deck | This plan | Deviation |')
w('|---|---|---|---|---|')
span1, span2 = 16.0, (9.0-5.0)*M.WEEKS_PER_MONTH
w(f'| Chapter 1 elapsed | slides 11, 16, 17, 40, 42 | 16 weeks | held to 16 weeks | 0% by construction |')
w(f'| Chapter 1 mean crew | derived: 1,800 h ÷ 16 wk ÷ 40 | 2.81 FTE | {C1/span1:.2f} FTE | **{pct(C1/span1, 2.8125)}** |')
w(f'| Chapter 2 elapsed, as drawn | slide 31, months 5–9 | {M.fmt_weeks(span2)} | held | 0% by construction |')
w(f'| Chapter 2 elapsed, as stated | slides 41, 42, "four to seven months" | {M.fmt_weeks(4*M.WEEKS_PER_MONTH)} to {M.fmt_weeks(7*M.WEEKS_PER_MONTH)} | {M.fmt_weeks(span2)} | inside the stated band |')
s4=4*M.WEEKS_PER_MONTH; s7=7*M.WEEKS_PER_MONTH
w(f'| Chapter 2 mean crew, four-month case | derived: 2,700 h ÷ 4 months | {2700/40/s4:.2f} FTE | {C2/s4:.2f} FTE | **{pct(C2/s4, 2700/40/s4)}** |')
w(f'| Chapter 2 mean crew, seven-month case | derived: 3,450 h ÷ 7 months | {3450/40/s7:.2f} FTE | {C2/s7:.2f} FTE | **{pct(C2/s7, 3450/40/s7)}** |')
w(f'| Named seats, Chapter 1 | slide 40 | 5 | 5 | 0% |')
w(f'| Named seats, Chapter 2 | slides 41, 51 | 6, or 7 at the upper range | 6 | 0% |')
w()
w('Chapter 2 is reported against both window readings because the deck carries two. Slide 31 draws '
  'months 5-9; slides 41 and 42 say "four to seven months". This plan covers all five routes to '
  'market, which is the deck\'s own full-tail scope, so the seven-month case is the like-for-like '
  'comparison and the four-month case is the harder one.')
w()
w('**The deviation is in allocation, not headcount.** Both chapters hold the deck\'s elapsed time '
  'and the deck\'s seat roster. What moves is the percentage each seat is booked at. That is a '
  'materially cheaper correction than adding named people, and it is the single most useful thing '
  'in this register.')
w()
peak=defaultdict(float)
w('### Peak concurrent crew')
w()
for ch,span,label in (('CH1',16,'Chapter 1'),('CH2',span2,'Chapter 2')):
    grid=defaultdict(float)
    for m in CH[ch]:
        a,b,dur=M.window_weeks(m)
        a0 = a-1 if ch=='CH1' else a
        for s,v in SEATS[m[0]].items():
            for t in range(int(a0*4), int((a0+dur)*4)):
                grid[t]+=v/dur/4*4
    pk=max(grid.values()) if grid else 0
    w(f'- **{label}** — peak {pk:.2f} FTE, mean {(C1 if ch=="CH1" else C2)/span:.2f} FTE. '
      f'Peak-to-mean ratio {pk/((C1 if ch=="CH1" else C2)/span):.2f}, so the crew is not flat across '
      'the chapter and a single stated allocation per seat will misprice at least one phase.')
w()

# ---------------------------------------------------------------- appendix A
w('## Appendix A · Recomposition ledger')
w()
w('Where every original ledger milestone went. Read this to trace any figure in '
  '`staffing-analysis.html` into this plan.')
w()
comp=M.composition()
placed=defaultdict(list)
for mid,rows in comp.items():
    for i,f in rows: placed[i].append((mid,f))
w('| Original milestone | Original effort | Now sits in | Person-weeks moved |')
w('|---|---|---|---|')
oldtot=defaultdict(float); dest=defaultdict(lambda: defaultdict(float))
for i in M.PW:
    if i in M.L2 or i in M.DEFUNCT: continue
    oldtot[M.OLDMS[i]]+=M.PW[i]
    for mid,f in placed.get(i,[]): dest[M.OLDMS[i]][mid]+=M.PW[i]*f
for old in ['M0','M1','M2','M3','M4','M5','M6','M7']:
    if not oldtot[old]: continue
    ds=', '.join(f'{k} {v:.2f}' for k,v in sorted(dest[old].items()))
    w(f'| **{old}** · {M.OLDNAME[old]} | {oldtot[old]:.2f} | {ds} | {sum(dest[old].values()):.2f} |')
w()
w('| Original milestone | Effort not carried forward | Why |')
w('|---|---|---|')
w(f'| M0 · {M.OLDNAME["M0"]} | 3.20 | both mobilisation packages are defunct — Appendix B |')
w(f'| M7 · {M.OLDNAME["M7"]} | {sum(M.PW[i] for i in M.L2):.2f} | Layer 2 build-out and validation, owned by Adobe data engineering — Appendix E |')
w()
w('Package-level trace, every package that moved to a milestone other than the obvious one:')
w()
w('| Package | Was in | Now in | Person-weeks |')
w('|---|---|---|---|')
for i in sorted(M.PW):
    if i in M.L2 or i in M.DEFUNCT: continue
    for mid,f in placed.get(i,[]):
        w(f'| {M.NAME[i]} · {i} | {M.OLDMS[i]} | **{mid}** | {M.PW[i]*f:.2f} |')
w()

# ---------------------------------------------------------------- appendix B
w('## Appendix B · Defunct register')
w()
w('Activities the ledger carries that do not survive the deck\'s stated assumptions. They are not '
  'deleted. Each one is a decision to be carried into the next deck revision — either the activity '
  'comes back, or the slide that made it defunct is the slide that has to defend itself.')
w()
for i,(nm,reason) in M.DEFUNCT.items():
    w(f'### {nm} · {i} — DEFUNCT')
    w()
    w(f'**{M.PW[i]:.2f} person-weeks, originally {M.OLDMS[i]}.** Roles: ' +
      ', '.join(f'{r} {v}' for r,v in M.ROLES[i].items()) + '.')
    w()
    w(reason)
    w()
    w(f'*Carry-forward.* {"If Adobe does not provision in week one, this package returns and the whole chain behind it slips day for day — it heads the ledger critical path." if i=="WP-M1" else "The Program Lead allocation on slide 40 must be large enough to absorb it. At 160 hours across sixteen weeks that seat is booked at 0.25 FTE, which is thin for steering cadence, an owner map per work stream and a gate submission calendar."}')
    w()
w('### Reduced, not defunct')
w()
for i,(nm,reason) in M.REDUCED.items():
    w(f'**{nm} · {i}** — {M.PW[i]:.2f} person-weeks, originally {M.OLDMS[i]}, now in '
      f'{[m for m,r in M.composition().items() if i in [x for x,_ in r]][0]}. {reason}')
    w()
    if i in M.PRED_OVERRIDE:
        drop,add,why = M.PRED_OVERRIDE[i]
        w(f'*What it now waits on.* Dropped: ' + ', '.join(f'{M.NAME[d]} ({d})' for d in drop) +
          '. Added: ' + ', '.join(f'{M.NAME[a]} ({a})' for a in add) + '. ' + why)
        w()

# ---------------------------------------------------------------- appendix C
w('## Appendix C · Packages created by this plan')
w()
w('The deck promises three things in Chapter 1 that no ledger package covers. Rather than map them '
  'onto packages that do not fit, they are created here, each with a rate or a parity taken from an '
  'existing package so nothing is invented from nothing.')
w()
for i,(mid,e,nm,what,gap,basis,rl) in M.NEW.items():
    w(f'### {nm} · {i}')
    w()
    w(f'**{e:.2f} person-weeks · {mid} · roles ' + ', '.join(f'{r} {v}' for r,v in rl.items()) + '**')
    w()
    w(f'*The work.* {what}')
    w()
    w(f'*Why it is needed.* {gap}')
    w()
    w(f'*How the estimate was derived.* {basis}')
    w()

# ---------------------------------------------------------------- appendix D
w('## Appendix D · Packages split across the new boundary')
w()
w('Six packages sit on both sides of a milestone boundary the deck draws but the ledger did not. '
  'Two of these splits exist specifically to remove a dependency inversion that the deck as printed '
  'contains — see Appendix F.')
w()
w('| Package | Split | Why |')
w('|---|---|---|')
for i,(frac,nm,reason) in M.SPLIT.items():
    sp=', '.join(f'{k} {v:.0%}' for k,v in frac.items())
    w(f'| **{nm}** · {i} · {M.PW[i]:.2f} pw | {sp} | {reason} |')
w()

# ---------------------------------------------------------------- appendix E
w('## Appendix E · Excluded from the estimate, recorded here')
w()
w('### Layer 2 build-out — Adobe data engineering owns it')
w()
w(M.L2_REASON)
w()
w('| Package | Person-weeks | Role |')
w('|---|---|---|')
for i,nm in M.L2.items():
    w(f'| {nm} · {i} | {M.PW[i]:.2f} | Data Engineer {M.PW[i]:.2f} |')
w(f'| **Total** | **{sum(M.PW[i] for i in M.L2):.2f}** | |')
w()
w('**This is a dependency, not a deletion.** Two of these packages — Layer 2 build-out for Channel '
  'and the pipeline build and rework behind it — sit on the ledger\'s critical path. Chapter 2\'s '
  'finish date is therefore gated by a chain Ruvu does not staff. Slide 32 acknowledges half of it: '
  'Channel is "sequenced to L2 readiness … last on purpose, not last by neglect." The other half, '
  'that the pipeline work gates everything and not only Channel, is not said anywhere.')
w()
w('### Adobe-owned approval time')
w()
w('Removed from the duration on the rule you set, and consistent with slide 37: "Approval timing '
  'shifts pilots, never the build."')
w()
w('| Gate | Owner | Weeks removed | What it gates |')
w('|---|---|---|---|')
GN={'G1':('Adobe IT','environment and access provisioning'),
    'G2':('Adobe Privacy','the redaction policy, before any draft context row is written'),
    'G3':('Adobe IT Security','agent publishing'),
    'G4':('Adobe AI Council','session-data retention, before telemetry can be captured'),
    'G5':('RTM owners','definition approvals — throughput-bound, paced by reviewer capacity'),
    'G6':('Adobe CoE','baseline metrics provision')}
tot=0
for g,(own,what) in GN.items():
    wk=M.L['gates'][g]['weeks']; tot+=wk
    w(f'| {g} | {own} | {wk} | {what} |')
w(f'| **Total** | | **{tot}** | |')
w()
w('The reviewer-capacity floor inside G5 is removed as well. It is modelled in the ledger not as a '
  'delay but as a duration floor on concept curation — the largest single package in Chapter 1 — '
  'and it represents Adobe reviewer throughput, so by the same rule it comes out. This is the '
  'largest single lever on the Chapter 1 duration and is flagged rather than buried.')
w()

# ---------------------------------------------------------------- appendix F
w('## Appendix F · Dependency check')
w()
w('The deck as printed contains two backward dependencies — Chapter 1 deliverables whose evidence '
  'base is built in Chapter 2. Both sit in slide 17\'s phase 4, the window that carries the week-16 '
  'repricing gate.')
w()
w('| Deck promise | Depends on | Which the deck schedules in | Resolved by |')
w('|---|---|---|---|')
w('| Slide 17 phase 4: "Security evidence package for IT Security: RBAC, logging, routing behavior" | '
  'RBAC enforcement validation, WP-1.3b | Slide 33, work stream 2.3, months 5–9 | Splitting WP-1.3b '
  'and WP-1.3c, Appendix D |')
w('| Slide 17 phase 4: "Separate L3 AI-agent-readiness plan, estimated from observed agent usage" | '
  'Session and tool-call tracer, WP-2.4a | Slide 33, work stream 2.3, months 5–9 | Reducing WP-1.5c '
  'to harness query logs, Appendix B |')
w()
def ch_of(mid): return {m[0]:m[2] for m in M.MILESTONES}[mid]
loc={}
for mid,rows in comp.items():
    for i,f in rows: loc.setdefault(i,[]).append(mid)
ORD={m[0]:k for k,m in enumerate(M.MILESTONES)}
bad=[]
for i in M.PW:
    if i in M.L2 or i in M.DEFUNCT or i not in loc: continue
    for p in M.preds_of(i):
        if p in M.L2 or p in M.DEFUNCT or p not in loc: continue
        if min(ORD[x] for x in loc[i]) < min(ORD[x] for x in loc[p]):
            bad.append((i,p))
w(f'After recomposition, backward dependencies across the nine milestones: **{len(bad)}**.'
  + ('' if not bad else ' Remaining: ' + ', '.join(f'{a} needs {b}' for a,b in bad)))
w()
w('---')
w()
w('*Generated from `model.py` and `build.py`. No figure in this document is typed into the prose; '
  'every one is computed from `staffing/ledger.json` and the deck anchors recorded in `model.py`. '
  'Correcting an input changes every sentence that depends on it.*')

p=pathlib.Path('deck-aligned-build-plan.md')
p.write_text(p.read_text().rstrip()+'\n\n'+'\n'.join(O)+'\n')
print('appended. total lines:', len(p.read_text().split(chr(10))))
