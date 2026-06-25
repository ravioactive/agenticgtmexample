# ADR-0012 — Runtime language and delivery model

Status: Accepted · Date: 2026-06-21 · Deciders: Arun (review)
Related: `layers/6-deployment-cicd.md`, `layers/0-foundations.md`, ADR-0001 (reference stack)

## Context

The runtime language was assumed (Python) but never ratified, and the single-tenant-in-customer-VPC
posture (ADR-0001) left the CI/CD operating model open: who builds, who deploys, where artifacts live,
and how config ships relative to the binary. These shape the repo layout and pipeline.

## Decision

1. **Runtime language: Python.** The spine and the Assembler are Python (FastAPI service, Pydantic v2
   models generated from the JSON-Schema contracts, FastMCP for the MCP surface, tiktoken/NumPy/Splink
   in the pipeline). Matches the ML/eval surface and the agent tooling. Contracts and config remain
   language-agnostic, so a future re-implementation is not precluded.
2. **Delivery model: Ruvu-central build, cross-account deploy into the customer VPC.** Ruvu's pipeline
   builds, tests, signs, and publishes artifacts; ArgoCD deploys them into the customer's AWS account
   (single-tenant). A scoped cross-account role (or signed-artifact pull) bridges the boundary. A
   customer-deploys hybrid is the documented fallback if the trust posture tightens.
3. **Repos: polyrepo.** `ruvu-context` (contracts + default config = source of truth), `ruvu-spine`
   (runtime), and one `tenant-config-<customer>` per customer. Config ships independently of the binary.
4. **CI/CD tooling: GitHub Actions + ArgoCD.** GHA for build/test/lint/eval and signed-artifact publish;
   ArgoCD for GitOps deploy into EKS, with two independently-promotable streams (runtime image; config
   hot-reload).

## Consequences

- The Assembler is one deployable; the six constituents are in-process modules. The lint and per-recipe
  golden gate are CI gates; config changes hot-reload without a binary deploy.
- Cross-account delivery needs a scoped IAM role / ECR replication and signed images (cosign); recorded
  as the security surface to review in the rest of Stage 6.
- Per-tenant config in its own repo enables the GTM Context Engineer to ship recipe/metric/threshold
  changes on their own cadence, gated by the same lint + golden sets.
- Everything stays portable: contracts/config don't change across clouds; only the bindings do (the
  meta-defense). AWS + this toolchain is the reference realization, not a lock-in.
