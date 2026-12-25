WITH delivered AS (

    SELECT
        order_id,
        gmv,

        CASE
            WHEN EXTRACT(HOUR FROM created_at_ist) < 4
            THEN 'Night'
            ELSE 'Day'
        END AS period

    FROM delivered_orders

    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
),

refund_totals AS (

    SELECT
        original_order_id,
        SUM(gmv) AS refund_gmv

    FROM refunds

    GROUP BY original_order_id
)

SELECT
    d.period,

    COUNT(*) AS delivered_orders,

    ROUND(SUM(d.gmv), 2) AS delivered_gmv,

    ROUND(
        SUM(ABS(COALESCE(r.refund_gmv, 0))),
        2
    ) AS refunded_gmv,

    ROUND(
        100.0 * SUM(ABS(COALESCE(r.refund_gmv, 0)))
        / SUM(d.gmv),
        2
    ) AS refund_rate_pct

FROM delivered d

LEFT JOIN refund_totals r
    ON d.order_id = r.original_order_id

GROUP BY d.period

ORDER BY
    CASE WHEN d.period = 'Night' THEN 1 ELSE 2 END;