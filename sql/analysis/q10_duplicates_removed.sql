SELECT
    (SELECT COUNT(*) FROM canonical_orders) AS canonical_rows,
    (SELECT COUNT(*) FROM delivered_orders)
      + (SELECT COUNT(*) FROM refunds)
      + (SELECT COUNT(*) FROM cancelled_orders) AS cleaned_status_rows;