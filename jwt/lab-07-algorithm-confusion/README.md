# Lab: JWT Authentication Bypass via Algorithm Confusion

**Category:** JWT Attacks
**Difficulty:** Expert
**Lab link:** [JWT authentication bypass via algorithm confusion](https://portswigger.net/web-security/jwt/algorithm-confusion/lab-jwt-authentication-bypass-via-algorithm-confusion)

## Overview

The server uses RS256 to sign JWTs and exposes its public key at `/jwks.json`. Because the JWT library accepts both RS256 and HS256, an attacker can forge a token with `alg: HS256` and sign it using the server's RSA public key PEM bytes as the HMAC secret. The server then verifies it as HS256 using the same public key bytes — and it passes.

## Key Concepts

- **Algorithm confusion (key confusion):** When a server accepts both asymmetric (RS256) and symmetric (HS256) algorithms, switching `alg` to HS256 and signing with the public key PEM tricks the server into using the same key bytes for HMAC verification.
- **Public key as HMAC secret:** The PEM-encoded RSA public key is used byte-for-byte as the HS256 HMAC secret. The server fetches its own public key (via `kid`), then uses it as the HMAC key because the attacker set `alg: HS256`.
- **Exposed public key:** `/jwks.json` leaks the RSA public key, giving the attacker everything needed to perform the confusion attack.

## Attack Flow

### Step 1 — Log in and capture JWT

Log in as `wiener:peter` and copy the `session` cookie JWT.

### Step 2 — Fetch the server's public key

```
GET /jwks.json
```

### Step 3 — Convert JWK to PEM

In Burp JWT Editor:
- **New RSA Key** → paste the JWK JSON object → **OK**
- Right-click → **Copy Public Key as PEM**

### Step 4 — Base64-encode the PEM

Burp Decoder → paste PEM → **Encode as Base64**.

### Step 5 — Create symmetric key with PEM bytes

In JWT Editor:
- **New Symmetric Key** → **Generate**
- Replace `k` value with the Base64-encoded PEM
- **OK**

### Step 6 — Forge the token in Repeater

In the JWT tab:
- Change `alg` to `HS256`
- Change `sub` to `administrator`
- **Sign** with the symmetric key created above

### Step 7 — Delete carlos

```
GET /admin/delete?username=carlos
```

with the forged JWT as the session cookie.

## Notes

- `requests.Session.cookies.set()` can mangle JWTs; use an explicit `Cookie:` header instead.
- The `kid` in the header must remain unchanged so the server looks up the RSA public key to use as the HMAC secret.

## Remediation

- Enforce a fixed algorithm server-side — never trust the `alg` header from the token.
- Reject HS256 tokens entirely if the server uses asymmetric keys.
- Use a JWT library that validates that the key type matches the algorithm.
