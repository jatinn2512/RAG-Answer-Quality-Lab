# Transporting bearer access tokens

## Protect possession of the token

A bearer token authorizes its holder without separate proof of possession. Send it in the Authorization header over TLS. Avoid placing a token in the URL because URLs can appear in access logs, browser history, or copied links. Redact authorization headers in request logging so routine diagnostics do not retain reusable credentials.

## Choose a response for the caller

A client calling the orders API with an expired bearer token can receive a 401 response with a Bearer challenge indicating invalid_token. When the token is valid but lacks the required scope, a 403 response with insufficient_scope distinguishes the authorization failure. Requesting another token with the same limited permissions will leave that failure unchanged.

## References

[Technical reference](https://www.rfc-editor.org/rfc/rfc6750.html)
