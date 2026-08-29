"""Deck-aligned build plan — the model.

Reads the untouched staffing ledger and re-composes its 60 work packages into
nine milestones that map one-to-one onto the structures printed in
Adobe_Ch12Proposal_Consolidated_v22_20260815.pptx. Neither the deck nor
staffing-analysis.html is modified. Every figure in the output document is
computed here; nothing is typed into the prose.
"""
import json, pathlib
from collections import defaultdict

SRC = pathlib.Path('/sessions/gracious-hopeful-thompson/mnt/ruvu/proposal_work/staffing')
L = json.loads((SRC/'ledger.json').read_text())
S = json.loads((SRC/'schedule.json').read_text())
W = {w['id']: w for w in L['work_packages']}
PW = {i: W[i]['effort_pw'] for i in W}
ROLES = {i: W[i]['roles'] for i in W}
NAME = {i: W[i]['name'] for i in W}
WHAT = {i: W[i]['what'] for i in W}
OLDMS = {}
for m in S['milestones']:
    for x in m['wps']:
        OLDMS[x] = m['id']
OLDNAME = {m['id']: m['name'] for m in S['milestones']}

WEEKS_PER_MONTH = 4.345
HOURS_PER_PW = 40

# ---------------------------------------------------------------- exclusions
L2 = {'WP-1.1d': 'Layer 2 build-out, Channel', 'WP-1.1e': 'Layer 2 build-out, CORP',
      'WP-1.1f': 'Layer 2 build-out, EDU', 'WP-1.1g': 'L2 final validation, SMB and X-RTM',
      'WP-1.1h': 'Pipeline build and rework'}
L2_REASON = ('Slide 16: "L2 remediation itself sits with Adobe data engineering." Slide 17 phase 3: '
             '"L2 closure sequencing and data-model standards handed to Adobe DE, who own the build." '
             'Ruvu keeps the sequencing (WP-1.1c); Adobe owns the build.')

DEFUNCT = {
 'WP-M1': ('Environment and access provisioning',
   'Slide 37: "Access lands in week one. Databricks read access, a Copilot tenant, and a Claude org. '
   'The clock starts when access does." Slide 40 lists it under WHAT WE ASK OF ADOBE. Under the deck\'s '
   'assumption this is an Adobe obligation with no Ruvu line, so the package does not survive.'),
 'WP-M3': ('Governance and gate calendar',
   'Slide 40 gives the Program Lead "delivery, the gates, escalation, commercial ownership", and slide 16 '
   'prints the three stage gates as a fixed structure. The work survives; the separate package does not, '
   'because its effort is inside the Program Lead allocation the deck already states.'),
}

# ---------------------------------------------------------------- splits
SPLIT = {
 'WP-1.3b': ({'A3': 0.5, 'B0': 0.5},
   'RBAC enforcement validation',
   'Slide 37 puts row and column security on L2 and L3 objects inside Chapter 1 — "If it lives only in '
   'Power BI today, that gap is named at the week-four" gate. But the ledger package validates RBAC '
   '"under agent access", and no agent runs in Chapter 1. Split: half validates enforcement on the '
   'governed query path in Chapter 1, half re-validates under agent access once the front door exists.'),
 'WP-1.3c': ({'A4': 0.5, 'B3': 0.5},
   'IT Security evidence package',
   'Slide 17 phase 4 promises the evidence pack in Chapter 1, but it depended on RBAC validation that '
   'slide 33 schedules in Chapter 2 — a backward dependency in the deck as printed. Splitting it removes '
   'the inversion: Chapter 1 evidences the foundation, Chapter 2 evidences the agent layer for the '
   'publishing gate.'),
 'WP-2.2c': ({'B2': 0.5, 'B4': 0.5}, 'Hub exemplar builds',
   'Slide 32 places one knowledge hub in wave one and the rest in later waves, so one exemplar is built '
   'in the pathfinder and one during scale.'),
 'WP-2.2e': ({'B2': 0.5, 'B4': 0.5}, 'Hub readiness acceptance tests',
   'Follows the hub builds it tests.'),
 'WP-2.1h': ({'B2': 0.2, 'B4': 0.8}, 'Per-RTM skill configuration',
   'The ledger derives 20 skill-route pairs: 4 capabilities across 5 routes to market. The pathfinder '
   'route takes 4 of them, leaving 16. Split 4/20 to the pathfinder and 16/20 to the waves. Knowledge '
   'hubs are not part of the 20 and are split separately through WP-2.2c and WP-2.2e.'),
 'WP-2.1i': ({'B2': 0.2, 'B4': 0.8}, 'Skill certification against the live bar',
   'Same 5-of-25 wave split as the configuration it certifies.'),
}

