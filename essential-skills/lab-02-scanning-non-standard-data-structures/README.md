# Lab: Scanning Non-Standard Data Structures

**Category:** Essential Skills
**Difficulty:** Practitioner
**Lab link:** [Scanning non-standard data structures](https://portswigger.net/web-security/essential-skills/using-burp-scanner-during-manual-testing/lab-scanning-non-standard-data-structures)

## Overview

The session cookie uses a non-standard structure: `<data>:<token>`. The data portion is stored server-side and reflected in the account page without sanitisation, creating a stored XSS vulnerability. Burp Scanner cannot find this automatically because it doesn't recognise the structure — a custom insertion point is required to scan inside the cookie's data field.

## Key Concepts

- **Non-standard data structure:** The session cookie has a custom `data:token` format rather than a plain opaque token. The data portion is a user-controlled field stored and rendered server-side.
- **Custom insertion point:** Burp Scanner's "Audit selected items" with manually defined insertion points lets you tell Burp exactly where to inject inside a parameter. Without this, the scanner treats the whole cookie as an opaque value and misses the injection point inside it.
- **Stored XSS via cookie:** The malicious payload stored in the cookie's data field is later rendered as raw HTML when an admin views the user list or activity log, causing XSS to execute in the admin's browser.

## Attack Flow

### Step 1 — Identify the non-standard cookie structure

Log in as `wiener:peter`. In Burp Proxy, inspect the `session` cookie — it looks like:
```
wiener:wD6ktll0qxyan09HSWQDWHAIJQA1tmUw
```
The first segment (before `:`) is user-controlled data stored server-side. The second segment is the session token.

### Step 2 — Define a custom insertion point

In Proxy HTTP history, right-click `GET /my-account` → **Scan** → **Audit selected items** → **Next** → define an insertion point by highlighting only the data portion of the cookie (before the `:`). Run the scan.

### Step 3 — Scanner finds stored XSS

Burp Scanner injects payloads into the highlighted insertion point and identifies a stored XSS — the data value is reflected unsanitised in the page HTML, triggering an out-of-band callback to Burp Collaborator.

### Step 4 — Exploit to delete carlos

Craft a session cookie where the data portion is an XSS payload that deletes carlos:

```
<svg/onload=fetch('/admin/delete?username=carlos')>:REAL_SESSION_TOKEN
```

URL-encode and send:

```
GET /my-account?id=wiener HTTP/2
Cookie: session=%3csvg%2fonload%3dfetch%28%27%2fadmin%2fdelete%3fusername%3dcarlos%27%29%3e%3a<TOKEN>
```

The server stores the malicious payload as the session username. When the admin bot visits the page that renders all user sessions, the payload fires in their browser — their admin credentials execute the `fetch('/admin/delete?username=carlos')` request.

## Why This Is Hard to Find Manually

The cookie looks like a normal opaque session token. Without decoding it and recognising the `data:token` structure, there is no obvious indication that the data portion is user-controlled input stored and rendered server-side. Targeted scanning with a defined insertion point surfaces the vulnerability in seconds.

## Remediation

- HTML-encode all user-supplied values before inserting them into the DOM.
- Do not store raw user input in a cookie field that gets rendered as HTML.
- Use a single opaque session token with no embedded user-controlled data.
