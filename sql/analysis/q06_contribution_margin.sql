-- Q6: Contribution margin per order, Night vs Day
-- Official cost-sheet assumptions:
-- Gross margin = 22%
-- Packaging = Rs. 7 per order
-- Night store cost = Rs. 2,300 per enabled store per night

WITH order_economics AS (

    SELECT
        d.order_id,

        CASE
            WHEN EXTRACT(HOUR FROM d.created_at_ist) < 4
            THEN 'Night'
            ELSE 'Day'
        END AS period,

        0.22 * (d.gmv - d.discount) + d.delivery_fee
            AS net_revenue,

        c.rider_cost_per_order AS rider_cost,

        7.0 AS packaging_cost

    FROM delivered_orders d

    JOIN cost_rider_by_hour c
        ON EXTRACT(HOUR FROM d.created_at_ist) = c.hour

    WHERE d.created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
),

period_totals AS (

    SELECT
        period,
        COUNT(*) AS total_orders,
        SUM(net_revenue) AS total_net_revenue,
        SUM(rider_cost) AS total_rider_cost,
        SUM(packaging_cost) AS total_packaging_cost

    FROM order_economics
    GROUP BY period
),

date_bounds AS (

    SELECT
        DATE '2026-09-28' AS start_date,
        MAX(CAST(created_at_ist AS DATE)) AS end_date

    FROM delivered_orders

    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
),

calendar AS (

    SELECT CAST(gs AS DATE) AS night_date

    FROM date_bounds,

    generate_series(
        start_date,
        end_date,
        INTERVAL 1 DAY
    ) AS dates(gs)
),

night_store_cost AS (

    SELECT
        COUNT(*) AS total_store_nights,
        COUNT(*) * 2300.0 AS total_night_store_cost

    FROM calendar

    CROSS JOIN stores

    WHERE stores.night_enabled = TRUE
)

SELECT
    p.period,

    p.total_orders,

    ROUND(p.total_net_revenue, 2) AS net_revenue,

    ROUND(p.total_rider_cost, 2) AS rider_cost,

    ROUND(p.total_packaging_cost, 2) AS packaging_cost,

    CASE
        WHEN p.period = 'Night'
        THEN n.total_store_nights
        ELSE 0
    END AS store_nights_charged,

    ROUND(
        CASE
            WHEN p.period = 'Night'
            THEN n.total_night_store_cost
            ELSE 0
        END,
        2
    ) AS night_store_cost,

    ROUND(
        p.total_net_revenue
        - p.total_rider_cost
        - p.total_packaging_cost
        - CASE
            WHEN p.period = 'Night'
            THEN n.total_night_store_cost
            ELSE 0
          END,
        2
    ) AS total_contribution_margin,

    ROUND(
        (
            p.total_net_revenue
            - p.total_rider_cost
            - p.total_packaging_cost
            - CASE
                WHEN p.period = 'Night'
                THEN n.total_night_store_cost
                ELSE 0
              END
        ) / p.total_orders,
        2
    ) AS contribution_margin_per_order

FROM period_totals p

CROSS JOIN night_store_cost n

ORDER BY
    CASE WHEN p.period = 'Night' THEN 1 ELSE 2 END;