# ---------------------------------------------------------------- new packages
NEW = {
 'WP-N1': ('A4', 1.0, 'Per-RTM foundation validation runs',
   'Run the harness across all five routes to market against the foundation, without skills, and record '
   'accuracy, latency and cost per route.',
   'Slide 17 phase 4 promises "Representative workloads re-tested per RTM against the live bar". No ledger '
   'package covers this: WP-2.1i certifies skill-RTM pairs, and no skill exists in Chapter 1.',
   'Derived from WP-2.1i, which certifies 20 skill-RTM pairs for 4.0 person-weeks, a rate of 0.2 per pair. '
   'Five route foundations at that rate gives 1.0 person-week.',
   {'AIE': 0.5, 'AN': 0.5}),
 'WP-N2': ('A4', 2.0, 'Foundation blueprint export pack',
   'Package the target-state architecture, data-model standards, context schema and harness configuration '
   'as an exportable set Adobe can operate without Ruvu.',
   'Slide 17 phase 4 promises an "Exportable blueprint pack". The ledger\'s WP-2.2d is the portable '
   'blueprint for knowledge hubs, which do not exist in Chapter 1.',
   'Parity with WP-2.2d, the portable implementation blueprint, at 2.0 person-weeks for comparable scope.',
   {'SA': 1.5, 'DE': 0.5}),
 'WP-N3': ('A4', 2.0, 'Chapter 2 scope, staffing and price lock',
   'Convert week-16 evidence into the Chapter 2 backlog, the staffing shape and the priced starting line.',
   'Slide 17 phase 4 activity "Chapter 2 backlog, staffing, and targets locked on evidence" and deliverable '
   '"Chapter 2 scope, staffing, and price". This is the commercial hinge of the whole proposal and the '
   'ledger has no package for it at all.',
   'Parity with WP-1.1c, the L2 gap-closure plan and effort estimate, at 2.0 person-weeks — the closest '
   'analogue, being an estimate produced for Adobe to accept.',
   {'SA': 1.0, 'AN': 0.5, 'CO': 0.5}),
}

REDUCED = {
 'WP-1.5c': ('Observed L3 AI-readiness plan',
   'Slide 17 phase 4 promises a plan "estimated from observed agent usage", and the ledger notes the BRD '
   'defers L3 readiness "until agents are running". No agent runs in Chapter 1, so the activity as the deck '
   'words it cannot be performed. It survives in reduced form: readiness assessed from the harness query '
   'logs generated during weeks 7-16, not from production agent logs. The wording on the slide should '
   'change to match, or the deliverable should move to Chapter 2.'),
}

