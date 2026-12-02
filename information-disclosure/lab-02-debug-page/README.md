# Lab: Information Disclosure on Debug Page

**Category:** Information Disclosure
**Difficulty:** Apprentice
**Lab link:** [Information disclosure on debug page](https://portswigger.net/web-security/information-disclosure/exploiting/lab-infoleak-on-debug-page)

## Overview

A debug page has been left accessible in production. It dumps the PHP environment including all variables and secret keys — a common mistake when developers forget to remove or restrict diagnostic endpoints before deploying.

## Key Concepts

- **Debug pages in production:** Tools like `phpinfo()` are useful during development but expose the entire server environment (PHP version, loaded modules, environment variables, `$_SERVER`, `$_ENV`) if left accessible.
- **Source code comments:** Developers often leave commented-out links or TODOs pointing to debug paths in HTML source, which are visible to anyone who views the page source.

## Attack Flow

### Step 1 — Find the debug page reference

View the page source of the home page (Ctrl+U in browser or Burp). Look for an HTML comment referencing a debug URL:

```html
<!-- <a href=/cgi-bin/phpinfo.php>Debug</a> -->
```

### Step 2 — Visit the debug page

Navigate to the referenced path:

```
GET /cgi-bin/phpinfo.php HTTP/2
```

### Step 3 — Extract the secret key

The `phpinfo()` output includes all environment variables. Find `SECRET_KEY` (or similar) in the `$_ENV` / `Environment` section.

### Step 4 — Submit

Submit the secret key value to solve the lab.

## Remediation

- Remove all debug endpoints before deploying to production.
- If debug pages must exist, restrict them behind authentication and IP allowlists.
- Scrub HTML comments that reference internal paths from production builds.
- Use a build process that strips debug-only content automatically.
