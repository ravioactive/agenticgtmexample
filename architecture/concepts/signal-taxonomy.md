# SMB GTM Signal Taxonomy (source of truth)

Status: v0.1 · Owner: GTM Context Engineer · Date: 2026-06-21
Machine-readable SoT: `../config-examples/signal-taxonomy.yaml`. This doc is the narrative SoT and the
place collapses/splits are reasoned and recorded.

## Why this exists

Recipes (`signal_types`) and the ingestion/sync layer need a shared, named vocabulary of GTM signals.
Without it, "signal-based GTM" (Pocus/Common Room/Koala in the research) is just a slogan: recipes
cannot reliably request the right triggers, and freshness rules have nothing to attach to. The
taxonomy is the contract between *what enters the spine* (Stage 2 ingestion) and *what a recipe asks
for* (Stage 3E assembly).

## Design principle: simple now, splittable later

Per direction: keep it clear and simple. Where the boundary between two signal kinds is not yet decided,
**collapse them into one type** and record the collapse (`collapsed_from` + `note` in the YAML) so we
can split later without reworking recipes. A recipe that asks for a collapsed type keeps working when we
split it, because provenance on each signal still records the finer source.

## The seven types

| id | What it is | Volatility | Default freshness floor | Lifecycle events |
| --- | --- | --- | --- | --- |
| `product_usage` | first-party in-product behavior: activation events, feature use, depth, spikes/drops | volatile | 6h | activate, convert, adopt, expand |
| `lifecycle_state` | position in the subscription: trial start/end, plan/tier, renewal window, payment state | volatile | 12h | convert, onboard, renew, winback |
| `engagement` | touch-level engagement across channels (email, in-app, docs, events) | batch | 7d | acquire, activate, adopt |
| `account_graph_change` | structural changes: new user on a domain, seat change, champion/owner role change | volatile | 12h | expand, renew, convert |
| `intent` | buying-interest signals, first- and third-party | batch | 3d | acquire, expand |
| `risk` | churn-risk signals: escalations, sentiment drop, payment failure, usage decline | volatile | 12h | renew, winback, adopt |
| `advocacy` | positive expansion/referral signals: NPS promoter, invites, referrals, reviews | batch | 7d | referral, expand |

## Collapses recorded (so we can split intentionally)

1. **`engagement`** collapses `email_engagement` + `inapp_engagement` + `content_engagement`. Reason: no
   recipe yet weights channels differently. Split trigger: a recipe needs channel-level weighting.
2. **`intent`** collapses `first_party_intent` (site/pricing visits) + `third_party_intent` (e.g.
   6sense/Bombora). Reason: the precedence between first- and third-party intent is not yet decided.
   Provenance still distinguishes the source per signal. Split trigger: we set a precedence rule, or a
   recipe needs to weight first-party over third-party.

## Boundaries (what this taxonomy is not, yet)

- It does not define signal *scoring* or *thresholds* (that is the Metrics Catalog + benchmark
  thresholds). It only names and classifies.
- It does not define ingestion connectors (Stage 2) or storage placement beyond a hint (`primary_layer`).
- It is not a fixed list: it is config-as-code, versioned, owned by the GTM Context Engineer.

## How it is consumed

- **Recipes** declare `signal_types` they expect; the Element Planner uses this to scope retrieval and to
  set per-type freshness floors.
- **Ingestion/sync (Stage 2)** classifies incoming events to a type, which sets default volatility and
  freshness handling (volatile types stream on the volatile edge; batch types ride the schedule).