# ---------------------------------------------------------------- milestones
MILESTONES = [
 ('A1', 'Baseline established', 'CH1', 1, 4,
  'Establish the factual baseline every verdict stands on.',
  'Slide 17, phase UNDERSTAND + BASELINE, weeks 1-4.',
  'Verdicts issued per component, per-RTM readiness baseline recorded, first versioned test sets exist.',
  ['WP-M2','WP-1.1a','WP-1.2a','WP-1.5b','WP-1.5a','WP-1.4b','WP-1.4a']),
 ('A2', 'Target state specified', 'CH1', 4, 8,
  'Turn verdicts into a target state and a sequenced plan the owners approve.',
  'Slide 17, phase DESIGN + PRIORITIZE, weeks 4-8.',
  'Target-state diagram and data-model standards accepted; gap-closure plan sized per route; numeric '
  'targets proposed for approval.',
  ['WP-1.1b','WP-1.1c','WP-1.2b','WP-1.3a','WP-1.2f']),
 ('A3', 'Foundation engineered', 'CH1', 7, 13,
  'Build the context and readiness layer while Adobe data engineering closes Layer 2.',
  'Slide 17, phase ENGINEER FOUNDATION, weeks 7-13.',
  'Repository machinery live, filtering running upstream of any draft row, concepts reaching owner-approved '
  'state, harness reporting weekly.',
  ['WP-1.2c','WP-1.2d','WP-1.3d','WP-1.2e','WP-1.4d','WP-1.4e','WP-1.1i']),
 ('A4', 'Foundation validated, Chapter 2 priced', 'CH1', 12, 16,
  'Prove the foundation on the live bar and hand Chapter 2 a priced starting line.',
  'Slide 17, phase VALIDATE + PREPARE BUILD, weeks 12-16.',
  'Foundation re-tested per route against the bar; security evidence delivered; blueprint exported; '
  'Chapter 2 scope, staffing and price locked on evidence.',
  ['WP-1.5c']),
 ('B0', 'Single entry point live', 'CH2', 5.0, 5.9,
  'The front door lands first, because the capability pilots stand on its routing.',
  'Slide 31, lane 2.3 SINGLE ENTRY POINT, BUILD segment. Slide 31 note: "2.3 lands first because the 2.1 '
  'pilots stand on its routing."',
  'A question reaches governed data through Copilot on an endorsed MCP pattern, under the asking user\'s '
  'own identity, and is routed to the right destination.',
  ['WP-2.3a','WP-2.3b','WP-2.3c','WP-2.3e']),
 ('B1', 'Agent layer built once', 'CH2', 5.0, 7.0,
  'The pattern is built one time: four capability skills behind one entry point, the artifacts they produce, '
  'the surfaces users read, and the hub template — none of it rebuilt per route.',
  'Slide 30, stage "01 · BUILD THE PATTERN ONCE, M5-7". Slide 33, work stream 2.1: "Four capability skills, '
  'the routing taxonomy, and harness question banks as packaged Copilot skills"; work stream 2.2: "Standard '
  'hub template". Slide 30 states the argument this milestone exists to win: "4 x 5 = 20 builds, 20 '
  'acceptance cycles" is the trap, and building once is the answer.',
  'All four skills invocable through the orchestrator; artifact generators rendering dashboard, deck and '
  'email; hub template defined; answer keys authored and owner-approved.',
  ['WP-2.1a','WP-2.1b','WP-2.1c','WP-2.1d','WP-2.1e','WP-2.1f','WP-2.1g','WP-2.3d','WP-2.2a','WP-2.2b','WP-1.4c']),
 ('B2', 'Pathfinder route proven on the live bar', 'CH2', 7.0, 8.0,
  'One route takes all four capabilities and one hub end to end through acceptance. Everything after this '
  'is configuration.',
  'Slide 30, stage "02 · PROVE IT IN THE PATHFINDER RTM, M7-8". Slide 32, WAVE 01 THE PATHFINDER: "All four '
  'capabilities and one hub, taken end to end through live-bar acceptance in a single route."',
  'The pathfinder route clears accuracy, latency, usability and access criteria on every capability; the '
  'eight-user panel has run; routing quality measured.',
  ['WP-1.4f','WP-2.3g']),
 ('B3', 'Governed operations', 'CH2', 7.5, 9.0,
  'Every session traced, every claim checked against a source, cost bounded, and the security evidence '
  'Adobe needs in order to publish.',
  'Slide 33, work stream 2.3: "Observability into Sentinel: session, turn, tool call, citation, latency, '
  'and cost on one trace" and "RBAC and cost guardrails; skill lifecycle and anti-sprawl registry". '
  'Slide 31 lane 2.3 SCALE segment.',
  'Sentinel receiving telemetry; citation validation live; per-query cost ceiling enforced; registry and '
  'lifecycle policy in force; agent published through Adobe.',
  ['WP-2.4a','WP-2.4b','WP-2.4c','WP-2.4d','WP-2.4e','WP-2.3f','WP-2.5a','WP-2.5b']),
 ('B4', 'Configured across all five routes', 'CH2', 8.0, 9.0,
  'The remaining routes onboard in waves. Context, personas, routing weights and test deltas move; the '
  'pattern is never rewritten.',
  'Slide 30, stage "03 · CONFIGURE THE PATTERN PER RTM, M8+". Slide 32 waves 02, 03 and 04, with Channel '
  'sequenced last to its own Layer 2 readiness.',
  'The sixteen capability-route pairs outside the pathfinder pass the live bar; hubs live per route; '
  'portable blueprint handed over; consolidation roadmap accepted.',
  ['WP-2.2d','WP-2.5c']),
]

