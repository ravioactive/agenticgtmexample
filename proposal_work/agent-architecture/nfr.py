#!/usr/bin/env python3
"""Non-functional requirements, SLAs and capacity. ADOBE = stated in the BRD or the
proposal deck. RUVU = estimated here and offered for challenge."""
import json, pathlib

SLA = [
 ('Accuracy','>= 95% of answers correct against an owner-approved answer key','ADOBE',
  'BRD live-bar criteria','Evaluation harness, per capability per route'),
 ('Latency','< 8 seconds at the 95th percentile, question to answer','ADOBE',
  'BRD live-bar criteria','Session tracer, measured end to end'),
 ('Usability','>= 5 of 8 non-technical users succeed unassisted','ADOBE',
  'BRD live-bar criteria','Facilitated panel, two rounds per capability'),
 ('Access control','Zero access-control violations','ADOBE',
  'BRD live-bar criteria','Automated boundary suite over the full test set'),
 ('Cost','A per-query cost ceiling, with quarterly cost-per-active-user review','ADOBE',
  'Proposal, chapter 2.3 guardrails','Platform system tables, metered per query'),
 ('Data capture','Nothing logged until AI Council and Privacy decide how','ADOBE',
  'Proposal, what you ruled out','Retention switch, off by default'),
 ('Availability','99.5% monthly for the governed access surface','RUVU',
  'Estimated — matches a business-hours analytics tool, not a customer-facing service',
  'Synthetic probe against the tool surface'),
 ('Freshness','Context concepts re-validated on a 90-day cycle; staleness flagged at 60 days','RUVU',
  'Estimated — definitions drift about quarterly in a GTM estate','Freshness tracker in the repository'),
 ('Citation resolution','100% of figures carry a resolvable source, query id and freshness stamp','RUVU',
  'Estimated — a stricter internal bar than accuracy, because it is cheap to enforce',
  'Citation validation, on every answer'),
 ('Routing precision','>= 90% of questions reach the correct skill without clarification','RUVU',
  'Estimated — below the accuracy bar because a clarifying question is an acceptable outcome',
  'Routing-quality measurement'),
 ('Answer refusal','A withheld or unanswerable result is stated explicitly, never silently omitted','RUVU',
  'Estimated — the difference between an agent told not to mention something and one never given it',
  'Refusal behaviour tests in the harness'),
 ('Recovery','Any published release can be rolled back to the previous version within one hour','RUVU',
  'Estimated — registry holds version state, so rollback is a registry operation',
  'Skill registry and lifecycle policy'),
]

CAPACITY = [
 ('Data','Conformed tables in scope','425 core production tables','ADOBE'),
 ('Data','Layer 2 tables to build','72 across CORP, EDU and Channel','RUVU'),
 ('Data','Layer 2 tables to validate','170 across SMB and X-RTM','RUVU'),
 ('Data','Data dictionary terms','28,000','ADOBE'),
 ('Data','KPI lineage entries','1,100','ADOBE'),
 ('Data','Approved queries in the library','200+','ADOBE'),
 ('Data','Context concepts, seeded then target','160 today, 800 agent-ready','ADOBE / RUVU'),
 ('Data','Existing reporting surfaces assessed','52 dashboards','ADOBE'),
 ('Data','Existing knowledge projects to consolidate','12 Claude Projects','ADOBE'),
 ('Compute','Query execution','Serverless SQL Warehouse; the only step measured in seconds','ADOBE'),
 ('Compute','Observed request profile','6.40s total, of which 4.71s is SQL and the rest milliseconds','ADOBE'),
 ('Compute','Peak concurrent requests','10 concurrent at rollout across five routes','RUVU'),
 ('Compute','Steady request volume','about 1,200 questions per working day at full rollout','RUVU'),
 ('Network','Trace volume','about 20 MB per day of spans; roughly 7 GB per year retained','RUVU'),
 ('Network','SIEM ingestion','Real-time stream to Azure Sentinel, security-relevant events only','ADOBE'),
 ('Network','Result payloads','Result sets only — withheld rows never enter the payload','ADOBE'),
 ('Reliability','Users at full rollout','about 400 across five routes to market','RUVU'),
 ('Reliability','Test questions per capability','100, versioned','RUVU'),
 ('Reliability','Skill and route pairs to certify','20 — four capabilities across five routes','RUVU'),
 ('Reliability','Review throughput','25 concepts per reviewer per week, five named reviewers','RUVU'),
]

# where each NFR is enforced, for the annotated HLD
NFR_AT = [
 ('Front door','Usability >= 5 of 8 unassisted','ADOBE'),
 ('Intent router','Routing precision >= 90%','RUVU'),
 ('Governed access surface','Zero access violations · identity bound per request','ADOBE'),
 ('SQL warehouse','P95 < 8s end to end · 4.71s observed here','ADOBE'),
 ('Context repository','Freshness 90-day revalidation · 60-day staleness flag','RUVU'),
 ('Capability skills','Accuracy >= 95% against approved key','ADOBE'),
 ('Artifact surfaces','100% of figures carry a resolvable source','RUVU'),
 ('Observability','Cost ceiling per query · retention off until approved','ADOBE'),
 ('Registry','Rollback within one hour','RUVU'),
]
pathlib.Path('nfr.json').write_text(json.dumps(
 {'sla':SLA,'capacity':CAPACITY,'nfr_at':NFR_AT}, ensure_ascii=False, indent=1))
print('SLAs %d (adobe %d, ruvu %d) | capacity rows %d | annotated positions %d'
      % (len(SLA), sum(1 for x in SLA if x[2]=="ADOBE"), sum(1 for x in SLA if x[2]=="RUVU"),
         len(CAPACITY), len(NFR_AT)))
