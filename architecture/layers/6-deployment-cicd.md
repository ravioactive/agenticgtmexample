# Stage 6 (partial) — Code organization & deployment CI/CD for the Assembler

Status: DRAFT for review · Owner: Arun · Date: 2026-06-21
Decisions ratified this round (ADR-0012): runtime = **Python**; delivery = **Ruvu-central pipeline →
deploys cross-account into the customer's AWS VPC**; repos = **polyrepo + per-tenant config**; CI/CD =
**GitHub Actions + ArgoCD**. Scope here is the Assembler/spine; full topology + DR is the rest of Stage 6.

This concretizes pages 10/12 of the HTML companion. Reference stack, every concrete pick is still an ADR.

---

## 1. Code organization (polyrepo)

Three repo roles, versioned independently so **config ships without rebuilding the binary**:

```
ruvu-context           # CONTRACTS + DEFAULT CONFIG = source of truth (this repo)
  architecture/contracts/      JSON Schemas (the wire contracts)
  config-examples/             default catalogs (recipe lib, metrics, thresholds, JTBD, signals)
  eval/lint_config_bundle.py   + eval/golden/<recipe>/     (release-gate inputs)
  decisions/ layers/ concepts/
  → published artifact: a versioned, signed "context-bundle" (schemas + default config + lint)

ruvu-spine             # RUNTIME (Python), built & validated AGAINST ruvu-context
  ruvu_spine/contracts/        Pydantic v2 models GENERATED from the JSON Schemas
                               (datamodel-code-generator; CI fails on drift)
  ruvu_spine/assembler/        binder.py · planner.py · weights.py · packer.py ·
                               provenance.py · episode_hook.py · pipeline.py   (in-process modules)
  ruvu_spine/{intent,resolve,govern,orchestrate}/    sibling stage modules
  ruvu_spine/mcp/  (FastMCP, 8 tools)    ruvu_spine/api/  (REST adapter)
  ruvu_spine/config/           loader: fetch versioned bundle → run the SAME lint → build catalogs
                               → atomic hot-reload on config-version bump
  tests/  eval/(golden runner)  deploy/(Helm chart + ArgoCD Application + Dockerfile)

tenant-config-<customer>   # PER-TENANT override bundle (one repo per customer), GitOps source
  catalog/ (recipe overrides) metrics/ thresholds/ jtbd/ signals/ policy/(OPA) connectors/
  env/{dev,staging,prod}/    per-env values
```

The assembler is **one deployable**; the six constituents are modules (a library), unit-tested as pure
functions. Contracts + config are the source of truth; the runtime is generated/validated against them
and the lint blocks drift.

**Versioning.** Semver on the context-bundle, on each recipe and metric descriptor (already in their
schemas), and on the runtime image. Contract changes follow a compat policy: additive = minor (agents
unaffected); breaking = major + a deprecation window, since consuming agents validate against
`context-package.schema.json`.

---

## 2. CI (GitHub Actions)

**`ruvu-context` PR workflow** (gates merge):
1. JSON-Schema validity (all contracts).
2. `lint_config_bundle.py` — extends resolution, field id/alias resolution, budget invariant,
   cross-ref integrity, tenant-override locked-field enforcement.
3. Per-recipe golden-set eval where sets exist (provenance coverage = 100%, correct recipe bound,
   required elements present, metric resolved+disambiguated, within budget).
4. Publish a signed **context-bundle** artifact (cosign) on merge to main.

**`ruvu-spine` PR workflow** (gates merge):
1. Contract-codegen drift check (regenerate Pydantic from the pinned context-bundle; fail if diff).
2. Unit tests (the six modules) + integration tests against ephemeral deps (Postgres+pgvector, Redis,
   an OPA container, a Bedrock mock).
3. Build container, SBOM + SAST + dependency scan, push to **Ruvu ECR**, sign (cosign).
4. Golden eval against a staging spine (LLM-judge via Bedrock).

**`tenant-config-<customer>` PR workflow:** runs the same lint with the tenant override layered over the
pinned default bundle; the per-recipe gate runs on any recipe the tenant overrides.

---

## 3. CD (ArgoCD, GitOps) + cross-account delivery

Delivery model (ADR-0012): **Ruvu-central builds and publishes; ArgoCD deploys into the customer's AWS
account.** Two independently-promotable streams, both GitOps:

- **Runtime image stream.** Ruvu ECR image is replicated/pulled cross-account into the customer's ECR via
  a cross-account pull policy; ArgoCD (running in the customer account) syncs the `ruvu-spine` Helm release
  per env. Rolling deploy; HPA.
- **Config stream.** The `tenant-config-<customer>` repo is the GitOps source; a config-version bump
  triggers the spine's `config/` loader to **validate-then-hot-reload** the catalogs (no pod restart),
  so a recipe/threshold change ships in minutes without a binary deploy.

Promotion path **dev → staging → prod**, all inside the customer's account/VPC. Cross-account trust is a
scoped deploy/ECR-pull role assumed by Ruvu's pipeline (or, if you prefer the hybrid later, the customer's
ArgoCD pulls signed artifacts and Ruvu never holds a role).

```
ruvu-context ──(GHA: lint+golden, sign)──▶ context-bundle (ECR/registry)
ruvu-spine   ──(GHA: test+build+scan+sign)─▶ image (Ruvu ECR) ──cross-account──▶ customer ECR
tenant-config ─(GHA: lint w/ override)──────────────────────────────────────┐
                                                                             ▼
                                          ArgoCD (customer account) ─sync─▶ EKS dev→staging→prod
                                            • image stream (rolling)
                                            • config stream (hot-reload)
```

---

## 4. Release gates & rollback

- **Gates (in order):** lint (always) → per-recipe golden gate (a recipe version goes live only when its
  golden set passes; an ungraded recipe stays dark via catalog-disable/flag) → provenance coverage 100%
  → drift monitors green → prod canary.
- **Rollback per artifact:** image tag, context-bundle version, recipe version, weight-delta version,
  agent prompt version, each independently revertible (Git revert of the GitOps pointer; ArgoCD rolls
  back). A promoted weight-delta that degrades answer-to-action/outcome on the holdout auto-alarms and
  reverts (ADR-0003).

---

## 5. Secrets, identity, network

- Secrets in **AWS Secrets Manager**; encryption **KMS** (CMEK option). No secrets in images or config.
- **IRSA** gives each pod least-privilege IAM; the runtime holds **no source credentials** (OAuth token
  exchange → row-level security).
- **PrivateLink / VPC endpoints** for AWS services, the warehouse (Snowflake), and source SaaS; private
  subnets; controlled egress; multi-AZ Aurora + EKS nodes.

---

## 6. Environments & eval data

Dev/staging/prod live in the customer account. Golden sets are **prod-seeded** (the strongest eval signal)
but must pass a **PII/consent scrub** before crossing into the dataset (B2C, harness §1/C4.4) — the scrub
is a CI step in the `ruvu-context` golden pipeline.

---

## 7. Open / next (rest of Stage 6)

- Full runtime topology + DR/RTO-RPO targets and load/latency SLO validation.
- Connector/adapter packaging and deploy (read + sync adapters, Stage 2/3F).
- The onboarding golden-path (Stage 5): minimum config to stand up a new tenant, and whether the customer
  self-serves config changes vs Ruvu-run.
- Decision: image distribution = cross-account ECR replication vs a customer-pull hybrid (recorded as a
  follow-up to ADR-0012 if the trust posture tightens).
