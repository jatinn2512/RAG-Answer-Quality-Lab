# Choosing a FastAPI handler for blocking I/O

## Keep the event loop available

An async route runs on the event loop. When it awaits a network operation from an asynchronous client, other requests can make progress. Calling a synchronous client directly inside that route occupies the loop until the call returns. Adding the async keyword to the route does not change the client's behavior.

## A route with a synchronous dependency

Suppose a warehouse SDK exposes only `lookup_bin(code)` and may wait on a remote server. A straightforward route can use ordinary `def` and call the SDK there. FastAPI dispatches synchronous path operations to a worker thread. Bound concurrent calls if the SDK or the upstream service has a small connection limit. A large CPU-bound calculation has a different bottleneck and can be moved to a separate worker process.

## References

[Technical reference](https://fastapi.tiangolo.com/async/)
