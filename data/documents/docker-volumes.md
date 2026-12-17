# Managing database data outside a container

## Choose the persistence boundary

A container's writable layer is tied to that container. Replacing a database container can discard files kept only in that layer. Mount a named volume at the database's actual data directory so a replacement can attach the same data. Check the directory used by the specific image and version before mounting it.

## Test a restore separately

A volume lets data survive a normal container replacement. It cannot recover a table someone dropped or a failed storage device by itself. Use a database-consistent backup and rehearse restoring to a separate location. Removing a volume explicitly can remove the only durable copy, even when the service definition still contains the same volume name.

## References

[Technical reference](https://docs.docker.com/engine/storage/volumes/)
