# Reserving inventory with row locks

## Protect the read and update

A reservation transaction can read the stock row with SELECT FOR UPDATE, check the remaining count, then decrement it and commit. Another writer of the same row must wait for the lock. Keep the transaction short because performing a slow network call while holding the lock delays other reservations.

## Agree on a lock order

A transfer that updates two bins can deadlock with a transfer moving stock the other way. Acquire both row locks in ascending bin ID order in every transfer path. Consistent ordering removes this particular cycle. PostgreSQL can still abort transactions for deadlocks involving other resources, so callers should handle a deadlock failure at the transaction boundary.

## References

[Technical reference](https://www.postgresql.org/docs/current/explicit-locking.html)
