#!/usr/bin/env python3
"""Phase A — build the combined work ledger.

Joins the BOM (items_to_build_and_mockups.xlsx), the component registry
(mockups/scenario-data.json), the mockup pages and the BRD into one list of work
packages, each carrying what the later scheduling and costing analyses need.

Sized work is driven by parameters (build-plan rule A3), never by constants, so a
corrected count reflows every dependent number without touching the structure.

Writes ledger.json.
"""
import json, pathlib, re, math
from collections import Counter, defaultdict

HERE = pathlib.Path(__file__).resolve().parent
MOCKUPS = HERE.parent / 'mockups'
PW_DAYS = 5.0                      # one person-week

# ---------------------------------------------------------------- parameters
# Each carries a provenance label: BRD | DERIVED | RUVU (our assumption).
PARAMS = {
    'l2': {
        '_label': 'Layer 2 build-out sizing',
        '_note': 'Build-out means closing the gap between the Layer 2 tables Adobe has '
                 'today and the readiness level they have committed to: modelling the '
                 'fact and dimension tables that do not exist yet, and completing the '
                 'ones that are partly built, until each route to market reaches its '
                 'target. It is not repair of something broken. The BRD calls this '
                 '"L2 build-out for Channel, CORP, EDU; final L2 validation for SMB '
                 'and X-RTM" in Appendix C, row 1.1.',
        'tables_total':        {'v': 425,  'p': 'BRD',  'r': 'R-B2.2',
                                'd': 'C&P GTM metadata footprint: "roughly 425 core production tables". Treating all of it as L2 is ours.',
                                'ref': 'BRD Chapter 1.1: "roughly 425 core production tables". That the whole footprint is Layer 2 is our reading, not Adobe\'s statement.'},
        'rtm_share':           {'v': 0.20, 'p': 'RUVU', 'r': 'R-B2.2',
                                'd': 'Even split across five RTM scopes — a design choice so the model scales with new sources and destinations.',
                                'ref': 'No source. Adobe gives no per-RTM table counts, so an even split is our design choice.'},
        'maturity':            {'v': {'SMB': 95, 'X-RTM': 95, 'CORP': 80, 'EDU': 80, 'Channel': 40},
                                'p': 'BRD',  'r': 'R-B2.1',
                                'd': 'Stated Layer 2 maturity per RTM.',
                                'ref': 'BRD Chapter 1.1, current-state summary.'},
        'target':              {'v': 95,   'p': 'BRD',  'r': 'R-B2.1', 'd': 'Committed Layer 2 readiness target.',
                                'ref': 'BRD Chapter 1.1: 95% committed for every route to market.'},
        'pd_table_build':      {'v': 2.0,  'p': 'RUVU', 'r': 'R-B2.2', 'd': 'Person-days to model, build, test and sign off one fact/dimension table.',
                                'ref': 'No source. Industry norm for modelling one table on an existing lakehouse with established patterns.'},
        'pd_table_validate':   {'v': 0.25, 'p': 'RUVU', 'r': 'R-B2.6', 'd': 'Person-days to validate an already-mature table.',
                                'ref': 'No source. Our estimate for checking an already-complete table against the bar.'},
        'pipelines_per_table': {'v': 1/3,  'p': 'RUVU', 'r': 'R-B2.3', 'd': 'One pipeline per three tables built or completed.',
                                'ref': 'No source. Our estimate of how many tables typically share one feed.'},
        'pd_pipeline':         {'v': 3.0,  'p': 'RUVU', 'r': 'R-B2.3', 'd': 'Person-days per pipeline built or reworked.',
                                'ref': 'No source. Our estimate for building or reworking one pipeline.'},
    },
    'ctx': {
        '_label': 'Context repository sizing',
        'concepts_target':   {'v': 800, 'p': 'RUVU', 'r': 'R-S1.1', 'd': 'Concepts required to be agent-ready across all RTM scopes.',
                                'ref': 'No source. Adobe states the 160 seeded but never the finished total.'},
        'concepts_seeded':   {'v': 160, 'p': 'BRD',  'r': 'R-S1.1', 'd': 'Concepts already seeded from documentation, wikis and transcripts.',
                                'ref': 'BRD Chapter 1.2: 160 concepts already seeded from documentation, wikis and transcripts.'},
        'prep_per_week':     {'v': 60,  'p': 'RUVU', 'r': 'R-S1.3', 'd': 'Concepts our analyst can prepare, dedupe and route per week.',
                                'ref': 'No source. Our estimate of analyst throughput preparing concepts for review.'},
        'review_per_week':   {'v': 25,  'p': 'RUVU', 'r': 'R-S1.3', 'd': 'Concepts one Adobe reviewer approves per week — gate throughput, not our effort.',
                                'ref': 'No source. Our estimate of Adobe reviewer throughput.'},
        'reviewers':         {'v': 5,   'p': 'DERIVED', 'r': 'R-B5.1', 'd': 'One named reviewer per RTM.',
                                'ref': 'Derived from the BRD requirement for a named reviewer per source team.'},
        'connectors':        {'v': 4,   'p': 'RUVU', 'r': 'R-S1.4', 'd': 'SharePoint, wiki, transcripts, decision docs.',
                                'ref': 'BRD Chapter 1.2 names SharePoint, wikis, transcripts and decision records as the sources.'},
        'pw_per_connector':  {'v': 1.5, 'p': 'RUVU', 'r': 'R-S1.4', 'd': 'Person-weeks to build one ingestion connector.',
                                'ref': 'No source. Our estimate per connector.'},
    },
    'eva': {
        '_label': 'Evaluation sizing',
        'capabilities':       {'v': 4,   'p': 'BRD',  'r': 'R-S2.2', 'd': 'Pipeline/bookings, retention, accounts, analyst ops.',
                                'ref': 'BRD Chapter 2.1 names all four capabilities.'},
        'rtms':               {'v': 5,   'p': 'BRD',  'r': 'R-S2.2', 'd': 'SMB, X-RTM, CORP, EDU, Channel.',
                                'ref': 'BRD glossary: SMB, CORP, EDU, Channel, X-RTM.'},
        'questions_per_cap':  {'v': 100, 'p': 'RUVU', 'r': 'R-S2.1', 'd': 'Test questions per capability for the ≥95% accuracy bar.',
                                'ref': 'No source. Our proposal for a defensible test set size.'},
        'q_authored_per_day': {'v': 25,  'p': 'RUVU', 'r': 'R-S2.4', 'd': 'Answer-key items an analyst authors per day.',
                                'ref': 'No source. Our estimate of analyst authoring rate.'},
        'eval_rounds':        {'v': 2,   'p': 'RUVU', 'r': 'R-S2.3', 'd': 'Human-eval rounds per capability before acceptance.',
                                'ref': 'No source. Our estimate of rounds needed to clear the usability criterion.'},
        'pw_per_round':       {'v': 0.5, 'p': 'RUVU', 'r': 'R-S2.3', 'd': 'Person-weeks to run one eval round for one capability.',
                                'ref': 'No source. Our estimate for facilitating one round.'},
        'pw_rework_round':    {'v': 0.5, 'p': 'RUVU', 'r': 'R-D1',   'd': 'AI-engineer rework per round — the cost of having no designer.',
                                'ref': 'No source. Our estimate of rework per round, raised because no designer is on the programme.'},
        'pw_config_per_pair': {'v': 0.3, 'p': 'RUVU', 'r': 'R-S2.2', 'd': 'Person-weeks to configure one skill for one RTM.',
                                'ref': 'No source. Our estimate, and deliberately small — configuration behaving like rebuilding would break the build-once design.'},
        'pw_certify_per_pair':{'v': 0.2, 'p': 'RUVU', 'r': 'R-S2.2', 'd': 'Person-weeks to certify one skill-RTM pair against the live bar.',
                                'ref': 'No source. Our estimate per certification run.'},
        'hubs':               {'v': 5,   'p': 'RUVU', 'r': 'R-S3.2', 'd': 'One domain hub per RTM.',
                                'ref': 'BRD Chapter 2.2 organises hubs by route to market.'},
    },
}

ROLES = {
    'DE':  {'name': 'Data Engineer',                 'costed': True,  'min_fte': 1.0},
    'AIE': {'name': 'AI Engineer',                   'costed': True,  'min_fte': 1.0},
    'AN':  {'name': 'Analyst',                       'costed': True,  'min_fte': 1.0},
    'SA':  {'name': 'Solution Architect',            'costed': True,  'min_fte': 0.5},
    'SEC': {'name': 'Security & Governance Engineer','costed': True,  'min_fte': 1.0},
    'DVO': {'name': 'Platform / DevOps Engineer',    'costed': True,  'min_fte': 0.5},
    'CO':  {'name': 'Delivery Coordination',         'costed': False, 'min_fte': 0.0},
}

