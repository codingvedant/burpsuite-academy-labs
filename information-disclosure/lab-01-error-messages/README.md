# Lab: Information Disclosure in Error Messages

**Category:** Information Disclosure
**Difficulty:** Apprentice
**Lab link:** [Information disclosure in error messages](https://portswigger.net/web-security/information-disclosure/exploiting/lab-infoleak-in-error-messages)

## Overview

The application throws verbose, unhandled exceptions that include the full framework version in the error message. This exposes technology details an attacker can use to find known CVEs for that specific version.

## Key Concepts

- **Verbose error messages:** Unhandled exceptions that propagate to the user often include stack traces, class names, and framework/library versions — information that should never reach a production response.
- **Framework fingerprinting:** Knowing the exact version of a framework (e.g., Apache Struts 2.3.31) lets an attacker look up public CVEs and known exploits for that exact version.

## Attack Flow

### Step 1 — Trigger an error

Navigate to a product page and submit a non-integer `productId`:

```
GET /product?productId=abc HTTP/2
```

### Step 2 — Read the error message

The application throws an unhandled exception. The error page includes the framework version, e.g.:

```
Apache Struts 2.3.31
```

### Step 3 — Submit the version

Copy the version string from the error message and submit it to solve the lab.

## Remediation

- Configure a generic error handler that returns a user-friendly message without internal details.
- Never expose stack traces, class names, or dependency versions in production responses.
- Use HTTP 500 with a fixed message like "An error occurred" regardless of the exception type.
