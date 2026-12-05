# Lab: Exploiting NoSQL Operator Injection to Bypass Authentication

**Category:** NoSQL Injection
**Difficulty:** Apprentice
**Lab link:** [Exploiting NoSQL operator injection to bypass authentication](https://portswigger.net/web-security/nosql-injection/lab-nosql-injection-bypass-authentication)

## Overview

The login endpoint accepts JSON and passes the credentials directly to a MongoDB query without sanitisation. By injecting MongoDB query operators into the JSON body, the authentication check can be bypassed — logging in without knowing the password.

## Key Concepts

- **MongoDB operator injection:** MongoDB query operators (`$ne`, `$gt`, `$regex`, `$where`) can be injected when user input is used directly as a query object. Instead of a plain string, the attacker passes an object containing an operator.
- **`$ne` (not equal):** `{"password": {"$ne": ""}}` matches any user whose password is not an empty string — i.e., every real user.
- **`$regex`:** `{"username": {"$regex": "admin.*"}}` matches any username starting with "admin", avoiding the need to know the exact username.
- **Multi-document error:** Injecting `$ne` into both username and password fields may cause an internal server error if the query returns multiple documents and the application expects exactly one. Using `$regex` on the username field narrows the match.

## Attack Flow

### Step 1 — Confirm JSON content type

The login `POST /login` sends `Content-Type: application/json`.

### Step 2 — Inject operator into password (simple attempt)

```json
{"username": "administrator", "password": {"$ne": "invalid"}}
```

If "administrator" doesn't exist, this returns "invalid".

### Step 3 — Use regex on username + $ne on password

```json
{"username": {"$regex": "admin.*"}, "password": {"$ne": ""}}
```

Matches any username starting with "admin" and any non-empty password — bypasses authentication.

### Step 4 — Delete carlos

Navigate to `/admin` and delete carlos.

## Remediation

- Never pass raw user-supplied JSON directly into a MongoDB query object.
- Validate that credential fields are plain strings before use — reject objects.
- Use an ODM (e.g. Mongoose) with strict schema validation that rejects operator objects in string fields.