GATES = {
    'G1': {'name': 'Environment and access provisioning', 'weeks': 2,  'owner': 'Adobe IT',        'r': 'R-S4.1'},
    'G2': {'name': 'Privacy redaction policy approval',   'weeks': 3,  'owner': 'Adobe Privacy',   'r': 'R-B5.2'},
    'G3': {'name': 'IT Security agent-publishing approval','weeks': 3, 'owner': 'Adobe IT Security','r': 'R-B5.3'},
    'G4': {'name': 'AI Council session-data retention',   'weeks': 4,  'owner': 'Adobe AI Council','r': 'R-B5.4'},
    'G5': {'name': 'RTM owner definition approvals',      'weeks': 0,  'owner': 'RTM owners',      'r': 'R-B5.1',
           'note': 'Throughput-bound rather than fixed-duration: paced by reviewer capacity.'},
    'G6': {'name': 'Adobe baseline metrics provision',    'weeks': 2,  'owner': 'Adobe CoE',       'r': 'R-B5.6'},
}


# ------------------------------------------------------------ derived sizing
# Everything sized is a function of the parameter block, so a perturbed input can
# be pushed through the same code path to measure its blast radius.

def derive(P):
    l2p = P['l2']
    per_rtm = l2p['tables_total']['v'] * l2p['rtm_share']['v']
    l2 = {}
    for rtm, m in l2p['maturity']['v'].items():
        deficit = max(0.0, (l2p['target']['v'] - m) / 100.0)
        l2[rtm] = {'tables_in_scope': per_rtm,
                   'to_build': round(per_rtm * deficit, 1),
                   'to_validate': round(per_rtm, 1) if deficit == 0 else 0.0}
    return {
        'l2': l2,
        'build_tables': sum(v['to_build'] for v in l2.values()),
        'validate_tables': sum(v['to_validate'] for v in l2.values()),
        'ctx_to_curate': P['ctx']['concepts_target']['v'] - P['ctx']['concepts_seeded']['v'],
        'pairs': P['eva']['capabilities']['v'] * P['eva']['rtms']['v'],
    }


