# Snapshots and retries in PostgreSQL

## Observe a consistent view

At Read Committed, each ordinary SELECT sees a snapshot as of the start of that statement. Two SELECTs in one transaction can see different committed values. Repeatable Read keeps a single snapshot from the first non-transaction-control statement, so a report can read several tables from a consistent view.

## Retry a rejected transaction

At Serializable isolation, PostgreSQL may reject a transaction whose dependencies would prevent a serial ordering. On SQLSTATE 40001 restart the whole transaction, including reads that informed its decisions. Retrying only the last write can reuse a decision made from an obsolete snapshot. Keep external side effects out of the retry loop or give them a separate idempotent delivery mechanism.

## References

[Technical reference](https://www.postgresql.org/docs/current/transaction-iso.html)
