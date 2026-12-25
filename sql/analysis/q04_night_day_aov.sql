SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_at_ist) < 4
        THEN 'Night'
        ELSE 'Day'
    END AS period,

    COUNT(*) AS total_orders,

    ROUND(SUM(gmv), 2) AS total_gmv,

    ROUND(AVG(gmv), 2) AS average_order_value

FROM delivered_orders

WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'

GROUP BY period

ORDER BY
    CASE WHEN period = 'Night' THEN 1 ELSE 2 END;