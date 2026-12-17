# Reading row estimates in a query plan

## Compare estimates with observations

EXPLAIN displays the optimizer's estimated plan. EXPLAIN ANALYZE executes the statement and adds measured row counts and timings. Compare estimated and actual rows at the earliest node where they diverge. An underestimated join input can make repeated inner scans much more expensive than the planner expected.

## Investigate a recent data load

Suppose a table grew from a few hundred rows to a million during an import. Run ANALYZE to refresh column statistics, then inspect the plan again with production-like filters. Estimated costs use planner units and cannot be read as milliseconds. Use care with EXPLAIN ANALYZE on a write statement because it performs the write.

## References

[Technical reference](https://www.postgresql.org/docs/current/using-explain.html)