def build_packages(P, D):
    PARAMS = P
    L2, BUILD_TABLES = D['l2'], D['build_tables']
    VALIDATE_TABLES, CTX_TO_CURATE, EVA_PAIRS = D['validate_tables'], D['ctx_to_curate'], D['pairs']

    def pw(days):
        return round(days / PW_DAYS, 2)

    def l2_build_pw(rtm):
        return pw(L2[rtm]['to_build'] * P['l2']['pd_table_build']['v'])

    W = [
     # ---- Mobilisation (enabling; not a BOM line, but real work) ----------------
     dict(id='WP-M1', d='—', bom='Mobilisation', name='Environment and access provisioning',
          what='Databricks workspace, Unity Catalog roles, Entra identities, repo and CI onboarding inside Adobe tenancy.',
          comp=['ACC.1','ACC.2'], pages=[], brd='R&R App. C', state='EXISTS',
          roles={'DVO':1.5,'SEC':0.5}, conc=2, pred=[], gate='G1', value=1, risk='M'),
     dict(id='WP-M2', d='—', bom='Mobilisation', name='Current-state discovery',
          what='Walk L0–L5, the access-control model and cost governance with Adobe; collect the evidence the verdict matrix rests on.',
          comp=['L0.1','L1.1','L2.1','L3.1','L4.1','L5.1'], pages=['mockup-1-p1-today'],
          brd='Ch.1.1', state='EXISTS', roles={'SA':1.5,'DE':1.0,'SEC':0.5}, conc=3, pred=['WP-M1'], gate=None, value=1, risk='L'),
     dict(id='WP-M3', d='—', bom='Mobilisation', name='Governance and gate calendar',
          what='Steering cadence, Appendix C owner map per workstream, gate submission calendar.',
          comp=[], pages=[], brd='App. C', state='NEW', roles={'CO':1.0,'SA':0.2}, conc=1, pred=['WP-M1'], gate=None, value=1, risk='L'),

     # ---- D1.1 Architecture & Data Foundation ---------------------------------
     dict(id='WP-1.1a', d='D1.1', bom='Architecture & Data Foundation', name='Endorse-or-critique verdict matrix',
          what='Evidence-based verdict on the L0–L5 architecture, access control and cost governance against industry practice.',
          comp=['L2.1','L3.1','ACC.1'], pages=['mockup-1-p1-today','mockup-1-p4-index'],
          brd='Ch.1.1', state='EXISTS', roles={'SA':2.0,'SEC':0.5,'DE':0.5}, conc=2, pred=['WP-M2'], gate=None, value=1, risk='L'),
     dict(id='WP-1.1b', d='D1.1', bom='Architecture & Data Foundation', name='Target-state architecture blueprint',
          what='Target-state diagram and data-model standards for core GTM entities, separating L2 foundation maturity from L3 consumption readiness.',
          comp=['L2.1','L3.1','L4.1','L4.2','GW.1','AGT.2'], pages=['mockup-1-p2-target','mockup-1-p3-trace'],
          brd='Ch.1.1', state='NEW', roles={'SA':2.5,'DE':1.5}, conc=2, pred=['WP-1.1a'], gate=None, value=1, risk='M'),
     dict(id='WP-1.1c', d='D1.1', bom='Architecture & Data Foundation', name='L2 gap-closure plan and effort estimate',
          what='The estimate the BRD asks the vendor to produce, per RTM, against the committed Layer 2 targets.',
          comp=['L2.1','L2.2'], pages=['mockup-1-p4-index'], brd='Ch.1.1 scope', state='NEW',
          roles={'DE':1.0,'SA':0.5,'AN':0.5}, conc=2, pred=['WP-M2'], gate=None, value=1, risk='M'),
     dict(id='WP-1.1d', d='D1.1', bom='Architecture & Data Foundation', name='Layer 2 build-out — Channel',
          what=f'Build and sign off the modelled fact/dimension tables that close Channel from 40% to 95%.',
          comp=['L2.1','L2.2'], pages=['mockup-1-p1-today'], brd='App. C 1.1', state='EXTEND',
          roles={'DE': l2_build_pw('Channel')}, conc=3, pred=['WP-1.1c'], gate='G5', value=2, risk='H',
          size_from='l2', size_note=f"{L2['Channel']['to_build']} tables × {PARAMS['l2']['pd_table_build']['v']} pd"),
     dict(id='WP-1.1e', d='D1.1', bom='Architecture & Data Foundation', name='Layer 2 build-out — CORP',
          what='Close CORP from 80% to 95%.', comp=['L2.1','L2.2'], pages=[], brd='App. C 1.1', state='EXTEND',
          roles={'DE': l2_build_pw('CORP')}, conc=2, pred=['WP-1.1c'], gate='G5', value=2, risk='M',
          size_from='l2', size_note=f"{L2['CORP']['to_build']} tables × {PARAMS['l2']['pd_table_build']['v']} pd"),
     dict(id='WP-1.1f', d='D1.1', bom='Architecture & Data Foundation', name='Layer 2 build-out — EDU',
          what='Close EDU from 80% to 95%.', comp=['L2.1','L2.2'], pages=[], brd='App. C 1.1', state='EXTEND',
          roles={'DE': l2_build_pw('EDU')}, conc=2, pred=['WP-1.1c'], gate='G5', value=2, risk='M',
          size_from='l2', size_note=f"{L2['EDU']['to_build']} tables × {PARAMS['l2']['pd_table_build']['v']} pd"),
     dict(id='WP-1.1g', d='D1.1', bom='Architecture & Data Foundation', name='L2 final validation — SMB and X-RTM',
          what='Validation only; both already at the 95% target.', comp=['L2.1'], pages=[], brd='App. C 1.1', state='EXISTS',
          roles={'DE': pw(VALIDATE_TABLES * PARAMS['l2']['pd_table_validate']['v'])}, conc=2,
          pred=['WP-1.1c'], gate=None, value=2, risk='L',
          size_from='l2', size_note=f"{VALIDATE_TABLES} tables × {PARAMS['l2']['pd_table_validate']['v']} pd"),
     dict(id='WP-1.1h', d='D1.1', bom='Architecture & Data Foundation', name='Pipeline build and rework',
          what='The ingestion and transformation pipelines the new and completed tables require.',
          comp=['L1.1','L2.1'], pages=[], brd='App. C 1.1', state='EXTEND',
          roles={'DE': pw(BUILD_TABLES * PARAMS['l2']['pipelines_per_table']['v'] * PARAMS['l2']['pd_pipeline']['v'])},
          conc=2, pred=['WP-1.1d','WP-1.1e','WP-1.1f'], gate=None, value=2, risk='M',
          size_from='l2', size_note=f"{round(BUILD_TABLES*PARAMS['l2']['pipelines_per_table']['v'],1)} pipelines × {PARAMS['l2']['pd_pipeline']['v']} pd"),
     dict(id='WP-1.1i', d='D1.1', bom='Architecture & Data Foundation', name='L3/L4 agent-ready views',
          what='Rollups and pre-joined views shaped for agent retrieval rather than dashboard rendering.',
          comp=['L4.1','L4.2'], pages=['mockup-1-p2-target'], brd='Ch.1.1', state='EXTEND',
          roles={'DE':2.0,'SA':0.5}, conc=2, pred=['WP-1.1b'], gate=None, value=2, risk='M'),

     # ---- D1.2 Context & Semantic Repository ----------------------------------
     dict(id='WP-1.2a', d='D1.2', bom='Context & Semantic Repository', name='Context-layer validation and benchmarking',
          what='Endorse or critique the dictionary, KPI lineage, query library and the in-build context repository.',
          comp=['CTX.1','CTX.2','CTX.3','CTX.4'], pages=['mockup-1-p1-today','mockup-2-p2-conflict'],
          brd='Ch.1.2 / App. C', state='EXISTS', roles={'SA':1.5,'AN':1.0}, conc=2, pred=['WP-M2'], gate=None, value=1, risk='L'),
     dict(id='WP-1.2b', d='D1.2', bom='Context & Semantic Repository', name='Context repository schema refinement',
          what='Schema and status model for concepts, owners, freshness and agent-ready state.',
          comp=['CTX.4'], pages=['mockup-2-p1-redaction'], brd='Ch.1.2', state='EXTEND',
          roles={'DE':2.0,'AN':1.0}, conc=2, pred=['WP-1.2a'], gate=None, value=1, risk='M'),
     dict(id='WP-1.2c', d='D1.2', bom='Context & Semantic Repository', name='Cross-functional ingestion connectors',
          what='Connectors for RevOps, SOps, Product and Finance sources — SharePoint, wikis, transcripts, decision docs.',
          comp=['CTX.5'], pages=['mockup-2-p1-redaction'], brd='Ch.1.2', state='NEW',
          roles={'DE': PARAMS['ctx']['connectors']['v'] * PARAMS['ctx']['pw_per_connector']['v']},
          conc=2, pred=['WP-1.2b'], gate='G5', value=2, risk='M',
          size_from='ctx', size_note=f"{PARAMS['ctx']['connectors']['v']} connectors × {PARAMS['ctx']['pw_per_connector']['v']} pw"),
     dict(id='WP-1.2d', d='D1.2', bom='Context & Semantic Repository', name='Curation and review workflow',
          what='Freshness tracking, staleness flagging, conflict detection across overlapping concepts, named-reviewer routing.',
          comp=['CTX.7'], pages=['mockup-2-p1-redaction','mockup-2-p2-conflict'], brd='Ch.1.2', state='NEW',
          roles={'AIE':2.0,'DE':1.0,'AN':1.0}, conc=3, pred=['WP-1.2b'], gate=None, value=2, risk='M'),
     dict(id='WP-1.2e', d='D1.2', bom='Context & Semantic Repository', name='Concept curation to agent-ready',
          what='Prepare, dedupe and route concepts until owner-approved agent-ready status is reached across all RTM scopes.',
          comp=['CTX.4'], pages=['mockup-2-p1-redaction'], brd='Ch.1.2 outcome', state='EXTEND',
          roles={'AN': round(CTX_TO_CURATE / PARAMS['ctx']['prep_per_week']['v'], 2)},
          conc=2, pred=['WP-1.2c','WP-1.2d'], gate='G5', value=2, risk='H',
          size_from='ctx', size_note=f"{CTX_TO_CURATE} concepts ÷ {PARAMS['ctx']['prep_per_week']['v']}/wk"),
     dict(id='WP-1.2f', d='D1.2', bom='Context & Semantic Repository', name='Source-team onboarding',
          what='Map each source team to a named reviewer and prioritise content with the owning function.',
          comp=['CTX.5','CTX.7'], pages=['mockup-2-p1-redaction'], brd='App. C 1.2', state='NEW',
          roles={'AN':1.5,'CO':0.5}, conc=2, pred=['WP-1.2a'], gate='G5', value=2, risk='M'),

     # ---- D1.3 Privacy & Security Guardrails ----------------------------------
     dict(id='WP-1.3a', d='D1.3', bom='Privacy & Security Guardrails', name='Sensitive-information detection and redaction',
          what='Detection and redaction applied before any draft context row is written, tuned with Adobe Privacy.',
          comp=['CTX.6'], pages=['mockup-2-p1-redaction'], brd='Ch.1.2 / App. C', state='NEW',
          roles={'SEC':2.5,'AIE':1.5}, conc=2, pred=['WP-1.2b'], gate='G2', value=1, risk='H'),
     dict(id='WP-1.3b', d='D1.3', bom='Privacy & Security Guardrails', name='RBAC enforcement validation',
          what='Prove Unity Catalog row/column security and Entra pass-through hold under agent access.',
          comp=['ACC.1','ACC.2'], pages=['mockup-1-p3-trace'], brd='Ch.2.3', state='EXTEND',
          roles={'SEC':2.0,'DE':1.0}, conc=2, pred=['WP-M1'], gate=None, value=1, risk='H'),
     dict(id='WP-1.3c', d='D1.3', bom='Privacy & Security Guardrails', name='IT Security evidence package',
          what='Audit logging, access evidence and the verification pack that supports the agent-publishing gate.',
          comp=['ACC.1','OBS.1'], pages=['mockup-6-p1-trace'], brd='Ch.2.3 gate', state='NEW',
          roles={'SEC':2.5,'CO':0.5}, conc=1, pred=['WP-1.3b'], gate='G3', value=1, risk='H'),
     dict(id='WP-1.3d', d='D1.3', bom='Privacy & Security Guardrails', name='Redaction test evidence and tuning',
          what='Test corpus, false-positive and false-negative evidence, tuning rounds with Privacy.',
          comp=['CTX.6'], pages=['mockup-2-p1-redaction'], brd='App. C 1.2', state='NEW',
          roles={'SEC':1.0,'AN':1.0}, conc=2, pred=['WP-1.3a'], gate='G2', value=2, risk='M'),

     # ---- D1.4 Live Evaluation Harness ----------------------------------------
     dict(id='WP-1.4a', d='D1.4', bom='Live Evaluation Harness Engine', name='Evaluation harness engine',
          what='The runner that executes a versioned test set against a capability and records accuracy, latency, cost and citations.',
          comp=['EVA.1'], pages=['mockup-3-p1-livebar','mockup-3-p2-targets'], brd='Success metrics', state='NEW',
          roles={'AIE':3.0,'DVO':1.0}, conc=2, pred=['WP-M1'], gate=None, value=1, risk='M'),
     dict(id='WP-1.4b', d='D1.4', bom='Live Evaluation Harness Engine', name='Test-question generator and versioned sets',
          what='Generation and version control of test sets per capability.',
          comp=['EVA.2'], pages=['mockup-3-p2-targets'], brd='Ch.2.1', state='NEW',
          roles={'AIE':2.0,'AN':1.0}, conc=2, pred=['WP-1.4a'], gate=None, value=2, risk='M'),
     dict(id='WP-1.4c', d='D1.4', bom='Live Evaluation Harness Engine', name='Answer-key authoring',
          what='Defensible answer key per capability, proposed by us and approved by the RTM owner.',
          comp=['EVA.2'], pages=['mockup-3-p2-targets'], brd='Ch.2.1', state='NEW',
          roles={'AN': pw(PARAMS['eva']['capabilities']['v'] * PARAMS['eva']['questions_per_cap']['v'] / PARAMS['eva']['q_authored_per_day']['v'])},
          conc=2, pred=['WP-1.4b'], gate='G5', value=2, risk='M',
          size_from='eva', size_note=f"{PARAMS['eva']['capabilities']['v']}×{PARAMS['eva']['questions_per_cap']['v']} questions ÷ {PARAMS['eva']['q_authored_per_day']['v']}/day"),
     dict(id='WP-1.4d', d='D1.4', bom='Live Evaluation Harness Engine', name='Accuracy, latency and cost scoring',
          what='Scoring against the answer key, P95 latency measurement and per-query cost metering.',
          comp=['EVA.1','OBS.3'], pages=['mockup-3-p1-livebar'], brd='Live bar', state='NEW',
          roles={'AIE':2.5}, conc=1, pred=['WP-1.4a'], gate=None, value=1, risk='M'),
     dict(id='WP-1.4e', d='D1.4', bom='Live Evaluation Harness Engine', name='RBAC test suite',
          what='Automated boundary tests proving zero unauthorised exposure across the test set.',
          comp=['ACC.1','EVA.1'], pages=['mockup-3-p1-livebar'], brd='Live bar', state='NEW',
          roles={'SEC':1.5,'DE':0.5}, conc=2, pred=['WP-1.3b','WP-1.4a'], gate=None, value=1, risk='H'),
     dict(id='WP-1.4f', d='D1.4', bom='Live Evaluation Harness Engine', name='Human evaluation protocol and rounds',
          what='Protocol kit plus the facilitated rounds that test whether 5 of 8 non-technical users succeed unassisted.',
          comp=['EVA.1'], pages=['mockup-3-p1-livebar'], brd='Live bar', state='NEW',
          roles={'AN': round(PARAMS['eva']['capabilities']['v']*PARAMS['eva']['eval_rounds']['v']*PARAMS['eva']['pw_per_round']['v'],2),
                 'AIE': round(PARAMS['eva']['capabilities']['v']*PARAMS['eva']['eval_rounds']['v']*PARAMS['eva']['pw_rework_round']['v'],2)},
          conc=2, pred=['WP-2.1g'], gate='G5', value=2, risk='H',
          size_from='eva', size_note=f"{PARAMS['eva']['capabilities']['v']} capabilities × {PARAMS['eva']['eval_rounds']['v']} rounds"),

     # ---- D1.5 Business Target & L3 Roadmap -----------------------------------
     dict(id='WP-1.5a', d='D1.5', bom='Business Target & L3 Roadmap', name='Target-setting framework',
          what='Framework and proposed numeric targets across the four value pillars, with stated reasoning per target.',
          comp=['EVA.3'], pages=['mockup-3-p2-targets'], brd='Success metrics', state='NEW',
          roles={'AN':2.0,'SA':1.0}, conc=2, pred=['WP-1.5b'], gate=None, value=2, risk='M'),
     dict(id='WP-1.5b', d='D1.5', bom='Business Target & L3 Roadmap', name='Baseline intake',
          what='Collect Adobe baselines with named measurement owners — the precondition for any target.',
          comp=['EVA.3'], pages=['mockup-3-p2-targets'], brd='Success metrics', state='NEW',
          roles={'AN':1.5}, conc=1, pred=['WP-M2'], gate='G6', value=1, risk='M'),
     dict(id='WP-1.5c', d='D1.5', bom='Business Target & L3 Roadmap', name='Observed L3 AI-readiness plan',
          what='L3 readiness assessed from real agent query logs, which the BRD defers until agents are running.',
          comp=['L3.1','L3.2','L3.3','OBS.1'], pages=['mockup-1-p2-target'], brd='Ch.1.1 (deferred)', state='NEW',
          roles={'SA':1.0,'DE':1.5,'AN':0.5}, conc=2, pred=['WP-2.4a','WP-2.1i'], gate=None, value=4, risk='M'),

     # ---- D2.1 Packaged Copilot Skills Engine ---------------------------------
     dict(id='WP-2.1a', d='D2.1', bom='Packaged Copilot Skills Engine', name='Skill framework and scaffold',
          what='The shared packaging, invocation contract and deployment path all four skills reuse.',
          comp=['AGT.4','AGT.1'], pages=['mockup-4-p2-pipeline'], brd='Ch.2.1', state='NEW',
          roles={'AIE':2.0,'DVO':1.0}, conc=2, pred=['WP-2.3b'], gate=None, value=1, risk='M'),
     dict(id='WP-2.1b', d='D2.1', bom='Packaged Copilot Skills Engine', name='Pipeline and bookings skill',
          what='Coverage view, stalled-deal flags, forecast variance, leadership email draft.',
          comp=['AGT.4'], pages=['mockup-4-p2-pipeline'], brd='Ch.2.1', state='NEW',
          roles={'AIE':3.0}, conc=1, pred=['WP-2.1a'], gate=None, value=2, risk='M'),
     dict(id='WP-2.1c', d='D2.1', bom='Packaged Copilot Skills Engine', name='Retention risk skill',
          what='Risk-ranked account list, QBR health slide, outreach email draft.',
          comp=['AGT.4'], pages=['mockup-4-p3-retention'], brd='Ch.2.1', state='NEW',
          roles={'AIE':3.0}, conc=1, pred=['WP-2.1a'], gate=None, value=3, risk='M'),
     dict(id='WP-2.1d', d='D2.1', bom='Packaged Copilot Skills Engine', name='Accounts and briefing skill',
          what='Account briefing, call-prep notes, top-account list, risk flags.',
          comp=['AGT.4'], pages=['mockup-4-p4-accounts'], brd='Ch.2.1', state='NEW',
          roles={'AIE':3.0}, conc=1, pred=['WP-2.1a'], gate=None, value=3, risk='M'),
     dict(id='WP-2.1e', d='D2.1', bom='Packaged Copilot Skills Engine', name='Analyst operations skill',
          what='RTB review deck, QBR pack, drift and anomaly flags — including the asynchronous long-running path.',
          comp=['AGT.4','AGT.6'], pages=['mockup-4-p5-async'], brd='Ch.2.1', state='NEW',
          roles={'AIE':3.0,'DVO':1.0}, conc=2, pred=['WP-2.1a'], gate=None, value=3, risk='M'),
     dict(id='WP-2.1f', d='D2.1', bom='Packaged Copilot Skills Engine', name='Artifact generators',
          what='Reusable atomic operations that render Power BI views, PowerPoint decks and email drafts.',
          comp=['AGT.5'], pages=['mockup-4-p5-async'], brd='Ch.2.1', state='NEW',
          roles={'AIE':3.0,'DVO':0.5}, conc=2, pred=['WP-2.1a'], gate=None, value=2, risk='M'),
     dict(id='WP-2.1g', d='D2.1', bom='Packaged Copilot Skills Engine', name='Front-end surfaces and output templates',
          what='Answer layouts, persona-framed presentation, refusal and withholding behaviour, output templates. LLM-generated by the AI engineer — no designer on the programme.',
          comp=['AGT.3','AGT.5'], pages=['mockup-4-p1-personas','mockup-4-p6-experience'], brd='Live bar (usability)', state='NEW',
          roles={'AIE':3.0}, conc=1, pred=['WP-2.1b','WP-2.1c','WP-2.1d','WP-2.1e'], gate=None, value=2, risk='H',
          alert='R-D1 scope increase: this lane has no designer behind it.'),
     dict(id='WP-2.1h', d='D2.1', bom='Packaged Copilot Skills Engine', name='Per-RTM skill configuration',
          what='Configure the four skills for each RTM rather than cloning agents — the anti-multiplication position.',
          comp=['AGT.4'], pages=['mockup-4-p6-experience'], brd='Ch.2.1', state='NEW',
          roles={'AIE': round(EVA_PAIRS*PARAMS['eva']['pw_config_per_pair']['v']*0.6,2),
                 'AN': round(EVA_PAIRS*PARAMS['eva']['pw_config_per_pair']['v']*0.4,2)},
          conc=3, pred=['WP-2.1g'], gate='G5', value=3, risk='M',
          size_from='eva', size_note=f"{EVA_PAIRS} skill-RTM pairs × {PARAMS['eva']['pw_config_per_pair']['v']} pw"),
     dict(id='WP-2.1i', d='D2.1', bom='Packaged Copilot Skills Engine', name='Skill certification against the live bar',
          what='Run each skill-RTM pair through the harness until accuracy, latency, usability and access criteria all pass.',
          comp=['EVA.1','AGT.4'], pages=['mockup-3-p1-livebar'], brd='Live bar', state='NEW',
          roles={'AIE': round(EVA_PAIRS*PARAMS['eva']['pw_certify_per_pair']['v']*0.5,2),
                 'AN': round(EVA_PAIRS*PARAMS['eva']['pw_certify_per_pair']['v']*0.5,2)},
          conc=2, pred=['WP-2.1h','WP-1.4d','WP-1.4e','WP-1.4f'], gate=None, value=2, risk='H',
          size_from='eva', size_note=f"{EVA_PAIRS} pairs × {PARAMS['eva']['pw_certify_per_pair']['v']} pw"),

     # ---- D2.2 RTM / Domain Knowledge Hubs ------------------------------------
     dict(id='WP-2.2a', d='D2.2', bom='RTM / Domain Knowledge Hubs', name='Hub template definition',
          what='Required source types, owner model, approved data-access pattern, refresh cadence and usage guidance.',
          comp=['HUB.2'], pages=['mockup-5-p3-template'], brd='Ch.2.2', state='NEW',
          roles={'SA':1.5,'AN':1.5}, conc=2, pred=['WP-1.2a'], gate=None, value=2, risk='M'),
     dict(id='WP-2.2b', d='D2.2', bom='RTM / Domain Knowledge Hubs', name='Hub and front-door handoff boundary',
          what='Which questions belong in a specialist hub and which belong at the single entry point.',
          comp=['HUB.3','AGT.2'], pages=['mockup-5-p1-handoff'], brd='Ch.2.2', state='NEW',
          roles={'SA':1.0,'AIE':1.0}, conc=2, pred=['WP-2.2a','WP-2.3c'], gate=None, value=3, risk='M'),
     dict(id='WP-2.2c', d='D2.2', bom='RTM / Domain Knowledge Hubs', name='Hub exemplar builds',
          what='Two hubs built to the template as working exemplars; Adobe replicates the rest.',
          comp=['HUB.1'], pages=['mockup-5-p2-grounded'], brd='Ch.2.2', state='EXTEND',
          roles={'AN':2.0,'AIE':1.0}, conc=2, pred=['WP-2.2a'], gate='G5', value=3, risk='M'),
     dict(id='WP-2.2d', d='D2.2', bom='RTM / Domain Knowledge Hubs', name='Portable implementation blueprint',
          what='Domain assets, source mappings, operating instructions, retrieval config, evaluation questions and ownership metadata separated from any vendor implementation.',
          comp=['HUB.2'], pages=['mockup-5-p3-template'], brd='Ch.2.2', state='NEW',
          roles={'SA':2.0}, conc=1, pred=['WP-2.2c'], gate=None, value=3, risk='L'),
     dict(id='WP-2.2e', d='D2.2', bom='RTM / Domain Knowledge Hubs', name='Hub readiness acceptance tests',
          what='Representative questions from RTM owners, analysts, data engineers and RevOps, run against each hub.',
          comp=['HUB.1','EVA.2'], pages=['mockup-5-p2-grounded'], brd='Ch.2.2', state='NEW',
          roles={'AN':1.5,'AIE':0.5}, conc=2, pred=['WP-2.2c','WP-1.4a'], gate='G5', value=3, risk='M'),

     # ---- D2.3 M365 Copilot Single Entry Point --------------------------------
     dict(id='WP-2.3a', d='D2.3', bom='M365 Copilot Single Entry Point', name='Copilot PoC review and verdict',
          what='Endorse or critique the PoC integration pattern, RBAC enforcement, governed retrieval and cost controls.',
          comp=['AGT.1','AGT.2'], pages=['mockup-1-p1-today'], brd='Ch.2.3', state='EXISTS',
          roles={'SA':1.0,'SEC':1.0}, conc=2, pred=['WP-M2'], gate=None, value=1, risk='L'),
     dict(id='WP-2.3b', d='D2.3', bom='M365 Copilot Single Entry Point', name='Databricks MCP connectors',
          what='Managed MCP tooling connecting Copilot to the governed L2/L3 layers and the query library.',
          comp=['GW.1','CTX.3'], pages=['mockup-1-p3-trace'], brd='Ch.2.3', state='EXTEND',
          roles={'DE':2.0,'AIE':2.0}, conc=2, pred=['WP-2.3a','WP-1.3b'], gate=None, value=1, risk='H'),
     dict(id='WP-2.3c', d='D2.3', bom='M365 Copilot Single Entry Point', name='Intent-routing orchestrator',
          what='Intent taxonomy, classifier and routing layer behind one entry point.',
          comp=['AGT.3','AGT.2'], pages=['mockup-4-p1-personas','mockup-4-p6-experience'], brd='Ch.2.3', state='NEW',
          roles={'AIE':4.0}, conc=2, pred=['WP-2.3b'], gate=None, value=1, risk='H'),
     dict(id='WP-2.3d', d='D2.3', bom='M365 Copilot Single Entry Point', name='Persona-framing engine',
          what='Same governed answer, framed for the persona that asked.',
          comp=['AGT.3','ACC.2'], pages=['mockup-4-p1-personas'], brd='Ch.2.3', state='NEW',
          roles={'AIE':2.5}, conc=1, pred=['WP-2.3c'], gate=None, value=2, risk='M'),
     dict(id='WP-2.3e', d='D2.3', bom='M365 Copilot Single Entry Point', name='Identity pass-through end to end',
          what='The asking user\'s identity carried into the query so access control applies at the data, not the prompt.',
          comp=['ACC.2'], pages=['mockup-1-p3-trace'], brd='Ch.2.3', state='EXTEND',
          roles={'SEC':1.5,'DVO':0.5}, conc=2, pred=['WP-2.3b'], gate=None, value=1, risk='H'),
     dict(id='WP-2.3f', d='D2.3', bom='M365 Copilot Single Entry Point', name='Agent packaging and publishing',
          what='Copilot Studio packaging and the handoff through which Adobe publishes each release.',
          comp=['AGT.1'], pages=['mockup-1-p2-target'], brd='Ch.2.3 gate', state='EXTEND',
          roles={'DVO':1.5,'AIE':1.0}, conc=2, pred=['WP-1.3c','WP-2.3c'], gate='G3', value=1, risk='H'),
     dict(id='WP-2.3g', d='D2.3', bom='M365 Copilot Single Entry Point', name='Routing-quality measurement',
          what='Measure whether questions reach the right skill, and what happens when they do not.',
          comp=['AGT.3','EVA.1'], pages=['mockup-6-p1-trace'], brd='Ch.2.3', state='NEW',
          roles={'AIE':1.5,'AN':0.5}, conc=2, pred=['WP-2.3c','WP-1.4a'], gate=None, value=3, risk='M'),

     # ---- D2.4 Observability & Cost Control -----------------------------------
     dict(id='WP-2.4a', d='D2.4', bom='Observability & Cost Control', name='Session and tool-call tracer',
          what='Turn-by-turn session logging and tool execution tracing for every request.',
          comp=['OBS.1'], pages=['mockup-6-p1-trace'], brd='Ch.2.3', state='NEW',
          roles={'AIE':2.5,'DVO':1.0}, conc=2, pred=['WP-2.3c'], gate='G4', value=1, risk='M'),
     dict(id='WP-2.4b', d='D2.4', bom='Observability & Cost Control', name='Citation validation and hallucination detection',
          what='Check that every claim resolves to a governed source before the answer is returned.',
          comp=['OBS.1','CTX.2'], pages=['mockup-6-p1-trace'], brd='Ch.2.3', state='NEW',
          roles={'AIE':3.0}, conc=1, pred=['WP-2.4a'], gate=None, value=2, risk='H'),
     dict(id='WP-2.4c', d='D2.4', bom='Observability & Cost Control', name='Azure Sentinel integration',
          what='Agent telemetry into the enterprise SIEM in real time.',
          comp=['OBS.2'], pages=['mockup-6-p1-trace'], brd='Ch.2.3', state='NEW',
          roles={'SEC':2.0,'DVO':1.0}, conc=2, pred=['WP-2.4a'], gate=None, value=2, risk='M'),
     dict(id='WP-2.4d', d='D2.4', bom='Observability & Cost Control', name='Cost guardrail enforcer',
          what='Per-query cost ceiling, partition enforcement and the quarterly cost-per-active-user review.',
          comp=['OBS.3'], pages=['mockup-6-p2-guardrail'], brd='Ch.2.3', state='NEW',
          roles={'DVO':1.5,'AIE':1.5}, conc=2, pred=['WP-2.4a'], gate=None, value=2, risk='M'),
     dict(id='WP-2.4e', d='D2.4', bom='Observability & Cost Control', name='Cost telemetry from system tables',
          what='Databricks System Tables wired into the cost view so the guardrail measures something real.',
          comp=['OBS.5'], pages=['mockup-6-p2-guardrail'], brd='Ch.2.3', state='EXTEND',
          roles={'DE':1.5,'DVO':0.5}, conc=2, pred=['WP-M1'], gate=None, value=2, risk='L'),

     # ---- D2.5 Governance & Lifecycle Kit -------------------------------------
     dict(id='WP-2.5a', d='D2.5', bom='Governance & Lifecycle Kit', name='Skill registry',
          what='Invocation rules, version control and lifecycle state for every skill in the estate.',
          comp=['OBS.4'], pages=['mockup-6-p3-registry'], brd='Ch.2.3', state='NEW',
          roles={'DVO':1.5,'AIE':1.5}, conc=2, pred=['WP-2.3f'], gate=None, value=3, risk='M'),
     dict(id='WP-2.5b', d='D2.5', bom='Governance & Lifecycle Kit', name='Lifecycle and deprecation policy',
          what='How a skill is promoted, versioned, deprecated and removed, and who decides.',
          comp=['OBS.4'], pages=['mockup-6-p3-registry'], brd='Ch.2.3', state='NEW',
          roles={'SA':1.0,'SEC':1.0,'CO':0.3}, conc=2, pred=['WP-2.5a'], gate=None, value=4, risk='L'),
     dict(id='WP-2.5c', d='D2.5', bom='Governance & Lifecycle Kit', name='Agent consolidation roadmap',
          what='Consolidation candidates across Tron agents and the 52 dashboards, sequenced against Adobe\'s deprecation gates. Adobe decides what retires.',
          comp=['L5.1','L5.2','OBS.4'], pages=['mockup-6-p3-registry'], brd='Ch.2.3 / Ch.3 boundary', state='NEW',
          roles={'SA':1.5,'AN':1.5}, conc=2, pred=['WP-2.5a'], gate=None, value=4, risk='M'),
    ]
    for w in W:
        w['effort_pw'] = round(sum(w['roles'].values()), 2)
        w['effort_costed_pw'] = round(sum(v for k, v in w['roles'].items() if ROLES[k]['costed']), 2)
    return W


