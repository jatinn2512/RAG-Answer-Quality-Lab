# Coalescing cache refreshes

## Handle a hot key expiring

When a popular entry expires, many requests may observe the same miss and start identical database reads. Coalesce concurrent refreshes for that key so one caller computes the new value and others wait briefly or use an acceptable stale value. Randomizing TTLs spreads expirations across different keys, but cannot by itself coordinate readers of one hot key.

## Use a bounded refresh lease

A cross-process refresh lease can use SET with NX and a short expiry plus a unique owner token. Release the lease only if the stored token still belongs to the caller, using an atomic comparison and delete. A stalled owner may outlive its lease, so duplicate refreshes remain possible. Treat the lease as load control for cache fills.

## References

[Technical reference](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/)
