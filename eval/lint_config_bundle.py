#!/usr/bin/env python3
"""
Config-bundle lint for the Context Assembler (red-team F1/F3/F4 + cross-ref integrity).

Validates the example config-as-code bundle against the contracts AND enforces rules
JSON Schema cannot express:
  - F1: every semantic_metrics `fields` entry resolves to an active Metric Descriptor by id OR alias (case-insensitive)
  - F3: `extends` recipes resolve (deep-merge) into a valid full recipe
  - F4: budget invariant on the RESOLVED recipe: sum(pinned+required sub_budgets) + headroom <= token_budget
  - cross-refs: recipe.jtbd_ref -> JTBD catalog; recipe.signal_types -> taxonomy;
    metric.threshold_ref <-> thresholds; threshold.metric_id -> metrics; jtbd outcomes/value_moment -> metrics/signals/taxonomy
  - binding targets exist (example gaps reported as warnings, not failures)

Exit non-zero on any FAIL. Run: python3 eval/lint_config_bundle.py
"""
import json, sys, copy
from pathlib import Path
import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1] / "architecture"
C = ROOT / "contracts"
X = ROOT / "config-examples"

def jload(p): return json.loads(Path(p).read_text())
def yload(p): return yaml.safe_load(Path(p).read_text())

fails, warns = [], []
def fail(m): fails.append(m)
def warn(m): warns.append(m)

# ---- load schemas + configs --------------------------------------------------
recipe_s = jload(C/"assembly-recipe.schema.json")
metric_s = jload(C/"metric-descriptor.schema.json")
thr_s    = jload(C/"benchmark-thresholds.schema.json")
jtbd_s   = jload(C/"jtbd-catalog.schema.json")
cat_s    = jload(C/"gtm-workflow-catalog.schema.json")
pkg_s    = jload(C/"context-package.schema.json")
core_schemas = {n: jload(C/f"{n}.schema.json") for n in
                ["request-context","canonical-id","provenance-tag","audit-record","mutation-envelope","policy-decision"]}
for n,s in ([("assembly-recipe",recipe_s),("metric-descriptor",metric_s),("benchmark-thresholds",thr_s),
            ("jtbd-catalog",jtbd_s),("gtm-workflow-catalog",cat_s),("context-package",pkg_s)]
            + list(core_schemas.items())):
    try: Draft202012Validator.check_schema(s)
    except Exception as e: fail(f"schema invalid: {n}: {e}")

# registry so cross-file $ref (catalog -> assembly-recipe) resolves offline
_all_schemas = [recipe_s, metric_s, thr_s, jtbd_s, cat_s, pkg_s] + list(core_schemas.values())
registry = Registry().with_resources([(s["$id"], Resource.from_contents(s)) for s in _all_schemas if s.get("$id")])

lib  = yload(X/"smb-recipe-library.yaml")
mc   = yload(X/"metrics-catalog-example.yaml")
thr  = yload(X/"benchmark-thresholds-example.yaml")
jt   = yload(X/"jtbd-catalog.yaml")
tax  = yload(X/"signal-taxonomy.yaml")

# ---- raw schema validation ---------------------------------------------------
rv = Draft202012Validator(recipe_s)
for r in lib["recipes"]:
    for e in rv.iter_errors(r): fail(f"recipe {r.get('recipe_id')} schema: {e.message} @ {list(e.path)}")
for name,(schema,doc) in {"metrics":(metric_s,mc),"thresholds":(thr_s,thr),"jtbd":(jtbd_s,jt)}.items():
    for e in Draft202012Validator(schema).iter_errors(doc): fail(f"{name} schema: {e.message} @ {list(e.path)}")

# ---- indices -----------------------------------------------------------------
metrics = {m["metric_id"]: m for m in mc["metrics"]}
# id-or-alias resolution, case-insensitive (F1)
alias_idx = {}
for m in mc["metrics"]:
    alias_idx[m["metric_id"].lower()] = m["metric_id"]
    for a in m.get("aliases", []): alias_idx[a.lower()] = m["metric_id"]
def resolve_metric(token):
    return alias_idx.get(str(token).lower())

sig_ids  = {s["id"] for s in tax["signal_types"]}
jtbd_ids = {j["jtbd_id"] for j in jt["jobs"]}
thr_ids  = {t["threshold_id"] for t in thr["thresholds"]}
recipes_by_id = {r["recipe_id"]: r for r in lib["recipes"]}

# ---- F3: resolve extends -----------------------------------------------------
def resolve_recipe(rid, seen=None):
    seen = seen or set()
    if rid in seen: fail(f"extends cycle at {rid}"); return {}
    r = recipes_by_id[rid]
    if "extends" not in r:
        return copy.deepcopy(r)
    parent_id = r["extends"]
    if parent_id not in recipes_by_id:
        fail(f"{rid} extends unknown parent {parent_id}"); return copy.deepcopy(r)
    base = resolve_recipe(parent_id, seen | {rid})
    merged = copy.deepcopy(base)
    # scalars / blocks override
    for k in ["recipe_id","version","lifecycle_event","deliverable","motion","grain","jtbd_ref",
              "pack","required_floor","learning","output_schema_ref"]:
        if k in r: merged[k] = copy.deepcopy(r[k])
    # signal_types union
    merged["signal_types"] = sorted(set(base.get("signal_types",[])) | set(r.get("signal_types",[])))
    # elements merge
    elems = {e["id"]: copy.deepcopy(e) for e in base.get("elements",[])}
    for oid in r.get("omit_elements", []): elems.pop(oid, None)
    for ov in r.get("element_overrides", []):
        oid = ov["id"]
        if ov.get("disposition") == "omit": elems.pop(oid, None); continue
        if oid in elems: elems[oid].update({k:v for k,v in ov.items()})
        else: elems[oid] = copy.deepcopy(ov)
    merged["elements"] = list(elems.values())
    merged.pop("extends", None); merged.pop("element_overrides", None); merged.pop("omit_elements", None)
    return merged

