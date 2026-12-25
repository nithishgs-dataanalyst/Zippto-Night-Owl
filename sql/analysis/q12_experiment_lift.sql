WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM delivered_orders
    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
      AND EXTRACT(HOUR FROM created_at_ist) < 4
    GROUP BY customer_id
),
customer_experiment AS (
    SELECT
        e.customer_id,
        e.experiment_group,
        COALESCE(n.night_orders, 0) AS night_orders
    FROM experiment_assignment e
    LEFT JOIN customer_night_orders n
        ON e.customer_id = n.customer_id
),
group_results AS (
    SELECT
        experiment_group,
        COUNT(*) AS assigned_users,
        SUM(night_orders) AS total_night_orders,
        AVG(night_orders) AS avg_night_orders
    FROM customer_experiment
    GROUP BY experiment_group
)
SELECT
    experiment_group,
    assigned_users,
    total_night_orders,
    ROUND(avg_night_orders, 4) AS night_orders_per_user,
    ROUND(
        100.0 * (
            MAX(CASE WHEN experiment_group = 'free_delivery'
                THEN avg_night_orders END) OVER ()
            -
            MAX(CASE WHEN experiment_group = 'control'
                THEN avg_night_orders END) OVER ()
        )
        /
        NULLIF(
            MAX(CASE WHEN experiment_group = 'control'
                THEN avg_night_orders END) OVER (),
            0
        ),
        2
    ) AS free_delivery_lift_pct
FROM group_results
ORDER BY experiment_group;