D0 = derive(PARAMS)
W = build_packages(PARAMS, D0)
L2 = D0['l2']
BUILD_TABLES, VALIDATE_TABLES = D0['build_tables'], D0['validate_tables']
CTX_TO_CURATE, EVA_PAIRS = D0['ctx_to_curate'], D0['pairs']


def pw(days):
    return round(days / PW_DAYS, 2)


# ------------------------------------------------------------------ validation
def validate(reg):
    errs, warns = [], []
    ids = {w['id'] for w in W}
    if len(ids) != len(W):
        errs.append('duplicate work-package ids')

    for w in W:
        for p in w['pred']:
            if p not in ids:
                errs.append(f"{w['id']}: unknown predecessor {p}")
        if w.get('gate') and w['gate'] not in GATES:
            errs.append(f"{w['id']}: unknown gate {w['gate']}")
        for rc in w['roles']:
            if rc not in ROLES:
                errs.append(f"{w['id']}: unknown role {rc}")
        for c in w['comp']:
            if c not in reg:
                errs.append(f"{w['id']}: unknown component {c}")
        if not w['roles']:
            errs.append(f"{w['id']}: no roles")

    # Source systems Adobe owns and we never touch. Absence from the ledger is
    # the correct outcome, not a coverage gap.
    NO_WORK_EXPECTED = {
        'L0.2': 'Chorus — Adobe source system, read only',
        'L0.3': 'Amazon Connect — Adobe source system, read only',
        'L0.4': 'Anaplan · VIPMP · A.com · Pivot — Adobe source systems, read only',
        'L1.2': 'Raw event logs — EDA-managed, upstream of our scope',
    }
    covered = {c for w in W for c in w['comp']}
    missing = [c for c in reg if c not in covered]
    unexpected = [c for c in missing if c not in NO_WORK_EXPECTED]
    if unexpected:
        errs.append('components with no work package and no exemption: ' + ', '.join(unexpected))
    validate.no_work_expected = NO_WORK_EXPECTED

    boms = {w['d'] for w in W if w['d'] != '—'}
    expected = {f'D{a}.{b}' for a in (1, 2) for b in range(1, 6)}
    if boms != expected:
        errs.append('BOM coverage gap: ' + ', '.join(sorted(expected - boms)))

    # cycle check
    seen, stack = set(), set()
    def visit(i):
        if i in stack:
            errs.append(f'dependency cycle at {i}')
            return
        if i in seen:
            return
        stack.add(i); seen.add(i)
        for p in next(w for w in W if w['id'] == i)['pred']:
            visit(p)
        stack.discard(i)
    for w in W:
        visit(w['id'])
    return errs, warns


