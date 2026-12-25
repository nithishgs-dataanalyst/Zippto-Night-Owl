WITH delivered AS (
    SELECT order_id, gmv
    FROM delivered_orders
    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
),

linked_refunds AS (
    SELECT
        d.order_id,
        SUM(r.gmv) AS refund_gmv
    FROM delivered d
    INNER JOIN refunds r
        ON d.order_id = r.original_order_id
    GROUP BY d.order_id
)

SELECT
    COUNT(*) AS delivered_orders,
    ROUND(SUM(d.gmv), 2) AS total_delivered_gmv,
    COUNT(r.order_id) AS orders_with_refunds,
    ROUND(SUM(COALESCE(r.refund_gmv, 0)), 2) AS total_refund_gmv,
    ROUND(
        SUM(d.gmv) + SUM(COALESCE(r.refund_gmv, 0)),
        2
    ) AS total_net_gmv
FROM delivered d
LEFT JOIN linked_refunds r
    ON d.order_id = r.order_id;
    