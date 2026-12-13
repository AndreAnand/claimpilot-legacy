# Warehouse (`marts` schema)

Built by `sql/warehouse.sql` when the seed job runs against Postgres. The copilot reads it through the `copilot_readonly` role, which has `SELECT` on `marts` only.

| View | Grain | Purpose |
|---|---|---|
| `marts.fct_claims` | 1 row per claim | Legacy claims translated to English column names |
| `marts.int_amount_p90` | 1 row per loss type | 90th percentile of estimated amount |
| `marts.int_fraud_signals` | 1 row per claim | Four flags plus `fraud_score` (0–100), the score handlers already trust |
| `marts.repair_benchmarks` | loss type × city | p25 / median / p75 of paid amounts on closed claims, average labour rate |

## Fraud score (fictional, documented weights)

| Signal | Rule | Points |
|---|---|---|
| Early claim | loss < 30 days after policy start | 30 |
| Frequent claims | ≥ 2 other claims on the policy in the prior 12 months | 25 |
| Late reporting | reported > 30 days after loss | 20 |
| High amount | estimated amount > p90 for the loss type | 25 |

Procedure PRO-SIN-AUTO-004 §4: score ≥ 50 → anti-fraud unit before any other action.