# ------------------------------------------------------- variables registry
# One record per input that carries into a calculation, with its blast radius
# measured rather than asserted: perturb the value, re-run the same sizing code,
# and report what actually moved.

import copy


def measure(param_path, factor=1.10):
    """Push a perturbed parameter through derive() + build_packages() and diff."""
    block, key = param_path
    P2 = copy.deepcopy(PARAMS)
    val = P2[block][key]['v']
    if not isinstance(val, (int, float)):
        return None
    P2[block][key]['v'] = val * factor
    return _diff(P2)


def measure_maturity(rtm, points=10):
    """A percentage vector cannot be scaled; move one RTM by N points instead."""
    P2 = copy.deepcopy(PARAMS)
    cur = P2['l2']['maturity']['v'][rtm]
    P2['l2']['maturity']['v'][rtm] = min(cur + points, P2['l2']['target']['v'])
    d = _diff(P2)
    d['note'] = f'{rtm} improving by {points} points'
    return d


def _diff(P2):
    W2 = build_packages(P2, derive(P2))
    base = {w['id']: w['effort_pw'] for w in W}
    moved = {w['id']: round(w['effort_pw'] - base[w['id']], 2)
             for w in W2 if abs(w['effort_pw'] - base[w['id']]) > 0.001}
    return {
        'delta_total_pw': round(sum(w['effort_pw'] for w in W2)
                                - sum(w['effort_pw'] for w in W), 2),
        'work_packages': sorted(moved),
        'per_role': {r: round(v, 2) for r, v in sorted(
            ((r, sum(w2['roles'].get(r, 0) - next(w for w in W if w['id'] == w2['id'])['roles'].get(r, 0)
                     for w2 in W2)) for r in ROLES), key=lambda x: -abs(x[1])) if abs(v) > 0.001},
    }


