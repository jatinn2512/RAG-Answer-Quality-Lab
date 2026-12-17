# Connecting containers with Compose service names

## Use the internal endpoint

Services on a common Compose network can resolve one another by service name. In the web container, localhost refers to that web container itself. If the database service is named db and listens on its container port 5432, the application should connect to db:5432. Publishing a port is needed for access from outside that network.

## Separate published and container ports

With a mapping of 15432:5432, a host-side SQL client can use localhost:15432. A sibling on the Compose network still uses db:5432. Service names survive container replacement while internal IP addresses may change. Reconnect and resolve the name again after an interrupted connection. Name resolution also does not imply the database is ready to accept queries.

## References

[Technical reference](https://docs.docker.com/compose/how-tos/networking/)
