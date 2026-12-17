# Resolving insert conflicts in PostgreSQL

## Use the unique key

When importing measurements, enforce a unique constraint on (sensor_id, sample_time). Use INSERT with ON CONFLICT on those columns to pick the action for an existing measurement. A SELECT followed by an unconditional INSERT leaves a race between the two statements when parallel importers see the same missing sample.

## Choose what to preserve

If the earliest accepted reading is authoritative, use DO NOTHING. If a newer import should correct the reading, use `DO UPDATE SET value = EXCLUDED.value`. EXCLUDED identifies the proposed input row. Decide separately how to handle an older file replayed after a correction, for example with a version comparison on the update. A unique key establishes identity but does not encode which reading is newer.

## References

[Technical reference](https://www.postgresql.org/docs/current/sql-insert.html)
