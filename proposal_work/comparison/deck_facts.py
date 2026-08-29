"""Everything this analysis knows about the Chapter 3 slide deck.

Every figure below was read out of Adobe_Ch3Proposal_v30_20260815.pptx, either
from slide text or, for the timeline, from the coordinates of the shapes on
slide 7. Nothing here is inferred from outside the file. The `src` field on each
block names the slide it came from so any claim in the document can be walked
back to a page of the deck.

The timeline decode: slide 7 places twelve week columns starting at x = 0.60 in
with a pitch of 1.01 in. Each activity is a horizontal LINE with a dot at each
end; each gate is a full-height vertical LINE with a diamond on top. Converting
every endpoint through week(x) = (x - 0.60) / 1.01 + 1 gives the integer week
bounds recorded in BARS and GATES.
"""

FILE = 'Adobe_Ch3Proposal_v30_20260815.pptx'
SLIDES = 19
TITLE = 'CXO and C&P GTM Unification Assessment'
SCOPE = 'BRD Chapter 3 · assessment of the CXO and C&P GTM estates'
WEEKS = 12

# ---------------------------------------------------------------- timeline
PHASES = [
    ('understand', 'UNDERSTAND · current state', 1, 6),
    ('envision',   'ENVISION · future state',    7, 9),
    ('plan',       'PLAN · roadmap',            10, 12),
]

# (id, label, first week, last week, phase) — decoded from shape geometry, slide 7
BARS = [
    ('A1', 'Kickoff, extract spec to Privacy, CRM access',   1,  2, 'understand'),
    ('A2', 'CXO fieldwork and stakeholder interviews',       1,  4, 'understand'),
    ('A3', 'Metadata harvest across both estates',           2,  4, 'understand'),
    ('A4', 'Component duplication, matching and overlap',    4,  6, 'understand'),
    ('A5', 'Shared-or-local calls written with evidence',    7,  8, 'envision'),
    ('A6', 'Owner reviews, batched and time-boxed',          7,  8, 'envision'),
    ('A7', 'Decision rights and operating model drafted',    8,  9, 'envision'),
    ('A8', 'Waves sequenced into deprecation gates',        10, 11, 'plan'),
    ('A9', 'Reconciliation with Chapters 1 and 2',          10, 11, 'plan'),
    ('A10', 'Readout with both leadership teams',           12, 12, 'plan'),
]

# (id, label, week the vertical sits at — end of that week)
GATES = [
    ('G1', 'Gate 1 · sizing',    4, 'The CXO estate is sized and access is confirmed or flagged.'),
    ('OR', 'Owner review',       9, 'Adobe owners sign off the shared-or-local calls.'),
    ('G2', 'Gate 2 · approval', 12, 'Model and roadmap go to both leadership teams for a decision.'),
]

# (id, name, accepted at week, acceptance criterion, slide)
DELIVERABLES = [
    ('D1', 'Matched Inventory and Gap Register', 6,
     'Every scoped asset inventoried or explicitly marked unconfirmed, and owners on '
     'both sides have validated or logged an exception.'),
    ('D2', 'Component Redundancy Analysis + Shared Account Map', 6,
     'Matching method, sample design and assumptions published, and duplication '
     'findings reconciled against Chapters 1 and 2.'),
    ('D3', 'Recommendation and Decision-Rights Matrix', 9,
     'Every call carries evidence and a reversal condition, and Adobe leadership '
     'approves or amends the decision rights.'),
    ('D4', 'Prioritized Roadmap', 12,
     'Every item maps to a dependency it closes and a gate in the existing plan '
     'that accepts it.'),
]

# ---------------------------------------------------------------- people
# (id, seat as the deck names it, allocation, first week, last week)
SEATS = [
    ('S1', 'Engagement Lead + Chief Architect', 0.50,  1, 12),
    ('S2', 'Data + Platform Engineer',          0.70,  1,  9),
    ('S3', 'Context Architect',                 0.60,  3, 12),
    ('S4', 'GTM Analyst',                       0.40,  2,  7),
]
SEAT_COLOUR = {'S1': 'sa', 'S2': 'de', 'S3': 'aie', 'S4': 'an'}

ABSORBED = [
    ('program lead', 'Engagement Lead + Chief Architect'),
    ('business advisor', 'Context Architect'),
]
REFERENCE_SEATS = 5      # Adobe's reference model, per slide 8

# Adobe-side obligations the deck quantifies
CLIENT = {
    'cxo_stakeholder_hours': 20,
    'stakeholder_groups': 6,
    'hours_per_stakeholder': (2, 3),
    'interview_window': (1, 4),
    'review_window': (7, 8),
    'gate_decisions': 2,
}

# ---------------------------------------------------------------- commercial
FEE = 365_000
FEE_BUNDLED = 340_000
BUNDLE_CREDIT = 25_000
BILLING = 'milestone billing against the gates'
CHANGE = 'mutually approved change order only'

# The workload denominator the fixed fee is priced against, slide 15
SIZING = [
    ('CXO platforms',      12),
    ('reporting surfaces', 80),
    ('stakeholder groups',  6),
]

# ---------------------------------------------------------------- derived
def seat_pw(s):
    """Person-weeks a seat contributes: allocation x weeks in its window."""
    _, _, alloc, a, b = s
    return round(alloc * (b - a + 1), 2)


def total_pw():
    return round(sum(seat_pw(s) for s in SEATS), 2)


def weekly_fte():
    """FTE on the programme in each of the twelve weeks."""
    out = []
    for w in range(1, WEEKS + 1):
        out.append(round(sum(a for _, _, a, x, y in SEATS if x <= w <= y), 2))
    return out


def peak_fte():
    return max(weekly_fte())


def mean_fte():
    return round(total_pw() / WEEKS, 3)


def rate_per_pw(fee=None):
    return round((fee or FEE) / total_pw())


def concurrency():
    """How many activity bars are live in each week."""
    return [sum(1 for _, _, a, b, _ in BARS if a <= w <= b) for w in range(1, WEEKS + 1)]
