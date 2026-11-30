# Lab: Inconsistent Handling of Exceptional Input

**Category:** Business Logic Vulnerabilities
**Difficulty:** Practitioner
**Lab link:** [Inconsistent handling of exceptional input](https://portswigger.net/web-security/logic-flaws/examples/lab-logic-flaws-inconsistent-handling-of-exceptional-input)

## Overview

The app truncates email addresses longer than 255 characters. The admin panel requires a `@dontwannacry.com` email domain. By registering with a specially crafted long email, the confirmation is sent to the full (untruncated) address routed to the exploit server, but the stored email is truncated — ending at `@dontwannacry.com` — granting admin access.

## Key Concepts

- **Exceptional input handling inconsistency:** The app sends email to the original address but stores the truncated version — the two operations apply different logic to the same input.
- **Email truncation abuse:** Truncation at 255 chars can be weaponized to strip a legitimate-looking subdomain suffix, leaving an attacker-controlled domain fragment.
- **Domain suffix routing:** `@dontwannacry.com.exploit-server.net` routes to `exploit-server.net` while appearing to involve `dontwannacry.com`.

## Exploit

### Email construction

| Component | Length |
|-----------|--------|
| `@dontwannacry.com` (target domain) | 17 chars |
| Filler `a` chars (255 − 17) | 238 chars |
| `.exploit-server.net` suffix (appended) | varies |
| **Total before truncation** | > 255 chars |
| **After truncation to 255** | `aaa...@dontwannacry.com` |

### Registration email

```
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaa@dontwannacry.com.exploit-SERVER.exploit-server.net
```
(238 × `a`, no line breaks — shown split here for readability)

### Steps

1. Register with the crafted email above (using your exploit server host)
2. Confirmation link arrives at the exploit server email client — click it
3. Log in — your stored email is now `aaa...@dontwannacry.com`
4. Access `/admin` and delete carlos

## Remediation

- Apply the same length enforcement consistently across all operations (storage AND delivery).
- Reject emails that exceed the maximum length at the point of submission — don't silently truncate.
- Validate the final stored email domain, not the submitted one.

## Key Takeaways

- Truncation applied inconsistently between sending and storing creates an exploitable discrepancy.
- Always test input fields at boundary lengths (max length, max+1, max+N).
- Domain-based access control is only safe if the full email lifecycle enforces it consistently.
