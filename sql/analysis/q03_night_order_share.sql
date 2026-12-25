SELECT
    COUNT(*) AS total_orders,

    SUM(
        CASE
            WHEN EXTRACT(HOUR FROM created_at_ist) < 4
            THEN 1
            ELSE 0
        END
    ) AS night_orders,

    SUM(
        CASE
            WHEN EXTRACT(HOUR FROM created_at_ist) >= 4
            THEN 1
            ELSE 0
        END
    ) AS day_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN EXTRACT(HOUR FROM created_at_ist) < 4
                THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_order_share_pct

FROM delivered_orders
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00';