def characterise(param_path):
    """Sample a variable across a range and classify how the answer responds.

    The functional form is fitted, not assumed: total effort is recomputed at each
    sample point through the same sizing code, then the best of five candidate
    shapes is chosen by R². Clamped inputs — a maturity that cannot exceed its
    target, a deficit that cannot go below zero — show up as asymmetry between the
    two directions rather than being asserted anywhere.
    """
    block, key = param_path
    base_val = PARAMS[block][key]['v']
    if not isinstance(base_val, (int, float)) or base_val == 0:
        return None
    factors = [0.5, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0]
    base_total = sum(w['effort_pw'] for w in W)

    pts = []
    for f in factors:
        P2 = copy.deepcopy(PARAMS)
        P2[block][key]['v'] = base_val * f
        W2 = build_packages(P2, derive(P2))
        pts.append((f, round(sum(w['effort_pw'] for w in W2), 3)))

    ys = [y for _, y in pts]
    if max(ys) - min(ys) < 0.01:
        return {'form': 'none', 'form_note': 'No effect at any sampled value.',
                'points': pts, 'elasticity_up': 0.0, 'elasticity_down': 0.0,
                'symmetric': True}

    # affected subtotal, so a linear driver reads as elasticity 1 on its own work
    aff = measure(param_path) or {'work_packages': []}
    aff_ids = set(aff['work_packages'])
    aff_base = sum(w['effort_pw'] for w in W if w['id'] in aff_ids) or 1.0

    def fit(transform):
        xs = [transform(f) for f, _ in pts]
        n = len(xs)
        mx, my = sum(xs) / n, sum(ys) / n
        sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        sxx = sum((x - mx) ** 2 for x in xs)
        if sxx == 0:
            return -1
        b = sxy / sxx
        a = my - b * mx
        ss_res = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
        ss_tot = sum((y - my) ** 2 for y in ys)
        return 1 - ss_res / ss_tot if ss_tot else -1

    cands = {'linear': lambda x: x, 'inverse': lambda x: 1 / x,
             'quadratic': lambda x: x * x, 'logarithmic': lambda x: math.log(x)}
    scores = {k: fit(v) for k, v in cands.items()}
    form = max(scores, key=scores.get)
    r2 = scores[form]

    def elastic(f_hi, f_lo):
        y_hi = dict(pts)[f_hi]
        y_lo = dict(pts)[f_lo]
        d_pct = (y_hi - y_lo) / aff_base
        return round(d_pct / (f_hi - f_lo), 3)

    up = elastic(1.25, 1.0)
    down = elastic(1.0, 0.75)
    symmetric = abs(abs(up) - abs(down)) < 0.05

    return {
        'form': form,
        'r2': round(r2, 4),
        'form_note': ('Fit is exact.' if r2 > 0.999 else
                      'Fit is close; small departures come from rounding to whole tables.'
                      if r2 > 0.98 else
                      'Fit is approximate — the response is piecewise, see the two directions.'),
        'points': pts,
        'elasticity_up': up,
        'elasticity_down': down,
        'symmetric': symmetric,
        'delta_up_25': round(dict(pts)[1.25] - base_total, 2),
        'delta_down_25': round(dict(pts)[0.75] - base_total, 2),
        'delta_double': round(dict(pts)[2.0] - base_total, 2),
        'delta_half': round(dict(pts)[0.5] - base_total, 2),
        'affected_base_pw': round(aff_base, 2),
    }


