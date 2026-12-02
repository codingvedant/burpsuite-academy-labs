# Lab: Source Code Disclosure via Backup Files

**Category:** Information Disclosure
**Difficulty:** Apprentice
**Lab link:** [Source code disclosure via backup files](https://portswigger.net/web-security/information-disclosure/exploiting/lab-infoleak-via-backup-files)

## Overview

A backup copy of a source file has been left in the web root. The path is listed in `/robots.txt`. The backup file contains a hardcoded database password that can be submitted to solve the lab.

## Key Concepts

- **Backup files in web root:** Editors and deployment tools sometimes leave backup copies (`.bak`, `~`, `.orig`, `.swp`) of source files accessible via HTTP. These expose source code that may contain credentials, API keys, or business logic.
- **robots.txt as a recon source:** The `Disallow` entries in `/robots.txt` reveal paths the site owner wants hidden from search engines — but the file itself is public, making it a roadmap for attackers.

## Attack Flow

### Step 1 — Read robots.txt

```
GET /robots.txt HTTP/2
```

Response reveals a disallowed path, e.g.:
```
Disallow: /backup
```

### Step 2 — Browse the backup directory

Navigate to the listed path and find a backup source file, e.g.:
```
GET /backup/ProductTemplate.java.bak HTTP/2
```

### Step 3 — Extract the password

The backup file contains the application source including a hardcoded database connection string, e.g.:

```java
String connectionString = "jdbc:postgresql://localhost/postgres?user=postgres&password=abc123secret";
```

### Step 4 — Submit

Submit the password value to solve the lab.

## Remediation

- Add `*.bak`, `*~`, `*.orig`, `*.swp` to `.gitignore` and web server deny rules.
- Never hardcode credentials in source code — use environment variables or a secrets manager.
- `robots.txt` is not a security control; do not rely on it to hide sensitive paths.
