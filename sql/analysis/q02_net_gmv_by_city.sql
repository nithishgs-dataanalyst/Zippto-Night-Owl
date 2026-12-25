WITH delivered AS (
    SELECT
        order_id,
        city,
        gmv
    FROM delivered_orders
    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
),

refund_totals AS (
    SELECT
        d.order_id,
        SUM(r.gmv) AS refund_gmv
    FROM delivered d
    INNER JOIN refunds r
        ON d.order_id = r.original_order_id
    GROUP BY d.order_id
),

city_totals AS (
    SELECT
        d.city,
        SUM(d.gmv) AS delivered_gmv,
        SUM(COALESCE(r.refund_gmv, 0)) AS refund_gmv,
        SUM(d.gmv) + SUM(COALESCE(r.refund_gmv, 0)) AS net_gmv
    FROM delivered d
    LEFT JOIN refund_totals r
        ON d.order_id = r.order_id
    GROUP BY d.city
)

SELECT
    RANK() OVER (ORDER BY net_gmv DESC) AS city_rank,
    city,
    ROUND(delivered_gmv, 2) AS delivered_gmv,
    ROUND(refund_gmv, 2) AS refund_gmv,
    ROUND(net_gmv, 2) AS net_gmv
FROM city_totals
ORDER BY net_gmv DESC;