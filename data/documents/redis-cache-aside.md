# Reading a catalog through a cache

## Read through the application

In cache-aside the application checks Redis for a product first. On a miss it reads the authoritative database, stores the result with a time to live, then returns it. Pick a lifetime that reflects how long a stale catalog entry is acceptable. A cache outage can send many concurrent misses to the database, so size the fallback path deliberately.

## Invalidate after a write

Commit the catalog update before deleting the cached product key. Deleting first lets a reader refill the cache from the old committed record while the writer is still working. Even deletion after commit leaves a race with an already-running reader. A bounded lifetime limits how long a late stale refill can survive.

## References

[Technical reference](https://redis.io/docs/latest/develop/use-cases/cache-aside/)
