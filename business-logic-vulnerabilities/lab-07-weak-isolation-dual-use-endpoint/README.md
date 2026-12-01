# Lab: Weak Isolation on Dual-Use Endpoint

**Category:** Business Logic Vulnerabilities
**Difficulty:** Practitioner
**Lab link:** [Weak isolation on dual-use endpoint](https://portswigger.net/web-security/logic-flaws/examples/lab-logic-flaws-weak-isolation-on-dual-use-endpoint)

## Overview

The change-password endpoint is shared between regular users and admin functionality. It only validates the `current-password` parameter if it is **present** in the request. By omitting it entirely and changing the `username` to `administrator`, any user can change the admin's password without knowing it.

## Key Concepts

- **Dual-use endpoint:** A single endpoint handles both regular and privileged operations, with insufficient isolation between the two code paths.
- **Conditional validation bypass:** The server checks `current-password` only when the parameter exists. Removing it skips the check entirely — a classic "absent parameter = no check" flaw.
- **Parameter-based privilege escalation:** Changing the `username` parameter targets any account, not just the authenticated user's.

## Exploit Flow

### Step 1 — Intercept the change-password request

Log in as `wiener`, submit the change-password form. The `POST` request looks like:
```
username=wiener&current-password=peter&new-password-1=test&new-password-2=test
```

### Step 2 — Modify the request in Repeater

- `username` → `administrator`
- Remove `current-password` parameter entirely
- `new-password-1` and `new-password-2` → any new password (e.g. `hacked`)

Final request body:
```
username=administrator&new-password-1=hacked&new-password-2=hacked
```

### Step 3 — Send

The server skips the current-password check — administrator's password is changed.

### Step 4 — Log in as administrator and delete carlos

Use `administrator / hacked` → `/admin` → delete carlos → lab solved.

## Remediation

- Always validate the current password server-side, regardless of whether the parameter is present — treat absence as failure.
- Verify that the `username` parameter matches the authenticated session's user; never allow cross-account operations without explicit privilege checks.
- Separate admin and user code paths rather than sharing a single endpoint with conditional logic.

## Key Takeaways

- Never make security checks conditional on parameter presence — an absent parameter should be treated as a failed check, not a skipped one.
- Dual-use endpoints are high-risk; always audit them for path-specific privilege assumptions.
- Always test: what happens if I remove this parameter? If security is bypassed, it's a flaw.
