# Ordering an Express middleware stack

## Registration order controls dispatch

Express visits matching middleware in registration order. A handler can end the response or call next to continue. If it does neither, the request can remain open. Mount the JSON body parser before routes that read req.body. A route that already sent its response should return so later code cannot accidentally send a second one.

## Attach an identifier early

Register a request ID middleware near the start of the stack, add the ID to the response headers, then call next. A route and a downstream error logger can now refer to the same request. Put a final missing-route handler after the routers. Putting it first would consume requests that a router could have handled.

## References

[Technical reference](https://expressjs.com/en/guide/using-middleware.html)
