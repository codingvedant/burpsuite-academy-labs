# Lab: Detecting NoSQL Injection

**Category:** NoSQL Injection
**Difficulty:** Apprentice
**Lab link:** [Detecting NoSQL injection](https://portswigger.net/web-security/nosql-injection/lab-nosql-injection-detection)

## Overview

The product category filter queries a MongoDB database with the user-supplied category value. Injecting a string operator that makes the condition always true bypasses the filter and returns all products, including unreleased ones.

## Key Concepts

- **NoSQL injection in MongoDB:** MongoDB queries are built from JavaScript-like expressions. Injecting operators or string syntax can alter query logic just like SQL injection alters SQL.
- **String injection vs operator injection:** This lab uses string injection — the input is embedded inside a string in the query. Breaking out of the string with `'` and appending a true condition (`||'1'=='1`) makes the entire expression evaluate to true.
- **Always-true payload:** `'||'1'=='1` closes the original string, appends `|| true`, and opens a new string to maintain syntax — returning all documents regardless of category.

## Attack Flow

### Step 1 — Confirm injection

```
/filter?category=Gifts'
```

An error or empty response confirms the input is embedded in the query without sanitisation.

### Step 2 — Inject always-true condition

```
/filter?category=Gifts'||'1'=='1
```

MongoDB evaluates `category == 'Gifts' || '1' == '1'` — always true. All products including unreleased ones are returned, solving the lab.

## Remediation

- Use parameterised queries or ODM (Object Document Mapper) methods that separate data from query logic.
- Validate and sanitise input — reject values containing `'`, `|`, `$`, or other operator characters.
