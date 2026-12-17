# Handling retries for a creation request

## Ambiguous delivery

A timeout may occur after the server has created a shipment but before the client sees the response. Retrying an ordinary POST can create a second shipment. In this API design, the client supplies a stable idempotency key for the logical operation and reuses it on retries. Scope each key to the caller and operation.

## Record the outcome

Store the key, a fingerprint of the accepted payload, and the created resource ID together with the shipment in one transaction. A unique constraint arbitrates simultaneous submissions. On a matching replay return the recorded outcome. Reject a reused key with a different payload. Document the retention window because a client replaying after expiry can trigger a fresh creation.

## References

[Technical reference](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2)
