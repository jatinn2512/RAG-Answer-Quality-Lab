# Storing password verifiers

## Use a dedicated password hash

Store a salted, configurable password hash such as Argon2id. A unique random salt lets two users with the same password have different stored verifiers. The work and memory settings make each guess more expensive. Use the library's verification operation against the stored encoding, which ordinarily includes the algorithm, salt, and cost parameters.

## Raise the cost gradually

Benchmark verification under realistic login concurrency before raising the cost. On a successful login with an older encoding, the server briefly has the submitted password and can rehash it with the current parameters. Accounts that never return need a separate migration or reset policy. Keep the plaintext password out of logs and durable storage.

## References

[Technical reference](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