# ---------------------------------------------------------------- seat fold
# Each ledger role folds into a deck seat, per package, following the ownership
# each seat is given on slides 40, 41, 47 and 48.
SEATS = [('PL','Program Lead'), ('EAA','Enterprise AI Architect'), ('CA','Context Architect'),
         ('DEK','Data Engineer'), ('EVS','Eval Specialist'), ('AWE','AI Engineer')]
SEATNAME = dict(SEATS)
SEAT_ORDER = [s for s,_ in SEATS]
FOLD_DEFAULT = {'CO':'PL','SA':'EAA','DE':'DEK','AN':'CA','AIE':'AWE','SEC':'DEK','DVO':'DEK'}
FOLD_OVERRIDE = {
 'WP-M2':{'SA':'EAA'}, 'WP-1.1c':{'AN':'EVS'},
 'WP-1.2a':{'AN':'CA'}, 'WP-1.2b':{'AN':'CA'}, 'WP-1.2d':{'AIE':'CA'},
 'WP-1.3a':{'SEC':'CA','AIE':'CA'}, 'WP-1.3d':{'SEC':'CA','AN':'EVS'},
 'WP-1.3b':{'SEC':'DEK'}, 'WP-1.3c':{'SEC':'DEK','CO':'PL'},
 'WP-1.4a':{'AIE':'EVS','DVO':'EVS'}, 'WP-1.4b':{'AIE':'EVS','AN':'EVS'},
 'WP-1.4c':{'AN':'EVS'}, 'WP-1.4d':{'AIE':'EVS'}, 'WP-1.4e':{'SEC':'EVS','DE':'EVS'},
 'WP-1.4f':{'AN':'EVS','AIE':'EVS'},
 'WP-1.5a':{'AN':'EVS','SA':'EAA'}, 'WP-1.5b':{'AN':'EVS'}, 'WP-1.5c':{'AN':'EVS','SA':'EAA'},
 'WP-2.1a':{'DVO':'AWE'}, 'WP-2.1e':{'DVO':'AWE'}, 'WP-2.1f':{'DVO':'AWE'},
 'WP-2.1h':{'AN':'CA'}, 'WP-2.1i':{'AN':'EVS','AIE':'EVS'},
 'WP-2.2a':{'AN':'CA','SA':'EAA'}, 'WP-2.2b':{'AIE':'AWE'}, 'WP-2.2c':{'AN':'CA'},
 'WP-2.2e':{'AN':'EVS','AIE':'EVS'},
 'WP-2.3e':{'SEC':'DEK','DVO':'DEK'}, 'WP-2.3f':{'DVO':'AWE'}, 'WP-2.3g':{'AIE':'EVS','AN':'EVS'},
 'WP-2.4a':{'DVO':'DEK','AIE':'DEK'}, 'WP-2.4b':{'AIE':'CA'},
 'WP-2.4c':{'SEC':'DEK','DVO':'DEK'}, 'WP-2.4d':{'DVO':'DEK','AIE':'DEK'}, 'WP-2.4e':{'DVO':'DEK'},
 'WP-2.5a':{'DVO':'AWE','AIE':'AWE'}, 'WP-2.5b':{'SEC':'EAA','SA':'EAA','CO':'PL'},
 'WP-2.5c':{'AN':'CA','SA':'EAA'},
 'WP-N1':{'AIE':'EVS','AN':'EVS'}, 'WP-N2':{'SA':'EAA','DE':'DEK'}, 'WP-N3':{'SA':'EAA','AN':'EVS','CO':'PL'},
}
AUX_ROLES = {'SEC','DVO','CO'}   # counted in the roster, never on the duration clock

