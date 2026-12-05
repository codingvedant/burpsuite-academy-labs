# Lab: JWT Authentication Bypass via Unverified Signature

**Category:** JWT Attacks
**Difficulty:** Apprentice
**Lab link:** [JWT authentication bypass via unverified signature](https://portswigger.net/web-security/jwt/lab-jwt-authentication-bypass-via-unverified-signature)

## Overview

The server decodes the JWT and uses its payload claims without ever verifying the signature. An attacker can modify the payload to change the `sub` claim to `administrator` and append any string as the signature — the server accepts the token regardless.

## Key Concepts

- **JWT structure:** `base64url(header).base64url(payload).signature` — three dot-separated parts.
- **Unverified signature:** If the server never calls a verify function, the signature field is decorative. Any value (or garbage) is accepted.
- **Claim modification:** The `sub` claim identifies the user. Changing it from `wiener` to `administrator` escalates privileges without needing a valid signature.
- **No algorithm enforcement:** The server trusts whatever claims are in the payload without cryptographic proof.

## Attack Flow

### Step 1 — Log in as wiener and capture the session JWT

Log in with `wiener:peter`. Copy the `session` cookie — it is a JWT.

### Step 2 — Decode and modify the payload

Decode the base64url payload. Change `"sub": "wiener"` to `"sub": "administrator"`. Re-encode.

### Step 3 — Forge the token with a junk signature

Reconstruct the token: `<original_header>.<modified_payload>.junk`

The server never checks the signature, so any value works.

### Step 4 — Use the forged token

Replace the `session` cookie with the forged token. Navigate to `/admin` and delete carlos.

## Remediation

- Always verify the JWT signature on every request before trusting any claim.
- Use a well-tested JWT library that makes signature verification mandatory, not optional.
- Reject tokens where verification is skipped or the signature field is missing.
