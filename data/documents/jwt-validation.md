# Checking a JWT at a resource server

## Verify the intended use

A resource server should select an allowed signing algorithm from its own configuration and verify the signature with trusted key material. Check the issuer and intended audience against configured values. Enforce the application's required expiration and time claims. Decoding a JWT payload merely reveals the claims and gives no assurance about who issued them.

## One issuer, two services

Suppose the same issuer creates tokens for a catalog and a billing API. A correctly signed catalog token still has the wrong audience for billing. Reject it at the billing service. After token validation, check the permission for the requested operation and resource. A valid identity alone does not authorize access to every customer's invoice.

## References

[Technical reference](https://www.rfc-editor.org/rfc/rfc8725.html)
