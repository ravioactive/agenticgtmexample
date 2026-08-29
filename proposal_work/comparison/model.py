"""The comparison itself, held as data so no claim in the document is typed twice.

Three structures:

  DIMENSIONS  the eighteen things a staffing plan can carry, and how far each
              document carries them. This is the coverage matrix.
  ROLE_MAP    which seat in the deck corresponds to which role in the HTML.
  FINDINGS    the ranked read, each one pointing at the dimensions behind it.

Coverage is scored on three levels, deliberately coarse:
  full     the document states the thing and uses it in a calculation
  partial  the document states the thing but does not calculate with it, or
           calculates with a version of it that covers only part of the question
  none     the document does not address it
"""
import json
import pathlib

import deck_facts as D

STAFFING = pathlib.Path(__file__).resolve().parent.parent / 'staffing'
L = json.loads((STAFFING / 'ledger.json').read_text())
S = json.loads((STAFFING / 'schedule.json').read_text())
C = json.loads((STAFFING / 'scenarios.json').read_text())

HTML_DOC = 'staffing-analysis.html'
HTML_SCOPE = L['_meta']['scope']
HTML_PW = L['totals']['effort_costed_pw']
HTML_WPS = L['_meta']['work_packages']
HTML_MS = len(S['milestones'])
HTML_ROLES = {r: v for r, v in L['roles'].items() if v['costed']}
HTML_FLOOR = S['floor_weeks']
HTML_PRACTICAL = C['practical_floor']['weeks']
HTML_C1 = C['c1']
HTML_SEED_RATE = 2500        # pages_d.SEED_RATE — the calculator's starting value
HTML_VARIABLES = len(L['variables'])

LEVELS = {'full': 2, 'partial': 1, 'none': 0}


def dur(x):
    """17.23 -> '17 weeks 1 day'. A reader never sees a decimal week."""
    w = int(x)
    d = int(round((x - w) * 5))
    if d == 5:
        w, d = w + 1, 0
    if w and d:
        return f'{w} week{"s" if w != 1 else ""} {d} day{"s" if d != 1 else ""}'
    if w:
        return f'{w} week{"s" if w != 1 else ""}'
    return f'{d} day{"s" if d != 1 else ""}'


HTML_FLOOR_WORDS = dur(HTML_FLOOR)