def seat_of(wp, role):
    return FOLD_OVERRIDE.get(wp, {}).get(role, FOLD_DEFAULT[role])

# ---------------------------------------------------------------- deck anchors
DECK_SEAT_HOURS = {
 'CH1': {'PL':160,'EAA':192,'CA':544,'DEK':448,'EVS':456},
 'CH2': {'PL':170,'EAA':210,'CA':590,'DEK':490,'EVS':550,'AWE':690},
}
DECK_HELD = {'PL'}   # held as a stated input, not derived
DECK_ANCHORS = [
 ('Chapter 1 hours',            'slide 40, 42', 1800,  'h'),
 ('Chapter 2 hours, committed', 'slide 41, 42', 2700,  'h'),
 ('Chapter 2 hours, full tail', 'slide 42',     3450,  'h'),
 ('Programme hours, committed', 'slide 42',     4500,  'h'),
 ('Programme hours, full tail', 'slide 42',     5250,  'h'),
]
DECK_TIME = [
 ('Chapter 1 elapsed',            'slides 11, 16, 17, 40, 42', 16.0, 'weeks'),
 ('Chapter 2 elapsed, as drawn',  'slide 31, months 5-9',      21.7, 'weeks'),
 ('Chapter 2 elapsed, as stated', 'slides 41, 42, four to seven months', 17.4, 'weeks'),
]
DECK_RATE = 275

# ---------------------------------------------------------------- aggregation
def composition():
    """Every milestone's package list, with fractional shares resolved."""
    out = {}
    for mid, *_rest, wps in [(m[0],)+m[1:] for m in MILESTONES]:
        rows = []
        for i in wps:
            rows.append((i, 1.0))
        for i, (frac, _n, _r) in SPLIT.items():
            if mid in frac:
                rows.append((i, frac[mid]))
        for nid, (nm_mid, e, *_x) in NEW.items():
            if nm_mid == mid:
                rows.append((nid, 1.0))
        out[mid] = rows
    return out

def pw_of(wp):
    if wp in NEW: return NEW[wp][1]
    return PW[wp]

def roles_of(wp):
    if wp in NEW: return NEW[wp][6]
    return ROLES[wp]

def milestone_effort():
    return {mid: round(sum(pw_of(i)*f for i, f in rows), 4) for mid, rows in composition().items()}

def milestone_seats():
    out = {}
    for mid, rows in composition().items():
        d = defaultdict(float)
        for i, f in rows:
            for r, v in roles_of(i).items():
                d[seat_of(i, r)] += v*f
        out[mid] = dict(d)
    return out

def milestone_roles():
    out = {}
    for mid, rows in composition().items():
        d = defaultdict(float)
        for i, f in rows:
            for r, v in roles_of(i).items():
                d[r] += v*f
        out[mid] = dict(d)
    return out

def chapter_of(mid):
    return {m[0]: m[2] for m in MILESTONES}[mid]

def window_weeks(m):
    _id, _n, ch, a, b = m[0], m[1], m[2], m[3], m[4]
    if ch == 'CH1':
        # slide 17 prints inclusive week bounds: "WEEKS 1-4" is four weeks of work
        return float(a), float(b), float(b)-float(a)+1.0
    a_w = (float(a)-5.0)*WEEKS_PER_MONTH
    b_w = (float(b)-5.0)*WEEKS_PER_MONTH
    return a_w, b_w, b_w-a_w

def fmt_weeks(x):
    """Never print a decimal week."""
    w = int(x); d = int(round((x-w)*5))
    if d == 5: w, d = w+1, 0
    if w and d: return f"{w} week" + ("s" if w != 1 else "") + f" {d} day" + ("s" if d != 1 else "")
    if w: return f"{w} week" + ("s" if w != 1 else "")
    return f"{d} day" + ("s" if d != 1 else "")

