# Lab: Discovering Vulnerabilities Quickly with Targeted Scanning

**Category:** Essential Skills
**Difficulty:** Practitioner
**Lab link:** [Discovering vulnerabilities quickly with targeted scanning](https://portswigger.net/web-security/essential-skills/using-burp-scanner-during-manual-testing/lab-discovering-vulnerabilities-quickly-with-targeted-scanning)

## Overview

The application processes XML server-side when checking product stock. The `productId` parameter is embedded into an XML document without sanitisation, allowing injection of XInclude directives. This lets an attacker read arbitrary files from the server.

## Key Concepts

- **XInclude injection:** When user input is embedded inside an XML document (not used as the full XML body), standard XXE DOCTYPE attacks don't apply. XInclude is an XML specification that allows one XML document to include another. By injecting `<xi:include>` directives, an attacker can include local files or remote URLs.
- **`parse="text"`:** By default, XInclude includes documents as XML and fails on non-XML files. The `parse="text"` attribute includes the resource as plain text, allowing arbitrary file reads.
- **Reflection via error:** The injected file content is reflected back in the "Invalid product ID" error message, making this an in-band read.
- **Targeted scan:** Burp Scanner's "Audit selected items" on the specific stock check request finds the XInclude injection quickly without crawling the entire site.

## Attack Flow

### Step 1 — Capture the stock check request

Browse to any product page and click **Check stock**. In Burp Proxy, find `POST /product/stock`.

### Step 2 — Run a targeted scan

Right-click the request → **Scan** → select **Audit selected items** → Scan.

Burp Scanner identifies XInclude injection in the `productId` parameter (or `storeId`), confirmed by out-of-band HTTP interaction with Burp Collaborator.

### Step 3 — Exploit to read /etc/passwd

Send the request to Repeater. Replace the body with:

```
productId=<foo xmlns:xi="http://www.w3.org/2001/XInclude"><xi:include href="file:///etc/passwd" parse="text"/></foo>&storeId=1
```

Keep `Content-Type: application/x-www-form-urlencoded`. Burp URL-encodes the value automatically.

### Step 4 — Read the response

The server responds with:

```json
"Invalid product ID: root:x:0:0:root:/root:/bin/bash\n..."
```

The full `/etc/passwd` file is returned in the error message. Submit it to solve the lab.

## Why XInclude, Not XXE?

Standard XXE requires control over the entire XML document (to inject a `<!DOCTYPE>` declaration). Here, the user input is embedded **inside** an existing XML structure on the server — only the element value is user-controlled, not the document root. XInclude works within element values, making it the correct technique for this scenario.

## Remediation

- Disable XInclude processing in the XML parser configuration.
- Never embed raw user input into XML documents; validate and escape all values before insertion.
- Use a whitelist for valid product IDs (e.g., integers only) and reject anything that doesn't match.
