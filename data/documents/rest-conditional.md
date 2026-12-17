# Conditional writes with entity tags

## Detect a stale edit

Return a strong ETag identifying a resource version when a client reads it. The client sends that tag in If-Match when updating. Compare the tag with the current version and apply the update atomically. If another client changed the version in the meantime, the precondition fails and the server can return HTTP 412.

## Resolve an editing conflict

Two editors load revision 8 of a product description. The first update creates revision 9. The second editor's request with the revision 8 tag must not overwrite it. Fetch the latest representation and let the editor reconcile changes before another submission. Comparing versions in one query and writing unconditionally later would reintroduce a race.

## References

[Technical reference](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1)