# Authored per variable: what it is, where it is consumed, and what moving it
# means in business terms. The numbers around these come from measurement; these
# sentences are the part a measurement cannot supply.
DEFS = {
 'l2.tables_total': dict(
   define='The size of the Layer 2 table population the maturity percentages are measured against.',
   used='per_rtm = tables_total × rtm_share, which sets every RTM\'s build and validate counts. Consumed by WP-1.1d/e/f/g/h.',
   up='A larger estate than the BRD\'s headline figure — more tables behind each percentage point, so closing the same gap costs more.',
   down='Either a smaller estate, or the recognition that only part of the 425 is really Layer 2. This is the single most likely correction, and it cuts the largest lane.'),
 'l2.rtm_share': dict(
   define='The fraction of the table population attributed to one RTM scope.',
   used='Multiplies tables_total to give per-RTM scope. Same consumers as tables_total.',
   up='A bigger slice per RTM. At 0.2 across five scopes the shares sum to 1.0; raising it alone implies the scopes overlap or the estate is larger.',
   down='Smaller per-RTM scope, less to build everywhere. Note this is a design position, not just an estimate — an even split is what makes the model scale as sources and destinations are added.'),
 'l2.maturity': dict(
   define='Layer 2 completeness per RTM as the BRD states it.',
   used='deficit = (target − maturity) / 100, which drives tables to build. Consumed by WP-1.1d/e/f/g.',
   up='An RTM in better shape than reported — less to build. The effect stops entirely once an RTM reaches target, which is why SMB and X-RTM show no response.',
   down='An RTM worse than reported. Channel dominates here: it starts furthest from target, so it carries the largest share of the build.'),
 'l2.target': dict(
   define='The Layer 2 readiness level every RTM must reach.',
   used='Sets the deficit for all five RTMs at once. Consumed by WP-1.1d/e/f/g.',
   up='A higher bar for every RTM at once, and the only input in the model that grows '
      'faster than the change you make to it. Two effects compound: every existing gap '
      'deepens, and RTMs already at target — SMB and X-RTM — stop being validate-only and '
      'join the build set. Raising the target by a quarter adds more than twice the effort '
      'that lowering it by a quarter removes.',
   down='Accepting less than 95%. The saving is real but smaller than the symmetric '
        'intuition suggests, and below 80% the CORP and EDU work disappears entirely — a '
        'step change rather than a smooth reduction.'),
 'l2.pd_table_build': dict(
   define='Person-days to model, build, test and hand over one Layer 2 fact or dimension table.',
   used='Multiplies the build count for Channel, CORP and EDU. Consumed by WP-1.1d/e/f.',
   up='Slower going — unfamiliar sources, weaker existing patterns, heavier review. This is the productivity assumption most likely to be wrong on the pessimistic side.',
   down='Faster going — strong templates, repeatable patterns, light sign-off. Worth testing against the first RTM before trusting it across all three.'),
 'l2.pd_table_validate': dict(
   define='Person-days to confirm one already-mature table meets the bar.',
   used='Multiplies the 170 SMB and X-RTM tables. Consumed by WP-1.1g.',
   up='Validation is deeper than a spot check. At 170 tables this is more sensitive than it looks — a quarter-day becomes eight and a half person-weeks.',
   down='Sampling rather than exhaustive validation, which is a scope decision to take with Adobe, not a productivity tweak.'),
 'l2.pipelines_per_table': dict(
   define='How many pipelines each table built or completed implies.',
   used='pipelines = tables_to_build × pipelines_per_table. Consumed by WP-1.1h.',
   up='Tables spread across more distinct feeds. Raises the pipeline lane proportionally.',
   down='Tables clustered behind shared pipelines — the more likely case if the estate is well-modelled.'),
 'l2.pd_pipeline': dict(
   define='Person-days to build or rework one pipeline.',
   used='Multiplies the derived pipeline count. Consumed by WP-1.1h.',
   up='Heavier orchestration, more source complexity.',
   down='Reuse of existing ingestion patterns.'),

 'ctx.concepts_target': dict(
   define='Concepts that must reach owner-approved, agent-ready status across all RTM scopes.',
   used='to_curate = concepts_target − concepts_seeded, divided by prep throughput. Consumed by WP-1.2e.',
   up='A broader definition of done for the context layer. It moves the answer by more '
      'than you change it — the work is the gap above the 160 already seeded, so a 10% '
      'rise in the target is a 12.5% rise in the gap. Also lengthens the Adobe review '
      'gate, which is elapsed time we do not control.',
   down='A narrower first cut — the natural lever if the review gate turns out to be the '
        'constraint rather than our preparation. The same amplification applies downward.'),
 'ctx.concepts_seeded': dict(
   define='Concepts already in the repository, from the BRD.',
   used='Subtracted from the target to give the remaining curation. Consumed by WP-1.2e.',
   up='More already done, less remaining. Moves the answer in the opposite direction to the target.',
   down='Less credit for existing work.'),
 'ctx.prep_per_week': dict(
   define='Concepts our analyst can prepare, deduplicate and route to a reviewer in a week.',
   used='Divides the remaining concept count. Consumed by WP-1.2e.',
   up='Faster preparation, less analyst time. Because it divides rather than multiplies, gains flatten — doubling it saves half of what the first improvement saved.',
   down='Slower preparation. Costs rise faster than the equivalent improvement saves, so this is worth protecting.'),
 'ctx.review_per_week': dict(
   define='Concepts one Adobe reviewer can approve per week.',
   used='Not consumed by effort. Sets the elapsed duration of gate G5 in Phase B.',
   up='The review gate clears faster. Does not change our effort by a single hour.',
   down='The gate becomes the constraint and our analyst waits. This is the variable most likely to decide whether the context lane finishes on time.'),
 'ctx.reviewers': dict(
   define='Named Adobe reviewers available in parallel, one per RTM.',
   used='Not consumed by effort. Divides the G5 gate duration in Phase B.',
   up='More parallel review capacity, shorter gate.',
   down='Fewer reviewers, longer queue. With one reviewer the gate is five times longer.'),
 'ctx.connectors': dict(
   define='Distinct ingestion connector types to build.',
   used='connectors × pw_per_connector. Consumed by WP-1.2c.',
   up='More source system types. Each is a separate build, so the response is straight-line.',
   down='Fewer types, or reuse of one connector across similar sources.'),
 'ctx.pw_per_connector': dict(
   define='Person-weeks to build one ingestion connector.',
   used='Multiplies the connector count. Consumed by WP-1.2c.',
   up='Harder integrations — bespoke auth, awkward APIs, transcript processing.',
   down='A shared connector framework paying off after the first.'),

 'eva.capabilities': dict(
   define='Business capabilities to certify — pipeline/bookings, retention, accounts, analyst ops.',
   used='Drives answer-key volume, eval rounds and the skill-RTM pair count. Consumed by WP-1.4c, WP-1.4f, WP-2.1h, WP-2.1i.',
   up='More capabilities. This one compounds: it multiplies both the answer keys and the pair count, so it moves more work packages than any other evaluation input.',
   down='A narrower first release. The most effective way to shrink the evaluation lane, and the one with the clearest business trade-off.'),
 'eva.rtms': dict(
   define='Route-to-market scopes each capability is configured and certified for.',
   used='pairs = capabilities × rtms. Consumed by WP-2.1h and WP-2.1i.',
   up='Wider rollout. Multiplies with capabilities, so four skills across five RTMs is twenty certifications, not four.',
   down='Fewer scopes in the first wave — the anti-multiplication position in the deck, applied to sequencing rather than architecture.'),
 'eva.questions_per_cap': dict(
   define='Test questions per capability behind the ≥95% accuracy bar.',
   used='Divided by the authoring rate to give analyst effort. Consumed by WP-1.4c.',
   up='A more defensible bar — more evidence per capability, and more analyst time authoring keys.',
   down='A thinner test set, which weakens the acceptance argument more than it saves effort.'),
 'eva.q_authored_per_day': dict(
   define='Answer-key items an analyst can author in a day.',
   used='Divides the total question count. Consumed by WP-1.4c.',
   up='Faster authoring, less effort, with flattening returns.',
   down='Slower authoring — the likely case where a question needs an RTM owner to adjudicate.'),
 'eva.eval_rounds': dict(
   define='Human-evaluation rounds run per capability before acceptance.',
   used='rounds × capabilities × (facilitation + rework). Consumed by WP-1.4f.',
   up='More rounds. Each one costs analyst facilitation and AI-engineer rework together, so it moves two lanes at once.',
   down='Fewer rounds, which raises the risk of failing the 5-of-8 usability criterion at the point where it is contractual.'),
 'eva.pw_per_round': dict(
   define='Person-weeks to run one evaluation round for one capability.',
   used='Multiplies rounds × capabilities. Consumed by WP-1.4f, analyst side.',
   up='Heavier facilitation — more participants, longer sessions, more synthesis.',
   down='Lighter sessions.'),
 'eva.pw_rework_round': dict(
   define='AI-engineer rework triggered by one evaluation round for one capability.',
   used='Multiplies rounds × capabilities. Consumed by WP-1.4f, AI-engineer side.',
   up='More rework per round — the direct cost of having no designer on the programme, since surface changes land here.',
   down='Surfaces that survive review largely unchanged. Optimistic until the first round has actually run.'),
 'eva.pw_config_per_pair': dict(
   define='Person-weeks to configure one skill for one RTM.',
   used='Multiplies the twenty skill-RTM pairs, split AI engineer and analyst. Consumed by WP-2.1h.',
   up='Configuration that behaves more like rebuilding — which would undermine the build-once position the whole design rests on.',
   down='Genuine configuration rather than cloning. Keeping this number small is the point of the packaged-skills architecture.'),
 'eva.pw_certify_per_pair': dict(
   define='Person-weeks to certify one skill-RTM pair against the live bar.',
   used='Multiplies the pair count. Consumed by WP-2.1i.',
   up='Certification runs that need more iteration to pass.',
   down='Clean first-pass certification.'),
 'eva.hubs': dict(
   define='Domain hubs, one per RTM.',
   used='Not consumed by effort — hub work is sized per exemplar in WP-2.2c, not per hub. Enters the Phase B schedule.',
   up='More hubs to stand up, which is Adobe\'s replication effort rather than ours.',
   down='Fewer hubs in the first wave.'),
}


