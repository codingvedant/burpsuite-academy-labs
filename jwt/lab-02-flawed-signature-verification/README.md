# Lab: JWT Authentication Bypass via Flawed Signature Verification

**Category:** JWT Attacks
**Difficulty:** Apprentice
**Lab link:** [JWT authentication bypass via flawed signature verification](https://portswigger.net/web-security/jwt/lab-jwt-authentication-bypass-via-flawed-signature-verification)

## Overview

The server accepts the `alg: none` algorithm, which the JWT spec defines as "unsecured JWT" — no signature required. By setting the algorithm to `none` and stripping the signature, an attacker can forge any payload and the server will accept it without any cryptographic check.

## Key Concepts

- **`alg: none`:** A valid JWT algorithm value meaning the token is explicitly unsigned. Legitimate servers must reject it, but many libraries accept it by default.
- **Stripped signature:** With `alg: none`, the signature part is omitted (or empty). The token format becomes `header.payload.` (trailing dot, empty signature).
- **Algorithm confusion:** The server uses whatever algorithm is declared in the header rather than enforcing a fixed expected algorithm.

## Attack Flow

### Step 1 — Log in as wiener and capture the session JWT

Log in with `wiener:peter`. Copy the `session` cookie JWT.

### Step 2 — Modify the header and payload

Decode the header. Change `"alg"` to `"none"`. Decode the payload, change `"sub"` to `"administrator"`. Re-encode both.

### Step 3 — Strip the signature

Construct: `<modified_header>.<modified_payload>.` (trailing dot, no signature bytes).

### Step 4 — Use the forged token

Replace the `session` cookie. Navigate to `/admin` and delete carlos.

## Remediation

- Explicitly reject `alg: none` on the server side regardless of what the token header declares.
- Enforce a fixed allowlist of accepted algorithms — never derive the algorithm from the token header.
- Use libraries with secure defaults that do not support `alg: none` without explicit opt-in.
