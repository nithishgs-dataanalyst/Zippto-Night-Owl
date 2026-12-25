WITH customer_night_orders AS (

    SELECT
        customer_id,
        COUNT(*) AS night_orders

    FROM delivered_orders

    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
      AND EXTRACT(HOUR FROM created_at_ist) < 4

    GROUP BY customer_id
)

SELECT
    COUNT(*) AS total_night_customers,

    SUM(
        CASE WHEN night_orders >= 2
        THEN 1 ELSE 0 END
    ) AS repeat_night_customers,

    ROUND(
        100.0 * SUM(
            CASE WHEN night_orders >= 2
            THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS night_repeat_rate_pct

FROM customer_night_orders;