def variables():
    """Every input that reaches a number, and where to change it."""
    out = []
    for block, vals in PARAMS.items():
        for key, v in vals.items():
            if key.startswith('_'):
                continue
            vid = f'{block}.{key}'
            sens = measure((block, key))
            if sens is None and isinstance(v['v'], dict):
                sens = {'vector': {r: measure_maturity(r) for r in v['v']}} \
                       if key == 'maturity' else None
            resp = characterise((block, key))
            if resp is None and key == 'maturity':
                resp = {'form': 'linear-clamped', 'r2': None,
                        'form_note': 'Straight-line in the gap to target, and flat once an '
                                     'RTM reaches it — SMB and X-RTM show no response at all.',
                        'points': [], 'symmetric': False,
                        'elasticity_up': None, 'elasticity_down': None}
            out.append({
                'definition': DEFS.get(vid, {}).get('define'),
                'used_in': DEFS.get(vid, {}).get('used'),
                'if_higher': DEFS.get(vid, {}).get('up'),
                'if_lower': DEFS.get(vid, {}).get('down'),
                'response': resp,
                'id': vid,
                'group': vals['_label'],
                'value': v['v'],
                'provenance': v['p'],
                'resolution': v['r'],
                'basis': v['d'],
                'edit_in': f"build_ledger.py · PARAMS['{block}']['{key}']['v']",
                'json_path': f'params.{block}.{key}.v',
                'phase': 'A',
                'sensitivity': sens,
            })

    # constants that are not in PARAMS but still carry into every number
    out.append({
        'id': 'const.PW_DAYS', 'group': 'Conversion constants', 'value': PW_DAYS,
        'provenance': 'RUVU', 'resolution': 'R-B1.3',
        'basis': 'Working days in one person-week. Converts person-days to person-weeks everywhere.',
        'edit_in': 'build_ledger.py · PW_DAYS', 'json_path': '_meta.person_week_days',
        'phase': 'A', 'sensitivity': {'note': 'Inverse-linear on every person-day-sized package.'}})
    for r, meta in ROLES.items():
        out.append({
            'id': f'roles.{r}.min_fte', 'group': 'Crew composition', 'value': meta['min_fte'],
            'provenance': 'RUVU' if r not in ('DE', 'AIE', 'AN') else 'ARUN',
            'resolution': 'R-D1', 'basis': f"Minimum crew allocation for {meta['name']}.",
            'edit_in': f"build_ledger.py · ROLES['{r}']['min_fte']",
            'json_path': f'roles.{r}.min_fte', 'phase': 'C',
            'sensitivity': {'note': 'Sets the C1 lane duration; does not change effort.'}})
    for g, meta in GATES.items():
        out.append({
            'id': f'gates.{g}.weeks', 'group': 'Adobe gate durations', 'value': meta['weeks'],
            'provenance': 'RUVU', 'resolution': meta['r'],
            'basis': f"{meta['name']} — elapsed weeks, owned by {meta['owner']}.",
            'edit_in': f"build_ledger.py · GATES['{g}']['weeks']",
            'json_path': f'gates.{g}.weeks', 'phase': 'B',
            'sensitivity': {'note': 'Elapsed time only — moves dates, never effort or cost.'}})
    # inputs that do not bite until later phases
    for vid, val, grp, basis, ph in [
        ('analysis.horizons', [16, 24, 34], 'Analysis thresholds',
         'Time horizons for the C2 resources-free analysis, in weeks.', 'C'),
        ('analysis.phase_envelopes', [5, 7, 9, 6], 'Analysis thresholds',
         'FTE ceiling per phase for C3 and C4.', 'C'),
        ('analysis.phase_windows', [6, 8, 8, 4], 'Analysis thresholds',
         'Weeks per phase for the C4 fixed-time analysis.', 'C'),
        ('analysis.ramp_curve', [0.5, 0.75, 1.0], 'Analysis thresholds',
         'Productivity of a person added mid-flight, by week since joining.', 'C'),
        ('analysis.coord_overhead_per_head', 0.05, 'Analysis thresholds',
         'Coordination drag added per concurrent head above six.', 'C'),
        ('cost.unit_rate_per_role_week', None, 'Cost inputs',
         'Placeholder until a rate card exists. Uniform across roles; prices, not costs.', 'D'),
    ]:
        out.append({'id': vid, 'group': grp, 'value': val, 'provenance': 'RUVU',
                    'resolution': 'R-D3' if vid.startswith('analysis') else 'R-B3.1',
                    'basis': basis, 'edit_in': 'render_doc.py · ANALYSIS' if ph == 'C'
                    else 'calculator input, in-page',
                    'json_path': f'{vid}', 'phase': ph,
                    'sensitivity': {'note': 'Not yet consumed — enters at Phase ' + ph + '.'}})
    return out


def main():
    reg_raw = json.loads((MOCKUPS / 'scenario-data.json').read_text())
    reg = {c['id']: c for c in reg_raw['component_registry']['components']}

    errs, warns = validate(reg)

    by_role = defaultdict(float)
    for w in W:
        for r, v in w['roles'].items():
            by_role[r] += v

    out = {
        '_meta': {
            'phase': 'A — combined ledger',
            'scope': 'BRD Chapters 1-2 · Deliverable 1 (BOM 1-5) and Deliverable 2 (BOM 1-5)',
            'resolutions': 'RESOLUTIONS.md',
            'person_week_days': PW_DAYS,
            'work_packages': len(W),
        },
        'params': PARAMS,
        'roles': ROLES,
        'gates': GATES,
        'derived': {
            'l2_per_rtm': L2,
            'l2_tables_to_build': round(BUILD_TABLES, 1),
            'l2_tables_to_validate': round(VALIDATE_TABLES, 1),
            'concepts_to_curate': CTX_TO_CURATE,
            'skill_rtm_pairs': EVA_PAIRS,
        },
        'variables': variables(),
        'work_packages': W,
        'totals': {
            'effort_pw': round(sum(w['effort_pw'] for w in W), 1),
            'effort_costed_pw': round(sum(w['effort_costed_pw'] for w in W), 1),
            'by_role': {k: round(v, 1) for k, v in sorted(by_role.items(), key=lambda x: -x[1])},
            'by_deliverable': {k: round(v, 1) for k, v in sorted(
                ((d, sum(w['effort_pw'] for w in W if w['d'] == d)) for d in {w['d'] for w in W}))},
        },
        'validation': {'errors': errs, 'warnings': warns,
                       'no_work_expected': validate.no_work_expected},
        'observed_load': {r: round(v / 40.0, 2) for r, v in by_role.items()},
    }
    (HERE / 'ledger.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))

    print(f"work packages      {len(W)}")
    print(f"total effort       {out['totals']['effort_pw']} person-weeks "
          f"({out['totals']['effort_costed_pw']} costed)")
    print(f"L2 tables          {round(BUILD_TABLES,1)} build · {round(VALIDATE_TABLES,1)} validate")
    print(f"concepts to curate {CTX_TO_CURATE}")
    print(f"skill-RTM pairs    {EVA_PAIRS}")
    print('\nby role:')
    for r, v in out['totals']['by_role'].items():
        tag = '' if ROLES[r]['costed'] else '  (uncosted)'
        print(f"  {r:<4} {ROLES[r]['name']:<32} {v:>6.1f} pw{tag}")
    print('\nby deliverable:')
    for d, v in out['totals']['by_deliverable'].items():
        print(f"  {d:<6} {v:>6.1f} pw")
    print(f"\nvalidation: {len(errs)} errors, {len(warns)} warnings")
    for e in errs:
        print('  ERROR  ', e)
    for w_ in warns:
        print('  warn   ', w_)


if __name__ == '__main__':
    main()
