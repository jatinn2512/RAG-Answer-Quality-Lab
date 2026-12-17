# Paging through a changing collection

## Seek from the last record

Offset pagination can skip or repeat entries when rows ahead of the offset are inserted or deleted between requests. For a newest-first list use a stable ordering by (created_at, id) and encode both fields from the last returned row in a cursor. The unique id resolves ties across a page boundary.

## Request the next page

For descending order, query `WHERE (created_at, id) < (:time, :id)` with the same ORDER BY and a bounded LIMIT. Require non-null cursor fields and keep filters consistent between pages. A cursor avoids counting preceding rows, but an update to an item's ordering field can still move it between pages. Use immutable ordering fields when possible.

## References

[Technical reference](https://www.postgresql.org/docs/current/queries-limit.html)
