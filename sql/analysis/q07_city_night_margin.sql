WITH night_orders AS (

    SELECT
        d.order_id,
        d.city,
        d.store_id,
        CAST(d.created_at_ist AS DATE) AS order_date,

        0.22 * (d.gmv - d.discount) + d.delivery_fee
            AS net_revenue,

        c.rider_cost_per_order AS rider_cost

    FROM delivered_orders d

    JOIN cost_rider_by_hour c
        ON EXTRACT(HOUR FROM d.created_at_ist) = c.hour

    WHERE d.created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
      AND EXTRACT(HOUR FROM d.created_at_ist) < 4
),

city_order_totals AS (

    SELECT
        city,
        COUNT(*) AS night_orders,
        SUM(net_revenue) AS net_revenue,
        SUM(rider_cost) AS rider_cost,
        COUNT(*) * 7.0 AS packaging_cost

    FROM night_orders
    GROUP BY city
),

date_bounds AS (

    SELECT
        DATE '2026-09-28' AS start_date,
        DATE '2026-11-22' AS end_date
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

city_store_cost AS (

    SELECT
        s.city,
        COUNT(*) AS store_nights,
        COUNT(*) * 2300.0 AS night_store_cost

    FROM calendar
    CROSS JOIN stores s

    WHERE s.night_enabled = TRUE

    GROUP BY s.city
)

SELECT
    o.city,
    o.night_orders,

    ROUND(o.net_revenue, 2) AS net_revenue,
    ROUND(o.rider_cost, 2) AS rider_cost,
    ROUND(o.packaging_cost, 2) AS packaging_cost,

    c.store_nights,

    ROUND(c.night_store_cost, 2) AS night_store_cost,

    ROUND(
        o.net_revenue
        - o.rider_cost
        - o.packaging_cost
        - c.night_store_cost,
        2
    ) AS total_contribution_margin,

    ROUND(
        (
            o.net_revenue
            - o.rider_cost
            - o.packaging_cost
            - c.night_store_cost
        ) / o.night_orders,
        2
    ) AS contribution_margin_per_order

FROM city_order_totals o

JOIN city_store_cost c
    ON o.city = c.city

ORDER BY contribution_margin_per_order ASC;