# (id, dimension, what it means, deck level, deck note, html level, html note)
DIMENSIONS = [
    ('P1', 'Scope decomposition',
     'The unit the plan is broken into before anything is estimated.',
     'full', 'Ten activity bars, four deliverables, three phases.',
     'full', f'{HTML_WPS} work packages grouped into {HTML_MS} milestones.'),

    ('P2', 'Effort per unit of work',
     'How much work each unit is, independent of who does it or when.',
     'none', 'No activity carries an effort figure.',
     'full', f'{HTML_PW} person-weeks across {HTML_WPS} packages, each one estimated.'),

    ('P3', 'Throughput per person',
     'How much of that work one person converts into finished output in a week.',
     'none', 'Allocation percentages are availability, not output.',
     'full', 'One mid-level person delivers one person-week per calendar week.'),

    ('P4', 'Seniority and skill mix',
     'Whether people of different levels are treated as delivering different amounts.',
     'partial', 'All four seats are senior. No mix, so no lever.',
     'full', 'Junior 0.5, mid 1.0, senior 2.0 against the same base.'),

    ('P5', 'Dependency links',
     'Which unit of work cannot start until which other unit finishes.',
     'partial', 'Phase order and bar placement imply sequence. No stated predecessors.',
     'full', 'An explicit predecessor graph over all work packages.'),

    ('P6', 'Critical path and float',
     'Which chain sets the end date, and how much slack everything else has.',
     'none', 'No chain is identified and no slack figure appears.',
     'full', f'A {HTML_FLOOR}-week floor with a named critical chain and per-package float.'),

    ('P7', 'Resource-constrained scheduling',
     'Whether the crew is derived from the work or asserted alongside it.',
     'none', 'Four seats and twelve weeks are both given, not derived.',
     'full', 'Weekly discrete-event scheduling, least-slack-first, five scenarios.'),

    ('P8', 'Utilisation and idle time',
     'How much of a person you pay for that the dependency order lets you use.',
     'none', 'Not reported for any seat.',
     'full', 'Used, idle and percentage utilisation per role in every scenario.'),

    ('P9', 'Client capacity',
     'How much of the client organisation the plan consumes, and whether it exists.',
     'full', f'{D.CLIENT["cxo_stakeholder_hours"]} CXO stakeholder hours across '
             f'{D.CLIENT["stakeholder_groups"]} groups; two to three hours each.',
     'none', 'Adobe appears only as gate durations. No hour budget is carried.'),

    ('P10', 'Approval latency',
     'How long a decision by the client takes, and what it holds up.',
     'partial', 'Gates are dated. Their duration and the cost of missing one are not modelled.',
     'partial', 'Six named gates with fixed durations; one is paced by reviewer capacity.'),

    ('P11', 'Unit price',
     'What one person-week costs.',
     'partial', f'Not stated. It divides out of the fee at '
                f'${D.rate_per_pw():,} per person-week.',
     'partial', f'A calculator input, seeded at ${HTML_SEED_RATE:,}. '
                'The ledger deliberately leaves it unset.'),

    ('P12', 'Commercial structure',
     'Fee basis, billing trigger, and what happens when scope moves.',
     'full', f'${D.FEE:,} fixed, {D.BILLING}, {D.CHANGE}.',
     'none', 'The calculator produces a cost. There is no price, no billing, no change trigger.'),

    ('P13', 'Sizing denominator',
     'The counted thing that drives how much work there is.',
     'full', 'Up to 12 CXO platforms, 80 reporting surfaces, 6 stakeholder groups.',
     'full', '425 Layer 2 tables, 800 target concepts, 4 capabilities across 5 routes.'),

    ('P14', 'Sensitivity',
     'How the answer moves when one of those counts moves.',
     'none', 'Beyond the band, a change order. No rate, so no slope.',
     'full', f'All {HTML_VARIABLES} variables carry a response curve in both directions.'),

    ('P15', 'Confidence and evidence quality',
     'What the plan produces when the evidence is thinner than hoped.',
     'full', 'Unconfirmed assets marked, overlap band widened, calls left open.',
     'none', 'Outputs are point estimates. Uncertainty sits on inputs, not on evidence.'),

    ('P16', 'Named individuals and continuity',
     'Whether the people are interchangeable or specific.',
     'full', 'Named at award; the team that presents does the work.',
     'none', 'Roles are fungible full-time equivalents.'),

    ('P17', 'Coordination overhead',
     'The cost of people having to agree with each other.',
     'partial', 'Two functions are absorbed into senior seats. Neither is costed.',
     'full', 'A per-package and a programme-wide drag term, both calibrated.'),

    ('P18', 'Ramp-up',
     'That a person joining is not immediately at full output.',
     'partial', 'Two seats start late. The stagger is never called a ramp.',
     'full', 'Half output in week one, three quarters in week two, full thereafter.'),
]

# (deck seat id or None, html role ids, note)
ROLE_MAP = [
    ('S1', ['SA', 'CO'],
     'Both documents absorb the coordination function into a senior seat instead of '
     'staffing it. The deck folds Adobe’s program-lead seat into the engagement '
     'lead; the HTML keeps Delivery Coordination visible in the swimlane and excludes '
     'it from every headcount and cost figure. Same decision, stated explicitly in both.'),
    ('S2', ['DE', 'DVO'],
     'One deck seat covers two HTML roles. In a twelve-week assessment nobody is '
     'standing up infrastructure, so the merge is reasonable; in the build the two '
     'separate because 73.4 and 12.5 person-weeks do not fit in one person.'),
    ('S3', ['AIE'],
     'The closest correspondence. The HTML’s AI Engineer owns the context layer and '
     'the model half of evaluation, which is what the deck’s Context Architect is '
     'described as doing.'),
    ('S4', ['AN'],
     'Direct. Sample design, matching method and the overlap figure sit with this seat '
     'in both documents.'),
    (None, ['SEC'],
     'No counterpart. The deck commits an entire appendix to data handling — a '
     'Privacy-approved extract spec in week 1, matching inside Adobe’s workspace under '
     'Adobe’s access controls, hashed keys, dated deletion, logged paths — and the '
     'week-1 activity bar carries the extract spec. No seat in the four-seat table owns any '
     'of it.'),
]

