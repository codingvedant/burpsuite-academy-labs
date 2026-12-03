# Lab: SQL Injection Vulnerability Allowing Login Bypass

**Category:** SQL Injection
**Difficulty:** Apprentice
**Lab link:** [SQL injection vulnerability allowing login bypass](https://portswigger.net/web-security/sql-injection/lab-login-bypass)

## Overview

The login form passes the username directly into a SQL query without sanitisation. Injecting a comment sequence into the username field bypasses password verification entirely, allowing login as any user.

## Key Concepts

- **Login bypass via comment injection:** Injecting `'--` after a username makes the query ignore the `AND password = '...'` condition, authenticating without a valid password.
- **Query truncation:** Everything after `--` is treated as a SQL comment and ignored by the database.

## Attack Flow

### Step 1 — Identify the injection point

The login form submits `username` and `password`. The underlying query is likely:
```sql
SELECT * FROM users WHERE username = 'wiener' AND password = 'peter'
```

### Step 2 — Inject into the username field

Enter:
- **Username:** `administrator'--`
- **Password:** anything (e.g. `x`)

Resulting query:
```sql
SELECT * FROM users WHERE username = 'administrator'--' AND password = 'x'
```

The `--` comments out the password check. The query returns the administrator row and login succeeds.

### Step 3 — Access the admin panel

Logged in as `administrator` — lab solved.

## Remediation

- Use parameterised queries; never concatenate user input into SQL strings.
- Implement account lockout and rate limiting on login endpoints.
