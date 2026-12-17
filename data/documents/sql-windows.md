# Ranking records within each group

## Preserve the detail rows

A window function can compare records in the same partition while retaining each input row. For example, row_number over a partition of readings by device can assign a position to every reading. A GROUP BY aggregate instead emits one row per group, losing the individual detail unless it is joined back.

## Latest reading per device

Compute `row_number() OVER (PARTITION BY device_id ORDER BY sampled_at DESC, id DESC)` as pos in a subquery, then filter pos = 1 in the outer query. The id breaks ties when two readings have the same timestamp. Without an ordering that resolves ties, the winning row may vary. Add a final ORDER BY when the presentation order of the resulting devices matters.

## References

[Technical reference](https://www.postgresql.org/docs/current/tutorial-window.html)