# (rank, title, body, dimensions it rests on, severity)
def findings():
    d = D
    ratio_pw = round(HTML_PW / d.total_pw(), 1)
    ratio_rate = round(d.rate_per_pw() / HTML_SEED_RATE, 2)
    sec_pw = HTML_ROLES and L['totals']['by_role']['SEC']
    sec_share = round(sec_pw / HTML_PW * 100, 1)
    return [
        ('F1', 'These are two different engagements, so the totals must not be compared',
         f'The deck prices {d.SCOPE.split("·")[1].strip()}. The HTML sizes '
         f'{HTML_SCOPE}. One is the assessment that decides what to build; the other is the '
         f'build. The HTML carries {HTML_PW} person-weeks against the deck’s '
         f'{d.total_pw()}, a factor of {ratio_pw}. Any sentence that sets those two numbers '
         f'side by side as rival estimates is wrong. What is worth comparing is the method '
         f'each uses and the seams where the two engagements have to agree.',
         [], 'context'),

        ('F2', 'The implied unit price differs by a factor of seven',
         f'The deck states a fixed fee of ${d.FEE:,} and a crew that totals '
         f'{d.total_pw()} person-weeks. Dividing gives ${d.rate_per_pw():,} per '
         f'person-week, or ${d.rate_per_pw(d.FEE_BUNDLED):,} at the bundled price. The '
         f'HTML seeds its calculator at ${HTML_SEED_RATE:,} per person-week and leaves the '
         f'ledger’s unit rate deliberately unset, because the onshore and offshore split '
         f'has not been decided. The ratio between the two is {ratio_rate}. Both can be '
         f'right — four named senior people on a twelve-week assessment is not the same '
         f'purchase as a blended build crew — but if one rate card has to cover both '
         f'chapters, this is the number that has to be reconciled before either document is '
         f'filed.',
         ['P11'], 'high'),

        ('F3', 'The deck has no seat that owns its own data-handling commitments',
         f'Appendix A2 commits to a Privacy-approved extract spec before any data moves, '
         f'matching confined to Adobe’s workspace under Adobe’s access controls, '
         f'hashed match keys, working tables with a deletion date set at creation, and work '
         f'through logged paths. The week-1 activity bar carries "extract spec to Privacy". '
         f'None of the four seats is a security or governance seat. The HTML spends '
         f'{sec_pw} person-weeks, {sec_share}% of its total, on a Security and Governance '
         f'Engineer. The exposure is not mainly the money; it is that a procurement or '
         f'privacy reviewer will ask which named individual signs these commitments, and the '
         f'deck answers with four seats that are all something else.',
         ['P1'], 'high'),

        ('F4', 'Time and crew are both fixed, so scope is the only thing left to move',
         f'Twelve weeks and four seats are both given. The HTML’s entire Phase C exists '
         f'because that pair cannot both be fixed for free: it runs five scenarios, each '
         f'holding a different thing constant, and reports what the others do in response. '
         f'The deck resolves the same tension commercially instead — a stated sizing band, '
         f'a week-4 gate that re-sizes, and a change order for anything beyond. That is a '
         f'defensible posture for a fixed-fee assessment. Its cost is that the deck cannot '
         f'answer "what would eight weeks look like", and that the change order it promises '
         f'has no unit price attached to it.',
         ['P7', 'P12', 'P14'], 'high'),

        ('F5', 'The deck states availability, not throughput, so its own crew cannot be checked',
         f'Four seats at {int(min(s[2] for s in d.SEATS)*100)} to '
         f'{int(max(s[2] for s in d.SEATS)*100)} per cent over stated windows give '
         f'{d.total_pw()} person-weeks of availability. Nothing states how much of an '
         f'activity one person finishes in a week, and no activity carries an effort '
         f'estimate. Effort divided by throughput is the step that turns a crew into a '
         f'duration, and neither of its two inputs is present. The consequence is narrow but '
         f'real: a reader cannot test whether {d.total_pw()} person-weeks is enough for the '
         f'ten activities, only whether it feels like enough.',
         ['P2', 'P3'], 'high'),

        ('F6', 'The deck applies dependency thinking to its output but not to its own process',
         f'Sample S3 gives every roadmap item an order, a dependency, a gap it closes and a '
         f'gate that accepts it. That is a properly sequenced plan — for the client’s '
         f'future work. The engagement’s own ten activities have start and end weeks and '
         f'an implied phase order, but no stated predecessors. So the claim that "a missed '
         f'review slips that one component and leaves the twelve weeks intact" is asserted '
         f'rather than computed: there is no float figure behind it. The HTML computes float '
         f'for every package and names the chain that sets the end date.',
         ['P5', 'P6'], 'medium'),

        ('F7', 'The HTML has no model of client capacity, which is the deck’s primary named risk',
         f'The deck budgets {d.CLIENT["cxo_stakeholder_hours"]} CXO stakeholder hours across '
         f'{d.CLIENT["stakeholder_groups"]} groups, two to three hours per named person, '
         f'interviews batched into weeks {d.CLIENT["interview_window"][0]} to '
         f'{d.CLIENT["interview_window"][1]} and reviews time-boxed into weeks '
         f'{d.CLIENT["review_window"][0]} to {d.CLIENT["review_window"][1]}. The HTML '
         f'represents Adobe only as six approval gates with fixed durations and an owner '
         f'each. It has no variable for how many Adobe hours the build consumes, so it cannot '
         f'be asked whether Adobe has the people — which for a 224 person-week programme '
         f'is a larger question than it is for a twelve-week assessment.',
         ['P9', 'P10'], 'medium'),

        ('F8', 'The HTML has no commercial layer',
         f'Fixed fee, milestone billing against gates, the change-order threshold, the '
         f'statement that no platform or compute cost passes through, and the '
         f'${d.BUNDLE_CREDIT:,} credit if an adjacent chapter is awarded — none of these '
         f'has a counterpart. The HTML’s calculator produces a cost: person-weeks times a '
         f'rate. Turning that into something a buyer can sign needs a fee basis, a billing '
         f'trigger and a rule for what happens when the sizing band is exceeded. The deck '
         f'already has all three, and they are transferable.',
         ['P12'], 'medium'),

        ('F9', 'The HTML has no confidence model, and confidence is how the deck degrades',
         f'The deck’s central mechanic is that thin access does not break the deliverable '
         f'structure, it lowers confidence: unconfirmed assets are marked unconfirmed, the '
         f'overlap band widens, and calls without evidence stay open rather than being closed '
         f'on inference. Its own sample sheet states overlap as a range with a stated match '
         f'confidence per tier. The HTML produces point estimates with sensitivity analysis '
         f'around the inputs. Sensitivity answers "what if the number is different"; the '
         f'deck’s mechanic answers "what if we could not find out". They are not the same '
         f'question and the HTML only asks the first.',
         ['P15'], 'medium'),

        ('F10', 'Where the two documents agree, they agree unusually strongly',
         f'Both absorb the coordination role rather than staffing it, and both say so out '
         f'loud. The deck collapses a {d.REFERENCE_SEATS}-seat reference model to four, '
         f'naming which seat absorbs which function. The HTML keeps Delivery Coordination in '
         f'the swimlane, states that it is real work, and excludes it from every headcount '
         f'and cost figure. Both also size from a stated denominator that the client is '
         f'invited to correct at a gate, and both use the same five-route vocabulary. That '
         f'shared shape is worth protecting: it is what makes the two documents readable as '
         f'one programme rather than two vendors.',
         ['P13', 'P17'], 'strength'),

        ('F11', 'The gate registers do not share a vocabulary',
         f'The deck attaches its roadmap to Adobe’s existing machinery: the 52-to-5 '
         f'deprecation plan, the data council, existing data gates, owner review. The HTML '
         f'names six gates by approving body — Adobe IT, Adobe Privacy, Adobe IT Security, '
         f'the AI Council, RTM owners, the CoE — with a duration each. Neither register '
         f'mentions the other. Filed together, a reader sees two unrelated sets of gates for '
         f'one programme, and no way to tell whether the deck’s week-4 sizing gate is or '
         f'is not the HTML’s environment and access gate.',
         ['P10'], 'medium'),
    ]
