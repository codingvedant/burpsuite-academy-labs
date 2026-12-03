# Lab: Visible Error-Based SQL Injection

**Category:** SQL Injection
**Difficulty:** Practitioner
**Lab link:** [Visible error-based SQL injection](https://portswigger.net/web-security/sql-injection/blind/lab-sql-injection-visible-error-based)

## Overview

The `TrackingId` cookie is vulnerable to SQL injection. By injecting a subquery inside a `CAST()` to an incompatible type, PostgreSQL throws a type conversion error that includes the subquery result in the error message — leaking data visibly in the HTTP response without needing blind techniques.

## Key Concepts

- **Error-based data extraction:** When a database error message reflects the value that caused the error, you can force a type mismatch to leak any string value. `CAST(text_value AS int)` fails and PostgreSQL includes the offending value in the error.
- **Avoiding inner quotes:** Specifying a username with `'administrator'` inside the injection can conflict with the outer SQL string delimiters. Using `LIMIT 1` sidesteps the issue by fetching the first row without a WHERE clause.
- **TrackingId as injection point:** The cookie value is embedded in a SQL query server-side. Clearing the original value and starting with `'` closes the existing string and begins the injection.

## Attack Flow

### Step 1 — Confirm injection

Append `'` to the TrackingId cookie value and send the request. A 500 error confirms the injection point.

### Step 2 — Trigger a type conversion error leaking the password

```
TrackingId=' AND 1=CAST((SELECT password FROM users LIMIT 1) AS int)--
```

PostgreSQL attempts to cast the password string to an integer, fails, and returns an error:

```
ERROR: invalid input syntax for type integer: "s3cur3p4ssw0rd"
```

The password is revealed in the error message.

### Step 3 — Log in and solve

Use the leaked password to log in at `/login` as `administrator`.

## Notes

- If you use `WHERE username='administrator'` instead of `LIMIT 1`, the inner single quotes can cause a syntax error. Dollar-quoting (`$$administrator$$`) also works in PostgreSQL as an alternative.
- If the cookie value is too long, delete the original TrackingId value entirely and keep only the payload starting from `'`.

## Remediation

- Use parameterised queries (prepared statements) — never interpolate user input into SQL strings.
- Configure the database to suppress detailed error messages in production responses.
