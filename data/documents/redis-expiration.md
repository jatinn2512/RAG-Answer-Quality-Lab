# Expiry and memory eviction in Redis

## Two reasons a key disappears

A TTL sets a time limit on a key's logical lifetime. Eviction responds to memory pressure when Redis reaches its configured maxmemory limit. An evictable cache key can disappear before its TTL runs out. A noeviction configuration can reject memory-growing writes when memory is full, even if some keys will expire later.

## Keep a cache miss recoverable

A worker caching a thumbnail lookup for an hour must still be able to recreate it after five minutes. Track evicted_keys and expired_keys separately when investigating early misses. A rise in evictions under load points to memory capacity or policy. Changing the TTL alone may do little if large new entries keep displacing older ones.

## References

[Technical reference](https://redis.io/docs/latest/develop/reference/eviction/)
