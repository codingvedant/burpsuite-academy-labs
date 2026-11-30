# Lab: Authentication Bypass via Flawed State Machine

**Category:** Business Logic Vulnerabilities
**Difficulty:** Practitioner
**Lab link:** [Authentication bypass via flawed state machine](https://portswigger.net/web-security/logic-flaws/examples/lab-logic-flaws-authentication-bypass-via-flawed-state-machine)

## Overview

The login process is a two-step state machine: authenticate with credentials, then select a role. If step 2 (role selection) is skipped by dropping the redirect request, the app never assigns a role and defaults to `administrator`. The flaw is assuming the user will always complete the full flow.

## Key Concepts

- **Flawed state machine:** The app relies on the user completing every step of a multi-step flow. Skipping a step leaves the app in an unexpected state with insecure defaults.
- **Default privilege escalation:** When no role is explicitly assigned, the app defaults to the highest privilege level instead of the lowest.

## Exploit Flow

### Step 1 — Enable Burp Intercept and log in

Submit credentials `wiener / peter` on the login page.

### Step 2 — Forward the POST /login request

The credentials are valid — forward this request through.

### Step 3 — Drop the role selector redirect

The app redirects to the role selection page. **Drop this request** in Burp instead of forwarding it.

### Step 4 — Disable Intercept and browse to `/`

Navigate to the homepage. The app defaulted to the administrator role since the selection was never made.

### Step 5 — Access /admin and delete carlos

Lab solved.

## Remediation

- Always default to the **least privileged** role when a flow is incomplete.
- Treat incomplete multi-step flows as unauthenticated — require re-completion rather than applying defaults.
- Validate that all required state machine steps are completed before granting access to any resource.

## Key Takeaways

- Multi-step flows must be robust against users skipping steps — both intentionally and accidentally.
- Never default to a privileged state; always default to the safest option.
- Test all multi-step authentication/authorization flows by dropping, repeating, or reordering requests.
