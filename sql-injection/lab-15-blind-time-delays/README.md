# Lab: Blind SQL Injection with Time Delays

**Category:** SQL Injection
**Difficulty:** Practitioner
**Lab link:** [Blind SQL injection with time delays](https://portswigger.net/web-security/sql-injection/blind/lab-time-delays)

## Overview

The `TrackingId` cookie is vulnerable to blind SQL injection. The application does not reflect query results or errors in the response, but it does execute the injected SQL. By triggering a time delay, the injection can be confirmed purely through response timing.

## Key Concepts

- **Blind SQL injection:** No data is returned in the response — the only observable effect is behaviour change (here, response time).
- **Time-based confirmation:** `pg_sleep(N)` pauses query execution for N seconds. A delayed response proves the injection is executing server-side.
- **String concatenation injection:** Using `||` appends the payload to the existing TrackingId value, keeping the original query valid while adding the sleep call.

## Attack Flow

### Step 1 — Inject the time delay payload

Modify the `TrackingId` cookie:

```
TrackingId=x'||pg_sleep(10)--
```

### Step 2 — Observe the delay

Send the request. The response takes ~10 seconds — confirming blind SQL injection execution.

The lab is solved as soon as the delay is observed.

## Notes

- This lab only requires confirming the injection via timing — no data extraction is needed.
- For MySQL/MariaDB the equivalent is `SLEEP(10)`.
- For Oracle: `dbms_pipe.receive_message(('a'),10)`.
- For Microsoft SQL Server: `WAITFOR DELAY '0:0:10'`.

## Remediation

- Use parameterised queries (prepared statements).
- Apply strict input validation — reject non-alphanumeric characters in tracking identifiers.
