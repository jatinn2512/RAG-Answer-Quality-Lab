# Ordering columns in a composite B-tree

## Match the search pattern

A typical event query fixes one tenant and asks for a time range. A B-tree on (tenant_id, occurred_at) can narrow the search to that tenant, then traverse its ordered timestamps. A query that filters only by time has a different access pattern because time values from different tenants occupy different parts of the index.

## Check the cost of an index

For a tenant's latest events, the same index can be scanned backward within that tenant. Use EXPLAIN with representative values to check the actual plan choice. An index consumes storage and its entries must be maintained as rows change. A separate time-only index is justified by measured cross-tenant queries and the added write cost.

## References

[Technical reference](https://www.postgresql.org/docs/current/indexes-multicolumn.html)
