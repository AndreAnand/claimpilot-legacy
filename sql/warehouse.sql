-- Atlas data warehouse (simulated). Postgres only.
-- The "marts" schema is what analytics and the copilot are allowed to read.
-- Column names are English: the BI team already translated the legacy schema.

CREATE SCHEMA IF NOT EXISTS marts;

CREATE OR REPLACE VIEW marts.fct_claims AS
SELECT
    s.num_sinistre        AS claim_id,
    s.num_police          AS policy_id,
    s.date_survenance     AS loss_date,
    s.date_declaration    AS reported_date,
    s.type_sinistre       AS loss_type,
    s.montant_estime_eur  AS estimated_amount_eur,
    s.montant_regle_eur   AS paid_amount_eur,
    s.statut              AS status,
    s.garage_id           AS garage_id
FROM public.sinistres s;

-- Type-level 90th percentile of estimated amounts (outlier detection).
CREATE OR REPLACE VIEW marts.int_amount_p90 AS
SELECT loss_type,
       percentile_cont(0.9) WITHIN GROUP (ORDER BY estimated_amount_eur) AS p90_amount_eur
FROM marts.fct_claims
GROUP BY loss_type;

-- Fraud signals: the SAME score the handlers already see in the BI dashboard.
-- Weights are fictional but deliberate and documented (see docs/warehouse.md).
CREATE OR REPLACE VIEW marts.int_fraud_signals AS
WITH base AS (
    SELECT c.claim_id, c.policy_id, c.loss_date, c.reported_date, c.loss_type,
           c.estimated_amount_eur,
           (c.loss_date - p.date_effet)          AS days_since_policy_start,
           (c.reported_date - c.loss_date)       AS reporting_delay_days,
           (SELECT count(*) FROM marts.fct_claims o
             WHERE o.policy_id = c.policy_id
               AND o.claim_id <> c.claim_id
               AND o.loss_date BETWEEN c.loss_date - 365 AND c.loss_date) AS prior_claims_12m,
           (c.estimated_amount_eur / NULLIF(a.p90_amount_eur, 0))        AS amount_vs_p90
    FROM marts.fct_claims c
    JOIN public.polices p ON p.num_police = c.policy_id
    JOIN marts.int_amount_p90 a ON a.loss_type = c.loss_type
)
SELECT base.*,
       (days_since_policy_start < 30)  AS flag_early_claim,
       (prior_claims_12m >= 2)         AS flag_frequent_claims,
       (reporting_delay_days > 30)     AS flag_late_reporting,
       (amount_vs_p90 > 1.0)           AS flag_high_amount,
       LEAST(100,
             30 * (days_since_policy_start < 30)::int
           + 25 * (prior_claims_12m >= 2)::int
           + 20 * (reporting_delay_days > 30)::int
           + 25 * (amount_vs_p90 > 1.0)::int) AS fraud_score
FROM base;

-- Repair cost benchmarks from closed claims, by loss type and garage city.
CREATE OR REPLACE VIEW marts.repair_benchmarks AS
SELECT c.loss_type,
       g.ville                                                         AS city,
       count(*)                                                        AS n_closed_claims,
       round(percentile_cont(0.25) WITHIN GROUP (ORDER BY c.paid_amount_eur)::numeric, 0) AS p25_paid_eur,
       round(percentile_cont(0.50) WITHIN GROUP (ORDER BY c.paid_amount_eur)::numeric, 0) AS median_paid_eur,
       round(percentile_cont(0.75) WITHIN GROUP (ORDER BY c.paid_amount_eur)::numeric, 0) AS p75_paid_eur,
       round(avg(g.taux_horaire_eur)::numeric, 0)                      AS avg_labour_rate_eur
FROM marts.fct_claims c
JOIN public.garages g ON g.garage_id = c.garage_id
WHERE c.status = 'CLOS' AND c.paid_amount_eur IS NOT NULL
GROUP BY c.loss_type, g.ville;
