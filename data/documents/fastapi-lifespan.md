# Sharing resources with FastAPI lifespan

## Open and close once per process

Use an async context manager as the application's lifespan handler. Create a connection pool before yield and close it in a finally block after yield. Routes can access the initialized pool through application state or a dependency. This arrangement reuses connections across requests and gives shutdown a defined cleanup step.

## Size a pool across workers

Each server worker runs its own lifespan. Four workers that each open a pool of ten connections may collectively use forty connections. Compare that total with the database limit and reserve room for migrations and maintenance. In a test that exercises startup, enter TestClient as a context manager so startup and shutdown surround the request.

## References

[Technical reference](https://fastapi.tiangolo.com/advanced/events/)
