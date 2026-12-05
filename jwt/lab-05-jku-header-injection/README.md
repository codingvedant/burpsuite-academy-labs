# Lab: JWT Authentication Bypass via JKU Header Injection

**Category:** JWT Attacks
**Difficulty:** Practitioner
**Lab link:** [JWT authentication bypass via jku header injection](https://portswigger.net/web-security/jwt/lab-jwt-authentication-bypass-via-jku-header-injection)

## Overview

The server fetches the JWKS (JSON Web Key Set) from the URL specified in the JWT's `jku` header parameter without validating that the URL belongs to a trusted domain. An attacker hosts their own JWKS on the exploit server, points `jku` to it, and signs the token with their private key — the server fetches the attacker-controlled JWKS and uses it to verify the signature.

## Key Concepts

- **JKU (JWK Set URL):** An optional JWT header parameter pointing to a URL where the server fetches the JWKS for signature verification.
- **SSRF-like key fetch:** The server makes an outbound HTTP request to the attacker-controlled URL to retrieve the public key, then uses that key to verify the token.
- **Attacker-hosted JWKS:** Generate an RSA key pair, host `{"keys": [<public_jwk>]}` at `/jwks.json` on the exploit server, set `jku` to that URL.
- **`kid` matching:** The `kid` in the token header must match a key in the JWKS by its `kid` field.

## Attack Flow

### Step 1 — Log in as wiener and capture the JWT

Log in with `wiener:peter`. Copy the `session` cookie JWT.

### Step 2 — Generate an attacker RSA key pair and build JWKS

```python
from cryptography.hazmat.primitives.asymmetric import rsa
private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
jwk = {"kty": "RSA", "kid": "attacker-key", "n": "...", "e": "AQAB"}
jwks = {"keys": [jwk]}
```

### Step 3 — Host the JWKS on the exploit server

Upload `{"keys": [<jwk>]}` as `/jwks.json` on the PortSwigger exploit server.

### Step 4 — Forge the JWT

Modify the payload: `"sub": "administrator"`. Set in the header:

```json
{
  "alg": "RS256",
  "kid": "attacker-key",
  "jku": "https://<exploit-server>/jwks.json"
}
```

Sign with the attacker's private key.

### Step 5 — Use the forged token

Replace the `session` cookie. Navigate to `/admin` and delete carlos.

## Remediation

- Never fetch verification keys from a URL supplied in the token itself.
- Maintain a static trusted JWKS on the server and validate `kid` against it.
- If JWKS URLs must be used, enforce a strict allowlist of trusted domains.
