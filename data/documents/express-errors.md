# Propagating Express errors to one handler

## Route failures

In Express 5 a rejected promise returned by a route handler enters the error middleware chain. For a callback-style operation, pass its error to next explicitly. Keep the error handler after the routes and declare all four parameters: err, req, res, next. Express uses this signature to distinguish error middleware.

## A partially written response

An export endpoint might have written a CSV header before its file read fails. When res.headersSent is true, delegate with next(err) so Express can finish error handling for the open connection. Sending a second status and JSON body at that point would produce an invalid response. For errors before headers go out, send a stable client message and log internal details on the server.

## References

[Technical reference](https://expressjs.com/en/guide/error-handling.html)
