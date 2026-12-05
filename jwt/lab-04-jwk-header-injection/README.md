# Lab: JWT Authentication Bypass via JWK Header Injection

**Category:** JWT Attacks
**Difficulty:** Practitioner
**Lab link:** [JWT authentication bypass via jwk header injection](https://portswigger.net/web-security/jwt/lab-jwt-authentication-bypass-via-jwk-header-injection)

## Overview

The server uses whatever public key is embedded in the JWT's `jwk` header parameter to verify the signature, without checking that the key belongs to a trusted set. An attacker generates their own RSA key pair, embeds the public key in the token header as a `jwk` object, signs the token with their private key, and the server verifies and accepts it.

## Key Concepts

- **JWK (JSON Web Key):** A JSON representation of a cryptographic key. The JWT spec allows an optional `jwk` header parameter to carry the public key used for verification.
- **Attacker-supplied key trust:** A flawed server fetches the key from the token header itself rather than from a trusted static JWKS — effectively letting the attacker supply their own verification key.
- **Self-signed attack:** Generate RSA key pair → embed public key as `jwk` in header → sign with private key → server verifies with the embedded public key → signature valid.

## Attack Flow

### Step 1 — Log in as wiener and capture the JWT

Log in with `wiener:peter`. Copy the `session` cookie JWT.

### Step 2 — Generate an attacker RSA key pair

```python
from cryptography.hazmat.primitives.asymmetric import rsa
private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
```

### Step 3 — Build the forged token

Modify the payload: `"sub": "administrator"`. Add to the header:

```json
{
  "alg": "RS256",
  "jwk": {
    "kty": "RSA",
    "n": "<base64url(modulus)>",
    "e": "AQAB",
    "kid": "attacker-key"
  }
}
```

Sign with the attacker's private key.

### Step 4 — Use the forged token

Replace the `session` cookie. Navigate to `/admin` and delete carlos.

## Remediation

- Never use the `jwk` header parameter to load the verification key dynamically.
- Maintain a server-side trusted JWKS and verify signatures only against keys in that set.
- Validate the `kid` against a known allowlist of trusted key identifiers.