# ---------------------------------------------------------------- pred overrides
# Reducing an activity changes what it waits on. Recorded, not silently dropped.
PRED_OVERRIDE = {
 'WP-1.5c': (['WP-2.4a', 'WP-2.1i'], ['WP-1.4d'],
   'The reduced form assesses L3 readiness from the harness query logs produced in A3, not from '
   'production agent telemetry. The session tracer and skill certification it originally waited on '
   'are Chapter 2 packages, and waiting on them was the second of the deck\'s two backward '
   'dependencies. The reduced package waits on accuracy, latency and cost scoring instead.'),
}
def preds_of(wp):
    if wp in NEW: return []
    base = list(W[wp]['pred'])
    if wp in PRED_OVERRIDE:
        drop, add, _r = PRED_OVERRIDE[wp]
        base = [p for p in base if p not in drop] + add
    return base

WHAT_OVERRIDE = {
 'WP-1.5c': 'L3 readiness assessed from the harness query logs produced in A3. Reduced from the '
            'ledger form, which assessed it from production agent logs — see Appendix B.',
}

# ---------------------------------------------------------------- naming
# Each milestone name must say what thing reaches what state. Bare nouns like
# "Governed operations" name no subject and were rejected in review.
RENAME = {
 'A1': 'Current estate assessed and measurement baselines collected',
 'A2': 'Target-state architecture and Layer 2 gap-closure plan approved',
 'A3': 'Context repository built and concepts curated to agent-ready',
 'A4': 'Foundation tested against the live bar and Chapter 2 priced',
 'B0': 'Copilot front door routing to governed data under the asking user identity',
 'B1': 'Four capability skills and the hub template built once',
 'B2': 'All four capabilities cleared on the pathfinder route',
 'B3': 'Session tracing, citation checks and cost ceilings enforced',
 'B4': 'Remaining sixteen capability-route pairs configured and certified',
}
# Structured deck reference: (slide number, slide title as printed, the element on that slide)
DECKREF = {
 'A1': [(17, '02 · brd chapter 1 · sixteen weeks, phase by phase',
         'phase column 1 of 4, "WEEKS 1-4 · UNDERSTAND + BASELINE"'),
        (16, '02 · brd chapter 1 · the detailed plan',
         'stage gate at week 4, "baseline and scope confirmed"')],
 'A2': [(17, '02 · brd chapter 1 · sixteen weeks, phase by phase',
         'phase column 2 of 4, "WEEKS 4-8 · DESIGN + PRIORITIZE"')],
 'A3': [(17, '02 · brd chapter 1 · sixteen weeks, phase by phase',
         'phase column 3 of 4, "WEEKS 7-13 · ENGINEER FOUNDATION"'),
        (16, '02 · brd chapter 1 · the detailed plan',
         'stage gate at week 12, "foundation validated, implementation backlog confirmed"')],
 'A4': [(17, '02 · brd chapter 1 · sixteen weeks, phase by phase',
         'phase column 4 of 4, "WEEKS 12-16 · VALIDATE + PREPARE BUILD"'),
        (16, '02 · brd chapter 1 · the detailed plan',
         'stage gate at week 16, "Chapter 2 scoped, staffed, and priced on Chapter 1 evidence"')],
 'B0': [(31, '03 · brd chapter 2 · the detailed plan · three work streams on one clock',
         'lane "2.3 SINGLE ENTRY POINT", BUILD segment, and the note "2.3 lands first because the '
         '2.1 pilots stand on its routing"'),
        (33, '03 · brd chapter 2 · work stream by work stream',
         'work stream "SEQUENCED FIRST · 2.3 SINGLE ENTRY POINT"')],
 'B1': [(30, '03 · brd chapter 2 · the pathfinder pattern',
         'stage "01 · BUILD THE PATTERN ONCE, M5-7"'),
        (33, '03 · brd chapter 2 · work stream by work stream',
         'work streams "MONTHS 5-9 · 2.1 COPILOT CAPABILITIES" and "MONTHS 5-9 · 2.2 KNOWLEDGE HUBS"')],
 'B2': [(30, '03 · brd chapter 2 · the pathfinder pattern',
         'stage "02 · PROVE IT IN THE PATHFINDER RTM, M7-8"'),
        (32, '03 · brd chapter 2 · the rollout, route by route',
         'WAVE 01 · THE PATHFINDER, "all four capabilities and one hub, taken end to end through '
         'live-bar acceptance in a single route"')],
 'B3': [(33, '03 · brd chapter 2 · work stream by work stream',
         'work stream 2.3 activities: observability into Sentinel, RBAC and cost guardrails, skill '
         'lifecycle and anti-sprawl registry'),
        (31, '03 · brd chapter 2 · the detailed plan · three work streams on one clock',
         'lane "2.3 SINGLE ENTRY POINT", SCALE segment')],
 'B4': [(30, '03 · brd chapter 2 · the pathfinder pattern',
         'stage "03 · CONFIGURE THE PATTERN PER RTM, M8+"'),
        (32, '03 · brd chapter 2 · the rollout, route by route',
         'WAVE 02 nearest neighbours, WAVE 03 longer tail, WAVE 04 Channel on its own clock')],
}
def ms_name(mid):
    return RENAME.get(mid, {m[0]: m[1] for m in MILESTONES}[mid])