resolved = {}
for rid in recipes_by_id:
    resolved[rid] = resolve_recipe(rid)

# resolved recipes must be schema-valid as full recipes (no extends)
for rid, r in resolved.items():
    rr = copy.deepcopy(r)
    for e in rv.iter_errors(rr):
        # a resolved recipe should have full elements/pack/required_floor
        fail(f"RESOLVED {rid} invalid: {e.message} @ {list(e.path)}")

# ---- F1 + F4 on resolved recipes --------------------------------------------
for rid, r in resolved.items():
    # F1 field resolution (semantic_metrics only)
    for el in r.get("elements", []):
        if el["id"] == "semantic_metrics":
            for f in el.get("fields", []):
                if resolve_metric(f) is None:
                    fail(f"{rid}: semantic_metrics field '{f}' does not resolve to a Metric Descriptor (id/alias)")
    # F4 budget invariant
    pack = r.get("pack", {})
    tb = pack.get("token_budget", 0); hr = pack.get("headroom_tokens", 0)
    must = sum(e.get("sub_budget_tokens",0) for e in r.get("elements",[]) if e.get("disposition") in ("pinned","required"))
    if must + hr > tb:
        fail(f"{rid}: budget invariant violated: pinned+required {must} + headroom {hr} = {must+hr} > token_budget {tb}")

# ---- cross-references --------------------------------------------------------
for rid, r in resolved.items():
    j = r.get("jtbd_ref")
    if j and j not in jtbd_ids: fail(f"{rid}: jtbd_ref '{j}' not in JTBD catalog")
    for s in r.get("signal_types", []):
        if s not in sig_ids: fail(f"{rid}: signal_type '{s}' not in taxonomy")

for m in mc["metrics"]:
    tr = m.get("threshold_ref")
    if tr and tr not in thr_ids: fail(f"metric {m['metric_id']}: threshold_ref '{tr}' not in thresholds")
for t in thr["thresholds"]:
    if t["metric_id"] not in metrics: fail(f"threshold {t['threshold_id']}: metric_id '{t['metric_id']}' not a descriptor")
    if t["source"]=="external_benchmark" and not t.get("source_note"): fail(f"threshold {t['threshold_id']}: external_benchmark needs source_note")

for j in jt["jobs"]:
    for o in j["desired_outcomes"]:
        if o.get("metric_id") and o["metric_id"] not in metrics: fail(f"jtbd {j['jtbd_id']}: outcome metric '{o['metric_id']}' missing")
    vm = j.get("value_moment",{})
    if vm.get("activation_event_ref") and vm["activation_event_ref"] not in metrics: fail(f"jtbd {j['jtbd_id']}: activation_event_ref missing")
    for s in vm.get("signal_types",[]):
        if s not in sig_ids: fail(f"jtbd {j['jtbd_id']}: value_moment signal '{s}' not in taxonomy")

# family integrity
for f in mc.get("families",[]):
    for mem in f["members"]:
        if mem not in metrics: fail(f"family {f['family_id']}: member '{mem}' missing")
    if f["default_member"] not in metrics: fail(f"family {f['family_id']}: default_member missing")

# default catalog validates against the workflow-catalog schema
for e in Draft202012Validator(cat_s, registry=registry).iter_errors(lib):
    fail(f"default catalog schema: {e.message} @ {list(e.path)}")

# F11/ADR-0010: tenant-override catalog resolution + locked-field enforcement
override_path = X/"tenant-override-catalog.example.yaml"
if override_path.exists():
    ov = yload(override_path)
    for e in Draft202012Validator(cat_s, registry=registry).iter_errors(ov):
        fail(f"tenant-override catalog schema: {e.message} @ {list(e.path)}")
    if ov.get("tier") != "tenant_override": fail("tenant-override example: tier must be tenant_override")
    if not ov.get("extends_catalog"): fail("tenant-override example: extends_catalog required")
    locked = set((lib.get("inheritance",{}) or {}).get("locked_fields", []))
    for r in ov.get("recipes", []):
        if "required_floor" in locked and "required_floor" in r:
            fail(f"tenant override {r.get('recipe_id')}: sets locked field 'required_floor' (ADR-0010)")
        if "elements.freshness_fail_closed" in locked:
            for el in (r.get("elements",[]) + r.get("element_overrides",[])):
                if "freshness_fail_closed" in el:
                    fail(f"tenant override {r.get('recipe_id')}: sets locked field elements.freshness_fail_closed (ADR-0010)")
    print(f"tenant-override '{ov['catalog_id']}' resolves over '{ov.get('extends_catalog')}'; locked-field check ok")

# binding targets (warn on example gaps)
for ev,d in lib["binding"]["map"].items():
    for k,target in d.items():
        if target not in recipes_by_id: warn(f"binding {ev}.{k} -> '{target}' not authored in example library")
if lib["binding"]["fallback_recipe"] not in recipes_by_id: fail("fallback_recipe not authored")

# ---- report ------------------------------------------------------------------
print(f"recipes: {len(recipes_by_id)} ({sum('extends' in r for r in lib['recipes'])} via extends) · "
      f"metrics: {len(metrics)} · jtbd: {len(jtbd_ids)} · signals: {len(sig_ids)} · thresholds: {len(thr_ids)}")
for w in warns: print("WARN:", w)
if fails:
    print(f"\nFAIL ({len(fails)}):"); [print("  -", f) for f in fails]; sys.exit(1)
print("\nPASS: all schemas valid, extends resolves, fields/refs resolve, budget invariant holds.")