def deckref_short(mid):
    return ' · '.join(f'slide {n}' for n, _t, _e in DECKREF[mid])

# ---------------------------------------------------------------- scope tags
# Four tiers, named from the deck's own words. Slide 30 stages the work as
# "BUILD THE PATTERN ONCE" -> "PROVE IT IN THE PATHFINDER RTM" ->
# "CONFIGURE THE PATTERN PER RTM". The nearer a milestone sits to rollout, the
# more it earns a named route; the further away, the more it is shared capability.
TIER = {
 'foundation': ('Shared foundation', 'Business-agnostic. Nothing here is attributable to a route to '
    'market: assessment, architecture, the context repository and the measurement baselines.'),
 'once':       ('Built once', 'Shared capability. Slide 30: "BUILD THE PATTERN ONCE". The harness, '
    'the front door, the four skills and the hub template, none of it rebuilt per route.'),
 'pathfinder': ('Pathfinder route', 'One named route to market carries the whole pattern through '
    'acceptance. Slide 30 stage 02; slide 32 WAVE 01. SMB in the deck, illustrative.'),
 'waves':      ('All five routes', 'Slide 30 stage 03, "CONFIGURE THE PATTERN PER RTM"; slide 32 '
    'waves 02 to 04. Per-route configuration and certification.'),
}
# (tier, BRD sections this milestone contributes to, routes it names)
SCOPE = {
 'A1': ('foundation', ['1.1','1.2','1.4','1.5'], []),
 'A2': ('foundation', ['1.1','1.2','1.3'], []),
 'A3': ('foundation', ['1.2','1.3','1.4','1.1'], []),
 'A4': ('foundation', ['1.3','1.5'], []),
 'B0': ('once',       ['2.3'], []),
 'B1': ('once',       ['2.1','2.2','2.3'], []),
 'B2': ('pathfinder', ['2.1','2.2','2.3'], ['SMB']),
 'B3': ('once',       ['2.3','2.4','2.5'], []),
 'B4': ('waves',      ['2.1','2.2','2.5'], ['X-RTM','CORP','EDU','Channel']),
}
SECNAME = {
 '1.1':'Data foundation','1.2':'Business context','1.3':'Access control and privacy',
 '1.4':'Evaluation harness','1.5':'Targets and baselines',
 '2.1':'Copilot capabilities','2.2':'Knowledge hubs','2.3':'Single entry point',
 '2.4':'Observability and cost','2.5':'Registry and lifecycle',
}
ROUTE_WAVE = {'SMB':'wave 01','X-RTM':'wave 02','CORP':'wave 02','EDU':'wave 03','Channel':'wave 04'}

def section_mix(mid, composition, pw_of):
    from collections import defaultdict
    d = defaultdict(float)
    for wp, f in composition[mid]:
        if wp.startswith('WP-N'):   k = 'new'
        elif wp.startswith('WP-M'): k = 'mobilisation'
        else:                       k = wp[3:6]
        d[k] += pw_of(wp)*f
    return dict(sorted(d.items(), key=lambda x: -x[1]))
